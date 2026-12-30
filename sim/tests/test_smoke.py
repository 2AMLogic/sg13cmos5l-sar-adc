"""Harness wiring on SG13CMOS5L.

    python3 -m unittest discover -s sim/tests -t sim      # from the repo root

The fake-PDK tests need no PDK or simulator. ``RealPdkTest`` needs the pinned
PDK with its OSDI objects (sim/README.md) and is skipped without them.
"""

import contextlib
import dataclasses
import io
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from harness import cli, runner
from harness.corners import CORNERS, build_grid
from harness.pdk import PdkConfigError, PdkNotFound, find_pdk
from harness.report import build_record
from harness.testbench import load

SIM = Path(__file__).resolve().parents[1]
SMOKE = SIM / "smoke-pdk"
PINS = json.loads((SIM / "toolchain.json").read_text())
CONFIG = json.loads((SIM / "pdk.json").read_text())
MOS = ("mos_tt", "mos_ff", "mos_ss", "mos_fs", "mos_sf")
CAP = ("cap_typ", "cap_bcs", "cap_wcs")
DROPPED = "Unknown model type cap_cmomi - ignored"

#: Stands in for ngspice: exit 0 and a complete set of measurements, plus
#: whatever $FAKE_DIAGNOSTIC says.
FAKE_NGSPICE = """#!/bin/sh
if [ "$1" = "--version" ]; then echo "** ngspice-46 : fake"; exit 0; fi
[ -n "$FAKE_DIAGNOSTIC" ] && echo "$FAKE_DIAGNOSTIC"
echo "m_id_on_a = 4.0e-04"
echo "m_cap_f = 1.0e-13"
"""


def fake_pdk(root: Path) -> Path:
    variant = root / CONFIG["default_variant"]
    for key, sections in (("model_lib", MOS), ("cap_lib", CAP)):
        lib = variant / CONFIG[key]
        lib.parent.mkdir(parents=True, exist_ok=True)
        lib.write_text("".join(f".LIB {s}\n.ENDL {s}\n" for s in sections))
    (variant / CONFIG["osdi_dir"]).mkdir(parents=True)
    for name in CONFIG["osdi"]:
        (variant / CONFIG["osdi_dir"] / name).write_bytes(b"")
    (variant / "SOURCES").write_text(PINS["pdk_version"] + "\n")
    return variant


class FakePdkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.variant = fake_pdk(self.tmp / "pdk")
        fake = self.tmp / "bin" / "ngspice"
        fake.parent.mkdir()
        fake.write_text(FAKE_NGSPICE)
        fake.chmod(0o755)
        env = mock.patch.dict(os.environ, {
            "SG13CMOS5L_PDK_PATH": str(self.variant),
            "PDK": CONFIG["default_variant"],
            "PATH": f"{fake.parent}{os.pathsep}{os.environ['PATH']}",
            "FAKE_DIAGNOSTIC": "",
        })
        env.start()
        self.addCleanup(env.stop)

    def run_cli(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["run", str(SMOKE), "--no-write",
                             "--workdir", str(self.tmp / "work")])
        return code, out.getvalue() + err.getvalue()

    def record(self):
        tb, pdk = load(SMOKE), find_pdk()
        points = build_grid([CORNERS["tt"]], [27.0], [1.2])
        results = runner.run_grid(tb, pdk, points, self.tmp / "record")
        return results, build_record(
            tb, pdk, points, results, "ngspice-46", SIM.parent, "test",
            "2000-01-01T00:00:00+00:00", 0.0)

    def test_complete_run_passes_the_dropped_device_control(self):
        # Spread checks need real corners, so only the point status is asserted.
        results, record = self.record()
        self.assertEqual(results[0].status, "ok", results[0].message)
        self.assertNotEqual(record["status"], "error")

    def test_parallel_grid_keeps_input_order_when_second_point_finishes_first(self):
        points = build_grid([CORNERS["tt"], CORNERS["ff"]], [27.0], [1.2])
        first, second = points
        second_reported = threading.Event()
        reported = []

        def run_point(tb, pdk, point, workdir, **kwargs):
            if point == first:
                self.assertTrue(second_reported.wait(timeout=5), "second point was not reported")
            return runner.PointResult(point, "failed" if point == second else "ok")

        def on_result(result):
            reported.append(result)
            if result.point == second:
                second_reported.set()

        with mock.patch.object(runner, "run_point", side_effect=run_point):
            results = runner.run_grid(load(SMOKE), find_pdk(), points, self.tmp,
                                      jobs=2, on_result=on_result)

        self.assertEqual([r.point for r in reported], [second, first])
        self.assertEqual([r.point for r in results], points)
        self.assertEqual([r.status for r in results], ["ok", "failed"])

    def test_dropped_device_fails_despite_zero_exit_and_full_output(self):
        os.environ["FAKE_DIAGNOSTIC"] = DROPPED
        results, record = self.record()
        self.assertEqual(results[0].status, "failed")
        self.assertIn(DROPPED, results[0].message)
        self.assertEqual(set(results[0].measurements), {"id_on_a", "cap_f"})
        self.assertEqual(record["status"], "error")
        code, text = self.run_cli()
        self.assertEqual(code, 1, text)
        self.assertIn("0/5 points ok", text)

    def test_missing_osdi_object_fails_before_simulating(self):
        for name in CONFIG["osdi"]:
            with self.subTest(name):
                path = self.variant / CONFIG["osdi_dir"] / name
                path.unlink()
                code, text = self.run_cli()
                self.assertEqual(code, 1, text)
                self.assertIn(name, text)
                self.assertFalse((self.tmp / "work").exists())
                path.write_bytes(b"")

    def test_missing_section_fails_before_simulating(self):
        lib = self.variant / CONFIG["cap_lib"]
        lib.write_text(lib.read_text().replace(".LIB cap_wcs\n", ""))
        code, text = self.run_cli()
        self.assertEqual(code, 1, text)
        self.assertIn("cap_wcs", text)

    def test_wrong_section_count_fails_before_simulating(self):
        for sections in [("mos_tt",), ("mos_tt", "cap_typ", "extra")]:
            with self.subTest(sections=sections):
                corner = dataclasses.replace(CORNERS["tt"], sections=sections)
                with mock.patch.dict(CORNERS, tt=corner):
                    code, text = self.run_cli()
                self.assertEqual(code, 1, text)
                self.assertIn("corner 'tt'", text)
                self.assertIn("one section per family", text)
                self.assertFalse((self.tmp / "work").exists())

    def test_other_revision_is_refused(self):
        (self.variant / "SOURCES").write_text("0" * 40 + "\n")
        code, text = self.run_cli()
        self.assertEqual(code, 3, text)

    def test_revision_from_store_marker(self):
        (self.variant / "SOURCES").unlink()
        self.assertEqual(find_pdk().version, "unknown")
        (self.variant / ".pdk-store.json").write_text(
            json.dumps({"name": CONFIG["default_variant"], "version": "abc"}))
        self.assertEqual(find_pdk().version, "abc")

    def test_deck_selects_each_family_from_its_own_library(self):
        tb, pdk = load(SMOKE), find_pdk()
        self.assertEqual([CORNERS[n].sections[0] for n in ("tt", "ff", "ss", "fs", "sf")],
                         list(MOS))
        point = build_grid([CORNERS["tt_cap_wcs"]], [27.0], [1.2])[0]
        deck = runner.compose_deck(tb, pdk, point)
        self.assertIn('cornerMOSlv.lib" mos_tt\n', deck)
        self.assertIn('cornerCAP.lib" cap_wcs\n', deck)
        self.assertLess(deck.index("pre_osdi "), deck.index("\n  op\n"))


class BuildOsdiTest(unittest.TestCase):
    def test_rejects_installs_before_fetch_or_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "sim/tools/build-osdi.sh"
            script.parent.mkdir(parents=True)
            shutil.copy(SIM / "tools/build-osdi.sh", script)
            curl = Path(tmp) / "curl"
            curl.write_text("#!/bin/sh\nexit 1\n")
            curl.chmod(0o755)
            env = {**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}"}
            for install in ("unmanaged", "store", "redirected"):
                with self.subTest(install=install):
                    root = Path(tmp) / install
                    variant = fake_pdk(root)
                    (variant / "libs.tech/verilog-a").mkdir()
                    osdi = variant / CONFIG["osdi_dir"]
                    if install != "unmanaged":
                        subprocess.run(["git", "init", "-q", root], check=True)
                    if install == "store":
                        (variant / ".pdk-store.json").write_text("{}")
                    if install == "redirected":
                        osdi.rename(Path(tmp) / "shared")
                        osdi.symlink_to(Path(tmp) / "shared", target_is_directory=True)
                    for name in ("mosvar.osdi", "r3_cmc.osdi"):
                        (osdi / name).write_bytes(b"existing model")
                    before = {p.name: p.read_bytes() for p in osdi.iterdir()}
                    result = subprocess.run(
                        ["bash", script], env={**env, "PDK_ROOT": str(root)},
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 3, result.stderr)
                    self.assertIn("sim/build/IHP-Open-PDK", result.stderr)
                    self.assertFalse((script.parents[1] / "build").exists())
                    self.assertEqual({p.name: p.read_bytes() for p in osdi.iterdir()}, before)


def real_pdk():
    try:
        pdk = find_pdk()
    except (PdkNotFound, PdkConfigError):
        return None
    if pdk.missing_osdi() or pdk.version != PINS["pdk_version"]:
        return None
    return pdk if shutil.which("ngspice") else None


@unittest.skipUnless(real_pdk(), "pinned PDK with OSDI objects (and ngspice) not available")
class RealPdkTest(unittest.TestCase):
    def run_points(self, pdk, corners):
        points = build_grid([CORNERS[c] for c in corners], [27.0], [1.2])
        with tempfile.TemporaryDirectory() as work:
            return runner.run_grid(load(SMOKE), pdk, points, Path(work))

    def test_controls(self):
        pdk = real_pdk()
        self.assertEqual(pdk.missing_sections(CORNERS.values()), [])
        results = self.run_points(pdk, ["tt", "ff", "ss", "tt_cap_bcs", "tt_cap_wcs"])
        for result in results:
            self.assertEqual(result.status, "ok", result.message)
        current = {r.point.corner.name: r.measurements["id_on_a"] for r in results}
        cap = {r.point.corner.name: r.measurements["cap_f"] for r in results}
        self.assertGreater(current["ff"] / current["tt"] - 1, 0.05)
        self.assertLess(current["ss"] / current["tt"] - 1, -0.05)
        for name in ("tt_cap_bcs", "tt_cap_wcs"):
            self.assertLessEqual(abs(cap[name] / cap["tt"] - 1), 1e-6)

    def test_unloaded_models_fail_the_point(self):
        result = self.run_points(dataclasses.replace(real_pdk(), osdi=()), ["tt"])[0]
        self.assertNotEqual(result.status, "ok")


if __name__ == "__main__":
    unittest.main()

# sim

Testbenches and PVT corner results (ngspice). `harness/` runs them (see
[harness/README.md](harness/README.md)). So far there is one bench,
`smoke-pdk`, which proves the wiring to the PDK and says nothing about the ADC.
[`sampling-switch`](sampling-switch/README.md) is the input sampling front end,
run through `klt sim` on the batch fleet.
[`cdac-switching`](cdac-switching/README.md) is the reference switches and the
switch-drive decode, with a 45-point settling grid.

## PDK pin

`pdk.json` / `toolchain.json`: IHP-Open-PDK commit
`f7bca32694fe3d58be0cc7d9df4b9f5db7161a14`. The harness refuses any other
revision.

Why this commit and not the `v.0.4.0` release (`266cbed6`): the low-voltage MOS
and capacitor model files and the Verilog-A sources are identical between the
two (they differ in diode, resistor and HBT models, none used here);
[sg13cmos5l-bandgap](https://github.com/2AMLogic/sg13cmos5l-bandgap) pins the
same commit, so the two blocks' results are comparable; and it is the revision
in the fleet PDK store. Moving the pin needs a new record.

## Setup (Linux x86_64)

From the repo root. Everything lands in the git-ignored `sim/build/`; nothing
is installed system-wide. Needs git, curl, dpkg-deb, gcc, g++, make, bison,
flex and Python >= 3.10.

```bash
# 1. PDK. Both ihp-sg13g2/ and ihp-sg13cmos5l/ are needed: MOS files are relative symlinks.
git init sim/build/IHP-Open-PDK
git -C sim/build/IHP-Open-PDK fetch --depth 1 https://github.com/IHP-GmbH/IHP-Open-PDK f7bca32694fe3d58be0cc7d9df4b9f5db7161a14
git -C sim/build/IHP-Open-PDK checkout FETCH_HEAD
export PDK_ROOT="$PWD/sim/build/IHP-Open-PDK" PDK=ihp-sg13cmos5l

# 2. OSDI objects (checksum-pinned openvaf-r, then the PDK's own compile script).
sim/tools/build-osdi.sh

# 3. ngspice 46 with OSDI (skip if ngspice >= 46 with OSDI is already on PATH).
mkdir -p sim/build/ngspice-src
curl -fL -o sim/build/ngspice-src/ngspice-46.tar.gz \
  https://downloads.sourceforge.net/project/ngspice/ng-spice-rework/46/ngspice-46.tar.gz
echo "a0d1699af1940b06649276dcd6ff5a566c8c0cad01b2f7b5e99dedbb4d64c19b  sim/build/ngspice-src/ngspice-46.tar.gz" | sha256sum -c
tar -xzf sim/build/ngspice-src/ngspice-46.tar.gz -C sim/build/ngspice-src
prefix="$PWD/sim/build/ngspice-46"
( mkdir -p sim/build/ngspice-src/ngspice-46/release && cd sim/build/ngspice-src/ngspice-46/release &&
  ../configure --prefix="$prefix" --enable-osdi --enable-klu --with-x=no --with-readline=no --disable-debug &&
  make -j2 && make install )
export PATH="$prefix/bin:$PATH"
```

Use a private Git checkout for step 2. The builder rejects shared PDK stores
and redirected OSDI directories before downloading anything. It compiles in a
temporary directory and checks the required objects before replacing the old
ones. The harness can use a provisioned store directly.

The floor is ngspice 46: the oldest major these OSDI 0.4 objects have been run
on here. Older majors are unverified. A `.spiceinit` in your home directory is
still read by ngspice; the records here were taken without one.

## Smoke bench

```bash
cd sim
python3 -m harness.cli run smoke-pdk --subset-reason "harness wiring smoke: 27 C, 1.2 V only"
python3 -m harness.cli run smoke-pdk --no-write     # reproduce without adding a record
python3 -m harness.cli selftest smoke-pdk           # corners forced to typical must stop moving Id
cd .. && python3 -m unittest discover -s sim/tests -t sim
```

| Quantity | Definition |
|---|---|
| `id_on_a` (A) | `sg13_lv_nmos` W=1 um L=0.13 um ng=1; drain and gate at 1.2 V, source and bulk at 0; current into the drain, DC operating point |
| `cap_f` (F) | `cap_cmomi` w=l=10 um, Metal1..Metal4, double feed; PLUS driven (0 V DC bias, 1 V AC), MINUS at 0, SUB tied to 0 by the PDK wrapper; C = -Im(I)/(2 pi f) at 1 MHz |

`cap_f` is effectively the PLUS-MINUS capacitance. The model's substrate oxide
shunt hangs off the MINUS-side internal node, which is grounded here (apart
from the series resistance), so that parasitic is **not** included.

The default smoke point is corner `tt` = `mos_tt` + `cap_typ`, 27 C, 1.2 V. To
reproduce the comparisons, read the "Points" table of the record:

| Comparison | Sections changed | Tolerance |
|---|---|---|
| MOS only | `tt` vs `ff` (`mos_ff`), `tt` vs `ss` (`mos_ss`) | \|Id/Id_tt - 1\| > 5 % |
| Capacitor only | `tt` vs `tt_cap_bcs` (`cap_bcs`), `tt_cap_wcs` (`cap_wcs`) | \|C/C_tt - 1\| <= 1e-6 |

The capacitance does not move because every `cornerCAP.lib` section includes
the same nominal `cap_cmomi.lib`: the PDK has no MoM process or mismatch data.
This is a missing model, not a corner-stable capacitor.

A missing OSDI object stops the run before simulating. A device ngspice drops
(`Unknown model type ... - ignored`) fails the point even at exit status 0 with
every measurement printed.

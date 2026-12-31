import re, shutil, sys, pathlib
src = pathlib.Path("sim/build/p1/v2")
def make(name, fn):
    d = pathlib.Path("sim/build")/name; d.mkdir(exist_ok=True)
    out, extra = [], {}
    for line in (src/"core.spice").read_text().splitlines():
        out.append(fn(line, extra))
    (d/"core.spice").write_text("\n".join(out + list(extra.values()))+"\n")
    for f in ("v2.spice","v2.request.json"): shutil.copy(src/f, d/f)
def boost(line, extra, pat, hi):
    p = line.split()
    if p and re.match(pat, p[0]):
        g = p[2]
        if g.startswith("en_"):
            extra[g] = f"Bbst_{g} bst_{g} 0 V={hi}*v({g})/v(vddr)"
            p[2] = f"bst_{g}"
    return " ".join(p) if p else line
make("boost_cm", lambda l,e: boost(l,e,r"XMcm_",1.5))
make("boost_all", lambda l,e: boost(l,e,r"XM(cm|rn|in)_",1.5))

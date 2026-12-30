import sys, shutil, pathlib, json
sys.path.insert(0,"sim/cdac-switching")
import make_testbench as mt, sizing_probe as sp
def run(name, wcm, cb_total, scale, n5=None):
    d = pathlib.Path("sim/build")/name; d.mkdir(exist_ok=True)
    core = mt.core(ref_widths=(wcm,300,120), monitors=False, boost=False).splitlines()
    units = dict(mt.L.ELEMENTS)
    out=[]
    for line in core:
        if line.startswith("XMcm_"):
            p=line.split(); tag=p[0][5:]; s,el=tag.split("_"); u=units[el]
            main=mt.width(wcm,u); k=main/scale
            bp=f"bp_{s}_{el}"; t=f"{tag}v"
            for n,(dd,g,src,b,kind,w) in mt.SS.BOOT.items():
                dd,g,src,b=(x.format(t=t,i="vcmn",o=bp,c=f"en_cm_{el}",cb=f"enb_cm_{el}") for x in (dd,g,src,b))
                if n=="ms": w=main
                else: w=round(max(0.15,w*k*(n5 if n5 and n=="n5" else 1)),3)
                out.append(mt.mos(f"{n}_{t}",dd,g,src,b,kind,w))
            out.append(f"Xcb_{t} p_{t} n_{t} cap_cmomi {mt.SS.UNIT} m={max(1,round(cb_total*u/512))}")
        else: out.append(line)
    (d/"core.spice").write_text("\n".join(out)+"\n")
    for f in ("v2.spice","v2.request.json"): shutil.copy(f"sim/build/p1/v2/{f}", d/f)
for a in sys.argv[1:]:
    n,w,c,s,*r = a.split(":")
    run(n,float(w),float(c),float(s),float(r[0]) if r else None)

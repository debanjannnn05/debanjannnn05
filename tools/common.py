"""Shared look: palette, fonts, panel frame, scale ruler, DR monogram. Standard library only."""
import base64
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
INK, INK2, LINE = "#07080f", "#0e101c", "#262a42"
TXT, DIM, SUB = "#f3efe6", "#a9acc6", "#b7bad2"
AMBER, COPPER, VIOLET, ICE = "#ffb43a", "#e8794a", "#9b7bff", "#a9d8ff"

def b64(p): return base64.b64encode(Path(p).read_bytes()).decode()
_z = None
def raster(name):
    """A rendered layer: loose in assets/raster (what the daily workflow needs) or packed in tools/layers.zip (everything else)."""
    global _z
    if (A / "raster" / name).exists(): return (A / "raster" / name).read_bytes()
    if _z is None: import zipfile; _z = zipfile.ZipFile(ROOT / "tools" / "layers.zip")
    return _z.read(name)
def jpg(name): return f"data:image/{'webp' if name.endswith('webp') else 'jpeg'};base64," + base64.b64encode(raster(name)).decode()
def img(name, x, y, w, h, extra="", inner=""):
    """Embedded photo layer, placed in panel units."""
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" href="{jpg(name)}" {extra}>{inner}</image>'
def loop(attr, vals, dur, times=None, begin=0, spline=False, typ=None):
    """SMIL loop. begin is negative seconds into the cycle; typ makes it an animateTransform."""
    v = ";".join(str(x) for x in vals); k = f' keyTimes="{";".join(f"{x:.4g}" for x in times)}"' if times else ""
    s = f' calcMode="spline" keySplines="{";".join([".45 0 .55 1"] * (len(vals) - 1))}"' + ("" if times else f' keyTimes="{";".join(f"{i/(len(vals)-1):.4g}" for i in range(len(vals)))}"') if spline else ""
    b = f' begin="{begin:.2f}s"' if begin else ""; tag = f'animateTransform attributeName="transform" type="{typ}"' if typ else f'animate attributeName="{attr}"'
    return f'<{tag} values="{v}"{k}{s} dur="{dur}s"{b} repeatCount="indefinite"/>'
def pulse(d, col, dur, begin=0, w=1.0, ln=9, hot="#fff6e4", window=1.0):
    """A packet of light running under the solder mask, brightest at its head and trailing off. window<1 pauses between runs."""
    o = []; kt = f' keyTimes="0;{window:.3g};1"' if window < 1 else ""; z = ln * 2.4
    for l, sw, op, c in ((z, 2.0, .16, col), (z * .62, 2.3, .30, col), (z * .45, 9, .10, col), (z * .34, 5, .20, col), (z * .30, 2.4, .55, col), (z * .12, 2.2, .9, hot)):          # heads aligned, tails staggered
        e = f"{l - 100 - z:.1f}"; vals = f"{l:.1f};{e}" + (f";{e}" if window < 1 else "")
        o.append(f'<path d="{d}" pathLength="100" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="{sw*w:.1f}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{l:.1f} 400" stroke-dashoffset="{l+3:.1f}"><animate attributeName="stroke-dashoffset" values="{vals}"{kt} dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/></path>')
    return "".join(o)
def fonts():
    f = lambda fam, w, n: f"@font-face{{font-family:{fam};font-weight:{w};src:url(data:font/woff2;base64,{b64(A/'fonts'/n)}) format('woff2')}}"
    return ("<style>" + f("CP", 700, "chakra-petch-700.woff2") + f("CP", 500, "chakra-petch-500.woff2") + f("JM", 500, "jetbrains-mono-500.woff2")
      + ".d{font-family:CP,'Segoe UI',sans-serif;font-weight:700}.e{font-family:CP,'Segoe UI',sans-serif;font-weight:500}.m{font-family:JM,Consolas,monospace;font-weight:500}</style>")
def t(x, y, s, size, fill=TXT, cls="e", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'
def pow10(n, size):
    return f'10<tspan dy="{-size*.38:.1f}" font-size="{size*.68:.1f}">{"−" if n < 0 else ""}{abs(n)}</tspan><tspan dy="{size*.38:.1f}"> m</tspan>'
def anim(attr, vals, dur, times=None, extra=""):
    v = ";".join(str(x) for x in vals); k = f' keyTimes="{";".join(f"{x:.4g}" for x in times)}"' if times else ""
    return f'<animate attributeName="{attr}" values="{v}"{k} dur="{dur}s" repeatCount="indefinite" {extra}/>'
def ruler(exp, x=742, y=58):
    """Log ruler from 1 nm to the galaxy: one tick per power of ten."""
    s = [f'<path d="M{x} {y}H{x+300}" stroke="{LINE}" stroke-width="2"/>']
    for e in range(-9, 22):
        X = x + (e + 9) * 10; big = e % 5 == 0 or e in (-9, 21)
        s.append(f'<path d="M{X} {y}v{-12 if big else -6}" stroke="{AMBER if e == exp else "#4a4f70"}" stroke-width="{3 if e == exp else 1.5}"/>')
    X = x + (exp + 9) * 10
    s.append(f'<circle cx="{X}" cy="{y}" r="6" fill="{AMBER}"/><circle cx="{X}" cy="{y}" r="6" fill="none" stroke="{AMBER}">{anim("r",[6,20],2.6)}{anim("opacity",[.9,0],2.6)}</circle>')
    s.append(t(x + 410, y + 5, pow10(exp, 26), 26, AMBER, "d", "end"))
    return "".join(s)
def svg(w, h, body, label, title=None, sub=None, exp=None, defs="", bg=True):
    """Panel outline has one cut corner: the pin-1 notch that tells you which way round a chip goes."""
    c = 26; P = f"M{c} 1H{w-9}a8 8 0 0 1 8 8V{h-9}a8 8 0 0 1-8 8H9a8 8 0 0 1-8-8V{c}Z"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">', fonts(),
         f'<defs><clipPath id="pn"><path d="{P}"/></clipPath>{defs}</defs><g clip-path="url(#pn)">']
    if bg: o.append(f'<rect width="{w}" height="{h}" fill="{INK}"/>')
    o.append(body)
    if title: o.append(t(44, 66, title, 38, TXT, "d"))
    if sub: o.append(t(44, 98, sub, 20, SUB))
    if exp is not None: o.append(ruler(exp))
    o.append(f'</g><path d="{P}" fill="none" stroke="{LINE}" stroke-width="2"/></svg>')
    return "".join(o)

# ---- DR monogram: two letters drawn as copper traces with 45-degree corners, ending in vias ----
D_ = "M0 0H34L54 20V60L34 80H0Z"; R_ = "M74 80V0H110L126 16V32L110 48H74M102 48L128 80"
def monogram(x, y, s, col=AMBER, w=11, live=True):
    via = lambda a, b: f'<circle cx="{a}" cy="{b}" r="8.5" fill="{INK}" stroke="{col}" stroke-width="5"/>'
    p = f'<path d="{D_}{R_}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
    run = "" if not live else f'<path d="{D_}" pathLength="100" fill="none" stroke="#fff6dd" stroke-width="{w*.42:.1f}" stroke-linecap="round" stroke-dasharray="14 86">{anim("stroke-dashoffset",[100,0],2.8)}</path><path d="{R_}" pathLength="100" fill="none" stroke="#fff6dd" stroke-width="{w*.42:.1f}" stroke-linecap="round" stroke-dasharray="14 86">{anim("stroke-dashoffset",[100,0],2.8)}</path>'
    return f'<g transform="translate({x} {y}) scale({s})">{p}{run}{via(0,0)}{via(0,80)}{via(74,80)}{via(128,80)}</g>'
def write(name, s):
    (A / name).write_text(s, encoding="utf-8"); print(f"{name:20s}{len(s)//1024:5d} KB")

# Genera assets/*.svg del README de perfil: portada animada + una tarjeta por proyecto.
# Desde la raíz del repo:  pip install fonttools brotli  y  python generador/gen.py
# Las fuentes y el logo se bajan de fabosistemas.com (no se suben: la licencia de Satoshi no deja redistribuirla).
import base64, io, os, re, urllib.request
from html import escape
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
def get(name): return urllib.request.urlopen("https://fabosistemas.com/" + name).read()
DATA = {n: get(n + ".woff2") for n in ("satoshi", "jetbrains-mono")}
def font(name): return TTFont(io.BytesIO(DATA[name]))
os.makedirs(OUT, exist_ok=True)

LOGO = re.search(r"<svg[^>]*>(.*)</svg>", get("fabosistemas-logo.svg").decode(), re.S).group(1)

CARDS = [
    dict(slug="laboratorio", title="El Laboratorio de Fabo", bg=("#14301f", "#0a1a11"), accent="#3ddc84", glyph="{}",
         desc="2.054 ejercicios resueltos de 21 materias"),
    dict(slug="clases", title="Clases 1 a 1", bg=("#2357e0", "#12348f"), accent="#b9ccff", glyph="1:1",
         desc="Con un profe que ya cursó tu materia"),
    dict(slug="secundaria", title="Informática 3°", bg=("#118a4f", "#09502e"), accent="#9ff5c6", glyph=">_",
         desc="Python desde cero, con la tortuga"),
    dict(slug="links", title="Comunidad", bg=("#6534c4", "#3b1d7c"), accent="#d9c4ff", glyph="@",
         desc="Redes, videos y grupos de WhatsApp"),
]
TERM = [  # (subdominio, color, detalle)
    ("laboratorio", "#3ddc84", ""),
    ("clases", "#7aa2ff", ""),
    ("secundaria", "#4fd18b", ""),
    ("links", "#b18cff", ""),
    ("cadp", "#f5b942", "// pronto"),
]
HEAD = ["Enseño a ", "programar,", "del secundario", "a la facultad."]
EYEBROW = "FABIÁN MARTÍNEZ RINCÓN · INFORMÁTICA UNLP"
CMD = "fabo --proyectos"

# --- fuentes: recorte a los caracteres usados, incrustadas en base64 ---
all_text = "".join([*HEAD, EYEBROW, CMD, "FaboSistemas", "fabosistemas.com", "fabo@laboratorio: ~$_ •/",
                    *[c["title"] + c["slug"] + c["glyph"] + c["desc"] for c in CARDS],
                    *["".join(t) for t in TERM], ".fabosistemas.com0123456789"])

def font_b64(name):
    f = font(name)
    missing = sorted({ch for ch in all_text if ord(ch) not in f.getBestCmap() and not ch.isspace()})
    if missing: print(name, "sin glifo:", [hex(ord(m)) for m in missing])
    s = subset.Subsetter(subset.Options(flavor="woff2", layout_features=["kern", "liga"]))
    s.populate(text=all_text); s.subset(f)
    f.flavor = "woff2"; buf = io.BytesIO(); f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()

SANS, MONO = font_b64("satoshi"), font_b64("jetbrains-mono")
FONTS = (f'@font-face{{font-family:S;src:url(data:font/woff2;base64,{SANS}) format("woff2");font-weight:300 900}}'
         f'@font-face{{font-family:M;src:url(data:font/woff2;base64,{MONO}) format("woff2");font-weight:400 800}}'
         '.s{font-family:S,"Segoe UI",Arial,sans-serif}.m{font-family:M,Consolas,monospace}'
         '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')

_cache = {}
def width(text, size, wght):  # ancho aproximado (sin kerning) para controlar que entra
    if wght not in _cache:
        f = instancer.instantiateVariableFont(font("satoshi"), {"wght": wght})
        _cache[wght] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cmap, hm, upm = _cache[wght]
    return sum(hm[cmap[ord(c)]][0] for c in text if ord(c) in cmap) * size / upm

def check(text, size, wght, maxw):
    w = width(text, size, wght)
    if w > maxw: print(f"NO ENTRA ({w:.0f} > {maxw}): {text}")
    return w

def floor(W, H, yh, vx, x0):
    """Piso en perspectiva: líneas que fugan a (vx, yh) y líneas horizontales que avanzan hacia la cámara."""
    k, zf, zn, n, T = (H - yh) * 1.15, 14, 1, 9, 3.6
    frames = []
    for i in range(13):
        t = i / 12
        z = zf - (zf - zn) * t
        frames.append(f"{t * 100:.1f}%{{transform:translateY({k / z:.1f}px);opacity:{min(1, t * 1.6):.2f}}}")
    css = "@keyframes fl{" + "".join(frames) + "}.hz{animation:fl " + f"{T}s linear infinite}}"
    hz = "".join(f'<path class="hz" d="M{x0} {yh}H{W}" style="animation-delay:-{T * i / n:.2f}s"/>' for i in range(n))
    vt = "".join(f'<path d="M{vx} {yh}L{vx + i * 150} {yh + k}"/>' for i in range(-14, 15))
    return css, f'''<g mask="url(#fm)" stroke="#5b8cff" stroke-opacity=".55" stroke-width="1.2" fill="none">
  <rect x="{x0}" y="{yh}" width="{W - x0}" height="{H - yh}" fill="url(#floorbg)" stroke="none"/>{vt}{hz}</g>
  <ellipse cx="{vx}" cy="{yh}" rx="520" ry="26" fill="url(#hglow)"/>'''

# --- portada ---
def hero():
    W, H = 1280, 380
    hs = 56
    w1 = width(HEAD[0], hs, 800)
    check(HEAD[0] + HEAD[1], hs, 800, 640)
    wp = width(HEAD[1], hs, 800)
    tx, ty, tw = 0, 0, 430  # terminal en coordenadas locales; se ubica con transform
    step, y0 = 27, 70
    th = y0 + (len(TERM) + 2) * step + 6
    css = []
    cmd_w = len(CMD) * 14 * 0.6 + 4
    css.append("@keyframes type{0%,6%{transform:translateX(0);animation-timing-function:steps(16)}20%,100%"
               f"{{transform:translateX({cmd_w + 20:.0f}px)}}}}")
    css.append("@keyframes cyc{0%,92%{opacity:1}97%,100%{opacity:0}}@keyframes blink{50%{opacity:0}}"
               "@keyframes float{50%{transform:translateY(-12px)}}@keyframes shadow{50%{transform:scale(.82);opacity:.35}}"
               "@keyframes drift{50%{transform:translate(-40px,20px)}}")
    css.append(f".cover{{transform:translateX({cmd_w + 20:.0f}px);animation:type 14s infinite}}"
               ".cyc{animation:cyc 14s infinite}.cur{animation:blink 1s steps(1) infinite}"
               ".fl3d{animation:float 6s ease-in-out infinite}"
               ".shd{transform-box:fill-box;transform-origin:center;animation:shadow 6s ease-in-out infinite}"
               ".g1{animation:drift 16s ease-in-out infinite}")
    rows = []
    for i, (sub, color, det) in enumerate(TERM):
        p = 24 + i * 6
        css.append(f"@keyframes r{i}{{0%,{p}%{{opacity:0;transform:translateY(8px)}}{p + 4}%,92%{{opacity:1;transform:none}}97%,100%{{opacity:0}}}}"
                   f".r{i}{{animation:r{i} 14s ease-out infinite}}")
        y = y0 + (i + 1.5) * step
        mark = "•"
        rows.append(f'<g class="r{i}"><text class="m" x="22" y="{y:.0f}" font-size="14">'
                    f'<tspan fill="{color}">{mark} {sub}</tspan><tspan fill="#6e6e78">.fabosistemas.com</tspan>'
                    f'<tspan fill="#84848c" fill-opacity="{.6 if sub == "cadp" else 1}">  {escape(det)}</tspan></text></g>')
    pc = 24 + len(TERM) * 6 + 2
    css.append(f"@keyframes rc{{0%,{pc}%{{opacity:0}}{pc + 1}%,92%{{opacity:1}}97%,100%{{opacity:0}}}}.rc{{animation:rc 14s infinite}}")
    yc = y0 + (len(TERM) + 1.5) * step
    fcss, fsvg = floor(W, H, 250, 1010, 560)
    css.append(fcss)
    slab = "".join(f'<rect x="{-i * 1.1:.1f}" y="{i * 1.6:.1f}" width="{tw}" height="{th}" rx="16" fill="#0a0a0d" stroke="#2a3a66" stroke-opacity="{.5 - i * .04:.2f}"/>'
                   for i in range(12, 0, -1))
    terminal = f'''<g transform="translate(800 40) skewY(-5) scale(.98 1)">
  <g class="fl3d">
  {slab}
  <rect width="{tw}" height="{th}" rx="16" fill="#16161a" stroke="#3a4a7a"/>
  <path d="M0 36h{tw}" stroke="#2f2f36"/>
  <circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
  <text class="m" x="{tw / 2}" y="23" font-size="12" fill="#84848c" text-anchor="middle">fabo@laboratorio: ~</text>
  <g class="cyc">
    <text class="m" x="22" y="{y0}" font-size="14"><tspan fill="#3ddc84">~</tspan><tspan fill="#84848c"> $ </tspan><tspan fill="#f2f2f0">{CMD}</tspan></text>
    <rect class="cover" x="{22 + 4 * 8.4:.0f}" y="{y0 - 15}" width="{cmd_w + 20:.0f}" height="21" fill="#16161a"/>
  </g>
  {"".join(rows)}
  <g class="rc"><text class="m" x="22" y="{yc:.0f}" font-size="14"><tspan fill="#3ddc84">~</tspan><tspan fill="#84848c"> $ </tspan></text>
  <rect class="cur" x="{22 + 4 * 8.4:.0f}" y="{yc - 13:.0f}" width="8.4" height="17" fill="#f2f2f0"/></g>
  </g>
</g>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="FaboSistemas: enseño a programar, del secundario a la facultad">
<style>{FONTS}{"".join(css)}</style>
<defs>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <radialGradient id="gb"><stop offset="0" stop-color="#155dfb" stop-opacity=".5"/><stop offset="1" stop-color="#155dfb" stop-opacity="0"/></radialGradient>
  <radialGradient id="gg"><stop offset="0" stop-color="#22c55e" stop-opacity=".25"/><stop offset="1" stop-color="#22c55e" stop-opacity="0"/></radialGradient>
  <radialGradient id="hglow"><stop offset="0" stop-color="#7aa2ff" stop-opacity=".55"/><stop offset="1" stop-color="#7aa2ff" stop-opacity="0"/></radialGradient>
  <radialGradient id="shadowg"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  <linearGradient id="floorbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#155dfb" stop-opacity=".16"/><stop offset="1" stop-color="#155dfb" stop-opacity="0"/></linearGradient>
  <linearGradient id="fmg" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity="1"/></linearGradient>
  <mask id="fm"><rect x="0" y="0" width="{W}" height="{H}" fill="url(#fmg)"/></mask>
  <linearGradient id="hl" gradientUnits="userSpaceOnUse" x1="{64 + w1:.0f}" x2="{64 + w1 + wp:.0f}" spreadMethod="repeat">
    <stop offset="0" stop-color="#3ddc84"/><stop offset=".5" stop-color="#5b8cff"/><stop offset="1" stop-color="#3ddc84"/>
    <animateTransform attributeName="gradientTransform" type="translate" from="0" to="{wp:.0f}" dur="5s" repeatCount="indefinite"/></linearGradient>
  <pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#fff" fill-opacity=".06"/></pattern>
</defs>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="#0c0c10"/>
  <rect width="{W}" height="250" fill="url(#dots)"/>
  <circle class="g1" cx="1080" cy="20" r="420" fill="url(#gb)"/>
  <circle cx="40" cy="420" r="380" fill="url(#gg)"/>
  {fsvg}
  <ellipse class="shd" cx="1015" cy="345" rx="230" ry="22" fill="url(#shadowg)"/>
  {terminal}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="none" stroke="#2b2b30"/>
<g transform="translate(64 40) scale(.115)">{LOGO}</g>
<text class="s" x="118" y="70" font-size="25" font-weight="700" fill="#f2f2f0">Fabo<tspan fill="#5b8cff">Sistemas</tspan></text>
<circle cx="70" cy="122" r="4" fill="#3ddc84"><animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>
<text class="m" x="84" y="127" font-size="13" font-weight="600" fill="#3ddc84" letter-spacing="1.4">{escape(EYEBROW)}</text>
<text class="s" x="62" y="188" font-size="{hs}" font-weight="800" fill="#f2f2f0" letter-spacing="-1.4">{escape(HEAD[0])}<tspan fill="url(#hl)">{escape(HEAD[1])}</tspan></text>
<text class="s" x="62" y="248" font-size="{hs}" font-weight="800" fill="#f2f2f0" letter-spacing="-1.4">{escape(HEAD[2])}</text>
<text class="s" x="62" y="308" font-size="{hs}" font-weight="800" fill="#f2f2f0" letter-spacing="-1.4">{escape(HEAD[3])}</text>
</svg>'''

# --- tarjetas ---
def card(c, n):
    W, H = 640, 200
    check(c["title"], 40, 800, 440)
    check(c["desc"], 21, 500, 470)
    depth = "".join(f'<text x="{i * 1.3:.1f}" y="{i * 1.3:.1f}" fill="#000" fill-opacity=".16">{escape(c["glyph"])}</text>' for i in range(12, 0, -1))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(c["title"])}: {escape(c["desc"])}">
<style>{FONTS}@keyframes nudge{{50%{{transform:translateX(5px)}}}}.arr{{animation:nudge 1.8s ease-in-out infinite}}
@keyframes float{{50%{{transform:translateY(-7px)}}}}.gl{{animation:float 6s ease-in-out infinite}}
@keyframes sweep{{0%,70%{{transform:translateX(-260px)}}100%{{transform:translateX({W + 260}px)}}}}.sh{{animation:sweep 7s ease-in-out {n * .6}s infinite}}</style>
<defs>
  <clipPath id="clip"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["bg"][0]}"/><stop offset="1" stop-color="{c["bg"][1]}"/></linearGradient>
  <radialGradient id="hi" cx="1" cy="0" r="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".18"/></linearGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#fff" fill-opacity=".09"/></pattern>
</defs>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <rect width="{W}" height="{H}" fill="url(#hi)"/>
  <g class="gl"><g transform="translate({W - 96} 104) skewX(-8)" class="m" font-size="80" font-weight="800" text-anchor="middle">
    {depth}<text fill="url(#face)" stroke="#fff" stroke-opacity=".35">{escape(c["glyph"])}</text></g></g>
  <rect class="sh" x="0" y="-40" width="180" height="{H + 80}" fill="url(#shine)" transform="skewX(-20)"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="#fff" stroke-opacity=".14"/>
<circle cx="42" cy="44" r="4.5" fill="{c["accent"]}"/>
<text class="m" x="56" y="49" font-size="15" font-weight="600" fill="#fff" fill-opacity=".8">{c["slug"]}<tspan fill-opacity=".55">.fabosistemas.com</tspan></text>
<text class="s" x="36" y="112" font-size="40" font-weight="800" fill="#fff" letter-spacing="-.8">{escape(c["title"])}</text>
<text class="s" x="36" y="154" font-size="21" font-weight="500" fill="#fff" fill-opacity=".85">{escape(c["desc"])}</text>
<circle cx="{W - 46}" cy="{H - 44}" r="22" fill="#fff"/>
<path class="arr" d="M{W - 56} {H - 44}h19m-7-7 7 7-7 7" stroke="{c["bg"][1]}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''

open(os.path.join(OUT, "hero.svg"), "w", encoding="utf-8").write(hero())
for n, c in enumerate(CARDS):
    open(os.path.join(OUT, c["slug"] + ".svg"), "w", encoding="utf-8").write(card(c, n))
for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")

# Genera assets/*.svg del README: la hoja, los post-its y el botón, como los apuntes de los sitios de materias.
# Desde la raíz del repo:  pip install fonttools brotli  y  python generador/gen.py
# Letra: Sedgwick Ave (licencia OFL). Va convertida a trazos: los SVG no dependen de ninguna fuente.
import os
from html import escape
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
F = TTFont(os.path.join(HERE, "SedgwickAve-latin.woff2"))
CMAP, GLYPHS, HMTX, UPM = F.getBestCmap(), F.getGlyphSet(), F["hmtx"].metrics, F["head"].unitsPerEm

TINTA, BIROME, ROJA, RESALTADOR, RENGLON = "#14161f", "#1a2f6f", "#b91c2f", "#fff83d", "#d2e2f4"
AMARILLO, CELESTE, VERDE, ROSA = "#fde068", "#99dbf5", "#cbe887", "#fbb0c9"

def ancho(s, size): return sum(HMTX[CMAP[ord(c)]][0] for c in s) * size / UPM

def texto(s, x, y, size, color=BIROME, medio=False, max_w=None):
    w, k = ancho(s, size), size / UPM
    assert max_w is None or w <= max_w, f"no entra ({w:.0f} > {max_w}): {s}"
    if medio: x -= w / 2
    pen = SVGPathPen(GLYPHS, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = CMAP[ord(c)]  # KeyError = la letra no tiene ese signo
        GLYPHS[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += HMTX[g][0] * k
    return f'<path fill="{color}" d="{pen.getCommands()}"/>'

def trazo(d, color=BIROME, w=3, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'

def escrito(s, x, y, size, t0, seg, color=BIROME):
    """Como texto(), pero cada letra aparece cuando le toca: se lee como si se escribiera."""
    w, x0, out = ancho(s, size), x, ""
    for c in s:
        if c != " ": out += f'<g class="l" style="animation-delay:{t0 + seg * (x - x0) / w:.2f}s">{texto(c, x, y, size, color)}</g>'
        x += ancho(c, size)
    return out

# Todo lo animado arranca de "from": sin animación (o con movimiento reducido) queda el dibujo terminado.
def svg(nombre, W, H, alt, css, cuerpo):
    with open(os.path.join(OUT, nombre + ".svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">'
                f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
                '<defs><filter id="s" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#0b1330" flood-opacity=".32"/></filter></defs>'
                f'{cuerpo}</svg>\n')

def pinta(t0, seg):  # el trazo se dibuja solo
    return f'class="p" pathLength="1" stroke-dasharray="1" style="animation-duration:{seg}s;animation-delay:{t0}s"'

def hoja():
    W, H, X = 1280, 400, 150
    renglones = "".join(f"M12 {y}H{W - 12}" for y in range(88, H - 62, 48))
    w = ancho("Enseño a ", 86)
    p = ancho("programar,", 86)
    w1, w2 = w + p, ancho("del secundario a la facultad.", 86)
    # La birome sigue a las letras: renglón 1 (0,3 a 1,5 s), resaltador, renglón 2 (1,9 a 3,4 s), subrayado.
    css = ("@keyframes l{from{opacity:0}}.l{animation:l .12s backwards}@keyframes p{from{stroke-dashoffset:1}}.p{animation:p ease-out backwards}"
           f"@keyframes b1{{0%{{transform:translate({X}px,176px);opacity:1}}99%{{opacity:1}}100%{{transform:translate({X + w1:.0f}px,176px);opacity:0}}}}"
           f"@keyframes b2{{0%{{transform:translate({X}px,272px);opacity:1}}99%{{opacity:1}}100%{{transform:translate({X + w2:.0f}px,272px);opacity:0}}}}"
           "@keyframes m{50%{transform:translate(3px,-26px)}}"
           ".b{opacity:0}.b1{animation:b1 1.2s .3s linear}.b2{animation:b2 1.5s 1.9s linear}.m{animation:m .17s ease-in-out infinite}"
           # while not sale do intentar(): dos cruces y el tilde
           "@keyframes x1{0%,8%{opacity:0}10%,26%{opacity:1}28%,100%{opacity:0}}@keyframes x2{0%,34%{opacity:0}36%,52%{opacity:1}54%,100%{opacity:0}}"
           "@keyframes ok{0%,60%{stroke-dashoffset:1;opacity:0}61%{stroke-dashoffset:1;opacity:1}66%,97%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}"
           "@keyframes i{0%,6%,28%,32%,54%,58%{transform:none}8%,34%,60%{transform:translateY(-6px)}10%,36%,62%{transform:none}}"
           ".x{opacity:0}.x1{animation:x1 8s 3.6s infinite}.x2{animation:x2 8s 3.6s infinite}.ok{animation:ok 8s 3.6s infinite backwards}.i{animation:i 8s 3.6s infinite}")
    birome = '<path d="M0 0L9-22L64-98Q72-104 79-98Q84-92 80-85L24-11Z" fill="#2b56c9" stroke="#14235a" stroke-width="2.5" stroke-linejoin="round"/><path d="M0 0L9-22L24-11Z" fill="#f3d9a4" stroke="#14235a" stroke-width="2.5" stroke-linejoin="round"/>'
    svg("hoja", W, H, "Fabián Martínez Rincón. Enseño a programar, del secundario a la facultad.", css, f'''
<path filter="url(#s)" fill="#fff" d="M12 8H{W - 12}V{H - 62}L{W - 58} {H - 16}H12Z"/>
<path d="{renglones}" stroke="{RENGLON}" stroke-width="2"/>
<path d="M112 8V{H - 16}" stroke="{ROJA}" stroke-opacity=".55" stroke-width="2.5"/>
<path d="M{W - 12} {H - 62}L{W - 58} {H - 16}L{W - 52} {H - 56}Z" fill="#dfe5ef"/>
{"".join(f'<circle cx="58" cy="{y}" r="13" fill="#8b93a5" fill-opacity=".45"/>' for y in (76, 200, 324))}
{texto("Fabián Martínez Rincón", X, 80, 36, ROJA)}
{trazo(f"M{X + w - 4:.0f} 158C{X + w + p * .3:.0f} 150 {X + w + p * .7:.0f} 162 {X + w + p + 6:.0f} 153", RESALTADOR, 50, pinta(1.45, .5))}
{escrito("Enseño a programar,", X, 180, 86, .3, 1.2)}
{escrito("del secundario a la facultad.", X, 276, 86, 1.9, 1.5)}
{trazo(f"M{X + 4} 304C{X + 260} 294 {X + 560} 310 {X + ancho('del secundario a la facultad.', 86):.0f} 297", ROJA, 4, pinta(3.4, .5))}
{texto("Informática, UNLP", X, 368, 34, TINTA)}
{texto("while not sale do", 960, 80, 32, TINTA)}
<g class="i">{texto("intentar();", 1000, 128, 32, TINTA)}</g>
{trazo("M1180 92l32 34M1212 92l-32 34", ROJA, 5, 'class="x x1"')}
{trazo("M1182 90l28 38M1214 96l-36 28", ROJA, 5, 'class="x x2"')}
{trazo("M1176 112l14 16 34-46", ROJA, 5, 'class="ok" pathLength="1" stroke-dasharray="1"')}
<g class="b b1"><g class="m">{birome}</g></g><g class="b b2"><g class="m">{birome}</g></g>''')

def postit(nombre, color, giro, titulo, lineas, orden, css, dibujo):
    # Se pega con un golpecito, uno después del otro, y queda moviéndose apenas desde la tira de pegamento.
    css += (f"@keyframes e{{from{{opacity:0;transform:rotate(-4deg) scale(1.05)}}60%{{opacity:1;transform:rotate(1.5deg) scale(.98)}}}}.e{{transform-origin:150px 24px;animation:e .5s {.2 + orden * .18:.2f}s ease-out backwards}}"
            f"@keyframes v{{50%{{transform:rotate({-1.1 if giro > 0 else 1.1}deg)}}}}.v{{transform-origin:150px 24px;animation:v {5 + orden * .7:.1f}s 1.2s ease-in-out infinite}}")
    svg(nombre, 300, 300, f"{titulo}: {' '.join(lineas)}", css, f'''<g class="e"><g class="v"><g transform="rotate({giro} 150 150)">
<path filter="url(#s)" fill="{color}" d="M18 18H282V250Q272 274 244 280L18 282Z"/>
<path d="M18 18H282V46H18Z" fill="#000" fill-opacity=".07"/>
<path d="M282 250Q272 274 244 280Q258 264 256 246Q270 254 282 250Z" fill="#000" fill-opacity=".16"/>
<g transform="translate(36 62)">{dibujo}</g>
{texto(titulo, 36, 180, 40, TINTA, max_w=236)}
{"".join(texto(l, 36, 218 + i * 31, 25, TINTA, max_w=225) for i, l in enumerate(lineas))}
</g></g></g>''')

def boton():
    s = "Reservá tu clase por WhatsApp"
    css = "@keyframes z{0%,86%,100%{transform:none}89%{transform:rotate(-1.6deg)}92%{transform:rotate(1.6deg)}95%{transform:rotate(-.8deg)}}.z{transform-origin:230px 42px;animation:z 6s 2s infinite}"
    svg("whatsapp", 460, 84, s, css, f'''<g class="z"><path d="M22 9Q230 3 436 10Q455 13 451 40Q455 70 434 74Q220 80 24 74Q6 70 9 42Q6 13 22 9Z" fill="#13773f" stroke="#0a4d27" stroke-width="3"/>
{texto(s, 230, 53, 30, "#fff", True, 420)}</g>''')

for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
hoja()
postit("laboratorio", AMARILLO, -1.6, "Laboratorio", ["Prácticas, parciales", "y finales resueltos"], 0,
       # las burbujas suben por el cuello y salen
       "@keyframes u{0%{transform:none;opacity:0}15%{opacity:1}70%{opacity:1}100%{transform:translateY(-68px);opacity:0}}.u{animation:u 2.8s linear infinite}"
       "@keyframes o{50%{transform:translateY(3px)}}.o{animation:o 1.6s ease-in-out infinite}",
       trazo("M24 4H50M29 4V28L6 66Q4 74 13 74H61Q70 74 68 66L45 28V4") + trazo("M17 50Q28 44 38 51T58 50", ROJA, 3, 'class="o"')
       + "".join(trazo(f"M{x} 62h.1", ROJA, g, f'class="u" style="animation-delay:-{d}s"') for x, g, d in ((34, 6, 0), (40, 8, .95), (36, 5, 1.9))))
postit("clases", CELESTE, 1.2, "Clases 1 a 1", ["Con un profe que ya", "cursó tu materia"], 1,
       # uno pregunta (?), el otro contesta escribiendo (...) y queda resuelto
       "@keyframes g1{0%,45%,100%{transform:none}8%{transform:translateY(-5px)}16%{transform:none}}.g1{animation:g1 5s 1s infinite}"
       "@keyframes g2{0%,45%,65%,100%{transform:none}55%{transform:translateY(-5px)}}.g2{animation:g2 5s 1s infinite}"
       "@keyframes d{0%,30%,100%{transform:none}15%{transform:translateY(-7px)}}.d{animation:d 1.2s ease-in-out infinite}",
       '<g class="g1">' + trazo("M4 8Q34 2 66 8Q72 28 65 44Q44 48 30 46L14 60L17 45L5 43Q-1 26 4 8Z") + trazo("M28 19Q30 12 37 13Q44 16 40 23Q35 26 35 30M35 37h.1", w=3.5) + "</g>"
       + '<g class="g2">' + trazo("M84 22Q112 18 140 23Q145 40 139 55L142 70L124 58Q104 61 84 57Q78 40 84 22Z", ROJA)
       + "".join(trazo(f"M{98 + i * 13} 42h.1", ROJA, 7, f'class="d" style="animation-delay:{i * .16:.2f}s"') for i in range(3)) + "</g>")
postit("secundaria", VERDE, -.8, "Secundaria", ["Python desde cero,", "con la tortuga"], 2,
       # forward(100): camina y deja la línea dibujada, como el módulo turtle
       "@keyframes t{0%,8%{transform:none;opacity:1}86%,90%{transform:translateX(100px);opacity:1}95%{transform:translateX(100px);opacity:0}96%{transform:none;opacity:0}100%{transform:none;opacity:1}}.t{animation:t 7s 1s linear infinite}"
       "@keyframes r{0%,8%{stroke-dashoffset:1;opacity:1}86%,90%{stroke-dashoffset:0;opacity:1}95%,100%{stroke-dashoffset:0;opacity:0}}.r{stroke-dashoffset:1;animation:r 7s 1s linear infinite}"
       "@keyframes k{from{transform:rotate(-13deg)}to{transform:rotate(13deg)}}.k{animation:k .35s ease-in-out infinite alternate}.k1{transform-origin:30px 56px}.k2{transform-origin:76px 56px;animation-direction:alternate-reverse}"
       "@keyframes h{50%{transform:translateY(-3px)}}.h{animation:h .7s ease-in-out infinite}",
       trazo("M3 74H103", ROJA, 4, 'class="r" pathLength="1" stroke-dasharray="1"') + '<g class="t">'
       + trazo("M24 56V70H36V56", extra='class="k k1"') + trazo("M70 56V70H82V56", extra='class="k k2"')
       + '<g class="h">' + trazo("M92 50Q94 30 108 30Q121 32 118 45Q114 56 92 56") + trazo("M109 40h.1", w=6) + "</g>"
       + trazo("M14 56Q16 16 52 16Q88 16 92 56ZM14 54L3 61") + trazo("M38 56L44 34H62L68 56M44 34L34 23M62 34L71 23", ROJA) + "</g>")
CORAZON = "c-5-9-17-3-12 6 3 5 8 8 12 11 4-3 9-6 12-11 5-9-7-15-12-6Z"
postit("comunidad", ROSA, 1.7, "Comunidad", ["Redes, videos y", "grupos de WhatsApp"], 3,
       # el play late y salen corazones del video
       "@keyframes y{0%,40%,100%{transform:none}20%{transform:scale(1.22)}}.y{transform-origin:51px 40px;animation:y 1.6s ease-in-out infinite}"
       "@keyframes c{0%{transform:translateY(22px) scale(.5);opacity:0}20%{opacity:1}75%{opacity:1}100%{transform:translate(8px,-34px);opacity:0}}.c{transform-origin:140px 46px;animation:c 3s ease-out infinite}",
       trazo("M6 12Q50 6 98 12Q103 40 98 68Q50 74 6 68Q1 40 6 12Z") + trazo("M42 27L66 40L42 54Z", ROJA, 3, 'class="y"')
       + "".join(f'<path class="c" style="animation-delay:-{d}s" fill="{ROJA}" d="M{x} {y}{CORAZON}"/>' for x, y, d in ((126, 44, 0), (150, 50, 1), (176, 42, 2))))
boton()
print({f: f"{os.path.getsize(os.path.join(OUT, f)) / 1024:.0f} KB" for f in sorted(os.listdir(OUT))})

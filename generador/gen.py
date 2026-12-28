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

def svg(nombre, W, H, alt, cuerpo):
    with open(os.path.join(OUT, nombre + ".svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">'
                '<style>.p{animation:p .9s .4s ease-out backwards}@keyframes p{from{stroke-dashoffset:1}}'
                '@media (prefers-reduced-motion:reduce){.p{animation:none}}</style>'
                '<defs><filter id="s" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#0b1330" flood-opacity=".32"/></filter></defs>'
                f'{cuerpo}</svg>\n')

PINTA = 'class="p" pathLength="1" stroke-dasharray="1"'  # se dibuja sola al cargar

def hoja():
    W, H, X = 1280, 400, 150
    renglones = "".join(f"M12 {y}H{W - 12}" for y in range(88, H - 62, 48))
    w = ancho("Enseño a ", 86)
    p = ancho("programar,", 86)
    svg("hoja", W, H, "Fabián Martínez Rincón. Enseño a programar, del secundario a la facultad.", f'''
<path filter="url(#s)" fill="#fff" d="M12 8H{W - 12}V{H - 62}L{W - 58} {H - 16}H12Z"/>
<path d="{renglones}" stroke="{RENGLON}" stroke-width="2"/>
<path d="M112 8V{H - 16}" stroke="{ROJA}" stroke-opacity=".55" stroke-width="2.5"/>
<path d="M{W - 12} {H - 62}L{W - 58} {H - 16}L{W - 52} {H - 56}Z" fill="#dfe5ef"/>
{"".join(f'<circle cx="58" cy="{y}" r="13" fill="#8b93a5" fill-opacity=".45"/>' for y in (76, 200, 324))}
{texto("Fabián Martínez Rincón", X, 80, 36, ROJA)}
{trazo(f"M{X + w - 4:.0f} 158C{X + w + p * .3:.0f} 150 {X + w + p * .7:.0f} 162 {X + w + p + 6:.0f} 153", RESALTADOR, 50, PINTA)}
{texto("Enseño a programar,", X, 180, 86)}
{texto("del secundario a la facultad.", X, 276, 86, max_w=W - X - 40)}
{trazo(f"M{X + 4} 304C{X + 260} 294 {X + 560} 310 {X + ancho('del secundario a la facultad.', 86):.0f} 297", ROJA, 4, PINTA)}
{texto("Informática, UNLP", X, 368, 34, TINTA)}
{texto("while not sale do", 960, 80, 32, TINTA)}
{texto("intentar();", 1000, 128, 32, TINTA)}
{trazo("M1176 112l14 16 34-46", ROJA, 5)}''')

def postit(nombre, color, giro, titulo, lineas, dibujo):
    svg(nombre, 300, 300, f"{titulo}: {' '.join(lineas)}", f'''<g transform="rotate({giro} 150 150)">
<path filter="url(#s)" fill="{color}" d="M18 18H282V250Q272 274 244 280L18 282Z"/>
<path d="M18 18H282V46H18Z" fill="#000" fill-opacity=".07"/>
<path d="M282 250Q272 274 244 280Q258 264 256 246Q270 254 282 250Z" fill="#000" fill-opacity=".16"/>
<g transform="translate(36 62)">{dibujo}</g>
{texto(titulo, 36, 180, 40, TINTA, max_w=236)}
{"".join(texto(l, 36, 218 + i * 31, 25, TINTA, max_w=225) for i, l in enumerate(lineas))}
</g>''')

def boton():
    s = "Reservá tu clase por WhatsApp"
    svg("whatsapp", 460, 84, s, f'''<path d="M22 9Q230 3 436 10Q455 13 451 40Q455 70 434 74Q220 80 24 74Q6 70 9 42Q6 13 22 9Z" fill="#13773f" stroke="#0a4d27" stroke-width="3"/>
{texto(s, 230, 53, 30, "#fff", True, 420)}''')

for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
hoja()
postit("laboratorio", AMARILLO, -1.6, "Laboratorio", ["Prácticas, parciales", "y finales resueltos"],
       trazo("M24 4H50M29 4V28L6 66Q4 74 13 74H61Q70 74 68 66L45 28V4") + trazo("M17 50Q28 44 38 51T58 50", ROJA)
       + trazo("M29 62h.1M44 61h.1M37 38h.1", ROJA, 6))
postit("clases", CELESTE, 1.2, "Clases 1 a 1", ["Con un profe que ya", "cursó tu materia"],
       trazo("M4 8Q34 2 66 8Q72 28 65 44Q44 48 30 46L14 60L17 45L5 43Q-1 26 4 8Z") + trazo("M82 28Q104 26 116 30Q121 48 115 61L117 74L101 63Q72 66 58 60", ROJA)
       + trazo("M20 21H50M20 32H40"))
postit("secundaria", VERDE, -.8, "Secundaria", ["Python desde cero,", "con la tortuga"],
       trazo("M14 56Q16 16 52 16Q88 16 92 56Z") + trazo("M92 50Q94 30 108 30Q121 32 118 45Q114 56 92 56M24 56V70H36V56M70 56V70H82V56M14 54L3 61")
       + trazo("M38 56L44 34H62L68 56M44 34L34 23M62 34L71 23", ROJA) + trazo("M109 40h.1", w=6))
postit("comunidad", ROSA, 1.7, "Comunidad", ["Redes, videos y", "grupos de WhatsApp"],
       trazo("M6 12Q50 6 98 12Q103 40 98 68Q50 74 6 68Q1 40 6 12Z") + trazo("M42 27L66 40L42 54Z", ROJA))
boton()
print({f: f"{os.path.getsize(os.path.join(OUT, f)) / 1024:.0f} KB" for f in sorted(os.listdir(OUT))})

"""Shared look for the profile panels: the studio's carbon, bone and turquoise (the website's tokens), the plus mark,
and the brand fonts embedded as subsets, since an SVG shown through <img> cannot load fonts of its own.
"""
import base64
import html
import io
import re
from functools import lru_cache
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SRC = Path(__file__).parent
OUT = SRC.parent / "assets"

CARBON, PANEL, BONE, TURQ = "#171C1E", "#1D2427", "#F3F0E9", "#6CC7B0"
MUTED, SUBTLE = "rgba(243,240,233,.78)", "rgba(243,240,233,.56)"
RULE, HAIR = "rgba(243,240,233,.24)", "rgba(243,240,233,.11)"

SANS, MONO = "'Cedra Sans', Montserrat, 'Segoe UI', sans-serif", "'Cedra Mono', 'JetBrains Mono', Consolas, monospace"
FONTS = {"sans": "Montserrat[wght].ttf", "mono": "JetBrainsMono[wght].ttf"}
FAMILY = {"sans": "Cedra Sans", "mono": "Cedra Mono"}


@lru_cache(None)
def _static(font, weight):
    return instancer.instantiateVariableFont(TTFont(SRC / "fonts" / FONTS[font]), {"wght": weight})


def text_width(text, size, font="sans", weight=500, tracking=0):
    """Advance width of one line in px; tracking in em, as in CSS letter-spacing."""
    ft = _static(font, weight)
    cmap, hmtx, upm = ft.getBestCmap(), ft["hmtx"], ft["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), ".notdef")][0] for c in text) * size / upm + len(text) * tracking * size


def font_face(font, weight, text):
    """@font-face for one weight, cut down to the characters of text."""
    buf = io.BytesIO()
    _static(font, weight).save(buf)
    buf.seek(0)
    ft = TTFont(buf)
    opts = subset.Options()
    opts.flavor, opts.layout_features, opts.name_IDs = "woff2", ["kern", "liga"], []
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(ft)
    out = io.BytesIO()
    ft.flavor = "woff2"
    ft.save(out)
    return (f"@font-face {{ font-family: '{FAMILY[font]}'; font-weight: {weight}; "
            f"src: url(data:font/woff2;base64,{base64.b64encode(out.getvalue()).decode()}) format('woff2'); }}")


def text_of(svg):
    runs = re.findall(r"<text\b[^>]*>(.*?)</text>", svg, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", "".join(runs)))


def image(path, width, quality=82):
    """A cover as a JPEG data URI at the given pixel width (2x the drawn size keeps it sharp on retina)."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, progressive=True, optimize=True)
    return f"data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}", im.size


def plus(cx, cy, size, arm=.36):
    """The studio's plus: two bars of equal length crossing at (cx, cy)."""
    t, h = size * arm, size / 2
    return (f"M{cx - t / 2:.2f} {cy - h:.2f}h{t:.2f}v{h - t / 2:.2f}h{h - t / 2:.2f}v{t:.2f}h-{h - t / 2:.2f}"
            f"v{h - t / 2:.2f}h-{t:.2f}v-{h - t / 2:.2f}h-{h - t / 2:.2f}v-{t:.2f}h{h - t / 2:.2f}z")


GRAIN = ('<filter id="grain" x="0" y="0" width="100%" height="100%">'
         '<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3" stitchTiles="stitch"/>'
         '<feColorMatrix values="0 0 0 0 .95  0 0 0 0 .94  0 0 0 0 .91  0 0 0 .055 0"/></filter>')


def card(w, h, body, *, label, faces, defs="", css="", radius=18, inset=0, background=CARBON):
    """A rounded carbon panel with a hairline edge and a fine grain. inset (one number, or left, top, right, bottom)
    leaves a transparent margin, so panels placed edge to edge in the README still read as separate cards."""
    left, top, right, bottom = inset if isinstance(inset, tuple) else (inset,) * 4
    x0, y0, cw, ch = left, top, w - left - right, h - top - bottom
    chars = text_of(body)
    style = "\n".join(font_face(f, wt, chars + chars.upper()) for f, wt in faces)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">
<title>{html.escape(label)}</title>
<defs>
  <clipPath id="card"><rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" rx="{radius}"/></clipPath>
  {GRAIN}
  {defs}
</defs>
<style>
{style}
  text {{ font-family: {SANS}; fill: {BONE}; text-rendering: geometricPrecision; }}
  .mono {{ font-family: {MONO}; }}
  .caps {{ text-transform: uppercase; letter-spacing: .2em; font-size: 11.5px; font-weight: 500; }}
  .subtle {{ fill: {SUBTLE}; }} .muted {{ fill: {MUTED}; }} .turq {{ fill: {TURQ}; }}
{css}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation-duration: 1ms !important; animation-delay: 0s !important;
    animation-iteration-count: 1 !important; }} }}
</style>
<g clip-path="url(#card)">
  <rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{background}"/>
{body}
  <rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" filter="url(#grain)"/>
</g>
<rect x="{x0 + .5}" y="{y0 + .5}" width="{cw - 1}" height="{ch - 1}" rx="{radius - .5}" fill="none" stroke="{HAIR}"/>
</svg>
"""


def write(name, svg):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    assert "—" not in svg and "–" not in svg, f"{name}: dash characters are off-brand"
    print(f"{name}: {len(svg.encode()) / 1024:.0f} KB")

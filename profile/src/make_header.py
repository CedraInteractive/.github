"""Builds the header: the stacked wordmark on black, rising letter by letter, beside the cedar in the courtyard, the
scene the website's home page opens with. Lanterns breathe, stars come and go, and a few plus marks drift up.

Run: python profile/src/make_header.py  -> writes profile/assets/header.svg
"""
import random
import re

from common import BONE, HAIR, MUTED, RULE, SRC, TURQ, card, image, plus, text_width, write

W, H = 1000, 470
EASE, POP = "cubic-bezier(.16,1,.3,1)", "cubic-bezier(.34,1.56,.64,1)"  # the website's rise and its plus pop
LOGO_X, LOGO_Y, LOGO_H = 40, 98, 190
RULE_Y = 404
GAMES = ["One Line", "Cube Party", "GASTRO", "Liar Lab", "Gunshot"]
SCENE_X, SCENE_W = 76, 944  # the cedar lands in the right half; the left edge fades to black under the logo
LANTERNS = [(.592, .80), (.634, .845), (.762, .825), (.80, .785)]  # as shares of the scene's width and height


def logo():
    """The stacked wordmark from the brand files, one group per glyph so each can rise on its own."""
    src = (SRC / "CedraLogoStacked.svg").read_text(encoding="utf-8")
    vh = float(re.search(r'viewBox="0 0 [\d.]+ ([\d.]+)"', src).group(1))
    out = []
    for i, p in enumerate(re.findall(r"<path [^>]*/>", src)):
        p = p.replace('fill="#ffffff"', f'fill="{BONE}"').replace('fill="#6ec7b1"', f'fill="{TURQ}"')
        small = 'M60.091' in p  # the little plus beside the C
        cls, delay = ("pop", 1.15) if small else ("rise", .2 + i * .045)
        out.append(f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{p}</g>')
    return (f'<g clip-path="url(#logo-clip)"><g transform="translate({LOGO_X} {LOGO_Y}) scale({LOGO_H / vh:.5f})">'
            + "".join(out) + "</g></g>")


def drifting(n=16, seed=5):
    """Small plus marks lifting off the courtyard floor and fading as they climb."""
    rng = random.Random(seed)
    out, frames = [], []
    for i in range(n):
        x, y, s = rng.uniform(430, W - 30), rng.uniform(280, RULE_Y - 20), rng.uniform(5, 10)
        frames.append(f"@keyframes d{i} {{ 0% {{ transform: translate(0px, 0px); opacity: 0; }} 20% {{ opacity: .8; }} "
                      f"100% {{ transform: translate({rng.uniform(-24, 24):.0f}px, -{rng.uniform(120, 240):.0f}px); opacity: 0; }} }}")
        out.append(f'<path class="drift" d="{plus(x, y, s)}" fill="{TURQ}" style="animation-name:d{i};'
                   f'animation-duration:{rng.uniform(9, 17):.1f}s;animation-delay:-{rng.uniform(0, 17):.1f}s"/>')
    return "".join(out), "\n  ".join(frames)


def svg():
    uri, (iw, ih) = image(SRC / "scenes" / "court.webp", 1600, 84)
    scene_h = SCENE_W * ih / iw
    marks, frames = drifting()
    rng = random.Random(3)
    stars = "".join(f'<circle class="star" cx="{rng.uniform(430, 990):.0f}" cy="{rng.uniform(20, 190):.0f}" r="{rng.uniform(.6, 1.3):.1f}" '
                    f'style="animation-duration:{rng.uniform(3, 7):.1f}s;animation-delay:-{rng.uniform(0, 7):.1f}s"/>' for _ in range(26))
    lanterns = "".join(f'<circle class="lantern" cx="{SCENE_X + fx * SCENE_W:.0f}" cy="{fy * scene_h:.0f}" r="30" fill="url(#warm)" '
                       f'style="animation-duration:{3.2 + i * .7:.1f}s;animation-delay:-{i * 1.3:.1f}s"/>' for i, (fx, fy) in enumerate(LANTERNS))
    count = f"{len(GAMES)} GAMES"
    defs = f"""<radialGradient id="warm"><stop offset="0" stop-color="#ffb765" stop-opacity=".6"/><stop offset="1" stop-color="#ffb765" stop-opacity="0"/></radialGradient>
  <linearGradient id="left" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset=".34" stop-color="#000"/>
    <stop offset=".62" stop-color="#000" stop-opacity="0"/></linearGradient>
  <linearGradient id="foot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".2" stop-color="#000" stop-opacity="0"/>
    <stop offset=".68" stop-color="#000" stop-opacity="0"/><stop offset=".86" stop-color="#000"/></linearGradient>
  <linearGradient id="spark" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TURQ}" stop-opacity="0"/>
    <stop offset=".6" stop-color="{TURQ}"/><stop offset="1" stop-color="{TURQ}" stop-opacity="0"/></linearGradient>
  <clipPath id="logo-clip"><rect x="0" y="{LOGO_Y - 2}" width="{W}" height="{LOGO_H + 4}"/></clipPath>
  <clipPath id="l1"><rect x="0" y="312" width="{W}" height="56"/></clipPath>"""
    css = f"""  .scene {{ transform-origin: 74% 60%; animation: kb 36s ease-in-out infinite alternate; }}
  .star {{ fill: {BONE}; animation: twinkle ease-in-out infinite alternate; }}
  .lantern {{ transform-box: fill-box; transform-origin: center; animation: breathe ease-in-out infinite alternate; }}
  .drift {{ opacity: 0; animation-timing-function: linear; animation-iteration-count: infinite; }}
  .rise {{ animation: rise 1.1s {EASE} both; }}
  .pop, .node {{ transform-box: fill-box; transform-origin: center; animation: pop .7s {POP} both; }}
  .up {{ animation: up 1.15s {EASE} both; }}
  .fade {{ animation: fade 1.1s {EASE} both; }}
  .draw {{ transform-box: fill-box; transform-origin: left; animation: draw 1.4s {EASE} both; }}
  .run {{ stroke: url(#spark); stroke-width: 1.4; stroke-dasharray: 140 1200; animation: run 7s linear infinite; }}
  .head {{ font-weight: 700; font-size: 42px; letter-spacing: -.03em; }}
  .eyebrow {{ font-size: 12px; font-weight: 500; letter-spacing: .24em; fill: {BONE}; fill-opacity: .86; }}
  @keyframes kb {{ from {{ transform: scale(1); }} to {{ transform: scale(1.05); }} }}
  @keyframes twinkle {{ from {{ opacity: .05; }} to {{ opacity: .8; }} }}
  @keyframes breathe {{ from {{ opacity: .35; transform: scale(.85); }} to {{ opacity: 1; transform: scale(1.1); }} }}
  @keyframes rise {{ from {{ transform: translateY(460px); }} to {{ transform: translateY(0); }} }}
  @keyframes pop {{ from {{ transform: scale(0); }} to {{ transform: scale(1); }} }}
  @keyframes up {{ from {{ transform: translateY(58px); }} to {{ transform: translateY(0); }} }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes draw {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes run {{ from {{ stroke-dashoffset: 140; }} to {{ stroke-dashoffset: -1200; }} }}
  {frames}"""
    body = f"""  <g class="scene"><image href="{uri}" x="{SCENE_X}" y="0" width="{SCENE_W}" height="{scene_h:.0f}"/>{lanterns}</g>
  {stars}
  <rect width="{W}" height="{H}" fill="url(#left)"/>
  <rect width="{W}" height="{H}" fill="url(#foot)"/>
  {marks}
  <g class="fade" style="animation-delay:.05s">
    <path d="{plus(46, 47.5, 11)}" fill="{TURQ}"/>
    <text x="60" y="52" class="eyebrow">INDEPENDENT GAME STUDIO</text>
    <text x="{W - 40}" y="52" text-anchor="end" class="eyebrow">TÜRKİYE  ·  EST. 2025</text>
  </g>
  {logo()}
  <g clip-path="url(#l1)"><text x="38" y="354" class="head up" style="animation-delay:.6s">Always <tspan fill="{TURQ}" style="fill:{TURQ}">a plus.</tspan></text></g>
  <line class="draw" x1="40" y1="{RULE_Y}" x2="{W - 40}" y2="{RULE_Y}" stroke="{HAIR}" style="animation-delay:.7s"/>
  <line class="run" x1="40" y1="{RULE_Y}" x2="{W - 40}" y2="{RULE_Y}"/>
  <path class="node" d="{plus(40, RULE_Y, 9)}" fill="{TURQ}" style="animation-delay:1.2s"/>
  <path class="node" d="{plus(W - 40, RULE_Y, 9)}" fill="{RULE}" style="animation-delay:1.3s"/>
  <g class="fade" style="animation-delay:1.1s">
    <text x="40" y="438" class="eyebrow" style="fill:{TURQ};fill-opacity:1">{count}</text>
    <text x="{40 + text_width(count, 12, tracking=.24) + 18:.0f}" y="438" class="eyebrow" style="fill:{MUTED}">{" · ".join(GAMES).upper()}</text>
    <text x="{W - 40}" y="438" text-anchor="end" class="eyebrow">CEDRAINTERACTIVE.COM</text>
  </g>"""
    label = ("CEDRA Interactive, an independent game studio from Türkiye, est. 2025. Always a plus. "
             f"Five games: {', '.join(GAMES[:-1])} and {GAMES[-1]}.")
    return card(W, H, body, label=label, defs=defs, css=css, faces=[("sans", 500), ("sans", 700)], background="#000")


if __name__ == "__main__":
    write("header.svg", svg())

"""Builds the header: the stacked wordmark rising letter by letter, the studio's line beside it, and the website's
plus field behind, where a slow turquoise light passes over the marks.

Run: python profile/src/make_header.py  -> writes profile/assets/header.svg
"""
import re

from common import BONE, CARBON, HAIR, MUTED, RULE, SRC, TURQ, card, plus, text_width, write

W, H = 1000, 440
EASE, POP = "cubic-bezier(.16,1,.3,1)", "cubic-bezier(.34,1.56,.64,1)"  # the website's rise and its plus pop
LOGO_X, LOGO_Y, LOGO_H = 40, 112, 196
TEXT_X = 476
GAMES = ["GASTRO", "One Line", "Gunshot", "Fineture"]


def logo():
    """The stacked wordmark from the brand files, one group per glyph so each can rise on its own."""
    src = (SRC / "CedraLogoStacked.svg").read_text(encoding="utf-8")
    vw, vh = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src).groups())
    k = LOGO_H / vh
    paths = re.findall(r"<path [^>]*/>", src)
    out = []
    for i, p in enumerate(paths):
        p = p.replace('fill="#ffffff"', f'fill="{BONE}"').replace('fill="#6ec7b1"', f'fill="{TURQ}"')
        small = 'M60.091' in p  # the little plus beside the C
        cls, delay = ("pop", 1.15) if small else ("rise", .2 + i * .045)
        out.append(f'<g class="{cls}" style="animation-delay:{delay:.2f}s">{p}</g>')
    return (f'<g clip-path="url(#logo-clip)"><g transform="translate({LOGO_X} {LOGO_Y}) scale({k:.5f})">'
            + "".join(out) + "</g></g>"), vw * k


def field():
    """The plus field: faint bone marks everywhere, turquoise ones where the moving light falls."""
    return f"""<rect width="{W}" height="{H}" fill="url(#marks)" opacity=".07"/>
  <g mask="url(#light)"><rect width="{W}" height="{H}" fill="url(#marks-lit)" opacity=".75"/></g>"""


def svg():
    glyphs, logo_w = logo()
    div_x = LOGO_X + logo_w + (TEXT_X - LOGO_X - logo_w) / 2
    names = "  ·  ".join(GAMES).upper()
    count_w = text_width("4 GAMES", 11.5, tracking=.26)
    defs = f"""<pattern id="marks" width="28" height="28" patternUnits="userSpaceOnUse"><path d="{plus(14, 14, 7)}" fill="{BONE}"/></pattern>
  <pattern id="marks-lit" width="28" height="28" patternUnits="userSpaceOnUse"><path d="{plus(14, 14, 7)}" fill="{TURQ}"/></pattern>
  <radialGradient id="blob"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".35"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <mask id="light" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
    <g class="sweep"><ellipse cx="0" cy="0" rx="210" ry="150" fill="url(#blob)"/></g></mask>
  <radialGradient id="orb-a"><stop offset="0" stop-color="rgb(45,212,191)" stop-opacity=".26"/><stop offset="1" stop-color="rgb(45,212,191)" stop-opacity="0"/></radialGradient>
  <radialGradient id="orb-b"><stop offset="0" stop-color="rgb(34,211,238)" stop-opacity=".18"/><stop offset="1" stop-color="rgb(34,211,238)" stop-opacity="0"/></radialGradient>
  <radialGradient id="orb-c"><stop offset="0" stop-color="rgb(99,102,241)" stop-opacity=".16"/><stop offset="1" stop-color="rgb(99,102,241)" stop-opacity="0"/></radialGradient>
  <linearGradient id="spark" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{TURQ}" stop-opacity="0"/>
    <stop offset=".6" stop-color="{TURQ}"/><stop offset="1" stop-color="{TURQ}" stop-opacity="0"/></linearGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CARBON}" stop-opacity=".88"/>
    <stop offset=".5" stop-color="{CARBON}" stop-opacity=".55"/><stop offset="1" stop-color="{CARBON}" stop-opacity=".2"/></linearGradient>
  <clipPath id="logo-clip"><rect x="0" y="{LOGO_Y - 2}" width="{W}" height="{LOGO_H + 4}"/></clipPath>
  <clipPath id="l1"><rect x="0" y="157" width="{W}" height="62"/></clipPath>
  <clipPath id="l2"><rect x="0" y="219" width="{W}" height="64"/></clipPath>"""
    css = f"""  .orb {{ animation: drift ease-in-out infinite alternate; }}
  .sweep {{ animation: sweep 16s ease-in-out infinite; }}
  .rise {{ animation: rise 1.1s {EASE} both; }}
  .pop {{ transform-box: fill-box; transform-origin: center; animation: pop .7s {POP} both; }}
  .up {{ animation: up 1.15s {EASE} both; }}
  .fade {{ animation: fade 1.1s {EASE} both; }}
  .draw {{ transform-box: fill-box; animation: draw 1.4s {EASE} both; }}
  .node {{ transform-box: fill-box; transform-origin: center; animation: pop .6s {POP} both; }}
  .run {{ stroke: url(#spark); stroke-width: 1.4; stroke-dasharray: 140 1200; animation: run 7s linear infinite; }}
  .head {{ font-weight: 700; font-size: 54px; letter-spacing: -.03em; }}
  .sub {{ font-size: 12px; font-weight: 500; letter-spacing: .3em; fill: {MUTED}; }}
  .eyebrow {{ font-size: 11.5px; font-weight: 500; letter-spacing: .26em; fill: {BONE}; fill-opacity: .82; }}
  @keyframes drift {{ from {{ transform: translate(-30px, 10px); }} to {{ transform: translate(40px, -18px); }} }}
  @keyframes sweep {{ 0% {{ transform: translate(80px, 360px); }} 30% {{ transform: translate(420px, 120px); }}
    60% {{ transform: translate(880px, 300px); }} 100% {{ transform: translate(80px, 360px); }} }}
  @keyframes rise {{ from {{ transform: translateY(460px); }} to {{ transform: translateY(0); }} }}
  @keyframes pop {{ 0% {{ transform: scale(0); }} 100% {{ transform: scale(1); }} }}
  @keyframes up {{ from {{ transform: translateY(66px); }} to {{ transform: translateY(0); }} }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes draw {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes vdraw {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
  @keyframes run {{ from {{ stroke-dashoffset: 140; }} to {{ stroke-dashoffset: -1200; }} }}"""
    body = f"""  <ellipse class="orb" cx="170" cy="400" rx="380" ry="300" fill="url(#orb-a)" style="animation-duration:22s"/>
  <ellipse class="orb" cx="880" cy="60" rx="360" ry="260" fill="url(#orb-b)" style="animation-duration:27s;animation-delay:-9s"/>
  <ellipse class="orb" cx="640" cy="460" rx="300" ry="200" fill="url(#orb-c)" style="animation-duration:31s;animation-delay:-4s"/>
  {field()}
  <rect width="{W}" height="{H}" fill="url(#fade)" opacity=".5"/>
  <g class="fade" style="animation-delay:.05s">
    <path d="{plus(46, 47.5, 11)}" fill="{TURQ}"/>
    <text x="60" y="52" class="eyebrow">CEDRA INT.</text>
    <text x="{W - 40}" y="52" text-anchor="end" class="eyebrow">TÜRKİYE  ·  EST. 2025</text>
  </g>
  {glyphs}
  <line class="draw" x1="{div_x:.1f}" y1="{LOGO_Y}" x2="{div_x:.1f}" y2="{LOGO_Y + LOGO_H}" stroke="{HAIR}"
    style="transform-origin:center top;animation-name:vdraw;animation-delay:.5s"/>
  <path class="node" d="{plus(div_x, LOGO_Y, 9)}" fill="{TURQ}" style="animation-delay:.9s"/>
  <path class="node" d="{plus(div_x, LOGO_Y + LOGO_H, 9)}" fill="{RULE}" style="animation-delay:1.05s"/>
  <g class="fade" style="animation-delay:.35s">
    <path d="{plus(TEXT_X + 5, 138.5, 10)}" fill="{TURQ}"/>
    <text x="{TEXT_X + 20}" y="143" class="eyebrow">INDEPENDENT GAME STUDIO</text>
  </g>
  <g clip-path="url(#l1)"><text x="{TEXT_X - 3}" y="205" class="head up" style="animation-delay:.45s">The future's</text></g>
  <g clip-path="url(#l2)"><text x="{TEXT_X - 3}" y="267" class="head up" style="fill:{TURQ};animation-delay:.58s">digital origin</text></g>
  <text x="{TEXT_X}" y="306" class="sub fade" style="animation-delay:.85s">CREATIVITY THAT BUILDS ITS OWN FOUNDATION</text>
  <line class="draw" x1="40" y1="366" x2="{W - 40}" y2="366" stroke="{HAIR}" style="transform-origin:left;animation-delay:.7s"/>
  <line class="run" x1="40" y1="366" x2="{W - 40}" y2="366"/>
  <path class="node" d="{plus(40, 366, 9)}" fill="{TURQ}" style="animation-delay:1.2s"/>
  <path class="node" d="{plus(W - 40, 366, 9)}" fill="{RULE}" style="animation-delay:1.3s"/>
  <g class="fade" style="animation-delay:1.1s">
    <text x="40" y="402" class="eyebrow" style="fill:{TURQ};fill-opacity:1">4 GAMES</text>
    <text x="{40 + count_w + 22:.0f}" y="402" class="eyebrow" style="fill-opacity:.6">{names}</text>
    <text x="{W - 40}" y="402" text-anchor="end" class="eyebrow">CEDRAINTERACTIVE.COM</text>
  </g>"""
    label = ("CEDRA Interactive, an independent game studio from Türkiye, est. 2025. The future's digital origin: "
             "creativity that builds its own foundation. Four games: GASTRO, One Line, Gunshot and Fineture.")
    return card(W, H, body, label=label, defs=defs, css=css, faces=[("sans", 500), ("sans", 700)])


if __name__ == "__main__":
    write("header.svg", svg())

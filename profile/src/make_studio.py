"""Builds the studio panel: the website's picture of the two systems the studio developed, what each one does, and the
four values under them, lit one after another by the studio's plus. All copy is the website's own (its About page).

Run: python profile/src/make_studio.py  -> writes profile/assets/studio.svg
"""
from common import BONE, HAIR, MUTED, SRC, SUBTLE, TURQ, card, image, plus, text_width, write
from make_games import wrap

W, H = 1000, 640
SCENE_H = 356
EASE, POP = "cubic-bezier(.16,1,.3,1)", "cubic-bezier(.34,1.56,.64,1)"
SYSTEMS = [  # x of the column, title, text
    (40, "CEDRA ID", "An optional account for our games. Your progress carries over from one device to another."),
    (524, "Analytics", "We measure how our games are played, and use the results in our design decisions."),
]
COL_W = 400
VALUES = ["Quality", "Creativity", "Sincerity", "Integrity"]
VALUES_Y = 592
CYCLE = 8.0  # seconds for the light to go once through the values


def values():
    """Four words in a row, each after a plus; the light walks through them, mark and word together."""
    out, frames = [], []
    size, mark, gap = 15, 11, 12
    widths = [mark + gap + text_width(v, size, weight=600) for v in VALUES]
    space = (W - 80 - sum(widths)) / (len(VALUES) - 1)
    x = 40
    for i, (v, w) in enumerate(zip(VALUES, widths)):
        on, off = 100 * i / len(VALUES), 100 * (i + 1) / len(VALUES)
        frames.append(f"@keyframes lit{i} {{ 0%, {on:.2f}% {{ opacity: 0; }} {on + 4:.2f}% {{ opacity: 1; }} "
                      f"{off - 3:.2f}% {{ opacity: 1; }} {off:.2f}%, 100% {{ opacity: 0; }} }}")
        shape = f'<path d="{plus(x + mark / 2, VALUES_Y - 5, mark)}"/><text x="{x + mark + gap:.1f}" y="{VALUES_Y}" class="value">{v}</text>'
        out.append(f'<g class="off">{shape}</g><g class="lit" style="animation-name:lit{i}">{shape}</g>')
        x += w + space
    return "\n  ".join(out), "\n  ".join(frames)


def svg():
    uri, (iw, ih) = image(SRC / "scenes" / "systems.webp", 1600, 84)
    row, frames = values()
    cols = []
    for i, (x, title, text) in enumerate(SYSTEMS):
        lines = wrap(text, COL_W, 16)
        cols.append(f'<g class="fade" style="animation-delay:{.3 + i * .15:.2f}s"><text x="{x}" y="420" class="title">{title}</text>'
                    + "".join(f'<text x="{x}" y="{454 + k * 25}" class="body">{line}</text>' for k, line in enumerate(lines)) + "</g>")
    scene_h = W * ih / iw
    defs = f"""<clipPath id="scene"><rect width="{W}" height="{SCENE_H}"/></clipPath>
  <linearGradient id="veil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset=".25" stop-color="#000" stop-opacity="0"/>
    <stop offset=".8" stop-color="#171C1E" stop-opacity="0"/><stop offset="1" stop-color="#171C1E"/></linearGradient>
  <radialGradient id="lamp"><stop offset="0" stop-color="#ffcb8a" stop-opacity=".5"/><stop offset="1" stop-color="#ffcb8a" stop-opacity="0"/></radialGradient>"""
    css = f"""  .scene {{ transform-origin: 50% 40%; animation: kb 36s ease-in-out infinite alternate; }}
  .lamp {{ transform-box: fill-box; transform-origin: center; animation: breathe 6s ease-in-out infinite alternate; }}
  .fade {{ animation: fade 1s {EASE} both; }}
  .draw {{ transform-box: fill-box; transform-origin: left; animation: draw 1.3s {EASE} both; }}
  .node {{ transform-box: fill-box; transform-origin: center; animation: pop .6s {POP} both; }}
  .off {{ fill: {SUBTLE}; }} .off text {{ fill: {SUBTLE}; }}
  .lit {{ fill: {TURQ}; opacity: 0; animation-duration: {CYCLE}s; animation-iteration-count: infinite; animation-timing-function: ease-in-out; }}
  .lit text {{ fill: {TURQ}; }}
  .eyebrow {{ font-size: 12px; font-weight: 500; letter-spacing: .24em; fill: {BONE}; fill-opacity: .9; }}
  .title {{ font-size: 26px; font-weight: 700; letter-spacing: -.02em; }}
  .body {{ font-size: 16px; font-weight: 400; fill: {MUTED}; }}
  .value {{ font-size: 15px; font-weight: 600; }}
  @keyframes kb {{ from {{ transform: scale(1); }} to {{ transform: scale(1.04); }} }}
  @keyframes breathe {{ from {{ opacity: .35; }} to {{ opacity: 1; }} }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes draw {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes pop {{ from {{ transform: scale(0); }} to {{ transform: scale(1); }} }}
  {frames}"""
    body = f"""  <g clip-path="url(#scene)">
    <g class="scene"><image href="{uri}" x="0" y="{SCENE_H - scene_h:.0f}" width="{W}" height="{scene_h:.0f}"/></g>
    <rect width="{W}" height="{SCENE_H}" fill="url(#veil)"/>
  </g>
  <g class="fade" style="animation-delay:.05s">
    <path d="{plus(46, 47.5, 11)}" fill="{TURQ}"/>
    <text x="60" y="52" class="eyebrow">SYSTEMS WE DEVELOPED</text>
  </g>
  {"".join(cols)}
  <line class="draw" x1="40" y1="540" x2="{W - 40}" y2="540" stroke="{HAIR}" style="animation-delay:.7s"/>
  <path class="node" d="{plus(40, 540, 9)}" fill="{TURQ}" style="animation-delay:1.1s"/>
  {row}"""
    label = ("Systems we developed. " + " ".join(f"{t}: {x}" for _, t, x in SYSTEMS) + f" Our values: {', '.join(VALUES).lower()}.")
    return card(W, H, body, label=label, defs=defs, css=css, faces=[("sans", 400), ("sans", 500), ("sans", 600), ("sans", 700)])


if __name__ == "__main__":
    write("studio.svg", svg())

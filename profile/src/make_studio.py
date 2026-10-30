"""Builds the studio panel: the two ways we work, as the website states them, and the four values set as the studio's
plus, assembled from blocks that light one by one. All copy is the website's own.

Run: python profile/src/make_studio.py  -> writes profile/assets/studio.svg
"""
from common import BONE, HAIR, MUTED, RULE, SUBTLE, TURQ, card, plus, text_width, write

W, H = 1000, 474
EASE, POP = "cubic-bezier(.16,1,.3,1)", "cubic-bezier(.34,1.56,.64,1)"
COL_W = 520  # the principles' text column
PRINCIPLES = [
    ("01", "Our own engine", "We build on an engine we make ourselves, so the tools bend to the game, not the other way "
                             "around. When Gunshot needs a tile painter, it goes into the editor."),
    ("02", "We watch how it plays", "We measure how players actually move through the games, in real time, and let "
                                    "what we learn steer the design."),
]
QUESTION = "Quality, creativity, sincerity and integrity: why do they matter this much?"
CX, CY, S, GAP = 772, 222, 52, 6  # centre of the plus, block size, gap between blocks
VALUES = [("Quality", 0, -1), ("Integrity", 1, 0), ("Sincerity", 0, 1), ("Creativity", -1, 0)]  # clockwise from the top
CYCLE = 8.0  # seconds for the light to go once round the four values


def wrap(text, width, size, weight=400):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_width(trial, size, weight=weight) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def principles():
    out, y = [], 112
    for i, (n, title, text) in enumerate(PRINCIPLES):
        lines = wrap(text, COL_W - 64, 15)
        d = .2 + i * .15
        out.append(f'<g class="fade" style="animation-delay:{d:.2f}s">'
                   f'<text x="40" y="{y + 22}" class="num">{n}</text>'
                   f'<text x="104" y="{y + 20}" class="ptitle">{title}</text>'
                   + "".join(f'<text x="104" y="{y + 50 + k * 23}" class="body">{line}</text>' for k, line in enumerate(lines))
                   + "</g>")
        y += 50 + len(lines) * 23 + 34
        if i == 0:
            out.append(f'<line class="draw" x1="104" y1="{y - 18}" x2="{40 + COL_W}" y2="{y - 18}" stroke="{HAIR}" '
                       f'style="transform-origin:left;animation-delay:.5s"/>')
    return "\n  ".join(out)


def values():
    """Four arm blocks fly in to the centre block; then the light walks round them, label and block together."""
    out, frames = [], []
    step = CYCLE / len(VALUES)
    for i, (name, dx, dy) in enumerate(VALUES):
        x, y = CX + dx * (S + GAP) - S / 2, CY + dy * (S + GAP) - S / 2
        on, off = 100 * i * step / CYCLE, 100 * (i + 1) * step / CYCLE
        frames.append(f"@keyframes lit{i} {{ 0%, {max(on - .01, 0):.2f}% {{ opacity: 0; }} {on + 4:.2f}% {{ opacity: 1; }} "
                      f"{off - 2:.2f}% {{ opacity: 1; }} {min(off + 6, 100):.2f}% , 100% {{ opacity: 0; }} }}")
        delay = .55 + i * .12
        out.append(f'<g class="fly" style="animation-name:fly{i};animation-delay:{delay:.2f}s">'
                   f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="5" class="arm"/>'
                   f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="5" class="lit" '
                   f'style="animation-name:lit{i};animation-delay:{2.2:.2f}s"/></g>')
        frames.append(f"@keyframes fly{i} {{ from {{ opacity: 0; transform: translate({dx * 46}px, {dy * 46}px); }} "
                      f"to {{ opacity: 1; transform: translate(0px, 0px); }} }}")
        # labels sit outside the block, on its own side
        lx = {(0, -1): CX, (1, 0): x + S + 16, (0, 1): CX, (-1, 0): x - 16}[(dx, dy)]
        ly = {(0, -1): y - 16, (1, 0): CY + 4, (0, 1): y + S + 26, (-1, 0): CY + 4}[(dx, dy)]
        anchor = {(0, -1): "middle", (1, 0): "start", (0, 1): "middle", (-1, 0): "end"}[(dx, dy)]
        out.append(f'<g class="fade" style="animation-delay:{delay + .4:.2f}s">'
                   f'<text x="{lx:.0f}" y="{ly:.0f}" text-anchor="{anchor}" class="value">{name.upper()}</text>'
                   f'<text x="{lx:.0f}" y="{ly:.0f}" text-anchor="{anchor}" class="value on" '
                   f'style="animation-name:lit{i};animation-delay:2.2s">{name.upper()}</text></g>')
    out.append(f'<g class="core" style="animation-delay:1.1s"><rect x="{CX - S / 2}" y="{CY - S / 2}" width="{S}" height="{S}" '
               f'rx="5" fill="{TURQ}"/><path d="{plus(CX, CY, 22)}" fill="#171C1E" opacity=".55"/></g>')
    return "\n  ".join(out), "\n  ".join(frames)


def svg():
    blocks, frames = values()
    q_words = QUESTION.split(": ")
    defs = f"""<radialGradient id="halo"><stop offset="0" stop-color="{TURQ}" stop-opacity=".22"/>
    <stop offset="1" stop-color="{TURQ}" stop-opacity="0"/></radialGradient>
  <pattern id="marks" width="28" height="28" patternUnits="userSpaceOnUse"><path d="{plus(14, 14, 7)}" fill="{BONE}"/></pattern>
  <radialGradient id="spot" cx=".77" cy=".47" r=".4"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <mask id="near" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#spot)"/></mask>"""
    css = f"""  .fade {{ animation: fade 1s {EASE} both; }}
  .draw {{ transform-box: fill-box; animation: draw 1.3s {EASE} both; }}
  .node {{ transform-box: fill-box; transform-origin: center; animation: pop .6s {POP} both; }}
  .fly {{ animation-duration: .9s; animation-timing-function: {POP}; animation-fill-mode: both; }}
  .core {{ transform-box: fill-box; transform-origin: center; animation: pop .8s {POP} both; }}
  .arm {{ fill: rgba(108,199,176,.12); stroke: rgba(108,199,176,.55); stroke-width: 1; }}
  .lit {{ fill: {TURQ}; opacity: 0; animation-duration: {CYCLE}s; animation-iteration-count: infinite; animation-timing-function: ease-in-out; }}
  .value.on {{ fill: {TURQ}; opacity: 0; animation-duration: {CYCLE}s; animation-iteration-count: infinite; animation-timing-function: ease-in-out; }}
  .halo {{ transform-box: fill-box; transform-origin: center; animation: breathe 6s ease-in-out infinite alternate; }}
  .eyebrow {{ font-size: 11.5px; font-weight: 500; letter-spacing: .26em; fill: {BONE}; fill-opacity: .82; }}
  .num {{ font-size: 26px; font-weight: 600; fill: {TURQ}; letter-spacing: -.01em; }}
  .ptitle {{ font-size: 22px; font-weight: 600; letter-spacing: -.01em; }}
  .body {{ font-size: 15px; font-weight: 400; fill: {MUTED}; }}
  .value {{ font-size: 11px; font-weight: 600; letter-spacing: .2em; fill: {SUBTLE}; }}
  .q {{ font-size: 21px; font-weight: 600; letter-spacing: -.01em; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes draw {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes pop {{ from {{ transform: scale(0); }} to {{ transform: scale(1); }} }}
  @keyframes breathe {{ from {{ opacity: .6; transform: scale(.92); }} to {{ opacity: 1; transform: scale(1.08); }} }}
  {frames}"""
    body = f"""  <rect width="{W}" height="{H}" fill="url(#marks)" opacity=".06" mask="url(#near)"/>
  <ellipse class="halo" cx="{CX}" cy="{CY}" rx="190" ry="170" fill="url(#halo)"/>
  <g class="fade" style="animation-delay:.05s">
    <path d="{plus(46, 47.5, 11)}" fill="{TURQ}"/>
    <text x="60" y="52" class="eyebrow">HOW WE BUILD</text>
    <text x="{W - 40}" y="52" text-anchor="end" class="eyebrow">THE STUDIO</text>
  </g>
  {principles()}
  {blocks}
  <line class="draw" x1="40" y1="372" x2="{W - 40}" y2="372" stroke="{HAIR}" style="transform-origin:left;animation-delay:.9s"/>
  <path class="node" d="{plus(40, 372, 9)}" fill="{TURQ}" style="animation-delay:1.3s"/>
  <path class="node" d="{plus(W - 40, 372, 9)}" fill="{RULE}" style="animation-delay:1.4s"/>
  <g class="fade" style="animation-delay:1.3s">
    <text x="40" y="408" class="eyebrow" style="fill-opacity:.6">THE QUESTION WE ASK OURSELVES</text>
    <text x="40" y="442" class="q"><tspan style="fill:{TURQ}">{q_words[0]}:</tspan> {q_words[1]}</text>
  </g>"""
    label = ("How we build. 01, our own engine: " + PRINCIPLES[0][2] + " 02, we watch how it plays: " + PRINCIPLES[1][2]
             + " The question we ask ourselves: " + QUESTION)
    return card(W, H, body, label=label, defs=defs, css=css, faces=[("sans", 400), ("sans", 500), ("sans", 600)])


if __name__ == "__main__":
    write("studio.svg", svg())

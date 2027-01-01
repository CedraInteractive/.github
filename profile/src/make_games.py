"""Builds one card per game, each its own SVG so each can link to the game's page on the website. Covers are the
website's share pictures; copy and status are its own too. Two released games, two in development, then a wide card.

Run: python profile/src/make_games.py  -> writes profile/assets/game-<slug>.svg
"""
from common import HAIR, MUTED, PANEL, SRC, SUBTLE, TURQ, card, image, text_width, write

# Cards sit two by two at 50% each, edge to edge; the transparent gutter is only on the inner sides, so the outer
# edges line up with the header. Rows get a slightly smaller gutter: the line box under an inline image adds a few px.
W, H, GX, GY = 500, 432, 8, 6
WIDE_W, WIDE_H, WIDE_COVER = 1000, 250, 452
COVER_H, PAD = 252, 26
EASE = "cubic-bezier(.16,1,.3,1)"

GAMES = [  # slug, title, status, genre, tagline, accent (taglines and genres are the website's)
    ("one-line", "One Line", "Out now", "Path puzzle", "Join every cell of the board with a single line.", "#5ad1e0"),
    ("cube-party", "Cube Party", "Out now", "Block puzzle", "Fill the rows and columns of an 8×8 board.", "#c08bff"),
    ("gastro", "GASTRO", "In development", "Roguelike deckbuilder", "Cook with ingredient cards and find 48 secret recipes.", "#e8503a"),
    ("liar-lab", "Liar Lab", "In development", "Social deduction", "Do the job, hide your secret directive, then lie to the lie detector.", "#3fd0c9"),
    ("gunshot", "Gunshot", "In development", "Dungeon crawler", "Go down through the floors of a dungeon, collect abilities and fight bosses.", "#8b5cf6"),
]
STORES = "Google Play · App Store · AppGallery"  # where both released games are out


def wrap(text, width, size):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_width(trial, size, weight=400) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def svg(i, slug, title, status, genre, tagline, accent):
    """A cover with the text under it; the last, odd card is wide and has its text beside the cover."""
    wide = i == len(GAMES) - 1 and i % 2 == 0
    col, row = i % 2, i // 2
    w, h = (WIDE_W, WIDE_H) if wide else (W, H)
    x0, y0 = (GX if col else 0), (GY if row else 0)
    inset = (x0, y0, 0 if col or wide else GX, 0 if i == len(GAMES) - 1 else GY)
    cw, ch = w - inset[0] - inset[2], h - inset[1] - inset[3]
    cover_w, cover_h = (WIDE_COVER, ch) if wide else (cw, COVER_H)
    tx, ty = (x0 + cover_w + 38, y0 + 26) if wide else (x0 + PAD, y0 + COVER_H)  # where the text starts
    right = x0 + cw - (40 if wide else PAD)
    shipped = status == "Out now"
    uri, _ = image(SRC / "covers" / f"{slug}.webp", 1000)
    dot = (f'<circle class="ping" cx="{tx + 3.5}" cy="{ty + 37.5}" r="7" fill="none" stroke="{accent}"/>'
           f'<circle cx="{tx + 3.5}" cy="{ty + 37.5}" r="3.5" fill="{accent}"/>' if shipped else
           f'<circle cx="{tx + 3.5}" cy="{ty + 37.5}" r="3" fill="none" stroke="{SUBTLE}" stroke-width="1.3"/>')
    lines = wrap(tagline, right - tx - 8, 15)
    if shipped:
        lines.append(STORES)
    veil = (f'<linearGradient id="veil" x1="0" y1="0" x2="1" y2="0"><stop offset=".7" stop-color="{PANEL}" stop-opacity="0"/>'
            f'<stop offset=".97" stop-color="{PANEL}"/></linearGradient>' if wide else
            f'<linearGradient id="veil" x1="0" y1="0" x2="0" y2="1"><stop offset=".9" stop-color="{PANEL}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{PANEL}" stop-opacity=".8"/></linearGradient>')
    d0 = .1 + i * .12
    defs = f"""{veil}
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="cover"><rect x="{x0}" y="{y0}" width="{cover_w}" height="{cover_h}"/></clipPath>"""
    css = f"""  .kb {{ transform-origin: {x0 + cover_w / 2}px {y0 + cover_h / 2}px; animation: kb 24s ease-in-out infinite alternate; }}
  .shine {{ animation: shine 9s {EASE} infinite both; }}
  .fade {{ animation: fade 1s {EASE} both; }}
  .ping {{ transform-box: fill-box; transform-origin: center; animation: ping 2.4s ease-out infinite; }}
  .status {{ font-size: 12px; font-weight: 600; letter-spacing: .16em; }}
  .genre {{ font-size: 12px; font-weight: 500; letter-spacing: .12em; fill: {SUBTLE}; }}
  .title {{ font-size: 30px; font-weight: 700; letter-spacing: -.02em; }}
  .tag {{ font-size: 15px; font-weight: 400; fill: {MUTED}; }}
  .stores {{ font-size: 13px; font-weight: 500; fill: {accent}; }}
  @keyframes kb {{ from {{ transform: scale(1); }} to {{ transform: scale(1.06); }} }}
  @keyframes shine {{ from {{ transform: translateX(-{cover_w}px); }} 22%, to {{ transform: translateX({cover_w * 1.2:.0f}px); }} }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes ping {{ from {{ transform: scale(.5); opacity: .9; }} to {{ transform: scale(1.6); opacity: 0; }} }}"""
    ax, ay = right - 17, ty + 80
    rule = (f'<line x1="{x0}" y1="{ty}" x2="{x0 + cw}" y2="{ty}" stroke="{HAIR}"/>' if not wide else "")
    body = f"""  <g clip-path="url(#cover)">
    <g class="kb"><image href="{uri}" x="{x0}" y="{y0}" width="{cover_w}" height="{cover_h}" preserveAspectRatio="xMidYMid slice"/></g>
    <rect class="shine" x="{x0}" y="{y0}" width="{cover_w * .5:.0f}" height="{cover_h}" fill="url(#sheen)" style="animation-delay:{d0 + .3:.2f}s"/>
  </g>
  <rect x="{x0}" y="{y0}" width="{cover_w + 2 * wide}" height="{cover_h}" fill="url(#veil)"/>
  {rule}
  <g class="fade" style="animation-delay:{d0:.2f}s">
    {dot}
    <text x="{tx + 16}" y="{ty + 41.5}" class="status" style="fill:{accent if shipped else SUBTLE}">{status.upper()}</text>
    <text x="{right}" y="{ty + 41.5}" text-anchor="end" class="genre">{genre.upper()}</text>
  </g>
  <g class="fade" style="animation-delay:{d0 + .1:.2f}s">
    <text x="{tx - 1}" y="{ty + 90}" class="title">{title}</text>
    <circle cx="{ax}" cy="{ay}" r="17" fill="none" stroke="{HAIR}"/>
    <path d="M{ax - 4.5} {ay + 4.5}l9 -9M{ax - 2.5} {ay - 4.5}h7v7" stroke="{TURQ}" stroke-width="1.6"
      fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g class="fade" style="animation-delay:{d0 + .18:.2f}s">
    {"".join(f'<text x="{tx}" y="{ty + 120 + k * 23 + (6 if line == STORES else 0)}" class="{"stores" if line == STORES else "tag"}">{line}</text>' for k, line in enumerate(lines))}
  </g>"""
    label = f"{title}: {genre}. {status}{' on Google Play, the App Store and AppGallery' if shipped else ''}. {tagline}"
    return card(w, h, body, label=label, defs=defs, css=css, faces=[("sans", 400), ("sans", 500), ("sans", 600), ("sans", 700)],
                inset=inset, radius=16, background=PANEL)


if __name__ == "__main__":
    for i, game in enumerate(GAMES):
        write(f"game-{game[0]}.svg", svg(i, *game))

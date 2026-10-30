"""Builds one card per game, each its own SVG so each can link to the game's page on the website. Copy, status and
accent colours are the website's own (src/lib/content.ts in Cedra-WEB).

Run: python profile/src/make_games.py  -> writes profile/assets/game-<slug>.svg
"""
from PIL import Image, ImageEnhance

from common import BONE, HAIR, MUTED, PANEL, SRC, SUBTLE, TURQ, card, image, text_width, write

# Cards sit two by two at 50% each, edge to edge; the transparent gutter is only on the inner sides, so the outer
# edges line up with the header. Rows get a slightly smaller gutter: the line box under an inline image adds a few px.
W, H, GX, GY = 500, 404, 8, 6
CW, CH = W - GX, H - GY
COVER_H, PAD = 224, 26
EASE = "cubic-bezier(.16,1,.3,1)"

GAMES = [  # slug, title, status, genre, tagline, accent, cover focus, brighten
    ("gastro", "GASTRO", "In development", "Deckbuilder · Roguelike",
     "A roguelike deckbuilder about cooking, played with ingredient cards.", "#e8503a", "xMidYMid", 1),
    ("one-line", "One Line", "Released", "Minimalist · Puzzle",
     "A minimalist path puzzle: one line, every box.", "#61bc46", "xMidYMid", 1),
    ("gunshot", "Gunshot", "In development", "Top-down · Dungeon crawler",
     "A top-down dungeon crawler, on the engine we build ourselves.", "#8b5cf6", "xMidYMid", 1.5),
    ("fineture", "Fineture", "Live", "Pixel RPG · Discord bot",
     "A pixel RPG played inside Discord: chat, and your hero fights.", "#e0662b", "xMidYMin", 1),
]
SHIPPED = {"Released", "Live"}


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


def cover(slug, brighten):
    path = SRC / "covers" / f"{slug}.webp"
    if brighten != 1:  # the Gunshot capture is a dark dungeon; lift it so the card does not read as a hole
        lifted = SRC / "covers" / f"_{slug}-lifted.png"
        ImageEnhance.Brightness(Image.open(path).convert("RGB")).enhance(brighten).save(lifted)
        path = lifted
    uri, _ = image(path, CW * 2)
    if brighten != 1:
        path.unlink()
    return uri


def svg(i, slug, title, status, genre, tagline, accent, focus, brighten):
    col, row = i % 2, i // 2
    X0, Y0 = (GX if col else 0), (GY if row else 0)
    inset = (X0, Y0, 0 if col else GX, 0 if row else GY)
    shipped = status in SHIPPED
    by = Y0 + COVER_H  # where the body starts
    tag = wrap(tagline, CW - 2 * PAD - 8, 15)
    dot = (f'<circle class="ping" cx="{X0 + PAD + 3.5}" cy="{by + 37.5}" r="7" fill="none" stroke="{accent}"/>'
           f'<circle cx="{X0 + PAD + 3.5}" cy="{by + 37.5}" r="3.5" fill="{accent}"/>' if shipped else
           f'<circle cx="{X0 + PAD + 3.5}" cy="{by + 37.5}" r="3" fill="none" stroke="{SUBTLE}" stroke-width="1.3"/>')
    d0 = .1 + i * .12
    defs = f"""<linearGradient id="veil" x1="0" y1="0" x2="0" y2="1">
    <stop offset=".55" stop-color="{PANEL}" stop-opacity="0"/><stop offset="1" stop-color="{PANEL}" stop-opacity=".9"/></linearGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="cover"><rect x="{X0}" y="{Y0}" width="{CW}" height="{COVER_H}"/></clipPath>"""
    css = f"""  .kb {{ transform-origin: {X0 + CW / 2}px {Y0 + COVER_H / 2}px; animation: kb 24s ease-in-out infinite alternate; }}
  .shine {{ animation: shine 1.6s {EASE} both; }}
  .fade {{ animation: fade 1s {EASE} both; }}
  .ping {{ transform-box: fill-box; transform-origin: center; animation: ping 2.4s ease-out infinite; }}
  .status {{ font-size: 11px; font-weight: 600; letter-spacing: .2em; }}
  .genre {{ font-size: 11px; font-weight: 500; letter-spacing: .18em; fill: {SUBTLE}; }}
  .title {{ font-size: 30px; font-weight: 700; letter-spacing: -.02em; }}
  .tag {{ font-size: 15px; font-weight: 400; fill: {MUTED}; }}
  @keyframes kb {{ from {{ transform: scale(1); }} to {{ transform: scale(1.07); }} }}
  @keyframes shine {{ from {{ transform: translateX(-{CW}px); }} to {{ transform: translateX({CW * 1.2:.0f}px); }} }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes ping {{ from {{ transform: scale(.5); opacity: .9; }} to {{ transform: scale(1.6); opacity: 0; }} }}"""
    arrow_x, arrow_y = X0 + CW - PAD - 17, by + 80
    body = f"""  <rect x="{X0}" y="{Y0}" width="{CW}" height="{CH}" fill="{PANEL}"/>
  <g clip-path="url(#cover)">
    <g class="kb"><image href="{cover(slug, brighten)}" x="{X0}" y="{Y0}" width="{CW}" height="{COVER_H}" preserveAspectRatio="{focus} slice"/></g>
    <rect x="{X0}" y="{Y0}" width="{CW}" height="{COVER_H}" fill="url(#veil)"/>
    <rect class="shine" x="{X0}" y="{Y0}" width="{CW * .5:.0f}" height="{COVER_H}" fill="url(#sheen)" style="animation-delay:{d0 + .3:.2f}s"/>
  </g>
  <line x1="{X0}" y1="{by}" x2="{X0 + CW}" y2="{by}" stroke="{HAIR}"/>
  <g class="fade" style="animation-delay:{d0:.2f}s">
    {dot}
    <text x="{X0 + PAD + 16}" y="{by + 41.5}" class="status" style="fill:{accent if shipped else SUBTLE}">{status.upper()}</text>
    <text x="{X0 + CW - PAD}" y="{by + 41.5}" text-anchor="end" class="genre">{genre.upper()}</text>
  </g>
  <g class="fade" style="animation-delay:{d0 + .1:.2f}s">
    <text x="{X0 + PAD - 1}" y="{by + 90}" class="title">{title}</text>
    <circle cx="{arrow_x}" cy="{arrow_y}" r="17" fill="none" stroke="{HAIR}"/>
    <path d="M{arrow_x - 4.5} {arrow_y + 4.5}l9 -9M{arrow_x - 2.5} {arrow_y - 4.5}h7v7" stroke="{TURQ}" stroke-width="1.6"
      fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g class="fade" style="animation-delay:{d0 + .18:.2f}s">
    {"".join(f'<text x="{X0 + PAD}" y="{by + 120 + k * 22}" class="tag">{line}</text>' for k, line in enumerate(tag))}
  </g>"""
    label = f"{title}: {genre.replace(' · ', ', ')}. {status}. {tagline}"
    return card(W, H, body, label=label, defs=defs, css=css, faces=[("sans", 400), ("sans", 500), ("sans", 600), ("sans", 700)],
                inset=inset, radius=16, background=PANEL)


if __name__ == "__main__":
    for i, game in enumerate(GAMES):
        write(f"game-{game[0]}.svg", svg(i, *game))

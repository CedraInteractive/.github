"""Builds the link buttons under the panels, one small pill per destination so each can be a link of its own.
Steam, X and Instagram marks come from simple-icons (CC0); the website gets the studio's plus.

Run: python profile/src/make_links.py  -> writes profile/assets/links/*.svg
"""
import re
import urllib.request

from common import BONE, CARBON, HAIR, SANS, SUBTLE, TURQ, font_face, plus, text_width, write

H, ICON, PAD, SIZE = 38, 16, 15, 13
SIMPLE_ICONS = "https://cdn.jsdelivr.net/npm/simple-icons@16.36.0/icons/{}.svg"
LINKEDIN = ("M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414"
            "v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063"
            "-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9"
            "h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271"
            "V1.729C24 .774 23.2 0 22.222 0h.003z")  # simple-icons dropped LinkedIn; this is its former CC0 path

LINKS = [  # (file, label, icon)
    ("site", "cedrainteractive.com", "plus"),
    ("steam", "Steam", "si:steam"),
    ("x", "@cedragames", "si:x"),
    ("instagram", "Instagram", "si:instagram"),
    ("linkedin", "LinkedIn", "linkedin"),
    ("mail", "info@cedrainteractive.com", "mail"),
]


def icon(kind, x, y):
    s = ICON
    if kind == "plus":
        return f'<path d="{plus(x + s / 2, y + s / 2, s)}" fill="{TURQ}"/>'
    if kind == "mail":
        return (f'<rect x="{x + .75}" y="{y + 2.75}" width="{s - 1.5}" height="{s - 5.5}" rx="2" fill="none" stroke="{TURQ}" stroke-width="1.5"/>'
                f'<path d="M{x + 1.5} {y + 4}l{s / 2 - 1.5} {s * .36:.2f}l{s / 2 - 1.5} -{s * .36:.2f}" fill="none" stroke="{TURQ}" '
                f'stroke-width="1.5" stroke-linejoin="round"/>')
    if kind == "linkedin":
        d = LINKEDIN
    else:
        with urllib.request.urlopen(SIMPLE_ICONS.format(kind[3:])) as r:
            d = re.search(r' d="([^"]+)"', r.read().decode()).group(1)
    k = .86 if kind == "si:x" else 1  # the X mark runs edge to edge; bring it in line with the rest
    return (f'<path fill="{TURQ}" transform="translate({x + s * (1 - k) / 2:.2f} {y + s * (1 - k) / 2:.2f}) '
            f'scale({s * k / 24:.4f})" d="{d}"/>')


def button(label, kind):
    w = round(PAD + ICON + 9 + text_width(label, SIZE, weight=500) + 11 + 8 + PAD)
    ax = w - PAD - 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {H}" width="{w}" height="{H}" role="img" aria-label="{label}">
<style>
{font_face("sans", 500, label)}
  text {{ font: 500 {SIZE}px {SANS}; fill: {BONE}; }}
</style>
<rect x=".5" y=".5" width="{w - 1}" height="{H - 1}" rx="{H / 2 - .5}" fill="{CARBON}" stroke="{HAIR}"/>
{icon(kind, PAD, (H - ICON) / 2)}
<text x="{PAD + ICON + 9}" y="{H / 2 + SIZE * .36:.2f}">{label}</text>
<path d="M{ax} {H / 2 + 4}l8 -8M{ax + 2.5} {H / 2 - 4}h5.5v5.5" stroke="{SUBTLE}" stroke-width="1.4" fill="none"
  stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


if __name__ == "__main__":
    for name, label, kind in LINKS:
        write(f"links/{name}.svg", button(label, kind))

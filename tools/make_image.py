#!/usr/bin/env python3
"""Render the front page for Friday 27 November 2026 as a 1024x1024 PNG.

A newspaper front page: masthead, a red dateline band naming the day,
one lead story in a tinted panel, four stories in a two-by-two grid, a
strip of briefs, and a sources footer. Pillow plus the system Noto fonts
only -- no network, no clock, no randomness -- so two runs write
identical bytes.

Run:  python3 tools/make_image.py [output.png]   (default: entry.png)

Stories (all first reported on Friday 27 November 2026, checked against
AP / WSJ / Military.com / Candid Dragon evening briefing):
  Lead: US Central Command said Friday a US aircraft fired precision
    munitions at the stern of the Palau-flagged Pacific Archer in the
    Gulf of Oman, disabling its propulsion after the crew tried to run
    the US blockade of Iranian ports; the crew was unharmed. Iran said
    its commandos retook two seized tankers; that claim was not confirmed.
  Ukraine: Zelensky, in a BBC interview, called Trump's "my friend"
    label for Putin "strange"; Trump replied he wants a deal, not a feud.
  Europe: EU leaders left Brussels after 12+ hours with no deal on the
    2028-2034 budget or a 45bn euro loan for Ukraine; talks resume in
    December.
  Economy: the US goods trade deficit widened to $149.5bn in October as
    imports hit a record $365.3bn, the Census Bureau said.
  Weather: a Thanksgiving storm brought high winds and flooding to the
    US East Coast; more than 800,000 customers lost power.
  Also: Brent crude nears $97 on Gulf supply fears; Mexico complained to
    Washington over a DEA tip line; SAP confirmed a security incident
    and said no customer data was accessed.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 48
CONTENT = W - 2 * MARGIN

PAPER = (248, 244, 236)
PANEL = (238, 229, 211)
INK = (22, 22, 22)
RED = (158, 28, 28)
GREY = (96, 90, 80)
LINE = (170, 163, 148)

SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, face, width):
    """Greedy word wrap measured in pixels; returns a list of lines."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if face.getlength(trial) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def block(draw, x, y, lines, face, fill, leading):
    """Draw lines top to bottom; return the y below the last line."""
    for line in lines:
        draw.text((x, y), line, font=face, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, text, size=20):
    face = font(SANS_BOLD, size)
    draw.text((x, y), text, font=face, fill=RED)
    return y + size + 8


def headline(draw, x, y, text, width, size, leading):
    face = font(SERIF_BOLD, size)
    lines = wrap(text, face, width)
    return block(draw, x, y, lines, face, INK, leading), len(lines)


def body(draw, x, y, text, width, size, leading, max_lines=None):
    face = font(SANS, size)
    lines = wrap(text, face, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    return block(draw, x, y, lines, face, INK, leading)


def rule(draw, x, y, width, weight=2, fill=LINE):
    draw.rectangle([x, y, x + width, y + weight - 1], fill=fill)
    return y + weight


LEAD = {
    "kicker": "GULF OF OMAN  •  US–IRAN BLOCKADE",
    "head": "US jet disables ship running Iran blockade",
    "body": "US Central Command said Friday a US aircraft fired precision "
            "munitions at the stern of the Palau-flagged Pacific Archer, "
            "disabling its propulsion. The crew was unharmed. Iran said "
            "its commandos retook two seized tankers; that claim was not "
            "confirmed.",
}

GRID = [
    {
        "kicker": "UKRAINE  •  KYIV",
        "head": "Zelensky calls Trump's \u2018friend\u2019 label for Putin \u2018strange\u2019",
        "body": "In a BBC interview, Zelensky questioned Trump's warmth "
                "toward Putin. Trump replied that he wants a deal, not "
                "a feud.",
    },
    {
        "kicker": "EUROPE  •  BRUSSELS",
        "head": "EU summit ends with no budget deal",
        "body": "After more than 12 hours, leaders left Brussels without "
                "agreeing the 2028\u20132034 budget or a \u20ac45bn loan for "
                "Ukraine. Talks resume in December.",
    },
    {
        "kicker": "ECONOMY  •  WASHINGTON",
        "head": "US trade deficit widens to $149.5bn",
        "body": "The goods deficit grew in October as imports hit a "
                "record $365.3bn, well above forecasts, the Census "
                "Bureau said.",
    },
    {
        "kicker": "WEATHER  •  US EAST COAST",
        "head": "Thanksgiving storm leaves 800,000 without power",
        "body": "High winds and flooding struck the East Coast, flooding "
                "Jersey Shore towns; more than 800,000 customers lost "
                "power.",
    },
]

ALSO = ("Brent crude nears $97  •  Mexico complains over a DEA tip line  •  "
        "SAP confirms a security incident")

# Four more stories in brief, to widen the day's coverage without
# shrinking the main stories: each is one bold lead plus one clause.
MORE = [
    ("NEW ZEALAND — ELECTION",
     "Luxon's coalition wins 65 of 130 seats, one short."),
    ("CHINA — MARKETS",
     "Shares jump 4.2%, biggest daily rise in two years."),
    ("KUWAIT — DRONE STRIKE",
     "Two Italian technicians killed; Iran blamed."),
    ("TECH — EXPORT RULES",
     "Nvidia halts AI shipments to four SE Asian nations."),
]

FOOTER = ("Sources: US Central Command, Reuters, Associated Press, BBC, "
          "Census Bureau  •  27 November 2026")


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = MARGIN
    y = 30

    # Masthead.
    mast = font(SERIF_BLACK, 56)
    d.text((x0, y), "THE WORLD IN ONE PAGE", font=mast, fill=INK)
    y += 72
    y = rule(d, x0, y, CONTENT, weight=4, fill=INK)
    y += 10

    # Dateline band: the day, impossible to miss.
    band_h = 44
    d.rectangle([x0, y, x0 + CONTENT, y + band_h], fill=RED)
    date_face = font(SANS_BOLD, 27)
    d.text((x0 + 14, y + 9), "FRIDAY, 27 NOVEMBER 2026", font=date_face,
           fill=(255, 255, 255))
    tag_face = font(SANS_BOLD, 18)
    tag = "TEN STORIES THAT DEFINED THE DAY"
    d.text((x0 + CONTENT - 14 - tag_face.getlength(tag), y + 13), tag,
           font=tag_face, fill=(255, 235, 225))
    y += band_h + 16

    # Lead story in a tinted panel: tint first, then the text once.
    pad = 22
    panel_x0, panel_y0 = x0, y
    panel_x1 = x0 + CONTENT
    inner_w = CONTENT - 2 * pad
    # Measure the panel height from the same draws we will paint.
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    cy = panel_y0 + pad
    cy = kicker(probe, panel_x0 + pad, cy, LEAD["kicker"], size=20)
    cy, _ = headline(probe, panel_x0 + pad, cy, LEAD["head"], inner_w,
                      size=48, leading=56)
    cy += 8
    cy = body(probe, panel_x0 + pad, cy, LEAD["body"], inner_w,
              size=21, leading=27, max_lines=3)
    panel_y1 = cy + pad
    d.rectangle([panel_x0, panel_y0, panel_x1, panel_y1], fill=PANEL)
    d.rectangle([panel_x0, panel_y0, panel_x1, panel_y1], outline=LINE,
                width=2)
    cy = panel_y0 + pad
    cy = kicker(d, panel_x0 + pad, cy, LEAD["kicker"], size=20)
    cy, _ = headline(d, panel_x0 + pad, cy, LEAD["head"], inner_w,
                      size=48, leading=56)
    cy += 8
    cy = body(d, panel_x0 + pad, cy, LEAD["body"], inner_w,
              size=21, leading=27, max_lines=3)
    y = panel_y1 + 14
    y = rule(d, x0, y, CONTENT, weight=2)
    y += 12

    # Two-by-two grid.
    gutter = 28
    col_w = (CONTENT - gutter) // 2
    row_h = 176
    for i, story in enumerate(GRID):
        gx = x0 + (i % 2) * (col_w + gutter)
        gy = y + (i // 2) * row_h
        cy = kicker(d, gx, gy, story["kicker"], size=18)
        cy, _ = headline(d, gx, cy, story["head"], col_w,
                          size=26, leading=32)
        cy += 6
        body(d, gx, cy, story["body"], col_w, size=19, leading=24,
             max_lines=3)
        if i % 2 == 0:
            d.line([gx + col_w + gutter // 2, gy,
                    gx + col_w + gutter // 2, gy + row_h - 16], fill=LINE)
    y += 2 * row_h + 4
    y = rule(d, x0, y, CONTENT, weight=2)
    y += 10

    # More in brief: four extra stories, two columns; kicker on its own
    # line so nothing collides across the gutter.
    more_kick = font(SANS_BOLD, 16)
    more_text = font(SANS, 16)
    for i, (kick, text) in enumerate(MORE):
        gx = x0 + (i % 2) * (col_w + gutter)
        gy = y + (i // 2) * 42
        d.text((gx, gy), kick, font=more_kick, fill=RED)
        d.text((gx, gy + 21), text, font=more_text, fill=INK)
    y += 2 * 42 + 2
    y = rule(d, x0, y, CONTENT, weight=2)
    y += 10

    # Briefs strip.
    also_face = font(SANS, 18)
    also_lines = wrap("ALSO:  " + ALSO, also_face, CONTENT)
    y = block(d, x0, y, also_lines, also_face, INK, 22)
    y += 6
    y = rule(d, x0, y, CONTENT, weight=2)
    y += 10

    # Footer.
    foot_face = font(SANS, 16)
    d.text((x0, y), FOOTER, font=foot_face, fill=GREY)
    y += 24
    assert y <= H - 8, f"page overflow: content ends at y={y}"
    return img


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("entry.png")
    img = draw_page()
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} "
          f"{out.stat().st_size} bytes")


if __name__ == "__main__":
    main()

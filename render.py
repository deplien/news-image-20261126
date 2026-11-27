#!/usr/bin/env python3
"""The Daily World - 26 November 2026 front page renderer (PIL).

Draws a dense modern-broadcast front page: deep navy, red breaking
banner, bold white headlines, region sections, live ticker.
Output: entry.png (1024x1024) next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

from stories import BREAKING, LEAD, STORIES, MARKETS, WEATHER, TICKER

W = H = 1024
MARGIN = 14

NAVY = (8, 18, 38)
PANEL = (13, 30, 58)
PANEL2 = (17, 38, 72)
RED = (213, 32, 39)
RED_DARK = (160, 20, 28)
WHITE = (244, 247, 252)
SOFT = (185, 199, 222)
FAINT = (130, 148, 178)
GOLD = (245, 197, 66)
LINE = (44, 66, 105)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]


def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.truetype("DejaVuSans.ttf", size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def regular(size):
    return font("DejaVuSans.ttf", size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(draw, t, f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_line(draw, s, f, max_w):
    """Single line, truncated with an ellipsis if needed."""
    if text_w(draw, s, f) <= max_w:
        return s
    while s and text_w(draw, s + "...", f) > max_w:
        s = s[:-1]
    return s.rstrip() + "..."


def draw_masthead(draw):
    y = 6
    draw.rectangle([0, 0, W, 48], fill=(5, 12, 26))
    f_title = bold(28)
    draw.text((MARGIN, y), "THE DAILY WORLD", font=f_title, fill=WHITE)
    tw = text_w(draw, "THE DAILY WORLD", f_title)
    # red LIVE pill
    px = MARGIN + tw + 14
    draw.rectangle([px, y + 5, px + 50, y + 24], fill=RED)
    draw.text((px + 8, y + 8), "LIVE", font=bold(12), fill=WHITE)
    f_date = bold(13)
    date = "THURSDAY 26 NOVEMBER 2026"
    draw.text((W - MARGIN - text_w(draw, date, f_date), y + 2), date, font=f_date, fill=GOLD)
    f_sub = regular(10)
    sub = "ONE IMAGE - THE WHOLE DAY'S WORLD NEWS"
    draw.text((W - MARGIN - text_w(draw, sub, f_sub), y + 21), sub, font=f_sub, fill=FAINT)
    draw.rectangle([0, 46, W, 48], fill=RED)
    return 48


def draw_breaking(draw, y):
    headline, detail = BREAKING
    draw.rectangle([0, y, W, y + 54], fill=RED_DARK)
    draw.rectangle([0, y, 128, y + 54], fill=RED)
    draw.text((MARGIN, y + 7), "BREAKING", font=bold(15), fill=WHITE)
    draw.text((MARGIN, y + 29), "NEWS", font=bold(15), fill=WHITE)
    f_h = bold(14)
    lines = wrap(draw, headline, f_h, W - 128 - MARGIN - 12)
    ly = y + 4
    for ln in lines[:2]:
        draw.text((140, ly), ln, font=f_h, fill=WHITE)
        ly += 17
    f_d = regular(9)
    d = fit_line(draw, detail, f_d, W - 140 - MARGIN)
    draw.text((140, ly + 1), d, font=f_d, fill=(255, 214, 214))
    return y + 54


def draw_lead(draw, y):
    headline, paras = LEAD
    box_h = 156
    draw.rectangle([MARGIN, y, W - MARGIN, y + box_h], fill=PANEL)
    draw.rectangle([MARGIN, y, MARGIN + 4, y + box_h], fill=RED)
    x = MARGIN + 14
    draw.text((x, y + 5), "TOP STORY - THE GULF", font=bold(11), fill=GOLD)
    f_h = bold(17)
    ly = y + 22
    for ln in wrap(draw, headline, f_h, 668)[:3]:
        draw.text((x, ly), ln, font=f_h, fill=WHITE)
        ly += 21
    f_d = regular(9)
    ly += 2
    for p in paras:
        for ln in wrap(draw, p, f_d, 668)[:2]:
            draw.text((x, ly), ln, font=f_d, fill=SOFT)
            ly += 11
        ly += 2
    # right rail: markets + weather boxes
    rx = W - MARGIN - 268
    draw.rectangle([rx, y + 6, W - MARGIN - 8, y + 72], fill=PANEL2)
    draw.text((rx + 8, y + 9), "MARKETS", font=bold(10), fill=GOLD)
    fy = y + 23
    for name, val in MARKETS:
        draw.text((rx + 8, fy), name, font=bold(8), fill=FAINT)
        draw.text((rx + 78, fy), val, font=regular(8), fill=WHITE)
        fy += 10
    draw.rectangle([rx, y + 78, W - MARGIN - 8, y + 150], fill=PANEL2)
    draw.text((rx + 8, y + 81), "WEATHER", font=bold(10), fill=GOLD)
    fy = y + 95
    for city, cond in WEATHER:
        draw.text((rx + 8, fy), city, font=bold(8), fill=FAINT)
        draw.text((rx + 78, fy), cond, font=regular(8), fill=WHITE)
        fy += 10
    return y + box_h


SECTION_ORDER = ["WORLD", "AMERICAS", "EUROPE", "MIDDLE EAST",
                 "ASIA-PACIFIC", "AFRICA", "BUSINESS & TECH", "SPORT"]
COL_W = (W - 2 * MARGIN - 2 * 12) // 3  # 3 columns, 12px gutters


def group_stories():
    groups = {name: [] for name in SECTION_ORDER}
    for region, headline, detail in STORIES:
        groups[region].append((headline, detail))
    return groups


def capped_lines(draw, s, f, max_w, cap):
    """Wrap to at most `cap` lines; the last line is ellipsis-fitted."""
    lines = wrap(draw, s, f, max_w)
    if len(lines) <= cap:
        return lines
    kept = lines[:cap - 1]
    rest = " ".join(lines[cap - 1:])
    kept.append(fit_line(draw, rest, f, max_w))
    return kept


def measure_section(draw, items, f_h, f_d, lead_h, lead_d, gap):
    """Height of one section block (header + stories) at given fonts."""
    h = 20  # section header
    for headline, detail in items:
        h += len(capped_lines(draw, headline, f_h, COL_W, 2)) * lead_h
        h += len(capped_lines(draw, detail, f_d, COL_W, 2)) * lead_d
        h += gap
    return h


def assign_columns(heights):
    """Search all 3^8 placements (section order preserved inside each
    column) and return the one whose tallest column is shortest."""
    import itertools
    best, best_max = None, None
    for combo in itertools.product(range(3), repeat=len(SECTION_ORDER)):
        cols = [[], [], []]
        sums = [0, 0, 0]
        for name, ci in zip(SECTION_ORDER, combo):
            cols[ci].append(name)
            sums[ci] += heights[name]
        if best_max is None or max(sums) < best_max:
            best, best_max = (cols, sums), max(sums)
    return best


def draw_section(draw, x, y, name, items, f_h, f_d, lead_h, lead_d, gap, bottom):
    draw.rectangle([x, y + 2, x + 4, y + 15], fill=RED)
    draw.text((x + 9, y), name, font=bold(12), fill=WHITE)
    draw.line([x, y + 17, x + COL_W, y + 17], fill=LINE)
    cy = y + 20
    for headline, detail in items:
        if cy + lead_h > bottom:
            break  # never draw under the ticker
        for ln in capped_lines(draw, headline, f_h, COL_W, 2):
            draw.text((x, cy), ln, font=f_h, fill=WHITE)
            cy += lead_h
        for ln in capped_lines(draw, detail, f_d, COL_W, 2):
            draw.text((x, cy), ln, font=f_d, fill=SOFT)
            cy += lead_d
        cy += gap
    return cy


def draw_ticker(draw, y):
    draw.rectangle([0, y, W, H], fill=(3, 7, 16))
    draw.rectangle([0, y, 118, H], fill=RED)
    draw.text((MARGIN, y + 8), "LIVE", font=bold(12), fill=WHITE)
    draw.text((MARGIN, y + 23), "UPDATES", font=bold(12), fill=WHITE)
    f_t = bold(9)
    text = "  ///  ".join(TICKER)
    lines = wrap(draw, text, f_t, W - 118 - MARGIN - 8)
    ly = y + 6
    for ln in lines[:3]:
        draw.text((126, ly), ln, font=f_t, fill=(214, 224, 240))
        ly += 12


def render():
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)
    y = draw_masthead(draw)
    y = draw_breaking(draw, y + 4)
    y = draw_lead(draw, y + 6)
    top = y + 8
    bottom = H - 44  # ticker height

    groups = group_stories()
    # Adaptive sizing: try roomy fonts first, tighten until the
    # three columns fit between the lead block and the ticker.
    configs = [
        (10, 8, 12, 10, 3),
        (10, 8, 12, 10, 2),
        (9, 8, 11, 10, 2),
        (9, 8, 11, 9, 1),
    ]
    chosen = None
    for hsize, dsize, lead_h, lead_d, gap in configs:
        f_h, f_d = bold(hsize), regular(dsize)
        heights = {name: measure_section(draw, groups[name], f_h, f_d, lead_h, lead_d, gap)
                   for name in SECTION_ORDER}
        cols, sums = assign_columns(heights)
        if max(sums) <= bottom - top:
            chosen = (f_h, f_d, lead_h, lead_d, gap, cols)
            print("fit config:", (hsize, dsize, lead_h, lead_d, gap), "column heights:", sums, "available:", bottom - top)
            break
    if chosen is None:  # tightest config regardless; overflow is truncated by page edge
        hsize, dsize, lead_h, lead_d, gap = configs[-1]
        f_h, f_d = bold(hsize), regular(dsize)
        heights = {name: measure_section(draw, groups[name], f_h, f_d, lead_h, lead_d, gap)
                   for name in SECTION_ORDER}
        cols, _ = assign_columns(heights)
        chosen = (f_h, f_d, lead_h, lead_d, gap, cols)
    f_h, f_d, lead_h, lead_d, gap, cols = chosen
    for ci, names in enumerate(cols):
        x = MARGIN + ci * (COL_W + 12)
        cy = top
        for name in names:
            cy = draw_section(draw, x, cy, name, groups[name], f_h, f_d, lead_h, lead_d, gap, bottom) + 4
    draw_ticker(draw, bottom)
    return img


def main():
    img = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()

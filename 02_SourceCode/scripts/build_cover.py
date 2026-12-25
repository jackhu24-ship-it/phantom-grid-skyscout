# -*- coding: utf-8 -*-
"""Build the SkyScout 16:9 cover image from the aggregate bundle only.

Output: 03_CoverImage_16x9/cover_16x9.png (1920x1080).
No raw GRID rows or coordinates are read; only aggregate cell counts.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "02_SourceCode", "web", "data", "aggregate.json")
OUT_DIR = os.path.join(ROOT, "03_CoverImage_16x9")
OUT = os.path.join(OUT_DIR, "cover_16x9.png")

W, H = 1920, 1080
BG0 = (5, 10, 21)
BG1 = (8, 20, 38)
PANEL = (12, 26, 46)
PANEL2 = (16, 35, 61)
LINE = (28, 56, 88)
CYAN = (94, 234, 212)
CYAN2 = (38, 198, 220)
GOLD = (244, 183, 64)
WHITE = (248, 250, 252)
SOFT = (203, 217, 234)
MUTED = (131, 152, 178)
DARKTXT = (7, 15, 28)

FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SB = r"C:\Windows\Fonts\segoeuisl.ttf"
FONT_R = r"C:\Windows\Fonts\segoeui.ttf"
FONT_M = r"C:\Windows\Fonts\consola.ttf"
FONT_MB = r"C:\Windows\Fonts\consolab.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient_background():
    img = Image.new("RGB", (W, H), BG0)
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = (x / W) * 0.45 + (y / H) * 0.55
            c = lerp(BG0, BG1, t)
            # subtle diagonal hatch-free vignette
            v = max(0.0, 1.0 - ((x - W * 0.72) ** 2 + (y - H * 0.46) ** 2) ** 0.5 / 1050.0)
            c = lerp(c, (11, 28, 51), min(0.55, v * 0.55))
            px[x, y] = c
    return img


def add_grid(img):
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=(25, 48, 78, 56), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(25, 48, 78, 56), width=1)
    return img


def glow(img, box, color=(32, 169, 196), radius=180, alpha=62):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(layer)
    gd.ellipse(box, fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    return img


def text(d, xy, s, f, fill, anchor="la", spacing=0):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, spacing=spacing)


def rounded(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def draw_target(d, cx, cy, r):
    # target/crosshair mark
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CYAN, width=5)
    d.ellipse([cx - r * 0.54, cy - r * 0.54, cx + r * 0.54, cy + r * 0.54], outline=(32, 134, 160), width=4)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=GOLD)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        d.line([(cx + dx * r * 1.42, cy + dy * r * 1.42), (cx + dx * r * 0.64, cy + dy * r * 0.64)],
               fill=CYAN, width=5)
    # NE tick in gold
    d.line([(cx + r * 0.85, cy - r * 0.85), (cx + r * 1.35, cy - r * 1.35)], fill=GOLD, width=5)


def cell_color(t):
    stops = [
        (0.00, (16, 29, 49)),
        (0.12, (18, 46, 73)),
        (0.42, (22, 99, 134)),
        (0.72, (34, 178, 203)),
        (0.90, (82, 224, 229)),
        (1.00, (244, 190, 72)),
    ]
    for i in range(1, len(stops)):
        if t <= stops[i][0]:
            a, b = stops[i - 1], stops[i]
            u = (t - a[0]) / (b[0] - a[0])
            return lerp(a[1], b[1], u)
    return stops[-1][1]


def load_cell_grid():
    agg = json.load(open(DATA, encoding="utf-8"))
    n = agg["meta"]["grid"]["n"]
    casts = [[0] * n for _ in range(n)]
    sector_weight = [[[0] * 8 for _ in range(n)] for _ in range(n)]
    for row in agg["utility"]:
        mp, side, ability, team, cell, sector, c = row[0], row[1], row[2], row[3], row[4], row[5], row[6]
        if team != "Cloud9 GC" or mp != "lotus" or side != 0:
            continue
        r, col = divmod(cell, n)
        casts[r][col] += c
        sector_weight[r][col][sector] += c
    total = sum(sum(r) for r in casts)
    return agg, casts, sector_weight, total


def draw_sector_arrow(d, cx, cy, sector, length, color, width=2):
    deg = math.radians(sector * 45.0)
    dx, dy = math.cos(deg), -math.sin(deg)
    x0, y0 = cx - dx * length * 0.45, cy - dy * length * 0.45
    x1, y1 = cx + dx * length, cy + dy * length
    d.line([(x0, y0), (x1, y1)], fill=color, width=width)
    # arrow head
    for off in (150, -150):
        a = math.radians(sector * 45.0 + off)
        hx, hy = x1 + math.cos(a) * length * 0.42, y1 - math.sin(a) * length * 0.42
        d.line([(x1, y1), (hx, hy)], fill=color, width=width)


def build_heat_card(agg, casts, sector_weight, total):
    card = Image.new("RGBA", (900, 908), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    rounded(d, [0, 0, 899, 907], 34, PANEL + (255,), LINE + (255,), 2)
    rounded(d, [1, 1, 898, 118], 33, (14, 31, 55, 255))
    d.rectangle([1, 84, 898, 118], fill=(14, 31, 55, 255))
    d.line([(1, 118), (898, 118)], fill=LINE, width=1)

    text(d, (44, 28), "UTILITY ATLAS  /  C9 GC  /  LOTUS  /  ATTACK", font(FONT_B, 21), CYAN)
    text(d, (44, 60), "Cast-origin heat, 12 x 12 grid", font(FONT_B, 31), WHITE)
    rounded(d, [724, 34, 858, 76], 21, (13, 47, 63, 255), (39, 126, 148, 255), 1)
    text(d, (791, 55), "SCHEMA 1.0", font(FONT_B, 16), CYAN, anchor="mm")

    n = 12
    cell = 50
    gap = 4
    gy = 160
    grid_px = n * cell + (n - 1) * gap
    gx = (900 - grid_px) // 2
    maxc = max(max(r) for r in casts)
    # labels every 3 cols / rows
    for c in range(0, n, 3):
        text(d, (gx + c * (cell + gap) + cell / 2, gy - 22), "C%d" % (c + 1), font(FONT_M, 14), MUTED, anchor="mm")
    for r in range(0, n, 3):
        text(d, (gx - 20, gy + r * (cell + gap) + cell / 2), "R%d" % (r + 1), font(FONT_M, 14), MUTED, anchor="mm")

    # heat cells
    for r in range(n):
        for c in range(n):
            v = casts[r][c]
            t = (v / maxc) ** 0.58 if maxc else 0.0
            fill = cell_color(t)
            x0 = gx + c * (cell + gap)
            y0 = gy + r * (cell + gap)
            rounded(d, [x0, y0, x0 + cell, y0 + cell], 8, fill)
            if v > 0:
                d.rounded_rectangle([x0, y0, x0 + cell, y0 + cell], radius=8,
                                    outline=(116, 210, 224, 55), width=1)
                txt_color = DARKTXT if t > 0.88 else (232, 243, 252)
                text(d, (x0 + cell / 2, y0 + cell / 2 - 2), str(v), font(FONT_B, 15 if v >= 100 else 14),
                     txt_color, anchor="mm")
                weights = sector_weight[r][c]
                best = max(range(8), key=lambda i: weights[i])
                if weights[best] > 0 and v >= 10:
                    ac = (7, 17, 30, 190) if t > 0.80 else (232, 248, 255, 185)
                    draw_sector_arrow(d, x0 + cell - 10, y0 + cell - 10, best, 10, ac, 2)

    # footer notes
    y = 826
    d.line([(44, y), (856, y)], fill=LINE, width=1)
    text(d, (44, y + 18), "Cell = caster position at cast time. Arrow = dominant facing sector.", font(FONT_R, 17), SOFT)
    text(d, (44, y + 48),
         "%s casts  |  900 ability-rounds  |  19 abilities  |  origin cells only" % format(total, ","),
         font(FONT_M, 15), MUTED)
    return card


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    agg, casts, sector_weight, total = load_cell_grid()
    meta = agg["meta"]
    counts = meta["counts"]
    teams = len(agg["teams"])
    maps = len(meta["maps"])
    abilities = len(meta["abilities"])
    op_players = len(agg["operator_players"])
    op_rounds = sum(p["op_rounds"] for p in agg["operator_players"])

    img = gradient_background()
    img = add_grid(img)
    img = glow(img, [1040, 40, 2060, 1060], (26, 140, 170), 190, 64)
    img = glow(img, [-260, 60, 520, 760], (14, 76, 130), 180, 40)

    # main accents
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, 12], fill=(13, 29, 50))
    d.rectangle([0, 0, 420, 12], fill=GOLD)
    d.rectangle([420, 0, 690, 12], fill=CYAN2)
    d.rectangle([74, 82, 82, 998], fill=CYAN)
    d.rectangle([74, 82, 82, 226], fill=GOLD)

    # header
    text(d, (116, 76), "CLOUD9 x JETBRAINS  |  SKY'S THE LIMIT HACKATHON 2026  |  CATEGORY 1: VAL/GC",
         font(FONT_B, 21), GOLD)
    text(d, (1826, 78), "SOLO ENTRY  |  v0.1.0", font(FONT_MB, 18), MUTED, anchor="ra")

    # logo + title
    draw_target(d, 148, 198, 36)
    text(d, (206, 128), "Sky", font(FONT_B, 130), WHITE)
    # measure "Sky" width to place "Scout"
    f_title = font(FONT_B, 130)
    sky_w = d.textlength("Sky", font=f_title)
    text(d, (206 + sky_w, 128), "Scout", font(FONT_B, 130), CYAN)

    text(d, (118, 288), "Utility Placement & Operator Scouting Cockpit", font(FONT_SB, 39), SOFT)
    d.line([(118, 348), (890, 348)], fill=(29, 59, 92), width=2)

    text(d, (118, 374),
         "Turns raw GRID event feeds into coach-readable utility maps,\n"
         "Operator profiles, comp baselines and a copy-ready scouting brief.",
         font(FONT_R, 24), (200, 216, 234), spacing=12)

    # metric cards
    cards = [
        (format(counts["rounds"], ","), "ROUNDS ANALYZED", "%d series  |  %d games" % (counts["series"], counts["games"]), CYAN),
        (format(counts["atlas_casts"], ","), "QUALIFIED CAST ORIGINS", "%d maps  |  %d abilities" % (maps, abilities), GOLD),
        (format(counts["operator_kills"], ","), "OPERATOR KILLS", "%d profiles  |  %s OP rounds" % (op_players, format(op_rounds, ",")), (154, 190, 255)),
    ]
    cw, ch, gap = 266, 176, 20
    cy = 496
    for i, (val, label, sub, accent) in enumerate(cards):
        x = 114 + i * (cw + gap)
        rounded(d, [x, cy, x + cw, cy + ch], 18, PANEL + (235,), LINE, 1)
        d.rectangle([x, cy + 22, x + 4, cy + ch - 22], fill=accent)
        text(d, (x + 26, cy + 20), val, font(FONT_B, 52), accent)
        text(d, (x + 26, cy + 92), label, font(FONT_B, 15), WHITE)
        text(d, (x + 26, cy + 122), sub, font(FONT_R, 15), MUTED)

    # feature pills
    pills = ["UTILITY ATLAS", "OPERATOR PROFILER", "COMP LEDGER", "SCOUTING BRIEF"]
    px = 116
    py = 712
    for p in pills:
        tw = d.textlength(p, font=font(FONT_B, 16))
        pw = int(tw + 36)
        rounded(d, [px, py, px + pw, py + 44], 22, (14, 34, 58), (37, 80, 116), 1)
        text(d, (px + pw / 2, py + 22), p, font(FONT_B, 16), CYAN, anchor="mm")
        px += pw + 12

    # ribbon facts
    ry = 800
    facts = [
        ("7 / 7", "BUILD-TIME QA GATES"),
        ("0", "RAW ROWS PUBLISHED"),
        ("324.77 s", "FULL 82-SERIES RUN"),
    ]
    for i, (big, lab) in enumerate(facts):
        x = 114 + i * 266
        text(d, (x, ry), big, font(FONT_B, 34), WHITE)
        text(d, (x + 1, ry + 46), lab, font(FONT_B, 14), MUTED)
        if i < 2:
            d.line([(x + 236, ry + 4), (x + 236, ry + 64)], fill=(30, 58, 88), width=2)

    # footer
    d.line([(114, 938), (890, 938)], fill=(29, 59, 92), width=2)
    text(d, (114, 958),
         "Solo entrant: Jack Hu (PHANToM Grid)  |  Offline Python 3.12 + static HTML/CSS/JS",
         font(FONT_R, 19), SOFT)
    text(d, (114, 992),
         "Deadline 2027-01-13 03:00 Taipei (2027-01-12 11:00 PT)  |  Aggregate-only bundle, no raw GRID data",
         font(FONT_M, 15), MUTED)

    # paste heat card on right
    card = build_heat_card(agg, casts, sector_weight, total)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([944, 106, 1844, 1014], radius=34, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
    img.paste(card, (944, 92), card)
    d = ImageDraw.Draw(img, "RGBA")

    # small side tag under card
    footer = "SkyScout 0.1.0  |  schema 1.0.0  |  aggregate.json SHA-256 ac443fdbe22b...  |  built in mirror sandbox"
    text(d, (1826, 1038), footer, font(FONT_M, 14), (92, 112, 138), anchor="ra")

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes", img.size)
    print("cells total", total, "max cell", max(max(r) for r in casts))


if __name__ == "__main__":
    main()

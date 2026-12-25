# -*- coding: utf-8 -*-
"""Build the SkyScout 9-slide English deck (2560x1440 frames + slides.pdf).

Only aggregate bundle numbers and UI screenshots are used. No raw GRID rows.
Run from 02_SourceCode/scripts:
    python -X utf8 build_slides.py
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "02_SourceCode" / "web"
DATA = WEB / "data" / "aggregate.json"
SHOTS = ROOT / "06_LiveApp"
COVER = ROOT / "03_CoverImage_16x9" / "cover_16x9.png"
OUTDIR = ROOT / "04_Slides_PDF"
TMP = Path(os.environ.get("SKYSCOUT_MEDIA_TMP", str(Path(os.environ.get("TEMP", ".")) / "opencode" / "skyscout_media")))
FRAMES = TMP / "frames"

W, H = 2560, 1440
N_SLIDES = 9

BG0, BG1 = (5, 10, 21), (8, 20, 38)
PANEL = (12, 26, 46)
PANEL2 = (15, 33, 57)
LINE = (30, 59, 92)
CYAN = (94, 234, 212)
CYAN2 = (38, 198, 220)
GOLD = (244, 183, 64)
WHITE = (248, 250, 252)
SOFT = (203, 217, 234)
MUTED = (132, 152, 178)
GREEN = (134, 239, 172)
BLUE = (154, 190, 255)
DARK = (7, 15, 28)

FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SB = r"C:\Windows\Fonts\segoeuisl.ttf"
FONT_R = r"C:\Windows\Fonts\segoeui.ttf"
FONT_M = r"C:\Windows\Fonts\consola.ttf"
FONT_MB = r"C:\Windows\Fonts\consolab.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def B(s): return F(FONT_B, s)
def SB(s): return F(FONT_SB, s)
def R(s): return F(FONT_R, s)
def M(s): return F(FONT_M, s)
def MB(s): return F(FONT_MB, s)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_bg():
    img = Image.new("RGB", (W, H), BG0)
    d = ImageDraw.Draw(img)
    for y in range(H):
        c = lerp(BG0, BG1, y / H)
        d.line([(0, y), (W, y)], fill=c)
    # soft right glow via cheap alpha overlay
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([1500, -420, 3300, 1500], fill=(24, 115, 146, 46))
    gd.ellipse([-700, 760, 900, 2100], fill=(12, 62, 108, 36))
    glow = glow.filter(ImageFilter.GaussianBlur(210))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, W, 100):
        d.line([(x, 0), (x, H)], fill=(25, 48, 78, 44), width=1)
    for y in range(0, H, 100):
        d.line([(0, y), (W, y)], fill=(25, 48, 78, 44), width=1)
    d.rectangle([0, 0, W, 14], fill=(13, 29, 50))
    d.rectangle([0, 0, 560, 14], fill=GOLD)
    d.rectangle([560, 0, 930, 14], fill=CYAN2)
    return img


BG = None


def t(d, xy, s, f, fill, anchor="la", spacing=8):
    d.multiline_text(xy, s, font=f, fill=fill, anchor=anchor, spacing=spacing)


def wrap(d, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if d.textlength(cand, font=f) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return "\n".join(lines)


def card(d, box, fill=PANEL, outline=LINE, radius=26, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def slide_frame(kicker, title, subtitle, idx):
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([96, 92, 106, 1330], fill=CYAN)
    d.rectangle([96, 92, 106, 200], fill=GOLD)
    t(d, (132, 64), kicker, B(28), GOLD)
    t(d, (130, 102), title, B(64), WHITE)
    if subtitle:
        t(d, (132, 194), subtitle, SB(33), SOFT)
    d.line([(130, 250), (2430, 250)], fill=LINE, width=2)
    # footer
    d.line([(130, 1352), (2430, 1352)], fill=LINE, width=2)
    t(d, (132, 1374),
      "SkyScout v0.1.0  |  Cloud9 x JetBrains Sky's The Limit 2026  |  Category 1 (VAL/GC)  |  aggregate-only build",
      R(21), (105, 126, 152))
    t(d, (2430, 1374), "%02d / %02d" % (idx, N_SLIDES), MB(22), (140, 160, 184), anchor="ra")
    return img, d


def load_fit(path, w, h, crop=None, focus=0.5):
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    nw, nh = max(w, round(sw * scale)), max(h, round(sh * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = round((nh - h) * focus)
    return im.crop((left, top, left + w, top + h))


def paste_round(img, im, x, y, w, h, radius=18, outline=LINE):
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(im, (x, y), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=radius, outline=outline, width=2)
    return d


def arrow(d, x0, y, x1, color=CYAN2, w=5):
    d.line([(x0, y), (x1 - 14, y)], fill=color, width=w)
    d.polygon([(x1, y), (x1 - 20, y - 10), (x1 - 20, y + 10)], fill=color)


def bullet_block(d, x, y, w, title, body, idx=None, accent=CYAN, title_sz=31, body_sz=26):
    card(d, [x, y, x + w, y + 166], fill=PANEL2, outline=LINE, radius=20)
    d.rectangle([x, y + 22, x + 5, y + 144], fill=accent)
    tx = x + 30
    if idx is not None:
        t(d, (tx, y + 18), idx, MB(20), accent)
        tx += 48
    t(d, (tx, y + 16), title, B(title_sz), WHITE)
    wrapped = wrap(d, body, R(body_sz), w - 62)
    t(d, (x + 30, y + 68), wrapped, R(body_sz), SOFT, spacing=8)


def build_slide_01():
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([96, 92, 108, 1348], fill=CYAN)
    d.rectangle([96, 92, 108, 252], fill=GOLD)
    t(d, (146, 82), "CLOUD9 x JETBRAINS  |  SKY'S THE LIMIT HACKATHON 2026  |  CATEGORY 1: VAL/GC", B(27), GOLD)
    t(d, (2350, 84), "SOLO ENTRY  |  v0.1.0", MB(22), MUTED, anchor="ra")

    # target mark
    cx, cy, r = 188, 205, 46
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CYAN, width=6)
    d.ellipse([cx - r * 0.54, cy - r * 0.54, cx + r * 0.54, cy + r * 0.54], outline=(32, 134, 160), width=5)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=GOLD)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        d.line([(cx + dx * r * 1.42, cy + dy * r * 1.42), (cx + dx * r * 0.64, cy + dy * r * 0.64)], fill=CYAN, width=6)
    d.line([(cx + r * 0.85, cy - r * 0.85), (cx + r * 1.35, cy - r * 1.35)], fill=GOLD, width=6)

    f_big = B(172)
    t(d, (260, 118), "Sky", f_big, WHITE)
    t(d, (260 + d.textlength("Sky", font=f_big), 118), "Scout", f_big, CYAN)
    t(d, (152, 332), "Utility Placement & Operator Scouting Cockpit", SB(48), SOFT)
    d.line([(152, 414), (1370, 414)], fill=LINE, width=2)
    para = ("An offline Python pipeline + framework-free static dashboard that turns raw GRID\n"
            "event feeds into coach-readable utility maps, Operator profiles, comp baselines and a\n"
            "copy-ready scouting brief.")
    t(d, (152, 448), para, R(32), (205, 219, 236), spacing=12)

    stats = [
        ("4,017", "ROUNDS ANALYZED", "82 series  |  196 games", CYAN),
        ("126,344", "QUALIFIED CAST ORIGINS", "12 maps  |  109 abilities", GOLD),
        ("1,062", "OPERATOR KILLS", "80 profiles  |  1,527 OP rounds", BLUE),
        ("109", "MAPPED ABILITIES", "0 unknown ids in QA", GREEN),
    ]
    cw, gap, y = 278, 20, 656
    for i, (v, lab, sub, ac) in enumerate(stats):
        x = 150 + i * (cw + gap)
        card(d, [x, y, x + cw, y + 192], fill=PANEL, radius=20)
        d.rectangle([x, y + 24, x + 5, y + 168], fill=ac)
        t(d, (x + 26, y + 18), v, B(50), ac)
        t(d, (x + 26, y + 96), lab, B(15), WHITE)
        t(d, (x + 26, y + 132), sub, R(17), MUTED)

    pills = ["UTILITY ATLAS", "OPERATOR PROFILER", "COMP LEDGER", "SCOUTING BRIEF"]
    px, py = 152, 886
    for p in pills:
        pw = int(d.textlength(p, font=B(20)) + 44)
        d.rounded_rectangle([px, py, px + pw, py + 52], radius=26, fill=(14, 34, 58), outline=(37, 80, 116), width=2)
        t(d, (px + pw / 2, py + 26), p, B(20), CYAN, anchor="mm")
        px += pw + 14

    facts = [("7 / 7", "BUILD-TIME QA GATES"), ("0", "RAW ROWS PUBLISHED"), ("324.77 s", "FULL 82-SERIES RUN")]
    for i, (big, lab) in enumerate(facts):
        x = 152 + i * 300
        t(d, (x, 984), big, B(42), WHITE)
        t(d, (x + 1, 1040), lab, B(17), MUTED)
        if i < 2:
            d.line([(x + 268, 988), (x + 268, 1060)], fill=LINE, width=2)
    t(d, (150, 1110), "Solo entrant: Jack Hu (PHANToM Grid)  |  Offline Python 3.12 + static HTML/CSS/JS", R(24), SOFT)
    t(d, (150, 1150), "Deadline 2027-01-13 03:00 Taipei (2027-01-12 11:00 PT)  |  zero paid APIs  |  $0.00", M(19), MUTED)

    # right visual: crop heat card from the cover image
    cover = Image.open(COVER).convert("RGB")
    heat = cover.crop((944, 92, 1844, 1000)).resize((966, 975), Image.LANCZOS)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([1495, 272, 2461, 1247], radius=36, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
    img.paste(heat, (1495, 252))
    d = ImageDraw.Draw(img, "RGBA")
    t(d, (1978, 1268), "Cast-origin heat on C9 GC Lotus Attack  |  aggregate cells only", R(22), MUTED, anchor="ma")
    return img


def build_slide_02():
    img, d = slide_frame("THE PROBLEM", "Raw GRID feeds are rich. Coaching needs shape, not rows.",
                         "SkyScout is a compact answer to four practical VAL/GC scouting questions.", 2)
    cols = [
        ("WHAT THE FEED GIVES US", CYAN, [
            "5 Hz ability casts with caster position and view vector",
            "Round state, kills, damage and buy-phase inventory snapshots",
            "Series-state events with duplicate round signals and rare 1 Hz feeds",
        ]),
        ("WHY A NAIVE TOOL FAILS", GOLD, [
            "Landing-spot guessing: GRID exposes cast origin + facing, not impact",
            "Raw row dumps break the dataset licence and drown coaches",
            "Tiny samples and mis-resolved games create confident noise",
        ]),
        ("SKYSCOUT'S DESIGN BET", GREEN, [
            "Map the cast origin on a 12x12 cell grid + 8 facing sectors",
            "Measure outcomes in fixed windows: kill 6 s, death 6 s, damage 3 s",
            "Publish only aggregate counts and rates, with sample gates and QA",
        ]),
    ]
    cw = 730
    for i, (head, ac, items) in enumerate(cols):
        x = 130 + i * (cw + 48)
        card(d, [x, 300, x + cw, 1010], fill=PANEL, radius=26)
        d.rectangle([x + 34, 332, x + 84, 340], fill=ac)
        t(d, (x + 34, 358), head, B(30), ac)
        yy = 442
        for j, item in enumerate(items):
            d.ellipse([x + 38, yy + 11, x + 54, yy + 27], fill=ac)
            wrapped = wrap(d, item, R(29), cw - 118)
            t(d, (x + 76, yy), wrapped, R(29), SOFT, spacing=10)
            yy += 178 if len(wrapped.split("\n")) >= 3 else 142
    # flow strip
    flow = [
        ("LOCAL GRID FEED", "raw events stay on this machine"),
        ("EXTRACT + AGGREGATE", "series-by-series, fail-closed"),
        ("AGGREGATE BUNDLE", "counts, cells, sectors, rates"),
        ("STATIC DASHBOARD", "five tabs, no framework"),
    ]
    bw, bgap = 508, 76
    y = 1090
    for i, (head, sub) in enumerate(flow):
        x = 130 + i * (bw + bgap)
        card(d, [x, y, x + bw, y + 150], fill=PANEL2, outline=(36, 82, 118), radius=22)
        t(d, (x + 28, y + 26), head, B(25), CYAN if i < 3 else GOLD)
        t(d, (x + 28, y + 76), sub, R(22), SOFT)
        if i < 3:
            arrow(d, x + bw + 12, y + 75, x + bw + bgap - 12)
    t(d, (130, 1280), "Every number shown to a coach is an aggregate; no raw rows, frames or per-event coordinates leave the local boundary.",
      R(25), MUTED)
    return img


def build_slide_03():
    img, d = slide_frame("THE PRODUCT", "One cockpit, five focused tabs",
                         "Every view answers a scouting question with sample sizes visible on screen.", 3)
    cards = [
        ("UTILITY ATLAS", "shot_utility_atlas.png",
         "12x12 cast-origin heat + 8 aim sectors per map, side, ability and class.",
         "5 outcome metrics  |  low-n masking"),
        ("OPERATOR PROFILER", "shot_operator_profiler.png",
         "Buy-phase Operator ledger, side/map splits and 10 m kill-distance bins.",
         "80 profiles  |  5-round sample gate"),
        ("COMP LEDGER", "shot_comp_ledger.png",
         "Round baseline vs five-agent comps, with explicit small-sample flags.",
         "476 comp rows in scope"),
        ("SCOUTING BRIEF", "shot_scouting_brief.png",
         "Deterministic threats, Operator report and counter drills; Markdown export.",
         "offline copy-ready brief"),
    ]
    cw, gap, y = 556, 24, 300
    for i, (name, img_name, desc, tag) in enumerate(cards):
        x = 130 + i * (cw + gap)
        card(d, [x, y, x + cw, y + 618], fill=PANEL, radius=24)
        shot = load_fit(SHOTS / img_name, cw - 32, 224, crop=(0, 0, 1500, 640))
        d = paste_round(img, shot, x + 16, y + 16, cw - 32, 224, radius=14)
        t(d, (x + 24, y + 262), name, B(31), CYAN)
        desc_wrapped = wrap(d, desc, R(23), cw - 48)
        t(d, (x + 24, y + 316), desc_wrapped, R(23), SOFT, spacing=8)
        d.rounded_rectangle([x + 24, y + 528, x + cw - 24, y + 584], radius=14, fill=PANEL2, outline=LINE, width=1)
        t(d, (x + cw / 2, y + 556), tag, B(18), GOLD, anchor="mm")

    stats = [("7 / 7", "BUILD-TIME QA GATES"), ("109", "MAPPED ABILITIES"), ("12", "MAPS, 85K CELL ROWS"),
             ("13", "UNIT + SYNTHETIC TESTS"), ("0", "RAW ROWS PUBLISHED")]
    sw, sgap = 440, 20
    for i, (v, lab) in enumerate(stats):
        x = 130 + i * (sw + sgap)
        card(d, [x, 962, x + sw, 1126], fill=PANEL2, outline=LINE, radius=20)
        t(d, (x + sw / 2, 1010), v, B(46), WHITE if i not in (0, 4) else CYAN, anchor="mm")
        t(d, (x + sw / 2, 1070), lab, B(18), MUTED, anchor="mm")
    d.rounded_rectangle([130, 1172, 2430, 1264], radius=20, fill=(12, 27, 47), outline=(36, 78, 112), width=2)
    t(d, (158, 1198),
      "Method & Evidence tab documents every definition, threshold and QA gate in the app, so a coach can audit the number they are reading.",
      R(26), SOFT)
    t(d, (158, 1236), "Screenshots above are the delivered dashboard opened offline from file:// with query-selected Cloud9 GC views.", R(21), MUTED)
    return img


def build_slide_04():
    img, d = slide_frame("ARCHITECTURE", "Series-by-series extraction, fail-closed aggregation",
                         "Single sequential process; 82 series in 324.77 s on a 16 GB machine.", 4)
    boxes = [
        ("LOCAL GRID CLONE", ["val/events_*.jsonl.zst", "val-ability-supplements/", "meta series index", "never copied into repo"]),
        ("extract.py", ["active game per snapshot", "rounds + winners", "casts -> cell + sector", "OP snapshots + kills"]),
        ("aggregate.py", ["merge series fragments", "ability / cell rollups", "7 fail-closed QA gates", "SHA-256 receipt"]),
        ("web/data BUNDLE", ["aggregate.json 4.86 MB", "aggregate.js wrapper", "schema 1.0.0", "aggregate counts + rates"]),
        ("STATIC DASHBOARD", ["5 tabs, no framework", "offline file:// friendly", "SVG heatmaps + filters", "Markdown brief export"]),
    ]
    bw, bgap, y = 436, 35, 300
    for i, (head, lines) in enumerate(boxes):
        x = 130 + i * (bw + bgap)
        card(d, [x, y, x + bw, y + 246], fill=PANEL, outline=(34, 76, 110), radius=22)
        t(d, (x + 26, y + 22), head, B(26), CYAN if i not in (0, 4) else GOLD)
        yy = y + 74
        for ln in lines:
            t(d, (x + 26, yy), ln, M(19), SOFT if i not in (0, 3) else MUTED)
            yy += 36
        if i < 4:
            arrow(d, x + bw + 6, y + 123, x + bw + bgap - 6, color=(64, 170, 195), w=4)

    # left panel
    lx, ly, lw, lh = 130, 596, 1130, 498
    card(d, [lx, ly, lx + lw, ly + lh], fill=PANEL, radius=24)
    t(d, (lx + 30, ly + 24), "CONTRACT MOVES THAT MATTER", B(27), GOLD)
    bullets = [
        ("Active game", "last unfinished game in series state, never games[0]"),
        ("Round registration", "only game-started-round; freezetime duplicate ignored"),
        ("Abandoned games", "rounds of absent or restarted games dropped (16 here)"),
        ("Low-rate feeds", "declared list or frame gap > 600 ms; atlas excluded"),
        ("Unknown ability id", "fail-closed QA gate; 109 mapped, 0 unknown"),
    ]
    yy = ly + 78
    for head, body in bullets:
        d.ellipse([lx + 34, yy + 9, lx + 48, yy + 23], fill=CYAN)
        t(d, (lx + 64, yy), head, B(22), WHITE)
        t(d, (lx + 290, yy + 2), body, R(21), SOFT)
        yy += 78

    rx, ry, rw, rh = 1300, 596, 1130, 498
    card(d, [rx, ry, rx + rw, ry + rh], fill=PANEL, radius=24)
    t(d, (rx + 30, ry + 24), "BUNDLE SHAPE  (SCHEMA 1.0.0)", B(27), CYAN)
    rows = [
        ("meta", "scope, grid, windows, thresholds, QA, licence note"),
        ("utility", "78,052 rows  |  map, side, ability, team, cell, sector, 5 metrics"),
        ("ability", "6,556 rows  |  per-ability totals and rounds"),
        ("operator_players", "80 rows  |  OP rounds, K/D, distance bins, sides, maps"),
        ("operator_cells / comps", "1,737 kill/death cells  |  476 comp rows"),
        ("team_rounds / players", "304 team-map-side rows  |  125 player rows"),
    ]
    yy = ry + 82
    for k, v in rows:
        t(d, (rx + 30, yy), k, MB(20), GOLD)
        t(d, (rx + 30, yy + 27), v, R(20), SOFT)
        yy += 66
    t(d, (rx + 30, ry + 474), "teams (26)  +  meta.maps (12)  +  meta.abilities (109)", M(18), MUTED)

    # invariants strip
    d.rounded_rectangle([130, 1140, 2430, 1288], radius=22, fill=(12, 27, 47), outline=(36, 78, 112), width=2)
    t(d, (158, 1162), "NON-NEGOTIABLE INVARIANTS", B(22), GOLD)
    inv = [
        "rounds = distinct rounds; never summed across cells, sectors or abilities",
        "additive columns = casts, conv, dmg, deaths, wins",
        "sample gates: >= 5 casts per setup  |  >= 5 OP rounds per profile",
    ]
    for i, s in enumerate(inv):
        x = 158 + i * 760
        t(d, (x, 1210), s, R(21), SOFT if i < 2 else CYAN)
    return img


def build_slide_05():
    img, d = slide_frame("UTILITY ATLAS", "Where utility starts - and what happens next",
                         "Cast origin, facing sector and short-window outcomes on a 12x12 grid.", 5)
    shot = load_fit(SHOTS / "shot_utility_atlas.png", 1260, 792, crop=(0, 0, 1500, 940))
    d = paste_round(img, shot, 130, 300, 1260, 792, radius=20)
    t(d, (132, 1108), "Cloud9 GC  |  Lotus  |  Attack  |  all abilities: 1,228 casts across 900 ability-rounds", M(21), MUTED)
    x, w = 1450, 980
    cards = [
        ("CAST ORIGIN", "Cell = caster position at the cast frame; never a landing coordinate."),
        ("FACING SECTOR", "Arrow = dominant 8-way aim bin (0 degrees = East, counter-clockwise)."),
        ("FIVE METRICS", "Cast volume, kill conversion, caster punished, ability damage, round win share."),
        ("HONEST DEFAULTS", "Under 5 casts: rates are masked and cells are hatched. Rounds never add up."),
    ]
    for i, (head, body) in enumerate(cards):
        y = 300 + i * 202
        card(d, [x, y, x + w, y + 174], fill=PANEL2, radius=20)
        d.rectangle([x, y + 24, x + 5, y + 150], fill=CYAN if i % 2 == 0 else GOLD)
        t(d, (x + 30, y + 22), head, B(29), CYAN if i % 2 == 0 else GOLD)
        t(d, (x + 30, y + 78), wrap(d, body, R(25), w - 66), R(25), SOFT, spacing=8)
    d.rounded_rectangle([130, 1180, 2430, 1300], radius=22, fill=(12, 27, 47), outline=(36, 78, 112), width=2)
    t(d, (158, 1200), "SAMPLE READ  |  Cloud9 GC on Lotus Attack", B(22), GOLD)
    t(d, (158, 1240),
      "Dark Cover: 180 casts, 20% kill conversion, 4% caster punished, 74% win share.   Prowler: 131 casts, 19%, 4%, 73%.",
      R(24), SOFT)
    return img


def build_slide_06():
    img, d = slide_frame("OPERATOR PROFILER", "Who buys the Operator, and how it actually performs",
                         "Buy-phase snapshots + kill-event distance bins, by player, side and map.", 6)
    shot = load_fit(SHOTS / "shot_operator_profiler.png", 1260, 792, crop=(0, 0, 1500, 940))
    d = paste_round(img, shot, 130, 300, 1260, 792, radius=20)
    t(d, (132, 1108), "Cloud9 GC  |  marceline selected  |  map view set to Lotus; 78 team Operator rounds in scope", M(21), MUTED)
    x, w = 1450, 980
    cards = [
        ("OP ROUNDS", "Operator present in inventory at round-ended-freezetime (active game resolved)."),
        ("K/D & SIDE SPLIT", "Kills with weaponKills delta = operator; deaths of a holder; attack vs defense split."),
        ("KILL DISTANCE", "Euclidean killer-to-victim distance at the kill event; ten 10 m bins (0-100 m)."),
        ("SAMPLE GATE", "Profile cards require at least 5 Operator rounds; low-n rows stay tagged."),
    ]
    for i, (head, body) in enumerate(cards):
        y = 300 + i * 202
        card(d, [x, y, x + w, y + 174], fill=PANEL2, radius=20)
        d.rectangle([x, y + 24, x + 5, y + 150], fill=CYAN if i % 2 == 0 else GOLD)
        t(d, (x + 30, y + 22), head, B(29), CYAN if i % 2 == 0 else GOLD)
        t(d, (x + 30, y + 78), wrap(d, body, R(25), w - 66), R(25), SOFT, spacing=8)
    d.rounded_rectangle([130, 1180, 2430, 1300], radius=22, fill=(12, 27, 47), outline=(36, 78, 112), width=2)
    t(d, (158, 1200), "SAMPLE READ  |  marceline (Cloud9 GC)", B(22), GOLD)
    t(d, (158, 1240),
      "59 OP rounds (14.7% of 402 played)  |  55 K / 35 D (1.57 K/D)  |  median kill ~25 m  |  36% of kills >= 30 m  |  0.93 kills/OP round.",
      R(23), SOFT)
    return img


def build_slide_07():
    img, d = slide_frame("COMP LEDGER & SCOUTING BRIEF", "From round baselines to a copy-ready counter plan",
                         "Two fast reads for a coach: what we run, and what beats what the opponent runs.", 7)
    lw, lh = 1120, 702
    shot1 = load_fit(SHOTS / "shot_comp_ledger.png", lw, lh, crop=(0, 0, 1500, 940))
    d = paste_round(img, shot1, 130, 300, lw, lh, radius=18)
    shot2 = load_fit(SHOTS / "shot_scouting_brief.png", lw, lh, crop=(0, 0, 1500, 940))
    d = paste_round(img, shot2, 1310, 300, lw, lh, radius=18)

    t(d, (132, 1030), "COMP LEDGER", B(28), CYAN)
    t(d, (132, 1076), "Five-agent comps per team / map / side against the team round baseline.\nRows under 8 rounds carry a low-n tag; the ledger is capped to the top 60 rows.",
      R(23), SOFT, spacing=8)
    t(d, (1312, 1030), "SCOUTING BRIEF", B(28), GOLD)
    t(d, (1312, 1076), "Top setups, Operator report, comp tendencies and counter drills.\nCopy as Markdown exports the whole brief for notes or chat.",
      R(23), SOFT, spacing=8)

    d.rounded_rectangle([130, 1208, 2430, 1302], radius=22, fill=(12, 27, 47), outline=(36, 78, 112), width=2)
    t(d, (158, 1228),
      "Cloud9 GC on Lotus: Attack 53-23 (69.7%, n=76 rounds)  |  Defense 33-38 (46.5%, n=71)  |  four top setups generated at the >= 5 cast gate.",
      R(24), SOFT)
    return img


def build_slide_08():
    img, d = slide_frame("EVIDENCE", "Honest numbers, guarded by seven build-time gates",
                         "gc_na_2026 = Kickoff (14) + Split 1 (59) + Split 2 (9) series; all 82 are 5 Hz.", 8)
    metrics = [
        ("82", "SERIES", CYAN), ("196", "GAMES", CYAN), ("4,017", "ROUNDS", WHITE),
        ("126,344", "QUALIFIED CASTS", GOLD), ("1,062", "OP KILLS", BLUE), ("885", "OP DEATHS", BLUE),
    ]
    cw, gap = 362, 24
    for i, (v, lab, ac) in enumerate(metrics):
        x = 130 + i * (cw + gap)
        card(d, [x, 298, x + cw, 468], fill=PANEL, radius=20)
        t(d, (x + cw / 2, 342), v, B(46), ac, anchor="mm")
        t(d, (x + cw / 2, 418), lab, B(17), MUTED, anchor="mm")

    # QA table panel
    qx, qy, qw, qh = 130, 512, 1460, 604
    card(d, [qx, qy, qx + qw, qy + qh], fill=PANEL, radius=24)
    t(d, (qx + 30, qy + 22), "QA GATES  (FAIL-CLOSED, ALL TRUE IN gc_na_2026)", B(25), CYAN)
    d.line([(qx + 30, qy + 72), (qx + qw - 30, qy + 72)], fill=LINE, width=2)
    rows = [
        ("utility_rollup_matches_ability", "0 mismatches (additive columns only)"),
        ("unknown_abilities", "[]  -  109 abilities mapped"),
        ("comps_rounds_match_team_rounds", "0 mismatches"),
        ("operator_kill_cells_le_total", "1,062 <= 1,062"),
        ("operator_death_cells_le_total", "885 <= 885"),
        ("map_bounds_consistent", "12 maps consistent"),
        ("atlas_series_have_casts", "82 series / 126,344 casts"),
    ]
    yy = qy + 92
    for i, (gate, res) in enumerate(rows):
        if i % 2 == 0:
            d.rounded_rectangle([qx + 22, yy - 6, qx + qw - 22, yy + 50], radius=10, fill=(15, 33, 57))
        t(d, (qx + 34, yy + 4), gate, MB(21), GOLD)
        t(d, (qx + 820, yy + 4), res, R(22), SOFT)
        t(d, (qx + qw - 74, yy + 2), "ok", B(21), GREEN)
        yy += 68

    # boundary panel
    bx, by, bw, bh = 1630, 512, 800, 604
    card(d, [bx, by, bx + bw, by + bh], fill=PANEL, radius=24)
    t(d, (bx + 30, by + 22), "DATA BOUNDARIES", B(25), GOLD)
    d.line([(bx + 30, by + 72), (bx + bw - 30, by + 72)], fill=LINE, width=2)
    bl = [
        ("135,844", "supplement rows read; 126,344 qualified casts"),
        ("16", "abandoned / restarted rounds dropped"),
        ("0", "low-rate series inside gc_na_2026"),
        ("80 / 1,527", "Operator players / Operator rounds"),
        ("4,861,670 B", "aggregate.json  sha256 ac443fdb..."),
        ("0", "raw rows, frames or coordinates published"),
    ]
    yy = by + 96
    for big, sub in bl:
        t(d, (bx + 30, yy), big, B(30), CYAN)
        t(d, (bx + 30, yy + 40), sub, R(21), SOFT)
        yy += 82
    d.rounded_rectangle([130, 1160, 2430, 1288], radius=22, fill=(12, 27, 47), outline=(36, 78, 112), width=2)
    t(d, (158, 1182), "READ THIS HONESTLY", B(22), GOLD)
    t(d, (158, 1222),
      "QA gates verify internal arithmetic and schema consistency. They are a build-time structural check; independent acceptance and submission remain with Antigravity.",
      R(24), SOFT)
    return img


def build_slide_09():
    img, d = slide_frame("LIMITS & NEXT", "Built for a hackathon, explicit about its edges",
                         "A coaching aid for one licensed dataset - not a predictor, not a redistribution.", 9)
    lx, ly, lw, lh = 130, 300, 1170, 800
    card(d, [lx, ly, lx + lw, ly + lh], fill=PANEL, radius=24)
    t(d, (lx + 32, ly + 26), "KNOWN LIMITS", B(30), GOLD)
    limits = [
        "5 Hz interpolation can move up to roughly one cell during fast peeks.",
        "Rows with quality != ok are dropped, never imputed.",
        "12x12 grid ignores walls, geometry and Riot callout names.",
        "Facing sector is not a projectile landing vector; bounces are not modelled.",
        "6 s and 3 s outcomes are unadjusted associations, not causal lifts.",
        "Operator ledger ignores dropped Operators and mid-round pickups.",
        "Game Changers NA is one sample; 1 Hz feeds are atlas-excluded.",
    ]
    yy = ly + 92
    for s in limits:
        d.ellipse([lx + 36, yy + 10, lx + 50, yy + 24], fill=GOLD)
        t(d, (lx + 68, yy), wrap(d, s, R(25), lw - 110), R(25), SOFT, spacing=8)
        yy += 94

    rx, ry, rw, rh = 1340, 300, 1090, 800
    card(d, [rx, ry, rx + rw, ry + rh], fill=PANEL, radius=24)
    t(d, (rx + 32, ry + 26), "WHAT'S NEXT", B(30), CYAN)
    items = [
        ("01", "JetBrains tooling activation", "Redeem promo codes, install the IDE / Junie, capture real usage evidence; pending account login."),
        ("02", "Independent verification", "Antigravity runs formal tests, confirms zero raw data and creates the public GitHub repo."),
        ("03", "Media + submission", "Upload the 1440p demo to YouTube; complete Devpost fields before 2027-01-13 03:00 Taipei."),
        ("04", "Model extensions", "Map masks, planted-spike splits, economy controls and cross-event validation."),
    ]
    yy = ry + 92
    for num, head, body in items:
        d.rounded_rectangle([rx + 34, yy + 2, rx + 94, yy + 52], radius=14, fill=(14, 44, 66), outline=(38, 110, 134), width=1)
        t(d, (rx + 64, yy + 27), num, MB(21), CYAN, anchor="mm")
        t(d, (rx + 116, yy - 1), head, B(25), WHITE)
        t(d, (rx + 116, yy + 38), wrap(d, body, R(22), rw - 160), R(22), SOFT, spacing=7)
        yy += 168

    d.rounded_rectangle([130, 1160, 2430, 1312], radius=24, fill=(11, 30, 52), outline=(42, 100, 132), width=2)
    t(d, (158, 1184), "See the origin. Coach the round.", B(46), CYAN)
    t(d, (158, 1252), "SkyScout 0.1.0  |  Offline Python 3.12 + static HTML/CSS/JS  |  $0.00  |  0 raw rows published  |  aggregate bundle only",
      R(23), SOFT)
    t(d, (2402, 1192), "JACK HU  |  PHANToM GRID", MB(21), GOLD, anchor="ra")
    t(d, (2402, 1234), "Solo entry  |  Cloud9 x JetBrains 2026", R(21), MUTED, anchor="ra")
    return img


BUILDERS = [build_slide_01, build_slide_02, build_slide_03, build_slide_04, build_slide_05,
            build_slide_06, build_slide_07, build_slide_08, build_slide_09]


def main():
    global BG
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=str(FRAMES))
    ap.add_argument("--pdf", default=str(OUTDIR / "slides.pdf"))
    args = ap.parse_args()
    frames_dir = Path(args.frames)
    frames_dir.mkdir(parents=True, exist_ok=True)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    BG = make_bg()
    pages = []
    thumbs = []
    for i, fn in enumerate(BUILDERS, 1):
        img = fn()
        p = frames_dir / ("slide_%02d.png" % i)
        img.save(p, "PNG", optimize=True)
        pages.append(img.resize((1600, 900), Image.LANCZOS).convert("RGB"))
        thumbs.append(img.resize((760, 428), Image.LANCZOS))
        print("frame", i, p, p.stat().st_size)
    pdf = Path(args.pdf)
    pages[0].save(pdf, "PDF", save_all=True, append_images=pages[1:], resolution=150.0,
                  title="SkyScout - Utility Placement & Operator Scouting Cockpit",
                  author="Jack Hu (PHANToM Grid)", subject="Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 - Category 1 (VAL/GC)")
    # contact sheet for QA only
    sheet = Image.new("RGB", (760 * 3 + 40, 428 * 3 + 40), (4, 8, 16))
    for i, th in enumerate(thumbs):
        x = (i % 3) * 760 + 10
        y = (i // 3) * 428 + 10
        sheet.paste(th, (x, y))
    sheet.save(TMP / "slides_contact_sheet.png", "PNG")
    print("wrote", pdf, pdf.stat().st_size, "bytes; pages", len(pages))


if __name__ == "__main__":
    main()

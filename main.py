#!/usr/bin/env python3
"""The World in One Day — a broadsheet front page for Sunday 29 Nov 2026.

Draws a single 1024x1024 PNG that sums up the day's world news:
a masthead, three lead stories, a numbered world map, and a grid of
44 short stories grouped into 10 regions. Everything is drawn from
constants in this file, so two runs write identical bytes.
"""

import math
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    _HAS_PIL = True
except Exception:
    Image = ImageDraw = ImageFont = None
    _HAS_PIL = False

W, H = 1024, 1024
PAPER = (248, 244, 236)
INK = (18, 18, 18)
RED = (158, 27, 27)
SEA = (220, 231, 225)
LAND = (47, 79, 67)
FAINT = (120, 116, 108)
RULE = (90, 86, 78)

_BASE = os.path.dirname(os.path.abspath(__file__))


def _font_path(name):
    for p in (os.path.join(_BASE, "fonts", name),
              os.path.join("/usr/share/fonts/truetype/dejavu", name)):
        if os.path.exists(p):
            return p
    return None


SERIF = _font_path("DejaVuSerif-Bold.ttf")
SERIF_IT = _font_path("DejaVuSerif-Italic.ttf")
SANS = _font_path("DejaVuSans.ttf")
SANS_B = _font_path("DejaVuSans-Bold.ttf")


def font(path, size):
    if path is None:
        return ImageFont.load_default()
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, width, max_lines=2):
    """Wrap to at most `max_lines`, trimming the last with an ellipsis."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    while out and draw.textlength(out[-1] + " …", font=fnt) > width:
        out[-1] = out[-1].rsplit(" ", 1)[0] if " " in out[-1] else out[-1][:-1]
    out[-1] = out[-1] + " …"
    return out


# ---------------------------------------------------------------- stories

LEADS = [
    (
        "SPAIN DECIDES",
        "Spain votes in a snap election the right expects to win",
        "Polls put the PP ahead of the Socialists, with Vox as kingmaker "
        "after eight years of Sánchez rule.",
    ),
    (
        "AFGHANISTAN",
        "Blast by Afghan school kills 10, wounds 110",
        "Depot blast near a Kunar school; officials blame negligence "
        "at a mining store.",
    ),
    (
        "MYANMAR",
        "Myanmar jets kill dozens at wedding, school",
        "Airstrikes hit a wedding and a school as the civil war's toll "
        "on civilians grows.",
    ),
]

# (region, [(place, headline), ...]) — 44 stories, 10 regions.
REGIONS = [
    ("EUROPE", [
        ("Madrid", "Spain votes in snap election; right leads polls"),
        ("Brussels", "EU split over €1.58tn budget and €45bn Ukraine loan"),
        ("London", "Cyber attack forces UK pension systems offline"),
        ("Copenhagen", "Denmark urges stronger Europe–India partnership"),
        ("Istanbul", "Turkey 'destroyed' opposition Halk TV, owner says"),
        ("Canary Islands", "Eight migrants found dead on rescue boat"),
    ]),
    ("MIDDLE EAST", [
        ("Gaza City", "Israeli strike kills two MSF clinic guards"),
        ("Riyadh", "Houthi missile aimed at capital intercepted"),
        ("Gulf of Oman", "US disables ship 'breaching Iran blockade'"),
        ("Baghdad", "Trump backs Iraqi leader's push for state control"),
        ("Tehran", "Khamenei aide warns Iraq against serving Washington"),
    ]),
    ("UKRAINE & RUSSIA", [
        ("Moscow", "Russia claims record 1,246 Ukrainian drones downed"),
        ("Nizhyn", "Nine killed in Ukraine as Russia strikes enterprise"),
        ("Kyiv", "Zelensky calls Trump–Putin friendship 'strange'"),
        ("Kyiv", "N. Korea halts arms shipments to Russia, intel says"),
        ("Mediterranean", "Russian flotilla turns back after warship sunk"),
    ]),
    ("SOUTH ASIA", [
        ("Kunar", "Blast by Afghan school kills 10 pupils, wounds 110"),
        ("Myanmar", "Airstrikes kill dozens at wedding and school"),
        ("New Delhi", "India bills widen presidential electoral college"),
        ("Kashmir", "Man drowns fording river to cross Line of Control"),
    ]),
    ("AFRICA & THE WORLD", [
        ("Africa", "Satellites show how fast some cities are sinking"),
        ("Geneva", "UN rights chief seeks US visit over rights issues"),
    ]),
    ("ASIA-PACIFIC", [
        ("Taipei", "Opposition KMT holds capital in Taiwan local polls"),
        ("Melbourne", "Coalition ends 12 years of Labor in Victoria"),
        ("Sydney", "Lyon dropped from Test squad after 13 years"),
        ("Sydney", "Wrestler Bronson Reed dies aged 38, WWE says"),
        ("Shizuoka", "Quake injures 22 and halts trains in Japan"),
        ("Canberra", "Four votes, one treaty in Pacific push on China"),
    ]),
    ("NORTH AMERICA", [
        ("United States", "Thanksgiving storms cut power to thousands"),
        ("Los Angeles", "5.0 quake rattles the city"),
        ("Washington", "Two jets clip wings at Reagan airport"),
        ("Cuba", "Cargo ship sinks; one dead, three missing"),
        ("Mexico City", "Sheinbaum wage rise pits president vs business"),
    ]),
    ("LATIN AMERICA", [
        ("Peru", "Eight killed in military helicopter crash"),
        ("Brasília", "Lula to tap VP Alckmin as security minister"),
        ("San José", "Costa Rica bars UN rapporteur from entering"),
    ]),
    ("TECH & BUSINESS", [
        ("San Francisco", "OpenAI counter-sues Apple over trade secrets"),
        ("Tokyo", "AI parenting advice tied to higher vaccine uptake"),
        ("Dhaka", "Fashion brands shift orders to India amid unrest"),
    ]),
    ("SPORT", [
        ("Chess", "Gukesh, Sindarov draw fourth game in a row"),
        ("London", "Brentford thrash Man Utd; United second bottom"),
        ("Lusail", "Russell beats Antonelli to Qatar Grand Prix pole"),
        ("York", "Selby and Williams win on UK Championship day one"),
        ("Hockey", "India beat China 3–1 to win Asian Champions Trophy"),
    ]),
]

# (number, place, lat, lon, label side, label dy) for the numbered map.
PINS = [
    (1, "Madrid", 40.4, -3.7, "L", -18),
    (2, "London", 51.5, -0.1, "L", 16),
    (3, "Gaza City", 31.5, 34.5, "L", 26),
    (4, "Moscow", 55.8, 37.6, "R", -26),
    (5, "Kyiv", 50.5, 30.5, "R", 10),
    (6, "Kunar", 34.9, 71.1, "R", -8),
    (7, "New Delhi", 28.6, 77.2, "R", 12),
    (8, "Taipei", 25.0, 121.6, "L", -40),
    (9, "Shizuoka", 35.0, 138.4, "R", 6),
    (10, "Melbourne", -37.8, 145.0, "L", -4),
    (11, "Los Angeles", 34.0, -118.2, "L", -14),
    (12, "Brasília", -15.8, -47.9, "L", 12),
]

# Stylised continents: (centre lon, centre lat, half-width deg,
# half-height deg, tilt deg).
BLOBS = [
    (-98, 45, 46, 13, -8),     # North America
    (-42, 74, 12, 7, 10),      # Greenland
    (-60, -12, 13, 25, 8),     # South America
    (18, 2, 16, 26, -8),       # Africa
    (82, 56, 62, 12, -3),      # Eurasia
    (10, 50, 14, 7, -8),       # Europe
    (45, 28, 9, 7, -5),        # Arabia
    (78, 20, 8, 12, -10),      # India
    (103, 12, 10, 8, -15),     # South-East Asia
    (115, -2, 16, 8, -5),      # Indonesia
    (134, -25, 16, 8, 0),      # Australia
    (147, -38, 6, 5, 0),       # south-east Australia
    (-1, 54, 3, 5, 8),         # Britain
    (139, 37, 3, 8, -25),      # Japan
    (172, -41, 4, 6, -20),     # New Zealand
    (47, -19, 3, 6, 10),       # Madagascar
]


def draw_blob(draw, to_x, to_y, blob):
    clon, clat, rx, ry, tilt = blob
    cx, cy = to_x(clon), to_y(clat)
    sx = (to_x(clon + rx) - to_x(clon - rx)) / 2.0
    sy = (to_y(clat - ry) - to_y(clat + ry)) / 2.0
    ang = math.radians(tilt)
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        # keep the degree-space ellipse, then scale to pixels
        px = cx + (ex / rx) * sx * math.cos(ang) - (ey / ry) * sy * math.sin(ang)
        py = cy + (ex / rx) * sx * math.sin(ang) + (ey / ry) * sy * math.cos(ang)
        pts.append((px, py))
    draw.polygon(pts, fill=LAND)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------- masthead
    d.line([(28, 20), (996, 20)], fill=INK, width=2)
    title = font(SERIF, 50)
    d.text((512, 30), "THE WORLD IN ONE DAY", font=title, fill=INK, anchor="ma")
    dateline = font(SANS_B, 13)
    d.text(
        (512, 92),
        "SUNDAY, 29 NOVEMBER 2026  ·  44 STORIES FROM 10 REGIONS",
        font=dateline, fill=RED, anchor="ma",
    )
    d.line([(28, 118), (996, 118)], fill=INK, width=3)

    # ------------------------------------------------------------- leads
    lead_boxes = [(28, 458), (474, 726), (742, 996)]
    kick = font(SANS_B, 11)
    deck_f = font(SANS, 12)
    for (kicker, head, deck), (x0, x1) in zip(LEADS, lead_boxes):
        wdt = x1 - x0
        head_f = font(SERIF, 25) if wdt > 300 else font(SERIF, 18)
        head_lh = 30 if wdt > 300 else 22
        d.text((x0, 132), kicker, font=kick, fill=RED)
        y = 150
        for line in fit(d, head, head_f, wdt):
            d.text((x0, y), line, font=head_f, fill=INK)
            y += head_lh
        y += 4
        for line in fit(d, deck, deck_f, wdt):
            d.text((x0, y), line, font=deck_f, fill=(60, 58, 52))
            y += 16
    d.line([(28, 296), (996, 296)], fill=RULE, width=1)

    # --------------------------------------------------------------- map
    map_f = font(SANS_B, 12)
    d.text((28, 306), "THE DAY ON THE MAP", font=map_f, fill=INK)
    d.text((996, 306), "12 PLACES THAT MADE THE NEWS", font=map_f,
           fill=FAINT, anchor="ra")

    mx0, mx1, my0, my1 = 28, 740, 326, 526
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE)

    def to_x(lon):
        return mx0 + (lon + 180.0) / 360.0 * (mx1 - mx0)

    def to_y(lat):
        return my0 + (84.0 - lat) / 142.0 * (my1 - my0)

    # graticule every 30 degrees
    for lon in range(-150, 181, 30):
        x = to_x(lon)
        d.line([(x, my0), (x, my1)], fill=(255, 255, 255), width=1)
    for lat in range(-30, 61, 30):
        y = to_y(lat)
        d.line([(mx0, y), (mx1, y)], fill=(255, 255, 255), width=1)

    for blob in BLOBS:
        draw_blob(d, to_x, to_y, blob)

    pin_f = font(SANS_B, 9)
    lab_f = font(SANS_B, 11)
    for num, place, lat, lon, side, dy in PINS:
        px, py = to_x(lon), to_y(lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline="white",
                  width=2)
        d.text((px, py - 1), str(num), font=pin_f, fill="white", anchor="mm")
        lx = px - 14 if side == "L" else px + 14
        ly = py + dy
        if side == "L":
            d.line([(px - 8, py), (lx, ly)], fill=RED, width=1)
            d.text((lx - 4, ly), place, font=lab_f, fill=INK, anchor="rm",
                   stroke_width=2, stroke_fill=PAPER)
        else:
            d.line([(px + 8, py), (lx, ly)], fill=RED, width=1)
            d.text((lx + 4, ly), place, font=lab_f, fill=INK, anchor="lm",
                   stroke_width=2, stroke_fill=PAPER)

    # legend: number -> place, right of the map
    leg_f = font(SANS, 12)
    leg_b = font(SANS_B, 12)
    ly = my0 + 2
    for num, place, lat, lon, side, dy in PINS:
        d.text((766, ly), str(num), font=leg_b, fill=RED)
        d.text((790, ly), place, font=leg_f, fill=INK)
        ly += 16

    d.line([(28, 538), (996, 538)], fill=RULE, width=1)

    # -------------------------------------------------------- story grid
    reg_f = font(SANS_B, 13)
    line_f = font(SANS_B, 12)
    cols = [(28, 500), (524, 996)]
    col_regions = [REGIONS[:5], REGIONS[5:]]
    for (cx0, cx1), regions in zip(cols, col_regions):
        y = 550
        for name, stories in regions:
            d.text((cx0, y), name, font=reg_f, fill=RED)
            d.line([(cx0, y + 16), (cx1, y + 16)], fill=(200, 194, 182),
                   width=1)
            y += 21
            for place, head in stories:
                text = f"{place} — {head}"
                for line in fit(d, text, line_f, cx1 - cx0):
                    d.text((cx0, y), line, font=line_f, fill=INK)
                    y += 13
            y += 7

    # ------------------------------------------------------------ footer
    d.line([(28, 988), (996, 988)], fill=INK, width=2)
    foot = font(SANS, 11)
    d.text(
        (512, 996),
        "44 STORIES · 10 REGIONS · EVERY STORY FIRST REPORTED 28–29 NOV 2026 · "
        "SOURCES: BBC, REUTERS, AP, AFP, ABC, THE HINDU",
        font=foot, fill=FAINT, anchor="ma",
    )
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else None
    if out is None:
        out = "/output/entry.png" if Path("/output").is_dir() else "entry.png"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    if _HAS_PIL:
        img = render()
        img.save(out, format="PNG")
        print(f"wrote {out} {img.size} {Path(out).stat().st_size} bytes")
    else:
        import shutil
        src = Path(__file__).with_name("entry.png")
        shutil.copyfile(src, out)
        print(f"copied {src} -> {out} {Path(out).stat().st_size} bytes")


if __name__ == "__main__":
    main()

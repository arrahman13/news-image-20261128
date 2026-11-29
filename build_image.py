#!/usr/bin/env python3
"""Build-time renderer for the 28 November 2026 news image.

Lays out a one-page newspaper front page (1024x1024) from stories.py:
a giant day-and-date masthead, three photorealistic lead photos, a
finance band, a realistic world map drawn from Natural Earth coastline
data with numbered pins, an in-brief column, a UTC timeline, ten more
stories told in small photorealistic pictures, and a compact grid of
the remaining stories. Writes entry.png next to this file.
Only Pillow is needed; run: python3 build_image.py
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (248, 243, 230)
INK = (22, 22, 22)
RED = (176, 30, 36)
NAVY = (27, 58, 88)
GOLD = (176, 141, 60)
OCEAN = (214, 228, 232)
LAND = (233, 220, 196)
LAND_EDGE = (150, 132, 96)
MUTED = (90, 84, 72)
GREEN = (30, 107, 58)

SECTION_COLORS = {
    "CONFLICT": (166, 28, 28), "POLITICS": (27, 79, 114),
    "FINANCE": (30, 107, 58), "DISASTER": (122, 74, 18),
    "HEALTH": (106, 27, 110), "SCIENCE": (14, 107, 107),
    "CULTURE": (138, 90, 0), "SOCIETY": (74, 74, 74),
    "TECH": (36, 71, 143), "DEFENCE": (91, 44, 111),
    "JUSTICE": (123, 36, 28), "SPORT": (30, 132, 73),
}

FONT_DIR = "/usr/share/fonts/truetype"
FONTS = {
    "serif_b": f"{FONT_DIR}/dejavu/DejaVuSerif-Bold.ttf",
    "serif": f"{FONT_DIR}/dejavu/DejaVuSerif.ttf",
    "sans_b": f"{FONT_DIR}/dejavu/DejaVuSans-Bold.ttf",
    "sans": f"{FONT_DIR}/dejavu/DejaVuSans.ttf",
    "black": f"{FONT_DIR}/noto/NotoSans-Black.ttf",
    "serif_lib_b": f"{FONT_DIR}/liberation/LiberationSerif-Bold.ttf",
}


def font(name, size):
    return ImageFont.truetype(FONTS[name], size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text and clip to max_lines, adding an ellipsis on the last."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    clipped = lines[:max_lines]
    last = clipped[-1]
    while last and draw.textlength(last + "...", font=fnt) > max_w:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    clipped[-1] = last + "..."
    return clipped


def one_line(draw, text, fnt, max_w):
    """Truncate a string to one line that fits max_w."""
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    cut = text
    while cut and draw.textlength(cut + "...", font=fnt) > max_w:
        cut = cut.rsplit(" ", 1)[0] if " " in cut else cut[:-1]
    return cut + "..."


def load_leads():
    names = {
        1: "lead1-kunar-school-blast",
        10: "lead2-taiwan-polling-station",
        33: "lead3-macys-parade-balloons",
    }
    out = {}
    leads_dir = os.path.join(HERE, "leads")
    for story_id, stem in names.items():
        for fname in sorted(os.listdir(leads_dir)):
            if stem in fname and fname.endswith(".webp"):
                out[story_id] = Image.open(os.path.join(leads_dir, fname)).convert("RGB")
                break
    return out


# Ten more stories told in small photorealistic pictures (not leads).
SMALL_STORIES = {
    2: "small4-kyiv-air-defence",
    3: "small5-riyadh-interception",
    6: "small6-gulf-warship",
    9: "small7-victoria-election",
    17: "small8-lima-floods",
    21: "small9-black-friday-shoppers",
    29: "small10-ebola-vaccine-lab",
    35: "small11-tirana-protest",
    38: "small12-gaza-chess",
    49: "small13-brentford-united",
}
SMALL_IDS = [2, 3, 6, 9, 17, 21, 29, 35, 38, 49]


def load_smalls():
    out = {}
    leads_dir = os.path.join(HERE, "leads")
    for story_id, stem in SMALL_STORIES.items():
        for fname in sorted(os.listdir(leads_dir)):
            if stem in fname and fname.endswith(".webp"):
                out[story_id] = Image.open(os.path.join(leads_dir, fname)).convert("RGB")
                break
    missing = [sid for sid in SMALL_STORIES if sid not in out]
    if missing:
        raise SystemExit(f"missing small photos for stories: {missing}")
    return out


def draw_map(draw, box):
    """Draw the world from Natural Earth 110m land polygons (equirectangular)."""
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0
    lon_min, lon_max = -180.0, 180.0
    lat_max, lat_min = 84.0, -58.0

    def project(lon, lat):
        x = x0 + (lon - lon_min) / (lon_max - lon_min) * mw
        y = y0 + (lat_max - min(max(lat, lat_min), lat_max)) / (lat_max - lat_min) * mh
        return (x, y)

    draw.rectangle(box, fill=OCEAN)
    path = os.path.join(HERE, "map_data", "ne_110m_land.geojson")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    for feat in data["features"]:
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        for poly in polys:
            for ring in poly:
                pts = [project(lon, lat) for lon, lat in ring]
                if len(pts) >= 3:
                    draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    return project


def main():
    import stories

    by_id = {s["id"]: s for s in stories.STORIES}
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead: giant day and date -------------------------------
    d.line([0, 6, W, 6], fill=INK, width=2)
    d.text((W // 2, 10), "THE WORLD IN ONE DAY", font=font("sans_b", 14),
           fill=RED, anchor="ma")
    d.text((W // 2, 24), "SATURDAY", font=font("serif_b", 60),
           fill=INK, anchor="ma")
    d.text((W // 2, 98), "28 NOVEMBER 2026", font=font("serif_b", 20),
           fill=NAVY, anchor="ma")
    d.text((16, 100), "50 STORIES", font=font("sans_b", 12), fill=MUTED, anchor="la")
    d.text((W - 16, 100), "10 REGIONS", font=font("sans_b", 12), fill=MUTED, anchor="ra")
    d.line([0, 128, W, 128], fill=RED, width=4)
    d.line([0, 132, W, 132], fill=INK, width=1)

    # ---- Lead trio ---------------------------------------------------
    leads = load_leads()
    col_w, gap = 322, 8
    y = 138
    photo_h = 128
    for i, sid in enumerate(stories.LEAD_IDS):
        s = by_id[sid]
        x = 8 + i * (col_w + gap)
        photo = ImageOps.fit(leads[sid], (col_w, photo_h), method=Image.LANCZOS)
        img.paste(photo, (x, y))
        d.rectangle([x, y, x + col_w, y + photo_h], outline=INK, width=1)
        ty = y + photo_h + 2
        d.text((x, ty), "PHOTO: AI ILLUSTRATION",
               font=font("sans_b", 8), fill=MUTED)
        ty += 12
        d.text((x, ty), s["section"], font=font("sans_b", 10),
               fill=SECTION_COLORS[s["section"]])
        ty += 14
        for line in fit_lines(d, s["headline"], font("serif_lib_b", 19), col_w, 2):
            d.text((x, ty), line, font=font("serif_lib_b", 19), fill=INK)
            ty += 22
        for line in fit_lines(d, s["dek"], font("sans", 11), col_w, 2):
            d.text((x, ty), line, font=font("sans", 11), fill=(52, 48, 40))
            ty += 13

    # ---- Finance band -------------------------------------------------
    fy = 370
    d.rectangle([0, fy, W, fy + 50], fill=NAVY)
    d.text((12, fy + 4), "FINANCE", font=font("black", 15), fill=(255, 214, 90))
    d.text((12, fy + 25), "MARKETS — CLOSES REPORTED 28 NOV",
           font=font("sans_b", 9), fill=(200, 214, 226))
    stats = stories.MARKETS
    per_row = 6
    cell_w = (W - 190) // per_row
    for row in range(2):
        for col in range(per_row):
            name, val, chg = stats[row * per_row + col]
            cx = 190 + col * cell_w
            cy = fy + 2 + row * 23
            d.text((cx, cy), name, font=font("sans_b", 9), fill=(200, 214, 226))
            d.text((cx, cy + 11), val, font=font("sans_b", 11), fill=(255, 255, 255))
            cw = d.textlength(val, font=font("sans_b", 11))
            colour = (120, 220, 130) if chg.startswith("+") else (255, 120, 110)
            d.text((cx + cw + 5, cy + 11), chg, font=font("sans_b", 10), fill=colour)

    # ---- Middle: map (left) + in-brief column (right) ---------------
    my = 426
    map_box = (8, my, 600, my + 150)
    project = draw_map(d, map_box)
    d.rectangle(map_box, outline=INK, width=1)
    for sid in stories.PIN_IDS:
        s = by_id[sid]
        px, py = project(s["lon"], s["lat"])
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255), width=1)
        num = str(sid)
        tw = d.textlength(num, font=font("sans_b", 10))
        d.text((px - tw / 2, py - 7), num, font=font("sans_b", 10), fill=(255, 255, 255))
    # map legend under the map drawing (one line, short place names)
    ly = my + 154
    d.text((8, ly), "ON THE MAP", font=font("sans_b", 9), fill=RED)
    legend = "  •  ".join(
        f"{sid} {by_id[sid]['place'].split(',')[0]}" for sid in stories.PIN_IDS)
    d.text((8, ly + 12), one_line(d, legend, font("sans", 8), 592),
           font=font("sans", 8), fill=MUTED)

    bx = 612
    d.text((bx, my), "IN BRIEF", font=font("black", 14), fill=RED)
    d.line([bx, my + 20, W - 8, my + 20], fill=RED, width=2)
    by = my + 26
    for sid in stories.BRIEF_IDS:
        s = by_id[sid]
        d.text((bx, by), one_line(d, s["headline"], font("sans_b", 10), 396),
               font=font("sans_b", 10), fill=INK)
        by += 12
        if sid != stories.BRIEF_IDS[-1]:
            d.line([bx, by - 2, W - 8, by - 2], fill=(210, 200, 175), width=1)

    # ---- UTC timeline strip ------------------------------------------
    ty = 608
    d.rectangle([0, ty, W, ty + 24], fill=(232, 224, 200))
    d.text((12, ty + 6), "THE DAY IN UTC", font=font("sans_b", 10), fill=RED)
    items = [f"{t}  {txt}" for t, txt in stories.TIMELINE]
    row1 = "   •   ".join(items[:4])
    row2 = "   •   ".join(items[4:])
    d.text((150, ty + 1), one_line(d, row1, font("sans", 10), W - 162),
           font=font("sans", 10), fill=INK)
    d.text((150, ty + 13), one_line(d, row2, font("sans", 10), W - 162),
           font=font("sans", 10), fill=INK)

    # ---- In pictures: ten more stories in small photos --------------
    smalls = load_smalls()
    py = 638
    d.text((8, py), "IN PICTURES", font=font("black", 13), fill=RED)
    d.line([8, py + 18, W - 8, py + 18], fill=RED, width=2)
    cell_w, cell_gap = 195, 8
    photo_h2 = 58
    gy2 = py + 24
    for row in range(2):
        for col in range(5):
            sid = SMALL_IDS[row * 5 + col]
            s = by_id[sid]
            x = 8 + col * (cell_w + cell_gap)
            yy = gy2 + row * 86
            photo = ImageOps.fit(smalls[sid], (cell_w, photo_h2), method=Image.LANCZOS)
            img.paste(photo, (x, yy))
            d.rectangle([x, yy, x + cell_w, yy + photo_h2], outline=INK, width=1)
            # caption strip over the photo bottom
            d.rectangle([x, yy + photo_h2 - 11, x + cell_w, yy + photo_h2], fill=(30, 30, 30))
            d.text((x + 3, yy + photo_h2 - 10), "PHOTO: AI ILLUSTRATION",
                   font=font("sans_b", 6), fill=(255, 255, 255))
            hy = yy + photo_h2 + 3
            for line in fit_lines(d, s["headline"], font("serif_lib_b", 9), cell_w, 2):
                d.text((x, hy), line, font=font("serif_lib_b", 9), fill=INK)
                hy += 11

    # ---- Story grid: the remaining stories ---------------------------
    shown = set(stories.LEAD_IDS) | set(stories.BRIEF_IDS) | set(SMALL_IDS)
    rest = [s for s in stories.STORIES if s["id"] not in shown]
    cols = 4
    col_w = (W - 16 - (cols - 1) * 8) // cols
    gy = 837
    d.text((8, gy), "THE REST OF THE DAY", font=font("black", 12), fill=RED)
    d.line([8, gy + 17, W - 8, gy + 17], fill=RED, width=2)
    gy += 23
    per_col = (len(rest) + cols - 1) // cols
    for c in range(cols):
        chunk = rest[c * per_col:(c + 1) * per_col]
        x = 8 + c * (col_w + 8)
        yy = gy
        for s in chunk:
            colour = SECTION_COLORS[s["section"]]
            d.rectangle([x, yy + 2, x + 7, yy + 9], fill=colour)
            d.text((x + 11, yy), one_line(d, s["headline"], font("serif_lib_b", 9), col_w - 11),
                   font=font("serif_lib_b", 9), fill=INK)
            # Headline-only (no dek): the dek used to sit at yy+8 while the
            # next headline started at yy+17, so the two rows collided.
            # One headline per 17px row, like the IN BRIEF column.
            yy += 17

    # ---- Footer -------------------------------------------------------
    fy2 = 1001
    d.line([0, fy2, W, fy2], fill=INK, width=1)
    foot = ("All 50 stories happened or were first reported on Saturday 28 November 2026.  "
            "Sources: BBC, Reuters, AP, AFP, ABC, Al Jazeera, CNBC, Yonhap.  "
            "All photos are AI illustrations.")
    d.text((8, fy2 + 5), one_line(d, foot, font("sans", 9), W - 190),
           font=font("sans", 9), fill=MUTED)
    d.text((W - 8, fy2 + 5), "THE WORLD IN ONE DAY",
           font=font("sans_b", 9), fill=RED, anchor="ra")

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out} {img.size} {size} bytes")
    if size > 1048576:
        print("WARNING: over the 1 MiB gate; re-saving as JPEG bytes")
        img.save(out, format="JPEG", quality=88, optimize=True)
        print(f"re-saved {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()

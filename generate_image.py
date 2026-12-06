#!/usr/bin/env python3
"""Build entry.png for news-image-20261206: a newspaper front page
summing up the world news of Sunday 6 December 2026.

Run: python3 generate_image.py [output-path]
Default output: entry.png next to this script.
Uses Pillow (build-time only). The shipped main.py only copies the
resulting PNG; it needs no Pillow.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF = "DejaVuSerif-Bold.ttf"
SERIF_REG = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"

PAPER = (247, 243, 234)
INK = (20, 20, 20)
NAVY = (18, 32, 58)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
GREY = (90, 90, 90)
RULE = (180, 172, 150)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading=None):
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.25)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def draw_globe(draw, cx, cy, r, outline, width=3):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=outline, width=width)
    draw.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                 outline=outline, width=2)
    draw.line([cx - r, cy, cx + r, cy], fill=outline, width=2)
    draw.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55],
             0, 360, fill=outline, width=2)


def draw_lead_art(draw, x0, y0, x1, y1):
    """Stylised night skyline with a blast burst over Gaza."""
    draw.rectangle([x0, y0, x1, y1], fill=(30, 32, 48))
    # stars
    for sx, sy in [(x0 + 20, y0 + 18), (x0 + 90, y0 + 40), (x0 + 150, y0 + 14),
                   (x0 + 210, y0 + 46), (x0 + 260, y0 + 22), (x0 + 300, y0 + 52)]:
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(240, 230, 180))
    # blast burst
    bx, by = x0 + (x1 - x0) // 2, y0 + 78
    for r, col in [(56, (255, 170, 40)), (38, (255, 110, 30)), (22, (255, 210, 90))]:
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
    # jagged blast edge: short spikes around the burst, not sun rays
    for ang in range(15, 360, 30):
        import math
        a = math.radians(ang)
        draw.line([bx + 58 * math.cos(a), by + 58 * math.sin(a),
                   bx + 74 * math.cos(a), by + 74 * math.sin(a)],
                  fill=(255, 110, 30), width=6)
    # skyline
    base = y1
    heights = [70, 110, 86, 130, 96, 120, 78, 104, 90, 118]
    bw = (x1 - x0) / len(heights)
    for i, hgt in enumerate(heights):
        bx0 = x0 + i * bw
        draw.rectangle([bx0 + 2, base - hgt, bx0 + bw - 2, base], fill=(12, 14, 24))
        for wy in range(int(base - hgt + 12), int(base - 8), 22):
            draw.rectangle([bx0 + 6, wy, bx0 + 12, wy + 8], fill=(255, 200, 90))
    # smoke
    for sx, sy, sr in [(bx - 90, by + 30, 26), (bx - 60, by + 12, 34),
                       (bx + 80, by + 26, 30), (bx + 110, by + 8, 22)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 118, 128))
    draw.rectangle([x0, y1 - 4, x1, y1], fill=GOLD)


def build(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 148], fill=NAVY)
    draw_globe(d, 78, 62, 42, GOLD)
    d.text((140, 22), "THE WORLD IN ONE IMAGE", font=font(SERIF, 46), fill=(255, 255, 255))
    d.text((140, 84), "SUNDAY  6  DECEMBER  2026", font=font(SANS_BOLD, 30), fill=GOLD)
    d.text((140, 118), "The day's news from every region, in one page",
           font=font(SERIF_REG, 17), fill=(200, 205, 220))
    d.rectangle([0, 148, W, 152], fill=GOLD)

    # ---- Lead story ----
    lx, ly = 40, 172
    d.text((lx, ly), "LEAD  ·  GAZA", font=font(SANS_BOLD, 17), fill=RED)
    y = ly + 28
    y = draw_wrapped(d, lx, y, "ISRAEL SAYS IT KILLED HAMAS'S MILITARY CHIEF IN GAZA",
                     font(SERIF, 33), 590, INK, leading=40)
    y += 6
    y = draw_wrapped(d, lx, y,
                     "Nafez Sbeih, head of the Al-Qassam Brigades, died in an "
                     "overnight strike, Israel said on Sunday. At least four "
                     "people were killed in a strike on a Gaza home.",
                     font(SERIF_REG, 19), 590, (40, 40, 40), leading=26)
    draw_lead_art(d, 668, 172, 984, 428)
    draw_wrapped(d, 668, 434, "A night strike on Gaza. Israel called him the top "
                 "Hamas military leader in the Strip.",
                 font(SERIF_REG, 14), 316, GREY, leading=18)
    d.rectangle([40, 478, 984, 480], fill=RULE)

    # ---- Story grid: 2 cols x 3 rows ----
    stories = [
        ("PAKISTAN",
         "Eight hostages killed in attack on Reko Diq mine",
         "Gunmen stormed the Barrick copper-gold site in Balochistan. "
         "The dead were one Australian, two South Africans and five Pakistanis."),
        ("STRAIT OF HORMUZ",
         "Iran says five tankers on fire; US F-16 down",
         "Tehran claims the ships burned in an illicit oil transfer. The jet's "
         "pilot was rescued by a drone boat, US officials said."),
        ("UKRAINE",
         "Twelve dead as Russia hits Kaniv dam",
         "Overnight drone and missile strikes targeted energy sites across "
         "Ukraine as winter closes in, Kyiv said."),
        ("CHINA",
         "China coast guard expels Japanese fishing boat",
         "Beijing said its coast guard drove the boat from waters near the "
         "disputed Senkaku-Diaoyu islands. Tokyo said Chinese vessels had "
         "entered its waters for a second straight day."),
        ("THE GAMBIA",
         "Barrow seeks third term as polls close",
         "Gambians voted in a presidential election against six rivals. "
         "The count is under way; results are awaited."),
        ("SPORT",
         "Norris takes F1 title as Verstappen wins finale",
         "Verstappen won the Abu Dhabi Grand Prix from pole, but Norris's "
         "third place gave him his first world championship, by two points."),
    ]
    gx0, gy0 = 40, 492
    cw, ch = 462, 124
    for i, (kicker, head, deck) in enumerate(stories):
        cx = gx0 + (i % 2) * (cw + 20)
        cy = gy0 + (i // 2) * (ch + 6)
        d.text((cx, cy), kicker, font=font(SANS_BOLD, 15), fill=RED)
        y = draw_wrapped(d, cx, cy + 22, head, font(SERIF, 21), cw, INK, leading=25)
        draw_wrapped(d, cx, y + 2, deck, font(SERIF_REG, 15), cw, (50, 50, 50), leading=19)
        if i % 2 == 0:
            d.line([cx + cw + 10, cy + 4, cx + cw + 10, cy + ch - 12], fill=RULE, width=1)

    # ---- Ticker ----
    ty = 880
    d.rectangle([0, ty, W, 958], fill=NAVY)
    d.text((40, ty + 12), "ALSO TODAY", font=font(SANS_BOLD, 17), fill=GOLD)
    ticker = ("Schumer to retire in 2028  ·  Search for MH370 resumes  ·  "
              "Bank of Japan set to lift rate to 1.5%  ·  Nigeria attacks toll rises to 80")
    draw_wrapped(d, 40, ty + 40, ticker, font(SANS, 17), 944, (235, 235, 235), leading=22)

    # ---- Footer ----
    d.text((40, 972), "Sources: Reuters, AP, AFP, Xinhua, NHK, Kyodo  ·  Every story happened, "
           "or was first reported, on 6 December 2026.",
           font=font(SANS, 14), fill=GREY)
    d.text((40, 996), "world-news-in-one-image-dec06  ·  make.fun news-image-20261206",
           font=font(SANS, 13), fill=GREY)

    img.save(path, "PNG", optimize=True)
    return path


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "entry.png"
    build(out)
    print(f"wrote {out} ({out.stat().st_size} bytes)")

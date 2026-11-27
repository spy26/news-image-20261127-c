#!/usr/bin/env python3
"""V-C "Front Page" — newspaper front page of world news, Friday 27 November 2026.

Procedural, deterministic, no network, no randomness, no timestamps.
Primary path uses PIL; a pure-stdlib fallback renders the same layout as PNG
when PIL is unavailable. Output: entry.png (JPEG bytes) 1024x1024, <= 1 MiB.

News facts (verified 27 Nov 2026 ~07:06-07:15 WIB; lead = Thanksgiving storm):
  LEAD: 900,000+ without power; Macy's 100th parade postponed for the first
  time ever -> Saturday 28 Nov 08:30; 2,100+ flights delayed, 400+ cancelled;
  80 million travelling; gusts to 70 mph; state of emergency NY + NJ.
  UKRAINE: Savasleyka raid, 5 jets hit (3 MiG-31 + 2 Su-34).
  CAIRO: fuel tanker blast, 31 dead. BANGKOK: refinery blast, 9 injured.
  GAZA: ceasefire frays, 9 killed. TRADE: Section 301 tariff threats;
  Dow falls 1,039, Nasdaq down 4.4%.
"""

import os
import sys

W, H = 1024, 1024
MARGIN = 36
CONTENT_W = 952
LEFT_X0, LEFT_X1 = 36, 600          # left column (storm panel + numbers)
RIGHT_X0, RIGHT_X1 = 624, 988       # right column (5 secondary stories)
COL_W_LEFT = LEFT_X1 - LEFT_X0      # 564
COL_W_RIGHT = RIGHT_X1 - RIGHT_X0   # 364
DIVIDER_X = 612

PAPER = (247, 243, 232)
INK = (17, 17, 17)
GRAY = (68, 68, 68)
RED = (163, 22, 33)
LINE_GRAY = (153, 153, 153)
SKY_TOP = (22, 40, 63)
SKY_BOT = (46, 74, 107)
CLOUD_DARK = (15, 29, 46)
CLOUD_MID = (26, 47, 71)
RAIN = (127, 163, 199)
BOLT = (245, 197, 24)
BOLT_CORE = (255, 255, 240)
BALLOON = (180, 69, 60)
BALLOON_HI = (214, 110, 96)
NIGHT = (10, 20, 31)

MASTHEAD = "THE WORLD"
DATELINE_LEFT = "WORLD EDITION"
DATELINE_CENTER = "FRIDAY, 27 NOVEMBER 2026"
DATELINE_RIGHT = "ONE DAY \u2022 ONE PAGE"
HEADLINE = "STORM RUINS THANKSGIVING"
DECK = ("Macy's 100th parade postponed for the first time ever \u2014 "
        "900,000 lose power as 80 million travel.")
CAPTION = ("A Thanksgiving storm lashes the US East Coast: high winds, "
           "flooding and snow leave more than 900,000 without power on the "
           "year's busiest travel day.")
PARADE_LINE = "Parade moves to Saturday 28 Nov, 08:30 \u2014 a first in 100 years."
FOOTER = "Compiled from world wires \u2014 Friday, 27 November 2026 \u2022 THE WORLD"

NUMBERS_TITLE = "THE STORM IN NUMBERS"
NUMBERS = [
    ("900,000+", "WITHOUT POWER"),
    ("2,100+", "FLIGHTS DELAYED"),
    ("400+", "FLIGHTS CANCELLED"),
    ("70 MPH", "PEAK WIND GUSTS"),
]

SECONDARY = [
    ("UKRAINE", "Kyiv strikes airbase, five jets hit",
     "Savasleyka raid hits 3 MiG-31s and 2 Su-34s; Kyiv warns of a new grid assault."),
    ("CAIRO", "Fuel tanker blast kills 31",
     "Tanker overturns and explodes on Cairo's Ring Road; dozens hurt, driver held."),
    ("BANGKOK", "Refinery blast injures nine",
     "Blast at the Bangchak refinery shuts every unit; 120,000 barrels a day offline."),
    ("GAZA", "Ceasefire frays as strikes kill nine",
     "Strikes kill a Hamas official and eight others; 1.4 million face food shortages."),
    ("TRADE", "Dow slides 1,039 on tariffs",
     "Trump threatens Section 301 tariffs on China, India, the EU; Nasdaq down 4.4%."),
]


def _font_dirs():
    here = os.path.dirname(os.path.abspath(__file__))
    return [os.path.join(here, "fonts"), "/usr/share/fonts/truetype/dejavu"]


def _find_font(name):
    for base in _font_dirs():
        path = os.path.join(base, name)
        if os.path.exists(path):
            return path
    return None


def _lcg(seed):
    """Deterministic pseudo-random stream (fixed seed -> fixed output)."""
    x = seed
    while True:
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        yield x


def _wrap(font, text, max_w):
    """Word-wrap `text` to lines no wider than max_w (measured with font)."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _fit_font(truetype, path, text, start, max_w, minimum=8):
    size = start
    while size > minimum:
        font = truetype(path, size)
        if font.getlength(text) <= max_w:
            return font
        size -= 1
    return truetype(path, minimum)


def _output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def draw_pil(out_path):
    from PIL import Image, ImageDraw, ImageFont

    serif = _find_font("DejaVuSerif.ttf")
    serif_b = _find_font("DejaVuSerif-Bold.ttf")
    sans_b = _find_font("DejaVuSans-Bold.ttf")
    if not (serif and serif_b and sans_b):
        raise ImportError("bundled DejaVu fonts not found")

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.line([(MARGIN, 36), (MARGIN + CONTENT_W, 36)], fill=INK, width=1)
    mast = _fit_font(ImageFont.truetype, serif_b, MASTHEAD, 110, CONTENT_W)
    d.text((512, 44), MASTHEAD, font=mast, fill=INK, anchor="ma")

    # ---- dateline ----
    dl_small = ImageFont.truetype(sans_b, 16)
    dl_center = ImageFont.truetype(serif_b, 30)
    d.text((MARGIN, 152), DATELINE_LEFT, font=dl_small, fill=INK, anchor="la")
    d.text((512, 146), DATELINE_CENTER, font=dl_center, fill=RED, anchor="ma")
    d.text((MARGIN + CONTENT_W, 152), DATELINE_RIGHT, font=dl_small,
           fill=INK, anchor="ra")
    # double rule
    d.line([(MARGIN, 190), (MARGIN + CONTENT_W, 190)], fill=INK, width=4)
    d.line([(MARGIN, 197), (MARGIN + CONTENT_W, 197)], fill=INK, width=1)

    # ---- lead headline (one line, shrink to fit) ----
    head = _fit_font(ImageFont.truetype, serif_b, HEADLINE, 58, CONTENT_W)
    d.text((512, 210), HEADLINE, font=head, fill=INK, anchor="ma")

    # ---- deck (2 lines, centered) ----
    deck_font = None
    deck_lines = []
    for size in (26, 24, 22):
        f = ImageFont.truetype(serif, size)
        lines = _wrap(f, DECK, CONTENT_W)
        if len(lines) <= 2:
            deck_font, deck_lines = f, lines
            break
    else:
        deck_font, deck_lines = f, lines[:2]
    y = 282
    for line in deck_lines:
        d.text((512, y), line, font=deck_font, fill=INK, anchor="ma")
        y += 33

    # ---- separator above columns ----
    d.line([(MARGIN, 352), (MARGIN + CONTENT_W, 352)], fill=INK, width=1)
    d.line([(DIVIDER_X, 364), (DIVIDER_X, 956)], fill=LINE_GRAY, width=1)

    # ---- storm panel (left column) ----
    px0, py0, px1, py1 = LEFT_X0, 364, LEFT_X1, 660
    # vertical gradient sky
    for yy in range(py0, py1):
        t = (yy - py0) / max(1, py1 - py0 - 1)
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        d.line([(px0, yy), (px1, yy)], fill=col)
    # storm clouds (dark overlapping ellipses near the top)
    for bbox, col in [
        ((px0 + 4, py0 + 8, px0 + 230, py0 + 66), CLOUD_DARK),
        ((px0 + 180, py0 + 2, px0 + 400, py0 + 58), CLOUD_MID),
        ((px0 + 360, py0 + 14, px1 - 4, py0 + 72), CLOUD_DARK),
        ((px0 + 90, py0 + 44, px0 + 320, py0 + 96), CLOUD_MID),
    ]:
        d.ellipse(bbox, fill=col)
    # rain (deterministic diagonal streaks)
    rng = _lcg(12345)
    for _ in range(46):
        r = next(rng)
        x0 = px0 + 8 + (r % (COL_W_LEFT - 24))
        y0 = py0 + 70 + ((r >> 9) % 170)
        d.line([(x0, y0), (x0 - 7, y0 + 19)], fill=RAIN, width=1)
    # lightning bolt
    bolt = [(352, 402), (330, 452), (348, 452), (312, 522), (330, 522),
            (306, 578), (344, 498), (326, 498), (348, 452), (360, 452)]
    d.polygon(bolt, fill=BOLT)
    d.line([(344, 420), (330, 462), (344, 462), (322, 510)], fill=BOLT_CORE,
           width=2)
    # leaning trees (dark silhouettes, bottom left)
    for (tx, th, lean) in [(70, 52, -14), (120, 38, -10), (165, 46, -16)]:
        base_y = py1
        d.polygon([(tx, base_y), (tx + 6, base_y),
                   (tx + 6 + lean, base_y - th),
                   (tx + lean, base_y - th)], fill=NIGHT)
        d.ellipse([tx - 16 + lean, base_y - th - 22,
                   tx + 22 + lean, base_y - th + 6], fill=NIGHT)
    # parade balloon (tilted, right side) with ropes
    d.ellipse([448, 428, 566, 528], fill=BALLOON)
    d.ellipse([462, 440, 520, 486], fill=BALLOON_HI)
    for (rx0, ry0, rx1, ry1) in [(470, 522, 452, 596), (505, 528, 500, 600),
                                 (540, 522, 556, 592)]:
        d.line([(rx0, ry0), (rx1, ry1)], fill=(90, 30, 26), width=1)
    # city skyline silhouette along the bottom
    skyline = [(36, 622, 84, 660), (84, 606, 132, 660), (132, 630, 178, 660),
               (178, 612, 226, 660), (226, 634, 272, 660), (272, 618, 330, 660),
               (330, 640, 380, 660), (380, 610, 428, 660), (428, 632, 478, 660),
               (478, 616, 528, 660), (528, 638, 600, 660)]
    for (x0, y0, x1, y1) in skyline:
        d.rectangle([x0, y0, x1, y1], fill=NIGHT)
    # panel label
    d.text((px0 + 12, py0 + 10), "THE STORM",
           font=ImageFont.truetype(sans_b, 18), fill=(255, 255, 255),
           anchor="la")

    # ---- caption (left column) ----
    cap_font = ImageFont.truetype(serif, 18)
    cap_lines = _wrap(cap_font, CAPTION, COL_W_LEFT)
    y = 668
    for line in cap_lines:
        d.text((LEFT_X0, y), line, font=cap_font, fill=INK, anchor="la")
        y += 24

    # ---- numbers box ----
    bx0, by0, bx1, by1 = LEFT_X0, 748, LEFT_X1, 930
    d.rectangle([bx0, by0, bx1, by1], outline=INK, width=1)
    d.rectangle([bx0 + 4, by0 + 4, bx1 - 4, by1 - 4], outline=LINE_GRAY,
                width=1)
    d.text((318, 758), NUMBERS_TITLE,
           font=ImageFont.truetype(sans_b, 20), fill=RED, anchor="ma")
    num_font = ImageFont.truetype(serif_b, 44)
    lab_font = ImageFont.truetype(sans_b, 16)
    mid_x = (LEFT_X0 + LEFT_X1) // 2
    d.line([(mid_x, 784), (mid_x, 920)], fill=LINE_GRAY, width=1)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = LEFT_X0 + (i % 2) * (COL_W_LEFT // 2) + (COL_W_LEFT // 4)
        ny = 786 if i < 2 else 856
        d.text((cx, ny), num, font=num_font, fill=INK, anchor="ma")
        d.text((cx, ny + 50), lab, font=lab_font, fill=GRAY, anchor="ma")
    # parade line below the box
    pl_font = None
    for size in (18, 17, 16):
        f = ImageFont.truetype(serif, size)
        if f.getlength(PARADE_LINE) <= COL_W_LEFT:
            pl_font = f
            break
    d.text((LEFT_X0 + COL_W_LEFT // 2, 938), PARADE_LINE, font=pl_font,
           fill=INK, anchor="ma")

    # ---- right column: 5 secondary stories ----
    kick_font = ImageFont.truetype(sans_b, 16)
    sec_head_font = ImageFont.truetype(serif_b, 26)
    sec_body_font = ImageFont.truetype(serif, 17)
    for i, (kick, head_text, body_text) in enumerate(SECONDARY):
        top = 364 + i * 120
        if i > 0:
            d.line([(RIGHT_X0, top - 2), (RIGHT_X1, top - 2)],
                   fill=LINE_GRAY, width=1)
        d.text((RIGHT_X0, top), kick, font=kick_font, fill=RED, anchor="la")
        head_lines = _wrap(sec_head_font, head_text, COL_W_RIGHT)
        if len(head_lines) <= 1:
            hf = sec_head_font
        else:
            hf = ImageFont.truetype(serif_b, 24)
            head_lines = _wrap(hf, head_text, COL_W_RIGHT)[:2]
        y = top + 21
        for line in head_lines:
            d.text((RIGHT_X0, y), line, font=hf, fill=INK, anchor="la")
            y += 26
        body_lines = _wrap(sec_body_font, body_text, COL_W_RIGHT)[:2]
        y = top + 78
        for line in body_lines:
            d.text((RIGHT_X0, y), line, font=sec_body_font, fill=GRAY,
                   anchor="la")
            y += 19

    # ---- footer ----
    d.line([(MARGIN, 966), (MARGIN + CONTENT_W, 966)], fill=INK, width=1)
    d.text((512, 972), FOOTER, font=ImageFont.truetype(serif, 15), fill=GRAY,
           anchor="ma")

    img.save(out_path, "JPEG", quality=88)
    return out_path


def main():
    out_path = _output_path()
    try:
        draw_pil(out_path)
    except ImportError:
        draw_fallback(out_path)
    print("wrote " + out_path)


# ---------------------------------------------------------------------------
# Pure-stdlib fallback (used only when PIL is unavailable).
# Renders the same layout and text (uppercased) as PNG via a 5x7 bitmap font.
# ---------------------------------------------------------------------------
import struct
import zlib

_FONT5X7 = {
    "A": (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    " ": (0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000),
    "'": (0b00100, 0b00100, 0b01000, 0b00000, 0b00000, 0b00000, 0b00000),
    ",": (0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b00100, 0b01000),
    ".": (0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100),
    ":": (0b00000, 0b01100, 0b01100, 0b00000, 0b01100, 0b01100, 0b00000),
    ";": (0b00000, 0b01100, 0b01100, 0b00000, 0b01100, 0b00100, 0b01000),
    "-": (0b00000, 0b00000, 0b00000, 0b01110, 0b00000, 0b00000, 0b00000),
    "\u2014": (0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000),
    "\u2022": (0b00000, 0b00000, 0b01100, 0b01100, 0b01100, 0b00000, 0b00000),
    "/": (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "+": (0b00000, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0b00000),
    "%": (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "!": (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00000, 0b00100),
    "?": (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0b00000, 0b00100),
    "(": (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "&": (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
}


def _fb_new():
    return bytearray(bytes(PAPER) * (W * H))


def _fb_px(fb, x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        fb[i:i + 3] = bytes(col)


def _fb_hline(fb, x0, x1, y, col, width=1):
    for yy in range(y, y + width):
        for x in range(x0, x1 + 1):
            _fb_px(fb, x, yy, col)


def _fb_vline(fb, x, y0, y1, col, width=1):
    for xx in range(x, x + width):
        for y in range(y0, y1 + 1):
            _fb_px(fb, xx, y, col)


def _fb_rect(fb, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        _fb_hline(fb, x0, x1, y, col)


def _fb_line(fb, x0, y0, x1, y1, col):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        _fb_px(fb, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def _fb_ellipse(fb, x0, y0, x1, y1, col):
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
    if rx <= 0 or ry <= 0:
        return
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * (1 - t * t) ** 0.5
        _fb_hline(fb, int(cx - dx), int(cx + dx), y, col)


def _fb_char(fb, ch, x, y, scale, col):
    glyph = _FONT5X7.get(ch, _FONT5X7["?"])
    for row in range(7):
        bits = glyph[row]
        for c in range(5):
            if bits & (1 << (4 - c)):
                for dy in range(scale):
                    for dx in range(scale):
                        _fb_px(fb, x + c * scale + dx, y + row * scale + dy, col)


def _fb_text(fb, text, x, y, scale, col):
    for ch in text.upper():
        _fb_char(fb, ch, x, y, scale, col)
        x += 6 * scale
    return x


def _fb_text_w(text, scale):
    return len(text) * 6 * scale


def _fb_wrap(text, scale, max_w):
    per = max(1, max_w // (6 * scale))
    words = text.upper().split(" ")
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if len(t) <= per or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _png_write(path, fb):
    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(fb[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


def draw_fallback(out_path):
    fb = _fb_new()
    _fb_hline(fb, MARGIN, MARGIN + CONTENT_W, 36, INK)
    tw = _fb_text_w(MASTHEAD, 14)
    _fb_text(fb, MASTHEAD, 512 - tw // 2, 44, 14, INK)
    _fb_text(fb, DATELINE_LEFT, MARGIN, 152, 2, INK)
    tw = _fb_text_w(DATELINE_CENTER, 3)
    _fb_text(fb, DATELINE_CENTER, 512 - tw // 2, 146, 3, RED)
    tw = _fb_text_w(DATELINE_RIGHT, 2)
    _fb_text(fb, DATELINE_RIGHT, MARGIN + CONTENT_W - tw, 152, 2, INK)
    _fb_hline(fb, MARGIN, MARGIN + CONTENT_W, 190, INK, width=4)
    _fb_hline(fb, MARGIN, MARGIN + CONTENT_W, 197, INK)
    tw = _fb_text_w(HEADLINE, 6)
    _fb_text(fb, HEADLINE, 512 - tw // 2, 210, 6, INK)
    for i, line in enumerate(_fb_wrap(DECK, 3, CONTENT_W)[:2]):
        tw = _fb_text_w(line, 3)
        _fb_text(fb, line, 512 - tw // 2, 282 + i * 27, 3, INK)
    _fb_hline(fb, MARGIN, MARGIN + CONTENT_W, 352, INK)
    _fb_vline(fb, DIVIDER_X, 364, 956, LINE_GRAY)
    # storm panel (flat bands + shapes)
    px0, py0, px1, py1 = LEFT_X0, 364, LEFT_X1, 660
    bands = 8
    for b in range(bands):
        y0 = py0 + b * (py1 - py0) // bands
        y1 = py0 + (b + 1) * (py1 - py0) // bands
        t = b / max(1, bands - 1)
        col = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        _fb_rect(fb, px0, y0, px1, y1, col)
    for (x0, y0, x1, y1), col in [
            ((px0 + 4, py0 + 8, px0 + 230, py0 + 66), CLOUD_DARK),
            ((px0 + 180, py0 + 2, px0 + 400, py0 + 58), CLOUD_MID),
            ((px0 + 360, py0 + 14, px1 - 4, py0 + 72), CLOUD_DARK),
            ((px0 + 90, py0 + 44, px0 + 320, py0 + 96), CLOUD_MID)]:
        _fb_ellipse(fb, x0, y0, x1, y1, col)
    rng = _lcg(12345)
    for _ in range(46):
        r = next(rng)
        x0 = px0 + 8 + (r % (COL_W_LEFT - 24))
        y0 = py0 + 70 + ((r >> 9) % 170)
        _fb_line(fb, x0, y0, x0 - 7, y0 + 19, RAIN)
    for (x0, y0, x1, y1) in [(352, 402, 330, 452), (330, 452, 348, 452),
                            (348, 452, 312, 522), (312, 522, 330, 522),
                            (330, 522, 306, 578)]:
        _fb_line(fb, x0, y0, x1, y1, BOLT)
    for (tx, th, lean) in [(70, 52, -14), (120, 38, -10), (165, 46, -16)]:
        _fb_rect(fb, tx, py1 - th, tx + 6, py1, NIGHT)
        _fb_ellipse(fb, tx - 16 + lean, py1 - th - 22, tx + 22 + lean,
                    py1 - th + 6, NIGHT)
    _fb_ellipse(fb, 448, 428, 566, 528, BALLOON)
    _fb_ellipse(fb, 462, 440, 520, 486, BALLOON_HI)
    for (x0, y0, x1, y1) in [(470, 522, 452, 596), (505, 528, 500, 600),
                            (540, 522, 556, 592)]:
        _fb_line(fb, x0, y0, x1, y1, (90, 30, 26))
    for (x0, y0, x1, y1) in [(36, 622, 84, 660), (84, 606, 132, 660),
                            (132, 630, 178, 660), (178, 612, 226, 660),
                            (226, 634, 272, 660), (272, 618, 330, 660),
                            (330, 640, 380, 660), (380, 610, 428, 660),
                            (428, 632, 478, 660), (478, 616, 528, 660),
                            (528, 638, 600, 660)]:
        _fb_rect(fb, x0, y0, x1, y1, NIGHT)
    _fb_text(fb, "THE STORM", px0 + 12, py0 + 10, 2, (255, 255, 255))
    # caption
    for i, line in enumerate(_fb_wrap(CAPTION, 2, COL_W_LEFT)[:4]):
        _fb_text(fb, line, LEFT_X0, 668 + i * 20, 2, INK)
    # numbers box
    bx0, by0, bx1, by1 = LEFT_X0, 748, LEFT_X1, 930
    _fb_hline(fb, bx0, bx1, by0, INK)
    _fb_hline(fb, bx0, bx1, by1, INK)
    _fb_vline(fb, bx0, by0, by1, INK)
    _fb_vline(fb, bx1, by0, by1, INK)
    _fb_hline(fb, bx0 + 4, bx1 - 4, by0 + 4, LINE_GRAY)
    _fb_hline(fb, bx0 + 4, bx1 - 4, by1 - 4, LINE_GRAY)
    _fb_vline(fb, bx0 + 4, by0 + 4, by1 - 4, LINE_GRAY)
    _fb_vline(fb, bx1 - 4, by0 + 4, by1 - 4, LINE_GRAY)
    tw = _fb_text_w(NUMBERS_TITLE, 3)
    _fb_text(fb, NUMBERS_TITLE, 318 - tw // 2, 758, 3, RED)
    mid_x = (LEFT_X0 + LEFT_X1) // 2
    _fb_vline(fb, mid_x, 784, 920, LINE_GRAY)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = LEFT_X0 + (i % 2) * (COL_W_LEFT // 2) + (COL_W_LEFT // 4)
        ny = 786 if i < 2 else 856
        tw = _fb_text_w(num, 5)
        _fb_text(fb, num, cx - tw // 2, ny, 5, INK)
        tw = _fb_text_w(lab, 2)
        _fb_text(fb, lab, cx - tw // 2, ny + 50, 2, GRAY)
    tw = _fb_text_w(PARADE_LINE, 1)
    _fb_text(fb, PARADE_LINE, LEFT_X0 + COL_W_LEFT // 2 - tw // 2, 940, 1, INK)
    # right column
    for i, (kick, head_text, body_text) in enumerate(SECONDARY):
        top = 364 + i * 120
        if i > 0:
            _fb_hline(fb, RIGHT_X0, RIGHT_X1, top - 2, LINE_GRAY)
        _fb_text(fb, kick, RIGHT_X0, top, 2, RED)
        for j, line in enumerate(_fb_wrap(head_text, 3, COL_W_RIGHT)[:2]):
            _fb_text(fb, line, RIGHT_X0, top + 20 + j * 24, 3, INK)
        for j, line in enumerate(_fb_wrap(body_text, 2, COL_W_RIGHT)[:3]):
            _fb_text(fb, line, RIGHT_X0, top + 72 + j * 14, 2, GRAY)
    # footer
    _fb_hline(fb, MARGIN, MARGIN + CONTENT_W, 966, INK)
    tw = _fb_text_w(FOOTER, 2)
    _fb_text(fb, FOOTER, 512 - tw // 2, 972, 2, GRAY)
    _png_write(out_path, fb)


if __name__ == "__main__":
    main()

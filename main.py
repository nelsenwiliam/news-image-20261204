#!/usr/bin/env python3
"""news-image-20261204 — sum up Friday 4 December 2026's world news in one image.

Pure standard library (zlib + struct for the PNG encoder, nothing else).
Draws a 1024x1024 newspaper front page: masthead, a lead illustration of the
Sarov nuclear-centre blast, and six more verified stories from 4 December 2026
across regions and beats, plus a "also today" ticker. Writes
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png locally).

Stories verified from AP / BBC / Al Jazeera reporting of 4 Dec 2026:
  1. Blast at Russia's Sarov nuclear research centre kills 5; officials say
     no radiation leaked.
  2. Death toll rises to 62 in unrest in Indonesia's Papua region.
  3. International stabilisation force could enter Gaza within 30-60 days.
  4. US economy shed 6,000 jobs in November; unemployment 4%.
  5. Kremlin-pushed "transcript" of a Burnham-Macron call branded fake by
     London and Paris.
  6. Edmundo Gonzalez returns to Venezuela from exile.
  7. Philippine VP Sara Duterte testifies at her impeachment trial.
  8. (ticker) Kim Jong Un home from China visit; Yoon sentence cut 30 to 23
     years; The Gambia votes tomorrow; Sydney bakes at 39C; Houthi strike on
     a Saudi base kills Syria's navy commander.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- PNG encoder
def encode_png(rgb, w, h):
    """Encode a flat RGB bytearray as a PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, dx * 2 + 1, 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5)
            self.rect(cx - dx, yy, dx * 2 + 1, 1, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def vgrad(self, x, y, w, h, top, bot):
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self.rect(x, y + yy, w, 1, c)

    def border(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)


# -------------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (18, 24, 38)
NAVY = (16, 32, 63)
NAVY2 = (24, 48, 92)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
DARKRED = (120, 20, 20)
ORANGE = (232, 116, 30)
YELLOW = (245, 196, 66)
CREAM = (255, 248, 220)
GREY = (90, 96, 110)
LIGHTGREY = (210, 208, 198)
SKY = (135, 190, 225)
DEEPSKY = (70, 130, 180)
GREEN = (46, 125, 70)
TEAL = (32, 120, 118)

# ------------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits ('#' = on). Uppercase, digits, punctuation.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    "'": ("00100", "00100", "00100", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

CHAR_W, CHAR_H = 6, 7  # glyph cell incl. 1px spacing


def text_w(text, scale):
    return len(text) * CHAR_W * scale - scale


def draw_text(cv, x, y, text, scale, color, align="left"):
    """Draw uppercase-friendly text; unknown chars render as space."""
    text = text.upper()
    w = text_w(text, scale)
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[' '])
        cx = x + ci * CHAR_W * scale
        for r, row in enumerate(glyph):
            for cc, bit in enumerate(row):
                if bit == '1':
                    cv.rect(cx + cc * scale, y + r * scale, scale, scale, color)
    return w


def wrap(text, max_w, scale):
    """Greedy word wrap; returns list of lines that fit max_w px."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(cv, x, y, text, scale, color, max_w, leading=None, align="left"):
    """Draw a wrapped paragraph; returns y just below the last line."""
    lh = leading or int(CHAR_H * scale * 1.35)
    for line in wrap(text, max_w, scale):
        draw_text(cv, x, y, line, scale, color, align)
        y += lh
    return y

# ------------------------------------------------------------ illustrations
def lead_scene(cv, x, y, w, h):
    """Sarov blast at night: dark sky, research-centre silhouette, explosion."""
    cv.vgrad(x, y, w, h, (14, 22, 46), (52, 44, 66))
    # stars
    import random as _r
    rnd = _r.Random(421204)
    for _ in range(46):
        sx, sy = x + rnd.randint(4, w - 4), y + rnd.randint(4, h // 2)
        cv.rect(sx, sy, 2, 2, (220, 220, 235))
    # distant hills
    cv.poly([(x, y + h), (x, y + h - 46), (x + w // 3, y + h - 70),
             (x + 2 * w // 3, y + h - 52), (x + w, y + h - 74), (x + w, y + h)],
            (20, 26, 44))
    # ground
    cv.rect(x, y + h - 34, w, 34, (12, 14, 24))
    # facility silhouette: cooling towers, dome, chimneys
    bx = x + 30
    cv.poly([(bx, y + h - 34), (bx + 14, y + h - 128), (bx + 62, y + h - 128),
             (bx + 76, y + h - 34)], (52, 60, 86))
    cv.poly([(bx + 96, y + h - 34), (bx + 108, y + h - 118), (bx + 160, y + h - 118),
             (bx + 172, y + h - 34)], (52, 60, 86))
    cv.circle(bx + 232, y + h - 52, 42, (52, 60, 86))
    cv.rect(bx + 190, y + h - 52, 84, 18, (52, 60, 86))
    for cx in (bx + 300, bx + 322):
        cv.rect(cx, y + h - 150, 10, 116, (52, 60, 86))
        cv.rect(cx - 3, y + h - 156, 16, 8, (52, 60, 86))
    # windows
    for wx in range(bx + 196, bx + 268, 14):
        cv.rect(wx, y + h - 46, 6, 6, (245, 196, 66))
    # explosion burst: layered glow, bright core, flame tongues at the base
    ex, ey = x + w - 150, y + 108
    cv.circle(ex, ey, 92, (200, 80, 20))
    cv.circle(ex, ey, 72, (232, 116, 30))
    cv.circle(ex, ey, 50, (245, 160, 40))
    cv.circle(ex, ey, 30, (245, 196, 66))
    cv.circle(ex, ey, 16, (255, 248, 220))
    for fx, fh, fw in ((ex - 78, 52, 26), (ex - 40, 70, 30), (ex + 6, 58, 26),
                       (ex + 44, 66, 28), (ex + 76, 44, 22)):
        cv.poly([(fx, ey + 66), (fx + fw // 2, ey + 66 - fh),
                 (fx + fw, ey + 66)], (245, 160, 40))
    # smoke puffs, small and high
    for sx, sy, sr, sc in ((ex - 84, ey - 78, 20, (66, 62, 74)),
                            (ex - 108, ey - 44, 24, (56, 52, 64)),
                            (ex + 84, ey - 80, 18, (66, 62, 74)),
                            (ex + 106, ey - 46, 22, (56, 52, 64))):
        cv.circle(sx, sy, sr, sc)
    # sparks
    for sx, sy in ((ex - 60, ey + 70), (ex + 40, ey + 84), (ex + 96, ey + 40),
                   (ex - 110, ey + 30), (ex + 10, ey + 100)):
        cv.circle(sx, sy, 3, (255, 220, 120))
    # caption tag inside the scene
    cv.rect(x + 14, y + h - 30, 190, 22, (178, 34, 34))
    draw_text(cv, x + 24, y + h - 25, "SAROV, RUSSIA", 2, CREAM)


def icon_papua(cv, x, y, w, h):
    """Flames over rooftops: unrest in Papua."""
    cv.vgrad(x, y, w, h, (64, 20, 16), (140, 44, 22))
    cv.rect(x, y + h - 34, w, 34, (30, 16, 12))
    for hx in (x + 8, x + 44, x + 82):
        cv.poly([(hx, y + h - 34), (hx + 12, y + h - 58), (hx + 24, y + h - 34)],
                (52, 26, 18))
    # flames
    for fx, fh, fc in ((x + 22, 66, ORANGE), (x + 58, 84, YELLOW),
                       (x + 92, 60, ORANGE)):
        cv.poly([(fx, y + h - 30), (fx + 8, y + h - 30 - fh),
                 (fx + 16, y + h - 30 - fh // 2), (fx + 22, y + h - 30)],
                fc)
        cv.poly([(fx + 4, y + h - 30), (fx + 10, y + h - 30 - fh // 2),
                 (fx + 16, y + h - 30)], (232, 116, 30))
    cv.circle(x + w - 22, y + 20, 12, (245, 196, 66))


def icon_gaza(cv, x, y, w, h):
    """Peacekeepers: blue helmets and a flag."""
    cv.vgrad(x, y, w, h, (168, 205, 232), (110, 160, 200))
    cv.rect(x, y + h - 26, w, 26, (96, 130, 88))
    for fx in (x + 22, x + 58, x + 94):
        cv.rect(fx - 9, y + h - 66, 18, 42, (38, 84, 130))
        cv.circle(fx, y + h - 76, 13, (240, 210, 180))
        cv.poly([(fx - 14, y + h - 82), (fx + 14, y + h - 82),
                 (fx + 11, y + h - 96), (fx - 11, y + h - 96)], (30, 90, 180))
    # flag pole + flag
    cv.rect(x + w - 18, y + 16, 3, 74, (60, 60, 60))
    cv.rect(x + w - 16, y + 16, 26, 16, (255, 255, 255))
    cv.rect(x + w - 16, y + 16, 26, 5, (0, 120, 180))
    cv.rect(x + w - 16, y + 27, 26, 5, (0, 120, 180))


def icon_jobs(cv, x, y, w, h):
    """Falling jobs chart: bars down, red arrow."""
    cv.rect(x, y, w, h, (240, 236, 224))
    cv.rect(x, y + h - 18, w, 2, GREY)
    bars = [62, 52, 44, 34, 22]
    for i, bh in enumerate(bars):
        bx = x + 12 + i * 22
        cv.rect(bx, y + h - 18 - bh, 14, bh, (38, 84, 130) if i < 3 else RED)
    cv.line(x + 14, y + 26, x + w - 16, y + h - 30, RED, 4)
    cv.poly([(x + w - 16, y + h - 30), (x + w - 34, y + h - 34),
             (x + w - 20, y + h - 14)], RED)


def icon_transcript(cv, x, y, w, h):
    """A document stamped FAKE."""
    cv.rect(x, y, w, h, (226, 222, 210))
    cv.rect(x + 14, y + 12, w - 28, h - 24, (255, 255, 255))
    cv.rect(x + 14, y + 12, w - 28, 3, INK)
    for i, ly in enumerate((y + 30, y + 44, y + 58, y + 72)):
        cv.rect(x + 24, ly, w - 48 - (18 if i == 3 else 0), 4, (120, 118, 110))
    cv.border(x + 22, y + h - 46, 76, 26, RED, 3)
    draw_text(cv, x + 30, y + h - 39, "FAKE", 2, RED)


def icon_plane(cv, x, y, w, h):
    """Airliner over a sunrise: Gonzalez comes home."""
    cv.vgrad(x, y, w, h, (250, 200, 120), (240, 140, 80))
    cv.circle(x + w - 26, y + 26, 16, (255, 248, 220))
    cv.ellipse(x + w // 2, y + h - 4, w // 2, 16, (120, 60, 40))
    # plane silhouette
    px, py = x + 18, y + 44
    cv.poly([(px, py + 8), (px + 70, py), (px + 96, py + 6), (px + 70, py + 12),
             (px + 40, py + 14), (px + 34, py + 26), (px + 26, py + 14),
             (px, py + 12)], (30, 34, 44))
    cv.poly([(px + 34, py + 2), (px + 44, py + 2), (px + 40, py + 12)], (30, 34, 44))
    # tricolour ribbon (Venezuela)    cv.rect(x, y + h - 10, w, 3, (255, 204, 0))
    cv.rect(x, y + h - 7, w, 3, (0, 47, 108))
    cv.rect(x, y + h - 4, w, 3, (207, 20, 43))


def icon_court(cv, x, y, w, h):
    """Courthouse columns: impeachment trial."""
    cv.vgrad(x, y, w, h, (200, 205, 215), (150, 155, 170))
    cv.poly([(x + 8, y + 34), (x + w // 2, y + 8), (x + w - 8, y + 34)], (90, 92, 104))
    cv.rect(x + 10, y + 34, w - 20, 6, (70, 72, 84))
    for i in range(4):
        cx = x + 18 + i * 26
        cv.rect(cx, y + 42, 10, h - 58, (240, 238, 230))
    cv.rect(x + 10, y + h - 18, w - 20, 8, (70, 72, 84))
    cv.rect(x + w // 2 - 16, y + h - 40, 32, 22, (60, 52, 40))

# ------------------------------------------------------------ page composition
def story_block(cv, x, y, w, icon_fn, kicker, headline, deck):
    """Right-column story: small illustration left, headline + deck right."""
    iw, ih = 116, 104
    icon_fn(cv, x, y, iw, ih)
    cv.border(x, y, iw, ih, INK, 2)
    tx = x + iw + 14
    tw = w - iw - 14
    draw_text(cv, tx, y + 2, kicker, 2, RED)
    ny = para(cv, tx, y + 26, headline, 3, INK, tw, leading=28)
    draw_text(cv, tx, ny + 2, deck, 2, GREY)


def bottom_panel(cv, x, y, w, icon_fn, kicker, headline, deck):
    """Bottom-row story: illustration on top, headline + deck below."""
    ih = 112
    icon_fn(cv, x, y, w, ih)
    cv.border(x, y, w, ih, INK, 2)
    draw_text(cv, x, y + ih + 12, kicker, 2, RED)
    ny = para(cv, x, y + ih + 34, headline, 3, INK, w, leading=28)
    para(cv, x, ny + 4, deck, 2, GREY, w, leading=17)


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.rect(0, 0, W, 112, NAVY)
    cv.hline(0, 112, W, GOLD, 4)
    draw_text(cv, W // 2, 16, "THE WORLD", 8, CREAM, align="center")
    draw_text(cv, W // 2, 82, "FRIDAY  -  4 DECEMBER 2026", 3, GOLD, align="center")

    # ---- lead story: Sarov blast
    lead_scene(cv, 24, 128, 596, 232)
    cv.border(24, 128, 596, 232, INK, 2)
    draw_text(cv, 24, 372, "BLAST AT RUSSIA'S", 4, INK)
    draw_text(cv, 24, 404, "NUCLEAR CENTRE KILLS 5", 4, INK)
    para(cv, 24, 440, "FIVE DEAD AT THE SAROV WEAPONS RESEARCH SITE. "
         "OFFICIALS SAY NO RADIATION LEAKED.", 2, GREY, 596, leading=17)
    cv.hline(24, 500, 596, LIGHTGREY, 2)
    draw_text(cv, 24, 514, "LEAD STORY  -  EUROPE", 2, RED)
    para(cv, 24, 536, "THE BLAST HIT ONE OF RUSSIA'S MOST SENSITIVE "
         "NUCLEAR SITES, 370 KM SOUTH-EAST OF MOSCOW.", 2, INK, 596, leading=17)

    # ---- right column: three more stories
    story_block(cv, 644, 128, 356, icon_papua, "INDONESIA",
                "PAPUA UNREST TOLL RISES TO 62", "11,111 DISPLACED")
    story_block(cv, 644, 282, 356, icon_gaza, "GAZA",
                "GAZA FORCE 'WITHIN 30-60 DAYS'", "500 TROOPS READY")
    story_block(cv, 644, 436, 356, icon_jobs, "WASHINGTON",
                "US SHEDS 6,000 JOBS IN NOVEMBER", "JOBLESS RATE 4%")

    # ---- divider
    cv.hline(24, 592, 976, INK, 3)

    # ---- bottom row: three stories
    bottom_panel(cv, 24, 612, 312, icon_transcript, "LONDON - PARIS",
                 "KREMLIN 'TRANSCRIPT' BRANDED FAKE",
                 "PURPORTED BURNHAM-MACRON CALL DENOUNCED.")
    bottom_panel(cv, 356, 612, 312, icon_plane, "CARACAS",
                 "GONZALEZ RETURNS TO VENEZUELA",
                 "EXILED OPPOSITION LEADER LANDS HOME.")
    bottom_panel(cv, 688, 612, 312, icon_court, "MANILA",
                 "DUTERTE TESTIFIES AT TRIAL",
                 "VICE PRESIDENT TAKES THE STAND.")

    # ---- ticker: also today
    cv.rect(0, 884, W, 84, NAVY)
    cv.hline(0, 884, W, GOLD, 3)
    draw_text(cv, 24, 900, "ALSO TODAY", 3, GOLD)
    para(cv, 24, 928, "KIM JONG UN HOME FROM CHINA VISIT * YOON SENTENCE CUT "
         "30 TO 23 YEARS * THE GAMBIA VOTES TOMORROW * SYDNEY BAKES AT 39C",
         2, CREAM, 976, leading=17)

    # ---- footer
    draw_text(cv, W // 2, 984, "THE WORLD IN ONE DAY - SUMMED UP FROM THE DAY'S REPORTING",
              2, GREY, align="center")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build().px, W, H)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()

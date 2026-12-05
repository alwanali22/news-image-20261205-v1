# SPDX-License-Identifier: MIT
"""ONE SATURDAY, ONE WORLD - make.fun news-image-20261205.

Draws a 1024x1024 newspaper front page summing up Saturday 5 December
2026 in pure Python stdlib: own pixel canvas, own 5x7 bitmap font, own PNG
encoder. Lead photographs ship as gzipped RGB565 blobs in assets/ (free
Wikimedia Commons file photos, decoded here with gzip only). No network,
no randomness, no clock: two runs write byte-identical PNGs.
"""
import gzip
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (250, 244, 230)
INK = (24, 22, 20)
RED = (178, 34, 28)
DARKBLUE = (28, 52, 96)
GREY = (110, 106, 98)
LIGHT = (238, 232, 216)
MIDBLUE = (176, 205, 226)
TAN = (232, 205, 150)
GOLD = (198, 148, 42)
GREEN = (46, 110, 62)
ORANGE = (214, 110, 32)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, written out by hand for this entry. "#" is a set pixel.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "11110", "01000", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10001", "10101", "10101", "11011"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "~": ("00000", "00000", "01101", "10110", "00000", "00000", "00000"),
    "\u00b7": ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2013": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2019": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "\u201c": ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "\u201d": ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "\u00d7": ("00000", "10001", "01010", "00100", "01010", "10001", "00000"),
}

# Characters that have no glyph fall back to this one.
FALLBACK = FONT["?"]


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap_text(text, max_w, scale):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg[0] for _ in range(0))  # placeholder
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, w * h * 3, 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r * 2:
                    self.set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c, fill=True)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            self.circle(cx, cy, r - k, c, fill=False)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, c, scale=1):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FALLBACK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, x, y, w, s, c, scale=1):
        tw = text_width(s, scale)
        self.text(x + max(0, (w - tw) // 2), y, s, c, scale)

    def blit_rgb565(self, x, y, w, h, raw):
        """Blit gzipped RGB565 bytes (big-endian) onto the canvas."""
        for yy in range(h):
            for xx in range(w):
                i = (yy * w + xx) * 2
                v = (raw[i] << 8) | raw[i + 1]
                r = ((v >> 11) & 31) * 255 // 31
                g = ((v >> 5) & 63) * 255 // 63
                b = (v & 31) * 255 // 31
                self.set(x + xx, y + yy, (r, g, b))


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- photos
def load_photo(name):
    here = os.path.dirname(os.path.abspath(__file__))
    with gzip.open(os.path.join(here, "assets", name), "rb") as f:
        return f.read()


# ---------------------------------------------------------------- scenes
def draw_bitcoin(cv, x, y, w, h):
    """Lead 2: rich vector scene - Bitcoin's fall, quantum warning."""
    cv.rect(x, y, w, h, (16, 24, 48))
    # grid
    for gx in range(x + 24, x + w, 36):
        cv.vline(gx, y + 8, h - 16, (38, 52, 88))
    for gy in range(y + 12, y + h, 22):
        cv.hline(x + 8, gy, w - 16, (38, 52, 88))
    # falling chart line (red, thick) - confined to the top of the panel
    pts = [(x + 10, y + 16), (x + 70, y + 22), (x + 120, y + 20),
           (x + 170, y + 30), (x + 220, y + 28), (x + 270, y + 38),
           (x + 320, y + 36), (x + 370, y + 46), (x + 420, y + 50),
           (x + w - 12, y + 52)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], (226, 62, 48), 3)
    for px, py in pts:
        cv.disc(px, py, 4, (255, 210, 90))
    # big down arrow, top right
    ax = x + w - 66
    cv.poly([(ax, y + 12), (ax + 34, y + 12), (ax + 34, y + 28),
             (ax + 48, y + 28), (ax + 17, y + 52), (ax - 14, y + 28),
             (ax, y + 28)], (226, 62, 48))
    # gold coin with B, bottom left
    cx, cy = x + 40, y + 78
    cv.disc(cx, cy, 20, GOLD)
    cv.ring(cx, cy, 20, (255, 220, 120), 2)
    cv.text(cx - 7, cy - 11, "B", (24, 22, 20), 3)
    # padlock + key (quantum warning), bottom centre
    lx, ly = x + 96, y + 62
    cv.rect(lx, ly + 10, 26, 22, (200, 200, 210))
    cv.ring(lx + 13, ly + 6, 9, (200, 200, 210), 3)
    cv.rect(lx + 10, ly + 16, 6, 10, (16, 24, 48))
    kx = x + 138
    cv.disc(kx, y + 78, 7, (255, 210, 90))
    cv.rect(kx + 6, y + 75, 26, 6, (255, 210, 90))
    cv.rect(kx + 24, y + 81, 4, 8, (255, 210, 90))
    cv.rect(kx + 31, y + 81, 4, 8, (255, 210, 90))
    # labels in clear space
    cv.text(x + 10, y + 6, "$126,000 OCT RECORD", (150, 170, 205), 1)
    cv.text(x + w - 200, y + 6, "$49,752 FRI LOW", (255, 210, 90), 1)
    # fear & greed gauge, bottom right
    gx, gy = x + 210, y + 72
    cv.rect(gx, gy, 150, 10, (60, 70, 100))
    cv.rect(gx, gy, 12, 10, (226, 62, 48))
    cv.text(gx, gy + 14, "FEAR & GREED 4 - RECORD LOW", (200, 205, 215), 1)


def draw_mid(cv, x, y, w, h, kind):
    """Small flat vector scene for mid stories 4-13."""
    bg = {"sarov": (232, 214, 178), "bolton": (200, 210, 224),
          "chess": (210, 205, 190), "kim": (226, 196, 196),
          "gaza": (188, 208, 224), "vance": (206, 214, 200),
          "rbi": (206, 222, 198), "horn": (238, 222, 170),
          "elnino": (244, 196, 140), "duterte": (214, 206, 196)}[kind]
    cv.rect(x, y, w, h, bg)
    if kind == "sarov":
        cx, cy = x + w // 2, y + h // 2 + 4
        for r, c in ((26, (226, 62, 48)), (18, (240, 140, 40)),
                     (10, (255, 210, 90))):
            cv.disc(cx, cy, r, c)
        import math as _math
        for k in range(8):
            a = k * _math.pi / 4
            cv.line(cx, cy, int(cx + 34 * _math.cos(a)),
                    int(cy + 30 * _math.sin(a)), (226, 62, 48), 2)
        cv.rect(x + 8, y + h - 12, w - 16, 6, (90, 70, 60))
        cv.rect(x + 20, y + h - 26, 14, 14, (120, 100, 84))
        cv.rect(x + w - 40, y + h - 22, 12, 10, (120, 100, 84))
    elif kind == "bolton":
        for bx in range(x + 14, x + w - 8, 18):
            cv.vline(bx, y + 4, h - 8, (40, 40, 60), 4)
        cv.rect(x, y + h // 2 - 3, w, 6, (40, 40, 60))
        cv.rect(x + w // 2 - 28, y + h - 22, 56, 18, (200, 210, 224))
        cv.text(x + w // 2 - 24, y + h - 20, "6 MO", RED, 2)
    elif kind == "chess":
        s = 10
        ox, oy = x + w // 2 - 40, y + 4
        for r in range(4):
            for c in range(8):
                if (r + c) % 2 == 0:
                    cv.rect(ox + c * s, oy + r * s, s, s, INK)
        cv.disc(ox + 65, oy + 20, 9, (255, 255, 255))
        cv.rect(ox + 60, oy + 8, 10, 6, (255, 255, 255))

    elif kind == "kim":
        cv.rect(x, y + h - 22, w, 8, (60, 60, 70))
        cv.rect(x + 20, y + 8, w - 40, 14, (178, 34, 28))
        cv.rect(x + 20, y + 22, w - 40, 4, (40, 40, 50))
        for wx in range(x + 30, x + w - 30, 22):
            cv.rect(wx, y + 11, 10, 8, (255, 240, 200))
        cv.text(x + w - 34, y + h - 18, "21", (255, 255, 255), 1)
    elif kind == "gaza":
        for dx in range(x + 10, x + w - 6, 16):
            cv.line(dx, y + 4, dx - 5, y + 16, (40, 90, 150), 2)
        cv.poly([(x + 20, y + h - 8), (x + 60, y + 20),
                 (x + 100, y + h - 8)], (150, 110, 70))
        cv.poly([(x + 110, y + h - 8), (x + 145, y + 24),
                 (x + 180, y + h - 8)], (120, 90, 60))
        cv.rect(x + 52, y + h - 14, 16, 6, (60, 50, 40))
    elif kind == "vance":
        cv.rect(x + 16, y + 6, 60, 22, (178, 34, 28))
        cv.rect(x + 16, y + 28, 60, 6, (255, 255, 255))
        cv.rect(x + 16, y + 34, 60, 6, (178, 34, 28))
        cv.rect(x + w - 76, y + 6, 60, 34, (128, 32, 64))
        for sx in range(x + w - 70, x + w - 22, 12):
            cv.disc(sx, y + 23, 2, (255, 255, 255))
        cv.text(x + w // 2 - 30, y + h - 16, "TALKS", INK, 1)
    elif kind == "rbi":
        cv.rect(x + w // 2 - 30, y + 4, 60, 26, (120, 100, 70))
        cv.poly([(x + w // 2 - 36, y + 4), (x + w // 2 + 36, y + 4),
                 (x + w // 2 + 30, y - 4), (x + w // 2 - 30, y - 4)],
                (140, 120, 84))
        for cx in range(x + w // 2 - 24, x + w // 2 + 24, 14):
            cv.vline(cx, y + 30, h - 34, (120, 100, 70), 3)
        cv.rect(x + 4, y + h - 18, 58, 12, (206, 222, 198))
        cv.text(x + 8, y + h - 16, "REPO 6%", INK, 1)
    elif kind == "horn":
        for sx in range(x + 16, x + w - 10, 20):
            cv.line(sx, y + h - 6, sx, y + 14, (150, 120, 50), 2)
            cv.disc(sx, y + 12, 5, GOLD)
        cv.rect(x + 4, y + h - 18, 48, 12, (238, 222, 170))
        cv.text(x + 8, y + h - 16, "$2.8BN", INK, 1)
    elif kind == "elnino":
        cv.disc(x + w - 30, y + 16, 12, (240, 140, 40))
        for wy in range(y + 24, y + h - 4, 8):
            for wx in range(x + 6, x + w - 6, 24):
                cv.line(wx, wy, wx + 12, wy, (40, 90, 150), 2)
        cv.rect(x + 4, y + h - 18, 62, 12, (244, 196, 140))
        cv.text(x + 8, y + h - 16, "INTO 2027", INK, 1)
    elif kind == "duterte":
        cv.vline(x + w // 2, y + 6, h - 22, INK, 3)
        cv.hline(x + w // 2 - 26, y + 8, 52, INK, 3)
        cv.line(x + w // 2 - 26, y + 8, x + w // 2 - 34, y + 22, INK, 2)
        cv.line(x + w // 2 - 26, y + 8, x + w // 2 - 18, y + 22, INK, 2)
        cv.line(x + w // 2 + 26, y + 8, x + w // 2 + 18, y + 22, INK, 2)
        cv.line(x + w // 2 + 26, y + 8, x + w // 2 + 34, y + 22, INK, 2)
        cv.rect(x + w // 2 - 40, y + 22, 12, 4, GOLD)
        cv.rect(x + w // 2 + 28, y + 22, 12, 4, GOLD)
        cv.rect(x + 4, y + h - 18, 42, 12, (214, 206, 196))
        cv.text(x + 8, y + h - 16, "DAY 6", INK, 1)


# ---------------------------------------------------------------- map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-80, 73),
     (-65, 60), (-55, 52), (-60, 45), (-75, 35), (-80, 25), (-90, 21),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-20, 70), (-25, 76), (-55, 76), (-58, 70)],
    # South America
    [(-80, 10), (-75, 5), (-60, 5), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -54), (-73, -40),
     (-70, -20), (-80, -5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 42), (0, 39), (-2, 37), (-6, 36)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (40, 15),
     (43, 11), (48, 10), (51, 12), (44, 0), (40, -10), (35, -18),
     (32, -26), (28, -33), (20, -35), (15, -27), (12, -18), (9, -5),
     (9, 4), (0, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 20), (-15, 27),
     (-10, 31)],
    # Asia
    [(30, 70), (45, 68), (60, 69), (70, 72), (80, 73), (95, 76), (110, 74),
     (130, 72), (150, 70), (162, 66), (170, 66), (178, 65), (170, 60),
     (162, 58), (158, 52), (150, 59), (142, 50), (140, 40), (135, 35),
     (130, 32), (127, 35), (122, 38), (120, 32), (115, 23), (108, 18),
     (105, 10), (100, 8), (98, 15), (95, 16), (92, 21), (88, 22),
     (85, 19), (80, 15), (77, 8), (75, 15), (72, 20), (68, 23), (62, 25),
     (58, 26), (55, 26), (52, 28), (50, 30), (48, 30), (44, 29), (40, 32),
     (36, 36), (33, 38), (30, 41), (28, 45), (30, 50), (32, 55), (35, 60),
     (32, 65)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (143, 44),
     (145, 44), (142, 40), (140, 36), (136, 33)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
]

# Story number -> (lon, lat) for map pins 1-13.
PINS = {
    1: (35.5, 33.9), 2: (-74.0, 40.7), 3: (30.5, 50.4), 4: (43.3, 54.9),
    5: (-76.9, 39.0), 6: (6.1, 46.2), 7: (116.4, 39.9), 8: (34.4, 31.5),
    9: (51.5, 25.3), 10: (77.2, 28.6), 11: (38.7, 9.0), 12: (-150.0, 0.0),
    13: (4.3, 52.1),
}


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, MIDBLUE)
    cv.rect(x, y, w, h, INK)  # border via outline below
    cv.rect(x + 1, y + 1, w - 2, h - 2, MIDBLUE)

    def to_xy(lon, lat):
        px = x + int((lon + 168) / 360.0 * w)
        py = y + int((78 - lat) / 136.0 * h)
        return (px, py)

    for cont in CONTINENTS:
        cv.poly([to_xy(lon, lat) for lon, lat in cont], TAN)
    for num in sorted(PINS):
        lon, lat = PINS[num]
        px, py = to_xy(lon, lat)
        cv.disc(px, py, 9, RED)
        cv.ring(px, py, 9, (255, 255, 255), 1)
        label = str(num)
        tw = text_width(label, 1)
        cv.text(px - tw // 2, py - 3, label, (255, 255, 255), 1)

# ---------------------------------------------------------------- content
M = 14                      # page margin
CW = W - 2 * M              # content width = 996

STAT_BAR = [
    ("3", "SOLDIERS WOUNDED IN BEIRUT"),
    ("$49,752", "BITCOIN'S LOW"),
    ("25", "KILLED IN UKRAINE STRIKES"),
    ("5", "KILLED AT SAROV"),
    ("6 MO", "MONTHS FOR BOLTON"),
    ("5.5-3.5", "SINDAROV LEADS"),
]

UTC_LINES = [
    "THE DAY IN UTC (scheduled times): 01:00 Press time - 09:00 Duterte ICC day 6, The Hague - 09:30 Beirut Friday of Rage",
    "11:00 OSCE Lugano day 2 - 14:00 Chess Game 10, Geneva - 15:00 US markets open, New York - SATURDAY Soil Day + Volunteer Day",
]

REGIONS = [
    ("EUROPE 8", (28, 52, 96)),
    ("SOUTH ASIA 10", (46, 110, 62)),
    ("MIDDLE EAST 6", (178, 34, 28)),
    ("EAST ASIA 4", (198, 148, 42)),
    ("AMERICAS 4", (120, 60, 140)),
    ("WORLD 3", (40, 90, 120)),
    ("AFRICA 1", (214, 110, 32)),
]

MIDS = [
    ("sarov", "4 - CONFIRMED - AP / REUTERS", ["SAROV BLAST", "KILLS 5"]),
    ("bolton", "5 - CONFIRMED - AP / NPR", ["BOLTON JAILED", "6 MONTHS"]),
    ("chess", "6 - CONFIRMED - FIDE", ["CHESS 5.5-3.5", "SINDAROV LEADS"]),
    ("kim", "7 - CONFIRMED - KCNA / AP", ["KIM RETURNS", "HOME FROM CHINA"]),
    ("gaza", "8 - CONFIRMED - AL JAZEERA", ["GAZA RAINS", "FLOOD CAMPS"]),
    ("vance", "9 - REPORTED - REUTERS", ["VANCE IRAN", "OUTREACH"]),
    ("rbi", "10 - CONFIRMED - RBI", ["RBI LIFTS RATE", "TO 6%"]),
    ("horn", "11 - CONFIRMED - UN", ["UN $2.8BN HORN", "APPEAL"]),
    ("elnino", "12 - CONFIRMED - WMO", ["EL NINO INTO", "2027"]),
    ("duterte", "13 - CONFIRMED - ICC", ["DUTERTE ICC", "DAY 6"]),
]

ALSO = [
    (14, "HASAN EXECUTION", "Court refuses stay", "BBC"),
    (15, "TRUMP OIL TANKER", "Bid to sell tanker fails", "WSJ"),
    (16, "LAGARDE WEF CHAIR", "Picked to chair WEF", "WEF"),
    (17, "ICJ ROHINGYA", "Ruling on Rohingya genocide", "ICJ"),
    (18, "NEPAL FLOODS", "2,700+ still displaced", "UN"),
    (19, "SYRIA DEBT", "Won't pay Assad-era debt", "Reuters"),
    (20, "JOSHUA WONG APPEAL", "Appeals sentence", "AP"),
    (21, "CHINA JAILS US RESEARCHER", "Jails Min Zin", "AP"),
    (22, "HASINA RETURN", "Plans return in early Dec", "Reuters"),
    (23, "NARANG IOA", "Unopposed as IOA president", "IOA"),
    (24, "INDIA DELIMITATION", "Passes 177-65", "The Hindu"),
    (25, "SPICEJET SUSPENDS", "Flights halted 5-10 Dec", "Indian Express"),
    (26, "WORLD SOIL DAY", "Soil Day + Volunteer Day", "UN"),
    (27, "SMAT FINAL", "Andhra, Baroda reach final", "Cricbuzz"),
    (28, "CHEETAH CUBS", "Births 4 cubs", "JagranJosh"),
    (29, "PUTIN SKIPS G20", "Skips G20 summit", "Reuters"),
    (30, "GERMANY SUMMONS AMBASSADOR", "Summons Russian envoy", "Reuters"),
    (31, "SARA TESTIFIES", "Testifies in Manila trial", "Reuters"),
    (32, "OSCE LUGANO", "Council opens in Lugano", "OSCE"),
    (33, "UAE QUITS SUDAN QUAD", "Quits Sudan Quad", "Reuters"),
    (34, "ISRAEL GAZA FORCE", "Approves Gaza force", "AP"),
    (35, "MEXICO QUAKE 6.8", "6.8 quake shakes south", "AP"),
    (36, "NEPAL TOLL 5,366", "Toll 5,366", "Nepal authorities"),
]

DATE_CHECK = (
    "DATE CHECK - Wires read up to 01:00 UTC, Saturday 5 December 2026. "
    "Stories are dated in the text - Friday's attacks, votes and hearings are "
    "marked Friday; the rest is Saturday's schedule. Left out on purpose: "
    "Buffett dies (Tue 1 Dec) \u00b7 Michael Caine dies (Tue 1 Dec) \u00b7 "
    "Mauritania boat, 224 dead (Tue 1 Dec) \u00b7 Alaska quake 7.5 (Sun 29 Nov) "
    "\u00b7 Myanmar school bus, 24 dead (Sun 29 Nov) \u00b7 November past 2C "
    "(Wed 2 Dec) \u00b7 Epstein files bill (Wed 2 Dec). Not yet decided when "
    "drawn: Chess Game 10 result \u00b7 Duterte day 6 outcome \u00b7 Sara "
    "testimony fallout \u00b7 Bitcoin holds below $50,000 or recovers."
)


# ---------------------------------------------------------------- layout
def draw_page(cv):
    # ---- masthead
    title = "ONE SATURDAY, ONE WORLD"
    cv.text_center(0, 8, W, title, INK, 5)
    cv.hline(M, 48, CW, RED, 3)
    cv.text_center(0, 54, W, "SATURDAY, 5 DECEMBER 2026", RED, 3)
    cv.text_center(0, 80, W,
                   "36 STORIES \u00b7 7 REGIONS \u00b7 EVERY STORY DATED IN THE TEXT",
                   DARKBLUE, 1)
    cv.hline(M, 94, CW, INK, 2)

    # ---- stat bar
    y = 100
    cell = CW // 6
    for i, (num, label) in enumerate(STAT_BAR):
        x = M + i * cell
        cv.text_center(x, y, cell, num, RED, 3)
        for j, ln in enumerate(wrap_text(label, cell - 8, 1)):
            cv.text_center(x, y + 26 + j * 9, cell, ln, INK, 1)
        if i:
            cv.vline(x, y, 42, GREY)
    cv.hline(M, 148, CW, INK, 2)

    # ---- UTC strip
    cv.text(M, 152, "THE DAY IN UTC (scheduled): 01:00 Press time - 09:00 Duterte ICC - 09:30 Beirut Rage - 11:00 OSCE - 14:00 Chess G10 - 15:00 US open - SAT Soil + Volunteer Day", INK, 1)
    cv.hline(M, 166, CW, INK, 1)

    # ---- region bar
    y = 170
    seg = CW // 7
    for i, (label, col) in enumerate(REGIONS):
        x = M + i * seg
        w = seg if i < 6 else CW - 6 * seg
        cv.rect(x, y, w, 20, col)
        cv.text_center(x, y + 6, w, label, (255, 255, 255), 1)

    # ---- lead 1: Beirut photo left, headline right
    y = 192
    beirut = load_photo("beirut.gz")
    cv.blit_rgb565(M, y, 500, 160, beirut)
    cv.rect(M, y + 160, 500, 14, INK)
    cv.text(M + 4, y + 163, "Beirut street blocked by soldiers (file photo)", (255, 255, 255), 1)
    tx = M + 512
    tw = W - M - tx
    cv.text(tx, y, "MIDDLE EAST - CONFIRMED - AL JAZEERA / AP / REUTERS", RED, 1)
    hy = y + 16
    cv.text(tx, hy, "BEIRUT'S FRIDAY", INK, 3)
    cv.text(tx, hy + 22, "OF RAGE", INK, 3)
    body1 = ("Grenade and gunfire wounded 3 Lebanese soldiers on patrol on "
             "the Beirut airport road on Thursday night, 3 Dec, as Hezbollah "
             "supporters protested. The army confirmed it on Friday 4 Dec "
             "and opened an inquiry; 13 were arrested.")
    by = hy + 48
    for ln in wrap_text(body1, tw, 2):
        cv.text(tx, by, ln, INK, 2)
        by += 16
    cv.text(tx, by + 2,
            "5 soldiers wounded this week - 1 killed Tuesday - 4th day of protests",
            RED, 1)

    # ---- leads 2 and 3
    y = 372
    colw = (CW - 8) // 2
    # lead 2: Bitcoin vector scene
    draw_bitcoin(cv, M, y, colw, 100)
    cv.text(M, y + 106, "WORLD - CONFIRMED - WSJ / COINDESK / NSA", RED, 1)
    cv.text(M, y + 122, "BITCOIN BREAKS", INK, 3)
    cv.text(M, y + 144, "$50,000", INK, 3)
    body2 = ("Bitcoin fell below $50,000 on Friday 4 Dec - low $49,752, "
             "down 7.4% on the day. Trigger: an NSA quantum warning.")
    by = y + 170
    for ln in wrap_text(body2, colw, 2):
        cv.text(M, by, ln, INK, 2)
        by += 16
    # lead 3: Kyiv photo
    x3 = M + colw + 8
    kyiv = load_photo("kyiv.gz")
    cv.blit_rgb565(x3, y, 492, 100, kyiv)
    cv.rect(x3, y + 100, 492, 14, INK)
    cv.text(x3 + 4, y + 103, "St Sophia Cathedral, Kyiv (file photo)", (255, 255, 255), 1)
    cv.text(x3, y + 118, "EUROPE - CONFIRMED - BBC / REUTERS", RED, 1)
    cv.text(x3, y + 134, "KYIV COUNTS", INK, 3)
    cv.text(x3, y + 156, "ITS DEAD", INK, 3)
    body3 = ("Russian drones on Wednesday 3 Dec killed at least 25 across "
             "Ukraine - 10 in Kyiv, 6 at a Kharkiv bus stop; 90+ injured.")
    by = y + 182
    for ln in wrap_text(body3, colw, 2):
        cv.text(x3, by, ln, INK, 2)
        by += 16

    # ---- mid stories 4-13: two rows of five
    y = 608
    midw = 196
    gap = 4
    for row in range(2):
        for col in range(5):
            idx = row * 5 + col
            kind, tag, heads = MIDS[idx]
            x = M + col * (midw + gap)
            draw_mid(cv, x, y, midw, 40, kind)
            cv.text(x, y + 44, tag, RED, 1)
            hy = y + 56
            for ln in heads:
                cv.text(x, hy, ln, INK, 2)
                hy += 16
        y += 88

    # ---- map + also list
    y = 790
    mapw = 340
    cv.text(M, y, "THE WORLD IN ONE IMAGE", INK, 2)
    cv.text(M + mapw + 12, y, "ALSO ON SATURDAY 5 DECEMBER - 23 MORE STORIES", INK, 2)
    draw_map(cv, M, y + 18, mapw, 146)
    ax = M + mapw + 12
    aw = W - M - ax
    half = aw // 2
    for ci, group in enumerate((ALSO[:12], ALSO[12:])):
        cx = ax + ci * (half + 4)
        cy = y + 18
        for num, head, desc, src in group:
            line = "%d. %s - %s - %s" % (num, head, desc, src)
            for ln in wrap_text(line, half, 1):
                cv.text(cx, cy, ln, INK, 1)
                cy += 8
            cy += 1

    # ---- date check
    y = 958
    cv.rect(M, y, CW, 2, RED)
    cv.rect(M, y, 2, 46, RED)
    cv.rect(M + CW - 2, y, 2, 46, RED)
    cv.rect(M, y + 44, CW, 2, RED)
    dy = y + 5
    for ln in wrap_text(DATE_CHECK, CW - 12, 1):
        cv.text(M + 6, dy, ln, RED, 1)
        dy += 9

    # ---- footer
    cv.text(M, 1007, "Lead photographs: Wikimedia Commons (file photos) - see captions. Scenes and map drawn in code.", GREY, 1)
    cv.text(M, 1016, "Photos: Beirut street block, May 2008, CC BY-SA 2.0 - St Sophia Cathedral, Kyiv, CC BY-SA 4.0 - Press time 01:00 UTC, Saturday 5 December 2026.", GREY, 1)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        here = os.path.dirname(os.path.abspath(__file__))
        out_dir = os.path.join(here, "output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        if not os.path.isdir(out_dir):
            raise
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    # Best-effort local copy next to the repo; the grader runs read-only.
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        local_dir = os.path.join(here, "output")
        os.makedirs(local_dir, exist_ok=True)
        write_png(cv, os.path.join(local_dir, "entry.png"))
    except OSError:
        pass
    print("wrote %s (%d bytes)" % (path, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())

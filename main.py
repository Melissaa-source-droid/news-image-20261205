#!/usr/bin/env python3
"""The World Today - Saturday 5 December 2026.

Draws a newspaper front page summing up the world's news of 5 December 2026
as a 1024x1024 PNG. Pure standard library only: hand-written PNG encoder and
a hand-written 5x7 bitmap font. No network, no randomness, no time - the
output is byte-identical on every run.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ----
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (176, 42, 32)
NAVY = (27, 58, 92)
TEAL = (14, 110, 110)
GOLD = (178, 134, 34)
GREY = (96, 94, 86)
SKY = (172, 206, 226)
SKY2 = (205, 226, 238)
SEA = (36, 88, 128)
SEA2 = (58, 122, 160)
SAND = (216, 198, 152)
WHITE = (255, 255, 255)
DARK = (40, 40, 44)

# ---- 5x7 bitmap font: each glyph is 7 rows of 5 characters ----
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".####", ".....", ".####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "·": (".....", ".....", ".....", ".##..", ".##..", ".....", "....."),
    "•": (".....", ".###.", "#####", "#####", ".###.", ".....", "....."),
    "°": (".##..", "#..#.", ".##..", ".....", ".....", ".....", "....."),
}

# fix the one glyph above that was written with 8 rows
FONT["j"] = (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##..")


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns list of lines fitting max_width px."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin = min(y0, y1, y2)
        ymax = max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.hline(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, c)

    def text(self, x, y, s, c, scale):
        s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
        s = s.replace("\u2014", "-").replace("\u2013", "-")
        cx = x
        for ch in s:
            if ch == "\n":
                y += 8 * scale
                cx = x
                continue
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, c, scale):
        self.text((self.w - text_width(s, scale)) // 2, y, s, c, scale)


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------- pictograms ----------

def draw_jet(cv, x, y, s, c):
    """Simple fighter-jet silhouette, nose pointing up-right."""
    cv.triangle([(x, y), (x + 34 * s, y + 6 * s), (x + 6 * s, y + 8 * s)], c)
    cv.triangle([(x + 12 * s, y + 2 * s), (x + 18 * s, y - 8 * s),
                 (x + 22 * s, y + 4 * s)], c)
    cv.triangle([(x + 12 * s, y + 8 * s), (x + 18 * s, y + 16 * s),
                 (x + 22 * s, y + 6 * s)], c)
    cv.triangle([(x + 2 * s, y + 2 * s), (x + 8 * s, y - 4 * s),
                 (x + 10 * s, y + 4 * s)], c)
    cv.fill_rect(x + 30 * s, y + 4 * s, 6 * s, 4 * s, c)


def draw_lead_scene(cv, x, y, w, h):
    """Strait of Hormuz: sky, sun, diving jet, parachute, sea, drone boat."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.fill_rect(x, y, w, h // 3, SKY2)
    cv.circle(x + w - 70, y + 42, 26, GOLD)
    cv.circle(x + w - 70, y + 42, 20, (232, 196, 90))
    # distant clouds
    for cx0, cy0, cw in ((x + 30, y + 26, 120), (x + 200, y + 14, 90),
                         (x + w - 260, y + 30, 110)):
        cv.circle(cx0, cy0, 14, WHITE)
        cv.fill_rect(cx0 - 10, cy0 - 6, cw, 16, WHITE)
        cv.circle(cx0 + cw - 20, cy0 + 2, 12, WHITE)
    # jet diving, with dashed flight path
    for i in range(0, 120, 16):
        cv.fill_rect(x + 60 + i, y + 96 - i // 2, 8, 3, GREY)
    draw_jet(cv, x + 190, y + 34, 2, DARK)
    # parachute and pilot
    px, py = x + 330, y + 62
    for yy in range(py - 36, py - 5):
        dx = int((34 ** 2 - (py - 6 - yy) ** 2) ** 0.5)
        cv.hline(px - dx, yy, 2 * dx, RED)
    cv.hline(px - 34, py - 6, 68, RED, 3)
    cv.line(px - 30, py - 4, px, py + 24, INK)
    cv.line(px + 30, py - 4, px, py + 24, INK)
    cv.circle(px, py + 30, 5, INK)
    cv.fill_rect(px - 3, py + 34, 6, 12, INK)
    # sea
    sea_y = y + int(h * 0.62)
    cv.fill_rect(x, sea_y, w, h - int(h * 0.62), SEA)
    cv.fill_rect(x, sea_y, w, 5, SEA2)
    for wy in range(sea_y + 16, y + h - 8, 18):
        for wx in range(x + 12, x + w - 12, 46):
            cv.hline(wx, wy, 26, SEA2, 2)
    # drone boat
    bx, by = x + w - 210, sea_y + 22
    cv.fill_rect(bx, by, 120, 16, DARK)
    cv.triangle([(bx, by + 16), (bx + 120, by + 16), (bx + 108, by + 30)], DARK)
    cv.vline(bx + 60, by - 26, 26, DARK, 3)
    cv.circle(bx + 60, by - 30, 4, RED)
    cv.fill_rect(bx + 18, by - 12, 26, 12, WHITE)
    cv.text(bx + 8, by + 38, "DRONE BOAT", WHITE, 1)
    # label
    cv.text(x + 14, y + h - 26, "STRAIT OF HORMUZ", WHITE, 1)


def draw_chart(cv, x, y, w, h):
    """Falling price chart with a $50,000 line."""
    cv.fill_rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK, 2)
    cv.hline(x + 8, y + h // 2, w - 16, RED, 2)
    cv.text(x + 10, y + h // 2 - 16, "$50,000", RED, 1)
    pts = [(x + 14, y + 18), (x + 60, y + 26), (x + 110, y + 22),
           (x + 160, y + 44), (x + 210, y + 40), (x + 260, y + 66),
           (x + 300, y + 84)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for t in range(3):
            cv.line(ax, ay + t, bx, by + t, NAVY)
    for (px0, py0) in pts:
        cv.circle(px0, py0, 3, NAVY)
    cv.text(x + w - 66, y + h - 18, "DEC 5", GREY, 1)


def draw_wheat(cv, x, y, s, c):
    cv.vline(x, y, 64 * s, c, 2 * s)
    for i in range(6):
        gy = y + i * 10 * s
        cv.circle(x - 7 * s, gy, 4 * s, GOLD)
        cv.circle(x + 7 * s, gy + 5 * s, 4 * s, GOLD)
    cv.circle(x, y - 6 * s, 4 * s, GOLD)


def draw_flags(cv, x, y, s):
    """China flag and North Korea flag on poles."""
    cv.vline(x, y, 66, INK, 2)
    cv.vline(x + 150, y, 66, INK, 2)
    cv.fill_rect(x + 2, y, 64, 40, RED)
    cv.circle(x + 14, y + 12, 4, GOLD)
    cv.circle(x + 30, y + 8, 2, GOLD)
    cv.circle(x + 36, y + 14, 2, GOLD)
    cv.circle(x + 30, y + 20, 2, GOLD)
    cv.circle(x + 22, y + 22, 2, GOLD)
    # North Korea flag: blue-white-red-white-blue bands
    fx = x + 152
    cv.fill_rect(fx, y, 64, 40, (2, 74, 154))
    cv.fill_rect(fx, y + 7, 64, 26, WHITE)
    cv.fill_rect(fx, y + 11, 64, 18, (237, 28, 36))
    cv.circle(fx + 20, y + 20, 7, WHITE)
    cv.circle(fx + 20, y + 20, 5, RED)


def draw_crown_ai(cv, x, y, s):
    """Gold crown above a small circuit board."""
    cv.triangle([(x, y + 26), (x + 10, y), (x + 20, y + 22)], GOLD)
    cv.triangle([(x + 18, y + 22), (x + 30, y - 6), (x + 42, y + 22)], GOLD)
    cv.triangle([(x + 40, y + 22), (x + 52, y), (x + 62, y + 26)], GOLD)
    cv.fill_rect(x, y + 26, 62, 10, GOLD)
    cv.circle(x + 10, y - 2, 3, RED)
    cv.circle(x + 31, y - 8, 3, RED)
    cv.circle(x + 52, y - 2, 3, RED)
    cv.fill_rect(x + 4, y + 44, 54, 22, NAVY)
    for lx in (x + 10, x + 26, x + 42):
        cv.vline(lx, y + 40, 4, TEAL, 2)
        cv.circle(lx, y + 40, 2, TEAL)
    cv.text(x + 8, y + 48, "AI", WHITE, 2)


def draw_chess(cv, x, y, s):
    sq = 18 * s
    for r in range(4):
        for cidx in range(4):
            if (r + cidx) % 2 == 0:
                cv.fill_rect(x + cidx * sq, y + r * sq, sq, sq, INK)
            else:
                cv.fill_rect(x + cidx * sq, y + r * sq, sq, sq, WHITE)
    cv.rect(x, y, 4 * sq, 4 * sq, INK, 2)
    cv.circle(x + sq + sq // 2, y + sq + sq // 2, 9, GOLD)
    cv.text(x + sq + 2, y + sq + 1, "K", INK, 1)
    cv.circle(x + 2 * sq + sq // 2, y + 2 * sq + sq // 2, 9, WHITE)
    cv.text(x + 2 * sq + 2, y + 2 * sq + 1, "Q", INK, 1)


# ---------- page ----------

def build():
    cv = Canvas(W, H, PAPER)
    M = 28  # margin
    inner = W - 2 * M

    # masthead
    cv.text_center(30, "THE WORLD TODAY", INK, 7)
    cv.hline(M, 96, inner, INK, 4)
    cv.hline(M, 104, inner, RED, 2)
    cv.text(M, 114, "SATURDAY, 5 DECEMBER 2026", RED, 2)
    right = "WORLD NEWS IN ONE IMAGE"
    cv.text(W - M - text_width(right, 2), 114, right, NAVY, 2)

    # ---- lead story ----
    y = 152
    cv.text(M, y, "F-16 DOWN NEAR STRAIT OF HORMUZ", INK, 4)
    y += 40
    cv.text(M, y, "PILOT RESCUED BY DRONE BOAT", RED, 3)
    y += 44
    draw_lead_scene(cv, M, y, inner, 190)
    y += 190 + 10
    for line in wrap_text(
            "A US fighter jet went down near the strait and its pilot was "
            "picked up by an unmanned boat. The cause is not yet known.",
            inner, 2):
        cv.text(M, y, line, INK, 2)
        y += 20

    cv.hline(M, y + 8, inner, INK, 2)
    y += 22

    # ---- row 2: bitcoin + UN famine ----
    half = (inner - 24) // 2
    row_top = y
    # bitcoin, left
    cv.text(M, row_top, "BITCOIN FALLS", INK, 3)
    cv.text(M, row_top + 28, "BELOW $50,000", RED, 3)
    draw_chart(cv, M, row_top + 62, half, 108)
    sy = row_top + 180
    for line in wrap_text("Crypto slides as encryption-security fears spook markets.",
                          half, 2):
        cv.text(M, sy, line, INK, 2)
        sy += 20
    # UN famine, right
    rx = M + half + 24
    cv.text(rx, row_top, "UN SEEKS $2.8BN", INK, 3)
    cv.text(rx, row_top + 28, "TO FIGHT FAMINE", RED, 3)
    draw_wheat(cv, rx + 22, row_top + 72, 1, TEAL)
    draw_wheat(cv, rx + 48, row_top + 78, 1, TEAL)
    sy = row_top + 70
    for line in wrap_text("Appeal to tackle hunger and the risk of famine in the Horn of Africa.",
                          half - 70, 2):
        cv.text(rx + 70, sy, line, INK, 2)
        sy += 20
    y = row_top + 234

    cv.hline(M, y, inner, INK, 2)
    y += 16

    # ---- row 3: three stories ----
    third = (inner - 48) // 3
    cols = [
        ("KIM ENDS FIRST", "STATE VISIT TO CHINA",
         "North Korean leader wraps up talks with Xi in Beijing.", "flags"),
        ("KING CHARLES SETS", "OUT AI PRINCIPLES",
         "Tech leaders join call to curb the risks of AI.", "crown"),
        ("GUKESH DRAWS", "GAME 9 IN GENEVA",
         "Sindarov keeps two-point lead in world chess final.", "chess"),
    ]
    top = y
    for i, (h1, h2, summ, kind) in enumerate(cols):
        cx = M + i * (third + 24)
        cv.text(cx, top, h1, INK, 2)
        cv.text(cx, top + 18, h2, RED, 2)
        if kind == "flags":
            draw_flags(cv, cx + 8, top + 48, 1)
        elif kind == "crown":
            draw_crown_ai(cv, cx + 8, top + 52, 1)
        else:
            draw_chess(cv, cx + 8, top + 48, 1)
        sy = top + 128
        for line in wrap_text(summ, third, 2):
            cv.text(cx, sy, line, INK, 2)
            sy += 20
        if i < 2:
            cv.vline(cx + third + 12, top, 168, GREY, 1)

    # also today strip
    ay = H - 86
    cv.hline(M, ay, inner, GREY, 1)
    cv.text_center(ay + 10, "ALSO TODAY: WORLD SOIL DAY - INTERNATIONAL VOLUNTEER DAY",
                   NAVY, 2)

    # footer
    fy = H - 34
    cv.hline(M, fy - 10, inner, INK, 2)
    cv.text(M, fy + 2, "Sources: Wall Street Journal, CNN, DW, Reuters, The Hindu, "
                       "Al Jazeera, United Nations.", GREY, 1)
    cv.text(M, fy + 14, "All stories first reported 5 December 2026.", GREY, 1)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()

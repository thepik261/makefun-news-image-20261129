#!/usr/bin/env python3
"""World news in one image -- Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page summing up the world news of
Sunday 29 November 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).

Pure Python standard library only (math, os, struct, zlib). No network,
no clock, no randomness: the same bytes come out of every run. The page
is drawn from code with a hand-built 5x7 bitmap font and simple vector
pictograms for each story.

Run:  python3 main.py
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ------------------------------------------------------------------ font ---
# 5x7 bitmap font, capitals and digits, newspaper style. Each glyph is 7
# rows of 5 cells; '#' is ink, '.' is blank. Designed for this entry.
GLYPHS = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}

# --------------------------------------------------------------- palette ---
PAPER = (250, 242, 218)
INK = (24, 24, 24)
WHITE = (255, 255, 255)
GREY = (88, 88, 88)
RED = (178, 34, 34)
BLUE = (30, 76, 120)
TEAL = (14, 104, 94)
GOLD = (172, 122, 20)
GREEN = (44, 108, 44)
PURPLE = (94, 54, 118)
BROWN = (120, 72, 30)
SKY = (212, 230, 238)
CREAM = (238, 228, 204)


class Screen:
    """An RGB pixel buffer with small drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill(self, x, y, w, h, c):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill and d <= r * r:
                    self.put(xx, yy, c)
                elif not fill and abs(d - r * r) <= 2 * r:
                    self.put(xx, yy, c)

    def fill_poly(self, pts, c):
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill(xs[i], y, xs[i + 1] - xs[i] + 1, 1, c)

    # -- text -------------------------------------------------------------
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            g = GLYPHS.get(ch, GLYPHS[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '#':
                        self.fill(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centre(self, y, s, scale, c, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        w = self.text_width(s, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, s, scale, c)

    def wrap(self, s, max_chars):
        words = s.upper().split(' ')
        lines = []
        cur = ''
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > max_chars:
                lines.append(cur)
                cur = wd
            elif cur:
                cur = cur + ' ' + wd
            else:
                cur = wd
        if cur:
            lines.append(cur)
        return lines

# ----------------------------------------------------------------- icons ---
# Each icon draws inside the box (x, y, w, h) it is given.

def icon_ballot(cv, x, y, w, h):
    """Ballot box with a paper going in and a red check."""
    cv.fill(x, y, w, h, (226, 238, 226))
    cx, cy = x + w // 2, y + h // 2 + 6
    cv.fill(cx - 52, cy - 8, 104, 50, BLUE)
    cv.fill(cx - 58, cy - 20, 116, 14, (18, 52, 88))
    cv.fill(cx - 8, cy - 17, 16, 8, INK)
    cv.fill_poly([(cx - 30, cy - 56), (cx + 28, cy - 60),
                  (cx + 32, cy - 10), (cx - 26, cy - 6)], WHITE)
    cv.line(cx - 18, cy - 36, cx - 6, cy - 22, RED)
    cv.line(cx - 6, cy - 22, cx + 22, cy - 54, RED)
    cv.line(cx - 18, cy - 34, cx - 6, cy - 20, RED)
    cv.line(cx - 6, cy - 20, cx + 22, cy - 52, RED)


def icon_burst_hall(cv, x, y, w, h):
    """A hall under a starburst blast (Myanmar wedding venue)."""
    cv.fill(x, y, w, h, (255, 226, 196))
    cx, cy = x + w // 2, y + h // 2 + 12
    cv.fill(x + 30, cy + 2, w - 60, 32, (118, 88, 58))
    cv.fill_poly([(x + 22, cy + 2), (cx, cy - 22), (x + w - 22, cy + 2)],
                 (148, 58, 48))
    for i in range(4):
        cv.fill(x + 42 + i * 38, cy + 12, 16, 14, (255, 240, 198))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        cv.line(cx, cy - 30,
                int(cx + 36 * math.cos(a)), int(cy - 30 + 36 * math.sin(a)),
                (198, 38, 18))
    cv.disc(cx, cy - 30, 12, (238, 158, 38))
    cv.disc(cx, cy - 30, 6, (255, 218, 88))


def icon_school(cv, x, y, w, h):
    """A schoolhouse with smoke and a burst above it (Kunar)."""
    cv.fill(x, y, w, h, (232, 226, 210))
    cx, cy = x + w // 2, y + h // 2 + 14
    cv.fill(x + 34, cy, w - 68, 34, (150, 96, 60))
    cv.fill_poly([(x + 26, cy), (cx, cy - 24), (x + w - 26, cy)],
                 (120, 60, 44))
    cv.disc(cx, cy - 16, 8, GOLD)
    for i in range(3):
        cv.fill(x + 46 + i * 48, cy + 10, 20, 16, (255, 244, 210))
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        cv.line(cx, cy - 34,
                int(cx + 26 * math.cos(a)), int(cy - 34 + 26 * math.sin(a)),
                (150, 30, 20))
    cv.disc(cx, cy - 34, 9, (240, 120, 30))
    cv.disc(cx - 16, cy - 44, 7, (150, 150, 150))
    cv.disc(cx + 18, cy - 48, 6, (170, 170, 170))


def icon_shield(cv, x, y, w, h):
    """A shield stopping a missile over a city (Riyadh)."""
    cv.fill(x, y, w, h, SKY)
    cx, cy = x + w // 2, y + h // 2
    # city skyline at the bottom
    for i, bh in enumerate((26, 40, 30, 48, 22)):
        cv.fill(x + 18 + i * 38, y + h - 12 - bh, 28, bh, (90, 110, 130))
    # missile streaking down from the top right
    cv.line(cx + 66, y + 8, cx + 46, y + 38, (120, 30, 30))
    cv.line(cx + 64, y + 10, cx + 44, y + 40, (120, 30, 30))
    cv.line(cx + 68, y + 10, cx + 48, y + 40, (120, 30, 30))
    cv.fill_poly([(cx + 70, y + 4), (cx + 60, y + 16), (cx + 72, y + 14)],
                 (120, 30, 30))
    cv.fill_poly([(cx + 46, y + 38), (cx + 34, y + 50), (cx + 48, y + 44)],
                 (120, 30, 30))
    cv.fill_poly([(cx + 50, y + 40), (cx + 62, y + 52), (cx + 54, y + 44)],
                 (120, 30, 30))
    # shield in the middle
    cv.fill_poly([(cx - 34, cy - 26), (cx + 34, cy - 26), (cx + 34, cy + 2),
                  (cx, cy + 30), (cx - 34, cy + 2)], (30, 76, 120))
    cv.fill_poly([(cx - 26, cy - 18), (cx + 26, cy - 18), (cx + 26, cy),
                  (cx, cy + 20), (cx - 26, cy)], WHITE)
    cv.line(cx - 14, cy - 2, cx - 4, cy + 8, BLUE)
    cv.line(cx - 4, cy + 8, cx + 16, cy - 12, BLUE)
    cv.line(cx - 14, cy, cx - 4, cy + 10, BLUE)
    cv.line(cx - 4, cy + 10, cx + 16, cy - 10, BLUE)


def icon_drones(cv, x, y, w, h):
    """Three drones in a night sky over a searchlight (Ukraine)."""
    cv.fill(x, y, w, h, (24, 38, 66))
    for (dx, dy) in ((36, 30), (118, 56), (182, 26)):
        px, py = x + dx, y + dy
        cv.fill(px - 13, py - 4, 26, 9, WHITE)
        cv.fill(px - 4, py - 11, 8, 22, WHITE)
        cv.hline(px - 21, py - 13, 14, WHITE, 2)
        cv.hline(px + 7, py - 13, 14, WHITE, 2)
        cv.hline(px - 21, py + 11, 14, WHITE, 2)
        cv.hline(px + 7, py + 11, 14, WHITE, 2)
    cv.hline(x + 8, y + h - 12, w - 16, (70, 70, 70), 3)
    cv.fill_poly([(x + 22, y + h - 12), (x + 58, y + h - 12),
                  (x + 128, y + 8), (x + 92, y + 8)], (255, 238, 150))


def icon_dome(cv, x, y, w, h):
    """A parliament dome with two flags (unity government)."""
    cv.fill(x, y, w, h, (230, 220, 198))
    cx, cy = x + w // 2, y + h // 2 + 6
    cv.fill_poly([(cx - 84, cy - 6), (cx, cy - 50), (cx + 84, cy - 6)], TEAL)
    cv.disc(cx, cy - 28, 10, GOLD)
    for i in range(5):
        cv.fill(cx - 78 + i * 34, cy - 4, 12, 52, (88, 68, 48))
    cv.fill(cx - 88, cy + 48, 176, 8, (88, 68, 48))
    cv.fill(cx - 88, cy + 56, 176, 6, TEAL)
    # two small flags flanking the dome
    for fx, fc in ((x + 14, BLUE), (x + w - 26, RED)):
        cv.vline(fx + 6, y + 12, 34, INK, 2)
        cv.fill(fx, y + 12, 14, 10, fc)


def icon_gavel_sea(cv, x, y, w, h):
    """A gavel over waves (sea tribunal, Falklands oil)."""
    cv.fill(x, y, w, h, (236, 228, 212))
    cx, cy = x + w // 2, y + h // 2 - 8
    cv.line(cx - 38, cy - 28, cx + 28, cy + 38, (88, 58, 28))
    cv.line(cx - 36, cy - 28, cx + 30, cy + 38, (88, 58, 28))
    cv.line(cx - 38, cy - 26, cx + 28, cy + 40, (88, 58, 28))
    cv.fill(cx - 56, cy - 42, 42, 18, BROWN)
    cv.fill(cx - 50, cy - 48, 30, 6, BROWN)
    cv.fill(cx - 50, cy - 18, 30, 6, BROWN)
    cv.fill(cx - 28, cy + 32, 86, 12, (138, 98, 58))
    cv.fill(cx - 34, cy + 44, 98, 6, (88, 58, 28))
    # sea waves below
    for i in range(3):
        yy = y + h - 24 + i * 7
        cv.hline(x + 12 + (i % 2) * 16, yy, w - 44, BLUE, 2)
    # oil drop
    cv.disc(cx + 72, cy - 30, 7, INK)
    cv.fill_poly([(cx + 65, cy - 30), (cx + 79, cy - 30),
                  (cx + 72, cy - 44)], INK)


def icon_chart_down(cv, x, y, w, h):
    """A falling market line (France recession)."""
    cv.fill(x, y, w, h, (224, 236, 224))
    for i in range(1, 5):
        cv.hline(x + 8, y + i * (h // 5), w - 16, (198, 208, 198), 1)
    pts = [(x + 14, y + 18), (x + 54, y + 26), (x + 94, y + 22),
           (x + 134, y + 52), (x + 174, y + 62), (x + 206, y + h - 22)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED)
        cv.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1,
                RED)
    for (px, py) in pts:
        cv.disc(px, py, 4, RED)
    ex, ey = pts[-1]
    cv.fill_poly([(ex, ey), (ex - 16, ey - 2), (ex - 2, ey - 16)], RED)
    cv.text(x + 124, y + 8, "-0.2%", 3, RED)


def icon_bag(cv, x, y, w, h):
    """A shopping bag with a rising chart (Black Friday)."""
    cv.fill(x, y, w, h, (226, 238, 226))
    cx, cy = x + w // 2, y + h // 2 + 4
    cv.fill(cx - 46, cy - 26, 92, 66, GREEN)
    cv.fill(cx - 46, cy - 26, 92, 10, (30, 82, 30))
    # handles
    cv.line(cx - 26, cy - 26, cx - 26, cy - 44, INK)
    cv.line(cx + 26, cy - 26, cx + 26, cy - 44, INK)
    cv.line(cx - 26, cy - 44, cx + 26, cy - 44, INK)
    cv.text(cx - 18, cy - 14, "$", 3, WHITE)
    # rising arrow top right
    cv.line(cx + 52, y + 46, cx + 78, y + 22, RED)
    cv.line(cx + 52, y + 47, cx + 78, y + 23, RED)
    cv.fill_poly([(cx + 78, y + 22), (cx + 62, y + 20), (cx + 76, y + 36)],
                 RED)

# --------------------------------------------------------------- stories ---
# (tag, tag colour, headline, body, key line, icon)
# All facts as reported on 29 November 2026.
LEAD = ("SPAIN", RED,
        "SPAIN VOTES IN SNAP ELECTION",
        "Polls favour Feijoo's conservative People's Party, which may "
        "need far-right Vox support to govern.",
        "PP AHEAD IN THE POLLS",
        icon_ballot)

STORIES = [
    ("MYANMAR", RED,
     "AIR STRIKES HIT WEDDING",
     "Military jets bomb a wedding venue in Moe Bye, Shan state; "
     "children among the dead.",
     "AT LEAST 21 KILLED",
     icon_burst_hall),
    ("AFGHANISTAN", BROWN,
     "BLAST BY SCHOOL KILLS 7",
     "Explosion beside a school in Asadabad, Kunar; about 110 wounded. "
     "A mining depot is blamed.",
     "7-10 PUPILS DEAD",
     icon_school),
    ("SAUDI ARABIA", BLUE,
     "MISSILE AT RIYADH STOPPED",
     "Saudi defences intercept a Houthi cruise missile amid strikes "
     "in Yemen.",
     "CRUISE MISSILE DOWNED",
     icon_shield),
    ("UKRAINE WAR", BLUE,
     "RUSSIA CLAIMS 1,246 DRONES DOWN",
     "Moscow says it downed 1,246 Ukrainian drones overnight; 10 "
     "killed in Ukraine, seven in Nizhyn.",
     "10 KILLED IN UKRAINE",
     icon_drones),
    ("ISRAEL", TEAL,
     "NETANYAHU OFFERS UNITY DEAL",
     "Caretaker PM offers opposition leader Eisenkot the first term in "
     "a rotating unity government.",
     "TALKS DUE BY 6 DEC",
     icon_dome),
    ("FALKLANDS", PURPLE,
     "COURT BACKS SEA LION OIL",
     "Sea tribunal rejects Argentina's bid to halt British-authorized "
     "drilling near the Falklands.",
     "DRILLING CAN GO AHEAD",
     icon_gavel_sea),
    ("FRANCE", GOLD,
     "FRANCE SLIPS INTO RECESSION",
     "GDP shrank 0.2 percent in the third quarter, putting France in "
     "technical recession.",
     "GDP DOWN 0.2 PCT IN Q3",
     icon_chart_down),
    ("UNITED STATES", GREEN,
     "BLACK FRIDAY SALES RECORD",
     "US online Black Friday sales hit a record 13.1 billion dollars, "
     "up 11 percent.",
     "$13.1 BN, UP 11 PCT",
     icon_bag),
]


def draw_panel(cv, x, y, w, h, tag, tag_bg, headline, body, stat, icon):
    cv.fill(x, y, w, h, INK)
    cv.fill(x + 1, y + 1, w - 2, h - 2, WHITE)
    cv.fill(x, y, w, 28, tag_bg)
    cv.text(x + 8, y + 7, tag, 2, WHITE)
    icon(cv, x + 8, y + 36, w - 16, 118)
    head_lines = cv.wrap(headline, (w - 16) // 12)
    hy = y + 164
    for i, ln in enumerate(head_lines):
        cv.text(x + 8, hy + i * 17, ln, 2, INK)
    by = hy + 17 * len(head_lines) + 6
    for i, ln in enumerate(cv.wrap(body, (w - 16) // 6)):
        cv.text(x + 8, by + i * 10, ln, 1, (64, 64, 64))
    stat_lines = cv.wrap(stat, (w - 16) // 12)
    sy = y + h - 12 - 17 * len(stat_lines)
    cv.hline(x + 8, sy - 7, w - 16, tag_bg, 2)
    for i, ln in enumerate(stat_lines):
        cv.text(x + 8, sy + i * 17, ln, 2, tag_bg)


def draw_lead(cv, x, y, w, h, tag, tag_bg, headline, body, stat, icon):
    cv.fill(x, y, w, h, INK)
    cv.fill(x + 1, y + 1, w - 2, h - 2, WHITE)
    icon(cv, x + 2, y + 2, 238, h - 4)
    tx = x + 256
    tw = w - 256 - 16
    cv.text(tx, y + 14, tag, 2, tag_bg)
    head_lines = cv.wrap(headline, tw // 18)
    hy = y + 44
    for i, ln in enumerate(head_lines):
        cv.text(tx, hy + i * 26, ln, 3, INK)
    by = hy + 26 * len(head_lines) + 10
    for i, ln in enumerate(cv.wrap(body, tw // 12)):
        cv.text(tx, by + i * 17, ln, 2, (64, 64, 64))
    stat_lines = cv.wrap(stat, tw // 12)
    sy = y + h - 12 - 17 * len(stat_lines)
    cv.hline(tx, sy - 7, tw, tag_bg, 2)
    for i, ln in enumerate(stat_lines):
        cv.text(tx, sy + i * 17, ln, 2, tag_bg)


def build_page():
    cv = Screen(W, H, PAPER)
    # outer frame
    cv.fill(0, 0, W, 6, INK)
    cv.fill(0, H - 6, W, 6, INK)
    cv.fill(0, 0, 6, H, INK)
    cv.fill(W - 6, 0, 6, H, INK)
    # masthead
    cv.text_centre(22, "THE WORLD IN ONE PAGE", 5, INK)
    cv.hline(24, 92, W - 48, INK, 3)
    cv.hline(24, 98, W - 48, INK, 1)
    cv.fill(24, 108, W - 48, 46, INK)
    cv.text_centre(120, "SUNDAY, 29 NOVEMBER 2026", 3, WHITE)
    cv.text_centre(164,
                   "NINE STORIES THAT DEFINED THE DAY - MADRID TO KABUL",
                   1, GREY)
    # lead story
    draw_lead(cv, 24, 184, W - 48, 190, *LEAD)
    # grid: 4 columns x 2 rows
    gx, gy = 24, 382
    pw, ph = 236, 300
    gap = 8
    for i, story in enumerate(STORIES):
        px = gx + (i % 4) * (pw + gap)
        py = gy + (i // 4) * (ph + gap)
        draw_panel(cv, px, py, pw, ph, *story)
    # footer
    fy = gy + 2 * ph + gap + 8
    cv.hline(24, fy, W - 48, INK, 2)
    cv.text_centre(fy + 10,
                   "SOURCES: AP, REUTERS, BBC, AFP - EVENTS OF 29 NOVEMBER 2026",
                   1, GREY)
    return cv


# ------------------------------------------------------------------- png ---
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def write_png(cv, path):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR",
                  struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        pass
    cv = build_page()
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, cv.w, cv.h))


if __name__ == "__main__":
    main()

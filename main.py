#!/usr/bin/env python3
"""news-image-20261129 v2 variant C — "World-atlas map-first".

Draws a 1024x1024 newspaper front page summing up Sunday 29 November 2026:
masthead, Spain lead banner, a large code-drawn world map with numbered pins
keyed to a dense grid of 45 dated story cards across 13 regions, plus 11
small drawn pictograms. Pure Python 3 standard library only, no network,
deterministic: two runs produce byte-identical output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 241, 227)
INK = (26, 26, 46)
NAVY = (20, 33, 61)
RED = (179, 57, 46)
RED_DK = (140, 40, 32)
OCEAN = (191, 217, 232)
OCEAN_DK = (165, 198, 218)
LAND = (222, 203, 160)
LAND2 = (203, 190, 150)
LAND_LINE = (150, 128, 92)
GOLD = (212, 160, 60)
GREY = (120, 116, 108)
WHITE = (255, 255, 255)
CREAM = (255, 252, 240)
GREEN = (90, 120, 80)

# ------------------------------------------------------------- 5x7 font ---
# Each glyph: 7 rows of 5 bits, leftmost bit is the leftmost pixel.
_FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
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
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "01100", "00100"),
    ':': ("00000", "01100", "00000", "00000", "01100", "00000", "00000"),
    ';': ("00000", "01100", "00000", "00000", "01100", "00100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '\u2022': ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
}

_ACCENTS = str.maketrans({
    '\u00e9': 'E', '\u00e8': 'E', '\u00ea': 'E', '\u00e0': 'A', '\u00e1': 'A',
    '\u00e2': 'A', '\u00ed': 'I', '\u00f3': 'O', '\u00fa': 'U', '\u00fc': 'U',
    '\u00f1': 'N', '\u00e7': 'C', '\u2019': "'", '\u2018': "'", '\u201c': '"',
    '\u201d': '"', '\u2013': '-', '\u2014': '-', '\u2026': '.', '\u00d7': 'X',
})


def _norm(text):
    return text.translate(_ACCENTS).upper()


def _text_width(text, scale):
    return len(_norm(text)) * 6 * scale - scale


# ------------------------------------------------------------------ canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, c, t=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.circle(x, y, t // 2, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t < d <= r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon (even-odd rule)."""
        if len(pts) < 3:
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

    def poly_outline(self, pts, c):
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, c)

    # -------------------------------------------------------------- text ---
    def glyph(self, x, y, ch, scale, c):
        rows = _FONT.get(ch, _FONT['?'])
        for r, row in enumerate(rows):
            for col in range(5):
                if row[col] == '1':
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c):
        s = _norm(s)
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx - x - scale

    def text_center(self, cx, y, s, scale, c):
        w = _text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)

    def text_right(self, x, y, s, scale, c):
        return self.text(x - _text_width(s, scale), y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines (each <= max_w)."""
        words = _norm(s).split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if _text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ------------------------------------------------------------------- data ---
# (region number, headline) — every story dated / first reported 29 Nov 2026.
STORIES = [
    (1, "SANCHEZ CONCEDES AFTER 8 YEARS IN POWER"),
    (1, "PSOE TAKES 116 SEATS AS RIGHT WINS 184 OF 350"),
    (1, "UPN'S 2 SEATS LIFT RIGHT BLOC TO 186"),
    (1, "SWITZERLAND VOTERS EASE ARMS EXPORT RULES"),
    (2, "DRONES OVER RAF LAKENHEATH REPELLED"),
    (2, "MAN CITY HELD BY ARSENAL AFTER VAR ROW"),
    (3, "ZELENSKY OFFERS FRONT-LINE CEASEFIRE"),
    (3, "ZELENSKY: NO RECOGNITION OF ANNEXATION"),
    (3, "MOSCOW GIVES NO ANSWER TO CEASEFIRE OFFER"),
    (3, "RUSSIA CLAIMS 1,017 DRONES DOWN IN ONE NIGHT"),
    (3, "UKRAINE HITS FUEL PLANT IN TOLYATTI"),
    (3, "TENS OF THOUSANDS RALLY IN TBILISI"),
    (4, "IRAN CLAIMS TANKERS HIT MINES IN HORMUZ"),
    (4, "US DESTROYS IRGC SEA DRONE LAYING MINES"),
    (4, "ARAGHCHI: 48-HOUR PLAN TO REOPEN STRAIT"),
    (4, "RIAL AT RECORD LOW: 3M PER DOLLAR"),
    (4, "OPEC+ KEEPS OIL OUTPUT FLAT INTO 2027"),
    (5, "NETANYAHU OFFERS UNITY ROTATION DEAL"),
    (5, "TALKS COLLAPSE AFTER 2 HOURS, NO DEAL"),
    (5, "EISENKOT WAS TO BE PM FIRST IN ROTATION"),
    (5, "ISRAEL APPROVES RAFAH STABILISATION FORCE"),
    (6, "PAKISTAN TO SEND TROOPS TO SAUDI ARABIA"),
    (7, "TAIWAN: DPP WINS 10 OF 22, DOUBLES SEATS"),
    (7, "KMT HOLDS TAIPEI IN TAIWAN LOCALS"),
    (7, "TAIWAN VOTERS BACK RETURN OF NUCLEAR POWER"),
    (7, "KIM JONG UN TO PAY STATE VISIT TO CHINA"),
    (8, "DUTERTE ICC TRIAL OPENS IN THE HAGUE"),
    (8, "MYANMAR AIRSTRIKES KILL AT LEAST 50-70 CIVILIANS"),
    (8, "CHILDREN AMONG THE DEAD IN MYANMAR STRIKES"),
    (9, "NZ LEADS INDIA BY 243 RUNS IN CRICKET"),
    (10, "LA QUAKE MAGNITUDE 5.0, 90+ AFTERSHOCKS"),
    (10, "BURST PIPES AT LAX AFTER LOS ANGELES QUAKE"),
    (10, "NO MAJOR INJURIES REPORTED IN LA QUAKE"),
    (10, "CONGRESS RETURNS WITH DEC 11 SHUTDOWN DEADLINE"),
    (10, "TRUMP PLANS NEW 20% TARIFFS"),
    (10, "BLACK FRIDAY ONLINE SPENDING HITS $13.1B"),
    (10, "CYBER MONDAY FORECAST $15.1B, AI TRAFFIC +88%"),
    (10, "BITCOIN HEADS FOR ABOUT 23% NOVEMBER DROP"),
    (10, "BITCOIN NEAR $60,000 AS ETF OUTFLOWS HIT RECORD"),
    (10, "TESLA-SPACEX MERGER TALKS REPORTED AT $3.5T"),
    (10, "BEACH BOYS FOUNDER MIKE LOVE DIES AT 85"),
    (11, "HONDURAS BUS CRASH KILLS 9, INJURES 28"),
    (12, "EL NINO FLOODS HIT 47,000 IN ECUADOR, PERU"),
    (12, "FALKLANDS TRIBUNAL REJECTS ARGENTINA BID"),
    (13, "EBOLA DEATHS PASS 6,000 IN DR CONGO"),
]

REGIONS = [
    "1 W EUROPE", "2 UK", "3 E EUROPE", "4 GULF", "5 LEVANT",
    "6 S ASIA", "7 E ASIA", "8 SE ASIA", "9 OCEANIA", "10 N AMERICA",
    "11 C AMERICA", "12 S AMERICA", "13 AFRICA",
]

# (lon, lat) of each numbered map pin, keyed to the region list above.
PINS = [
    (-7.0, 39.0),    # 1 Madrid (nudged: keeps clear of pin 2)
    (1.0, 52.5),     # 2 London (nudged: keeps clear of pin 1)
    (30.5, 50.4),    # 3 Kyiv
    (56.5, 26.5),    # 4 Strait of Hormuz
    (35.2, 31.8),    # 5 Jerusalem
    (73.1, 33.7),    # 6 Islamabad
    (116.4, 39.9),   # 7 Beijing
    (121.6, 24.0),   # 8 Taipei
    (127.0, 11.0),   # 9 Manila (nudged east: keeps clear of pin 8)
    (151.2, -33.9),  # 10 Sydney
    (-118.2, 34.0),  # 11 Los Angeles
    (-87.2, 14.1),   # 12 Tegucigalpa
    (15.3, -4.3),    # 13 Kinshasa
]

# Simplified continent outlines, (lon, lat) pairs.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 71), (-110, 72), (-95, 80), (-85, 73),
     (-75, 72), (-65, 62), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 28),
     (-125, 40), (-145, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-32, 68), (-20, 70), (-25, 76), (-55, 76), (-60, 70)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-50, -30), (-60, -35), (-70, -45),
     (-75, -55), (-70, -35), (-75, -20), (-80, -10)],
    # Africa
    [(-10, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -30), (12, -18), (8, -5), (0, 5),
     (-8, 5), (-15, 12), (-17, 15), (-10, 30)],
    # Europe
    [(-10, 36), (-9, 44), (0, 49), (5, 54), (8, 58), (12, 56),
     (18, 56), (24, 58), (30, 60), (28, 65), (20, 70), (15, 70),
     (5, 60), (0, 55), (-5, 50), (-10, 43)],
    # Asia
    [(30, 62), (40, 68), (60, 70), (80, 73), (100, 76), (120, 73),
     (140, 72), (160, 70), (170, 66), (178, 65), (170, 60), (160, 60),
     (155, 55), (145, 50), (140, 45), (135, 43), (130, 40), (127, 38),
     (122, 32), (120, 28), (115, 22), (108, 18), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 15), (75, 10), (72, 20),
     (65, 25), (60, 25), (55, 26), (50, 29), (48, 30), (45, 28),
     (40, 30), (35, 36), (30, 36), (28, 40), (30, 45), (30, 55)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -27),
     (150, -22), (146, -19), (142, -11), (136, -12), (132, -12),
     (126, -14), (122, -17), (118, -20)],
]

MAP_X, MAP_Y, MAP_W, MAP_H = 16, 172, 992, 256
LAT_TOP, LAT_BOT = 78.0, -58.0


def lonlat_to_xy(lon, lat):
    x = MAP_X + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * MAP_H
    return int(x), int(y)


# -------------------------------------------------------------- pictograms ---
def icon_box(cv, x, y):
    cv.rect(x, y, 32, 32, CREAM)
    cv.rect(x, y, 32, 2, NAVY)
    cv.rect(x, y + 30, 32, 2, NAVY)
    cv.rect(x, y, 2, 32, NAVY)
    cv.rect(x + 30, y, 2, 32, NAVY)


def icon_ballot(cv, x, y):
    icon_box(cv, x, y)
    cv.rect(x + 9, y + 16, 14, 10, NAVY)          # box
    cv.rect(x + 12, y + 13, 8, 3, WHITE)         # slip
    cv.thick_line(x + 11, y + 21, x + 14, y + 24, RED, 2)
    cv.thick_line(x + 14, y + 24, x + 21, y + 17, RED, 2)


def icon_tanker(cv, x, y):
    icon_box(cv, x, y)
    cv.poly([(x + 5, y + 20), (x + 27, y + 20), (x + 24, y + 26),
             (x + 8, y + 26)], NAVY)             # hull
    cv.rect(x + 20, y + 13, 5, 7, RED)           # bridge
    cv.rect(x + 8, y + 16, 3, 4, NAVY)           # funnel
    cv.line(x + 5, y + 29, x + 11, y + 29, OCEAN_DK)
    cv.line(x + 14, y + 29, x + 20, y + 29, OCEAN_DK)
    cv.line(x + 23, y + 29, x + 27, y + 29, OCEAN_DK)


def icon_dove(cv, x, y):
    icon_box(cv, x, y)
    cv.circle(x + 15, y + 19, 6, WHITE)          # body
    cv.ring(x + 15, y + 19, 6, NAVY, 1)          # body outline
    cv.circle(x + 21, y + 13, 4, WHITE)          # head
    cv.ring(x + 21, y + 13, 4, NAVY, 1)          # head outline
    cv.poly([(x + 9, y + 18), (x + 4, y + 14), (x + 4, y + 22)], WHITE)
    cv.poly([(x + 12, y + 16), (x + 18, y + 12), (x + 19, y + 18)], GREEN)
    cv.set(x + 22, y + 12, INK)                 # eye
    cv.line(x + 25, y + 13, x + 28, y + 14, GOLD)  # beak


def icon_vote(cv, x, y):
    icon_box(cv, x, y)
    cv.circle(x + 16, y + 16, 9, WHITE)
    cv.ring(x + 16, y + 16, 9, NAVY, 2)
    cv.thick_line(x + 11, y + 16, x + 14, y + 20, RED, 2)
    cv.thick_line(x + 14, y + 20, x + 22, y + 11, RED, 2)


def icon_gate(cv, x, y):
    icon_box(cv, x, y)
    cv.rect(x + 9, y + 10, 14, 16, NAVY)         # gate frame
    cv.rect(x + 11, y + 12, 5, 14, CREAM)        # left door
    cv.rect(x + 16, y + 12, 5, 14, CREAM)        # right door
    cv.circle(x + 16, y + 9, 4, GOLD)            # arch lamp


def icon_shield(cv, x, y):
    icon_box(cv, x, y)
    cv.poly([(x + 9, y + 7), (x + 23, y + 7), (x + 23, y + 17),
             (x + 16, y + 26), (x + 9, y + 17)], NAVY)
    cv.circle(x + 16, y + 15, 4, GOLD)
    cv.circle(x + 18, y + 14, 3, NAVY)


def icon_quake(cv, x, y):
    icon_box(cv, x, y)
    cv.rect(x + 7, y + 12, 7, 14, NAVY)          # building
    cv.rect(x + 18, y + 8, 7, 18, NAVY)          # taller building
    cv.thick_line(x + 8, y + 12, x + 12, y + 17, RED, 2)
    cv.thick_line(x + 12, y + 17, x + 10, y + 22, RED, 2)
    cv.thick_line(x + 19, y + 8, x + 23, y + 14, RED, 2)
    cv.thick_line(x + 23, y + 14, x + 21, y + 19, RED, 2)
    cv.rect(x + 5, y + 26, 22, 2, INK)           # ground


def icon_gavel(cv, x, y):
    icon_box(cv, x, y)
    cv.rect(x + 8, y + 8, 14, 6, NAVY)           # gavel head
    cv.thick_line(x + 12, y + 15, x + 22, y + 25, NAVY, 3)
    cv.rect(x + 6, y + 25, 12, 3, RED)           # sound block


def icon_flame(cv, x, y):
    icon_box(cv, x, y)
    cv.poly([(x + 16, y + 5), (x + 23, y + 16), (x + 21, y + 24),
             (x + 11, y + 24), (x + 9, y + 16)], RED)
    cv.poly([(x + 16, y + 13), (x + 20, y + 19), (x + 19, y + 23),
             (x + 13, y + 23), (x + 12, y + 19)], GOLD)


def icon_barrel(cv, x, y):
    icon_box(cv, x, y)
    cv.rect(x + 10, y + 7, 12, 17, NAVY)         # barrel
    cv.rect(x + 10, y + 11, 12, 2, GOLD)         # bands
    cv.rect(x + 10, y + 19, 12, 2, GOLD)
    cv.circle(x + 16, y + 28, 2, RED)            # oil drop


def icon_coin(cv, x, y):
    icon_box(cv, x, y)
    cv.circle(x + 16, y + 16, 10, GOLD)
    cv.ring(x + 16, y + 16, 10, NAVY, 2)
    cv.text(x + 12, y + 9, "B", 2, NAVY)


# Pictograms: (draw function, x, y) on the map.
ICONS = [
    (icon_ballot, 428, 200),   # Spain ballot box, Atlantic
    (icon_tanker, 692, 316),   # Hormuz tanker, Indian Ocean
    (icon_dove, 622, 186),     # Ukraine dove
    (icon_vote, 882, 296),     # Taiwan vote tick, Pacific
    (icon_gate, 584, 300),     # Rafah gate, Egypt (moved: clear of pin 13)
    (icon_shield, 748, 222),   # Pakistan shield, Central Asia
    (icon_quake, 148, 300),    # LA quake, Pacific
    (icon_gavel, 868, 344),    # Manila gavel (moved: clear of pin 10)
    (icon_flame, 788, 252),    # Myanmar flame (moved: clear of pin 7)
    (icon_barrel, 690, 205),   # OPEC barrel, Caspian (moved: clear of pin 4)
    (icon_coin, 300, 235),     # Bitcoin coin, Atlantic (moved: clear of pin 12)
]


# ------------------------------------------------------------------- draw ---
def draw_map(cv):
    cv.rect(MAP_X, MAP_Y, MAP_W, MAP_H, OCEAN)
    # graticule
    for lon in range(-150, 181, 30):
        x, _ = lonlat_to_xy(lon, 0)
        cv.vline(x, MAP_Y, MAP_H, OCEAN_DK, 1)
    for lat in range(-30, 61, 30):
        _, y = lonlat_to_xy(0, lat)
        cv.hline(MAP_X, y, MAP_W, OCEAN_DK, 1)
    # continents
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        cv.poly(pts, LAND)
        cv.poly_outline(pts, LAND_LINE)
    # subtle deterministic stipple on land for texture and richness
    for sx in range(MAP_X + 8, MAP_X + MAP_W, 16):
        for sy in range(MAP_Y + 8, MAP_Y + MAP_H, 16):
            i = (sy * cv.w + sx) * 3
            if tuple(cv.px[i:i + 3]) == LAND:
                cv.set(sx, sy, (190, 175, 130))
    # continent and ocean labels
    cv.text(120, 205, "NORTH AMERICA", 1, (90, 75, 50))
    cv.text(315, 350, "SOUTH AMERICA", 1, (90, 75, 50))
    cv.text(505, 195, "EUROPE", 1, (90, 75, 50))
    cv.text(530, 355, "AFRICA", 1, (90, 75, 50))
    cv.text(820, 205, "ASIA", 1, (90, 75, 50))
    cv.text(860, 375, "AUSTRALIA", 1, (90, 75, 50))
    cv.text(370, 380, "ATLANTIC OCEAN", 1, (110, 140, 160))
    cv.text(60, 340, "PACIFIC OCEAN", 1, (110, 140, 160))
    # compass rose, top-left of the map
    cx, cy = MAP_X + 34, MAP_Y + 30
    cv.circle(cx, cy, 15, CREAM)
    cv.ring(cx, cy, 15, NAVY, 2)
    cv.poly([(cx, cy - 12), (cx + 4, cy + 3), (cx - 4, cy + 3)], RED)
    cv.text(cx - 3, cy - 24, "N", 1, NAVY)
    # pictograms
    for fn, ix, iy in ICONS:
        fn(cv, ix, iy)
    # numbered pins
    for i, (lon, lat) in enumerate(PINS, start=1):
        px, py = lonlat_to_xy(lon, lat)
        cv.circle(px, py, 12, RED)
        cv.ring(px, py, 12, WHITE, 2)
        num = str(i)
        sc = 2 if len(num) == 1 else 2
        w = _text_width(num, sc)
        cv.text(px - w // 2, py - 7, num, sc, WHITE)


def draw_page(cv):
    # ---- masthead ----
    cv.rect(0, 0, W, 64, NAVY)
    cv.text(24, 11, "THE WORLD IN ONE DAY", 6, CREAM)
    cv.text_right(1000, 10, "SUNDAY 29 NOVEMBER", 2, CREAM)
    cv.text_right(1000, 30, "2026 - 45 STORIES", 2, GOLD)
    cv.hline(0, 64, W, RED, 4)

    # ---- lead banner: Spain ----
    cv.rect(0, 68, W, 84, CREAM)
    cv.text_center(512, 74, "SPAIN TURNS RIGHT", 7, RED)
    cv.text_center(
        512, 128,
        "PP 132 - VOX 52 - PSOE 116 - RIGHT BLOC 184 OF 350, MAJORITY 176 - SANCHEZ CONCEDES",
        2, INK)
    cv.hline(0, 152, W, NAVY, 2)

    # ---- map section header ----
    cv.text(16, 156, "THE WORLD AT A GLANCE - EVERY STORY PINNED ON THE MAP", 2, NAVY)
    cv.text_right(1008, 156, "29 NOV 2026", 2, RED)

    # ---- world map ----
    draw_map(cv)
    cv.rect(MAP_X, MAP_Y, MAP_W, 2, NAVY)
    cv.rect(MAP_X, MAP_Y + MAP_H - 2, MAP_W, 2, NAVY)
    cv.rect(MAP_X, MAP_Y, 2, MAP_H, NAVY)
    cv.rect(MAP_X + MAP_W - 2, MAP_Y, 2, MAP_H, NAVY)

    # ---- region index strip ----
    cv.text_center(512, 436, "BY REGION - 1 W EUROPE  2 UK  3 E EUROPE  4 GULF  5 LEVANT  6 S ASIA  7 E ASIA", 2, NAVY)
    cv.text_center(512, 454, "8 SE ASIA  9 OCEANIA  10 N AMERICA  11 C AMERICA  12 S AMERICA  13 AFRICA", 2, NAVY)
    cv.hline(16, 474, 992, NAVY, 2)

    # ---- story grid: 3 columns x 15 rows, column-major ----
    grid_y, row_h = 480, 34
    col_x = [16, 357, 698]
    col_w = 326
    for col in range(3):
        for row in range(15):
            idx = col * 15 + row
            region, headline = STORIES[idx]
            y = grid_y + row * row_h
            x = col_x[col]
            # number badge = region pin number
            cv.circle(x + 11, y + 15, 11, RED)
            cv.ring(x + 11, y + 15, 11, WHITE, 1)
            num = str(region)
            w = _text_width(num, 2)
            cv.text(x + 11 - w // 2, y + 8, num, 2, WHITE)
            # headline, wrapped to at most two lines
            lines = cv.wrap(headline, 2, col_w - 34)
            for li, ln in enumerate(lines[:2]):
                cv.text(x + 28, y + 2 + li * 15, ln, 2, INK)
            if row < 14:
                cv.hline(x, y + row_h - 1, col_w, (220, 214, 200), 1)
        if col < 2:
            cv.vline(col_x[col] + col_w + 7, grid_y, 15 * row_h, (220, 214, 200), 1)

    # ---- footer ----
    cv.rect(0, 992, W, 32, NAVY)
    cv.text_center(
        512, 1001,
        "ALL 45 STORIES DATED SUNDAY 29 NOVEMBER 2026 - CLAIMS LABELLED AS CLAIMS",
        2, CREAM)


# -------------------------------------------------------------------- png ---
def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    n = write_png(os.path.join(out_dir, "entry.png"), cv)
    print("wrote %s/entry.png (%d bytes, %d stories, %d regions)"
          % (out_dir, n, len(STORIES), len(REGIONS)))


if __name__ == "__main__":
    main()

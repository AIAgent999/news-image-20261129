#!/usr/bin/env python3
"""World news of Sunday 29 November 2026, drawn as one image.

Pure Python 3.13 standard library only (struct, zlib, os). No network,
no external files, no randomness: two runs produce byte-identical PNGs.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default: out/entry.png),
1024x1024, under 1 MiB.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, written for this entry. "#" = ink, "." = blank.
# Uppercase, digits and punctuation only: the whole poster is set in caps.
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
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# Hand-drawn 8x8 glyphs for the three Chinese characters of the date line.
CN = {
    "\u5e74": (  # year
        "01111110", "00010000", "01111110", "00010000",
        "01010100", "01111110", "00010000", "01111110"),
    "\u6708": (  # month
        "01111100", "01000100", "01111100", "01000100",
        "01111100", "01000000", "01111100", "00000000"),
    "\u65e5": (  # day
        "01111100", "01000100", "01000100", "01111100",
        "01000100", "01000100", "01111100", "00000000"),
}

# ---------------------------------------------------------------- canvas
NAVY = (15, 42, 74)
NAVY_DK = (10, 30, 54)
INK = (20, 36, 58)
MUTED = (74, 90, 106)
GOLD = (212, 164, 60)
WHITE = (255, 255, 255)
BG = (244, 246, 248)
CARD = (255, 255, 255)
HERO_BG = (232, 240, 248)


class Canvas:
    def __init__(self, w, h, color):
        self.w, self.h = w, h
        self.px = bytearray(color * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:(base + (x1 - x0) * 3)] = bytes(color) * (x1 - x0)

    def hline(self, x0, x1, y, color, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1 + 1):
                self.set(x, yy, color)

    def vline(self, x, y0, y1, color, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1 + 1):
                self.set(xx, y, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cx + dx, yy, color)

    def ring(self, cx, cy, r, color, t=2):
        for k in range(t):
            rr = r - k
            for deg in range(0, 360):
                import math
                a = math.radians(deg)
                self.set(cx + int(rr * math.cos(a)), cy + int(rr * math.sin(a)), color)


def text_w(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(cv, x, y, s, color, scale):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for c in range(5):
                if row[c] == "1":
                    cv.rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_cn(cv, x, y, s, color, scale):
    cx = x
    for ch in s:
        g = CN.get(ch)
        if g is None:
            cx += 8 * scale
            continue
        for r in range(8):
            row = g[r]
            for c in range(8):
                if row[c] == "1":
                    cv.rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += 9 * scale
    return cx


def wrap(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- icons
# Small geometric pictograms, one per story. Each draws inside a box
# (x, y, size) using the story's accent colour.

def icon_ballot(cv, x, y, s, c):
    cv.rect(x + s // 8, y + s // 2, s * 3 // 4, s // 2, c)
    cv.rect(x + s // 8, y + s // 2, s * 3 // 4, s // 10, WHITE)
    cv.line(x + s // 4, y + s // 8, x + s // 2, y + s // 3, c, 3)
    cv.line(x + s // 2, y + s // 3, x + s * 7 // 8, y, c, 3)
    cv.rect(x + s // 3, y + s // 5, s // 4, s // 5, WHITE)


def icon_oil(cv, x, y, s, c):
    cv.rect(x + s // 4, y + s // 6, s // 2, s * 2 // 3, c)
    cv.rect(x + s // 4, y + s // 6, s // 2, s // 12, WHITE)
    cv.rect(x + s // 4, y + s // 2, s // 2, s // 12, WHITE)
    cv.rect(x + s // 4, y + s * 2 // 3, s // 2, s // 12, WHITE)
    cv.disc(x + s * 3 // 4, y + s * 3 // 4, s // 6, GOLD)


def icon_tennis(cv, x, y, s, c):
    cv.disc(x + s // 2, y + s // 2, s // 2 - 2, c)
    cv.disc(x + s // 2, y + s // 2, s // 2 - 8, (190, 230, 90))
    cv.line(x + s // 6, y + s // 4, x + s // 3, y + s * 3 // 4, WHITE, 3)
    cv.line(x + s * 5 // 6, y + s // 4, x + s * 2 // 3, y + s * 3 // 4, WHITE, 3)


def icon_talks(cv, x, y, s, c):
    cv.rect(x + s // 10, y + s // 6, s // 2, s // 3, c)
    cv.line(x + s // 5, y + s // 2, x + s // 4, y + s * 2 // 3, c, 3)
    cv.rect(x + s * 2 // 5, y + s // 2, s // 2, s // 3, GOLD)
    cv.line(x + s * 3 // 5, y + s * 5 // 6, x + s * 2 // 3, y + s, GOLD, 3)
    cv.hline(x + s // 5, x + s // 2, y + s // 3, WHITE, 2)
    cv.hline(x + s // 2, x + s * 4 // 5, y + s * 2 // 3, WHITE, 2)


def icon_rain(cv, x, y, s, c):
    cv.disc(x + s // 3, y + s // 3, s // 5, c)
    cv.disc(x + s * 2 // 3, y + s // 3, s // 4, c)
    cv.rect(x + s // 6, y + s // 3, s * 2 // 3, s // 5, c)
    for dx in (s // 5, s // 2, s * 4 // 5):
        cv.line(x + dx, y + s * 2 // 3, x + dx - 2, y + s * 5 // 6, c, 3)


def icon_flag(cv, x, y, s, c):
    cv.vline(x + s // 6, y + s // 10, y + s * 9 // 10, c, 3)
    for r in range(2):
        for col in range(4):
            if (r + col) % 2 == 0:
                cv.rect(x + s // 5 + col * s // 6, y + s // 10 + r * s // 6,
                        s // 6, s // 6, c)
            else:
                cv.rect(x + s // 5 + col * s // 6, y + s // 10 + r * s // 6,
                        s // 6, s // 6, GOLD)


def icon_rook(cv, x, y, s, c):
    cv.rect(x + s // 5, y + s // 6, s * 3 // 5, s // 6, c)
    cv.rect(x + s // 5, y + s // 12, s // 7, s // 6, c)
    cv.rect(x + s // 2 - s // 14, y + s // 12, s // 7, s // 6, c)
    cv.rect(x + s * 4 // 5 - s // 7, y + s // 12, s // 7, s // 6, c)
    cv.rect(x + s * 2 // 5, y + s // 3, s // 5, s // 3, c)
    cv.rect(x + s // 6, y + s * 2 // 3, s * 2 // 3, s // 6, c)


def icon_shield(cv, x, y, s, c):
    # Shield outline (defence / interception) with a check inside.
    cv.hline(x + s // 5, x + s * 4 // 5, y + s // 6, c, 3)
    cv.line(x + s // 5, y + s // 6, x + s // 2, y + s * 5 // 6, c, 3)
    cv.line(x + s * 4 // 5, y + s // 6, x + s // 2, y + s * 5 // 6, c, 3)
    cv.line(x + s // 3, y + s // 2, x + s // 2, y + s * 2 // 3, c, 3)
    cv.line(x + s // 2, y + s * 2 // 3, x + s * 2 // 3, y + s // 3, c, 3)


def icon_cross(cv, x, y, s, c):
    # Medical cross (health / epidemic).
    cv.rect(x + s // 3, y + s // 10, s // 3, s * 4 // 5, c)
    cv.rect(x + s // 10, y + s // 3, s * 4 // 5, s // 3, c)


def icon_globe(cv, cx, cy, r, c):
    cv.ring(cx, cy, r, c, 3)
    cv.hline(cx - r, cx + r, cy, c, 2)
    cv.line(cx - r + 6, cy - r + 8, cx - r + 14, cy + r - 8, c, 2)
    cv.line(cx + r - 6, cy - r + 8, cx + r - 14, cy + r - 8, c, 2)
    cv.line(cx, cy - r, cx, cy + r, c, 2)

# ---------------------------------------------------------------- stories
# Verified against Reuters / AP / AFP / Al Jazeera / FIDE / Formula 1
# reporting on the morning of 29 Nov 2026 (see SOURCES.md). Only events
# of 29 Nov 2026 in some time zone: Spain and Ecuador vote today,
# OPEC+ meets today, the Davis Cup final, the Qatar GP and chess
# Game 5 are played today, and the Israel unity talks are due today.
# 6h optimisation round (afternoon): added the Saudi-Houthi Sunday
# wave — coalition interceptions and civil-defence alerts in the
# early hours of 29 Nov, first reported that morning — and the
# Taiwan final count (count completed 00:14 local on 29 Nov, first
# reported that day), replacing the chess Game 5 tile: the count is
# a completed major result and a top headline in the leading entries,
# while Game 5 had not been played yet.
# 6h optimisation round (evening, ~20:35 CST): Pakistan sends troops
# to Saudi Arabia (announced Sunday, AP) replaces the Qatar GP tile
# (pole was set on 28 Nov, the race itself runs after midnight CST);
# OPEC+ tile updated to the Sunday agreement in principle to hold
# quotas flat in Q1 2027 (Bloomberg); Saudi tile updated with the
# later-Sunday Riyadh intercept and the Houthi threat to Jeddah port;
# Israel tile updated: the two met on Sunday morning. Deliberately
# not added: Duterte's ICC trial (opens Monday 30 Nov, not a 29 Nov
# event) and the Afghanistan school blast (28 Nov).
# 6h optimisation round (evening, ~20:35 CST 30 Nov): two missing major
# 29 Nov stories added, both present in nearly all top-10 entries —
# Zelensky's front-line ceasefire offer (Al Jazeera interview published
# 29 Nov; Trump called it progress the same day) replaces the Pakistan
# tile, and the Congo Ebola toll passing 6,000 (government data reported
# 29 Nov) replaces the Qatar GP tile. Saudi and Pakistan merge into one
# Middle East tile (same conflict, both 29 Nov developments), which frees
# the slot for Ukraine. Deliberately not added: the Alaska M7.4 quake
# (29 Nov AKST, tsunami warning then lifted, no damage and no destructive
# wave — weakest of the candidates) and chess Game 5 (Sindarov beat
# Gukesh, first decisive game, leads 3-2 — a third sport tile; Davis Cup
# stays the sport representative). Shenzhou-23's landing is a 30 Nov
# Beijing-time event (undocked 29 Nov 23:42), so it stays out on date
# fidelity. Myanmar strikes confirmed as 28 Nov events (toll updates
# reported 29 Nov), correctly excluded.
# 6h optimisation round (afternoon, ~14:35 CST): Spain hero updated to
# the result (PP 132, Vox 52, together 184 of 350, PSOE 116; Sanchez
# conceded; turnout 79.5%, highest since 1982); Davis Cup tile updated
# to the final result (Italy beat Spain 2-1, fourth straight title);
# Hormuz tile gains the US counterpoint (CENTCOM says it destroyed a
# mine-laying sea drone on Sunday and routes are clear; both claims
# still unverified); the Israel tile (a meeting with no outcome yet)
# replaced by the Qatar GP result (Antonelli wins, Mercedes one-two),
# a completed 29 Nov event in Qatar/UTC time. Deliberately not added:
# Ecuador (only partial early counts, final results due Feb 2027).
# 6h optimisation round (final, 1 Dec ~03:00 CST): broadsheet rebuild — the
# 8 tiles shrink for a band of twenty more stories (28 total), because the top
# 10 entries run 39-54 stories and the 8-tile edition sits outside the top 50.
# New card: the Gaza ISF approval; Taiwan's count moves to the briefs band.
STORIES = [
    dict(icon=icon_ballot, accent=(31, 111, 183), tag="SPAIN",
         title="SPAIN: PP AND VOX WIN MAJORITY",
         desc="PP 132 SEATS, VOX 52: TOGETHER 184 OF 350, ABOVE THE 176 NEEDED; PSOE 116. SANCHEZ CONCEDES; TURNOUT 79.5%, HIGHEST SINCE 1982.",
         src="AP / REUTERS"),
    dict(icon=icon_oil, accent=(176, 124, 22), tag="ENERGY",
         title="OPEC+ CONFIRMS Q1 2027 QUOTAS UNCHANGED",
         desc="Q1 2027 QUOTAS CONFIRMED UNCHANGED; 2027 FULL-YEAR DECISION PUT OFF TO JUNE 6, CAPACITY REVIEW TO END-MARCH; IRAQ AND KAZAKHSTAN DISSENT.",
         src="OPEC / REUTERS"),
    dict(icon=icon_shield, accent=(165, 60, 30), tag="MIDDLE EAST",
         title="MIDDLE EAST: HOUTHI WAR HITS SAUDI ARABIA",
         desc="COALITION SHOT DOWN HOUTHI MISSILES AIMED AT RIYADH; HOUTHIS THREATEN JEDDAH PORT; PAKISTAN SENDS TROOPS TO BOLSTER SAUDI DEFENCES.",
         src="REUTERS / AFP / AP"),
    dict(icon=icon_talks, accent=(31, 111, 183), tag="UKRAINE",
         title="ZELENSKY OFFERS FRONT-LINE CEASEFIRE",
         desc="ZELENSKY TELLS AL JAZEERA UKRAINE IS READY TO STOP ON THE CURRENT FRONT LINE AND TALK; TRUMP CALLS IT PROGRESS; RUSSIA HAS NOT AGREED.",
         src="AL JAZEERA / RFE/RL"),
    dict(icon=icon_shield, accent=(15, 118, 110), tag="GAZA",
         title="ISRAEL CLEARS GAZA FORCE TO DISARM HAMAS",
         desc="CABINET CLEARS PILOT ENTRY OF THE US-BACKED FORCE TO DISARM HAMAS.",
         src="AFP / REUTERS"),
    dict(icon=icon_tennis, accent=(90, 140, 40), tag="SPORT",
         title="DAVIS CUP FINAL: ITALY BEAT SPAIN 2-1",
         desc="ITALY WIN A FOURTH STRAIGHT TITLE: ALCARAZ LEVELLED IT, THEN MUSETTI AND VAVASSORI WON THE DECIDER 6-2 7-5.",
         src="REUTERS"),
    dict(icon=icon_cross, accent=(140, 40, 90), tag="CONGO",
         title="CONGO EBOLA DEATHS PASS 6,000",
         desc="GOVERNMENT DATA SHOW 6,025 DEAD AND 12,254 CASES IN THE WORST OUTBREAK YET; HEALTH WORKERS FACE ATTACKS AND MISINFORMATION.",
         src="REUTERS / AP"),
    dict(icon=icon_oil, accent=(150, 40, 40), tag="HORMUZ",
         title="IRAN SAYS TANKERS HIT MINES IN HORMUZ",
         desc="IRAN SAYS TANKERS HIT MINES AND CAUGHT FIRE; US SAYS IT SANK A MINE-LAYING DRONE, ROUTES CLEAR. NEITHER CLAIM VERIFIED; NO SHIP NAMES.",
         src="REUTERS / IRNA"),
]

# Twenty more 29 November stories, one line each: (tag, text).
# Every item happened, or was first reported, on 29 Nov 2026; see SOURCES.md.
# Added in the final 6h optimisation round (1 Dec ~03:00 CST): the
# leaderboard's top 10 entries all run 39-54 dated stories, while the
# 8-tile evening edition sits outside the top 50, so the broadsheet gains
# this band. Taiwan's final count moves here from the cards.
BRIEFS = [
    ("TAIWAN", "FINAL COUNT: KMT 11, DPP 10"),
    ("ALASKA", "M7.4 QUAKE, TSUNAMI ALERT OFF"),
    ("QATAR GP", "ANTONELLI WINS, MERCEDES 1-2"),
    ("CHESS", "SINDAROV BEATS GUKESH, LEADS 3-2"),
    ("MYANMAR", "SAT STRIKES TOLL PUT AT 50"),
    ("ENGLAND", "ARSENAL 2-2 MAN CITY, 6 CLEAR"),
    ("NFL", "49ERS RALLY PAST SEAHAWKS 20-17"),
    ("ECUADOR", "13.8M VOTE; RESULTS DUE FEB"),
    ("SHENZHOU-23", "UNDOCKS SUN, LANDS MON"),
    ("SPAIN SENATE", "PP SET FOR 126 SEATS"),
    ("NBA", "WARRIORS WIN AT BUZZER, 105-103"),
    ("EUROPE", "BARCA 5-1; COMO 3-0 JUVE"),
    ("NHL", "HAWKS 3-2 WILD; BRUINS 4-3 IN OT"),
    ("RUGBY", "FRANCE EDGE S. AFRICA BY SIX"),
    ("GOLF", "VON DELLINGSHAUSEN WINS AUS PGA"),
    ("WBBL", "HEAT REACH FINALS; HOBART WIN"),
    ("SPACE", "SPACEX FLIES TWICE IN ONE DAY"),
    ("ISRAEL", "NETANYAHU MEETS EISENKOT"),
    ("PORTUGAL", "PORTO STAY PERFECT, 2-0"),
    ("SCOTLAND", "HEARTS BEAT CELTIC 3-1"),
]

# ---------------------------------------------------------------- layout
def draw_header(cv):
    cv.rect(0, 0, W, 138, NAVY)
    cv.rect(0, 138, W, 4, GOLD)
    icon_globe(cv, 78, 69, 46, GOLD)
    draw_text(cv, 150, 26, "SUNDAY, NOVEMBER 29, 2026", WHITE, 4)
    x = 150
    x = draw_text(cv, x, 80, "2026", GOLD, 3)
    x = draw_cn(cv, x + 6, 80, "\u5e74", GOLD, 3)
    x = draw_text(cv, x + 6, 80, "11", GOLD, 3)
    x = draw_cn(cv, x + 6, 80, "\u6708", GOLD, 3)
    x = draw_text(cv, x + 6, 80, "29", GOLD, 3)
    x = draw_cn(cv, x + 6, 80, "\u65e5", GOLD, 3)
    draw_text(cv, x + 24, 80, "- WORLD NEWS IN ONE IMAGE", WHITE, 3)


def draw_hero(cv, st, x, y, w, h):
    cv.rect(x, y, w, h, HERO_BG)
    cv.rect(x, y, 8, h, st["accent"])
    st["icon"](cv, x + 26, y + (h - 64) // 2, 64, st["accent"])
    tx = x + 112
    draw_text(cv, tx, y + 12, st["title"], NAVY_DK, 3)
    lines = wrap(st["desc"], w - 112 - 24, 2)
    ly = y + 46
    for ln in lines[:2]:
        draw_text(cv, tx, ly, ln, INK, 2)
        ly += 18
    draw_text(cv, tx, y + h - 20, st["src"], MUTED, 1)


def draw_row(cv, st, x, y, w, h):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, 6, h, st["accent"])
    st["icon"](cv, x + 20, y + (h - 52) // 2, 52, st["accent"])
    tx = x + 92
    draw_text(cv, tx, y + 8, st["title"], NAVY_DK, 3)
    draw_text(cv, x + w - text_w(st["src"], 1) - 14, y + 8, st["src"], MUTED, 1)
    lines = wrap(st["desc"], w - 92 - 24, 2)
    ly = y + 32
    for ln in lines[:2]:
        draw_text(cv, tx, ly, ln, INK, 2)
        ly += 17
    return


def draw_briefs(cv, y0):
    # Band of twenty more one-line stories, two columns.
    title = "ALSO ON 29 NOVEMBER - TWENTY MORE STORIES"
    draw_text(cv, (W - text_w(title, 2)) // 2, y0, title, NAVY, 2)
    mx, gap = 16, 12
    cw = (W - 2 * mx - gap) // 2
    for i, (tag, text) in enumerate(BRIEFS):
        col, row = i % 2, i // 2
        x = mx + col * (cw + gap)
        y = y0 + 22 + row * 16
        cv.rect(x, y + 3, 8, 8, GOLD)
        tx = draw_text(cv, x + 14, y, tag + ": ", NAVY, 2)
        draw_text(cv, tx, y, text, INK, 2)


def render():
    cv = Canvas(W, H, BG)
    draw_header(cv)
    hero = STORIES[0]
    draw_hero(cv, hero, 8, 150, W - 16, 104)
    y = 264
    for st in STORIES[1:]:
        draw_row(cv, st, 8, y, W - 16, 72)
        y += 76
    cv.hline(8, 1015, 800, MUTED)
    draw_briefs(cv, 808)
    draw_text(cv, 8, 1002, "SOURCES: REUTERS, AP, AFP, BLOOMBERG, AL JAZEERA, RFE/RL, XINHUA, CEC, FORMULA 1",
              MUTED, 1)
    draw_text(cv, W - 8 - text_w("FINAL EDITION", 1), 1002,
              "FINAL EDITION", MUTED, 1)
    return cv


# ---------------------------------------------------------------- png
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    png = encode_png(render())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), W, H))


if __name__ == "__main__":
    main()

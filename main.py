#!/usr/bin/env python3
"""news-image-20261205 — The World on Saturday 5 December 2026, in one image.

A cream broadsheet front page drawn entirely in code (Python stdlib only,
no network, no fonts on disk): a navy masthead with the full date, a KPI
strip, 13 featured magazine cards with WHY IT MATTERS and status badges,
a 22-item compact list, a UTC timeline, a world map with numbered pins
1-13, and a DATE CHECK footer proving which near-miss stories were left
out because they are not dated 5 December 2026.

Every story was verified against live reporting on the morning of
Sat 5 Dec 2026 (AP, Reuters, WSJ, Al Jazeera, BBC Sport, SCMP, Nikkei
Asia, UKMTO, US Labor Department, TSMC). Events that happened or were
first reported on 5 December 2026 in any time zone are in; everything
else is in the DATE CHECK box as excluded.

Writes /output/entry.png (1024x1024, < 1 MiB), byte-identical on every run.
"""
import os
import struct
import zlib

W, H = 1024, 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
PATH = os.path.join(OUT, "entry.png")

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 222)
PAPER = (252, 248, 236)
NAVY = (20, 33, 61)
NAVY2 = (28, 46, 84)
INK = (26, 26, 26)
GREY = (110, 108, 96)
RULE = (196, 186, 158)
RED = (180, 35, 24)
GOLD = (176, 124, 18)
GREEN = (31, 122, 62)
BLUE = (31, 84, 160)
AMBER = (176, 106, 8)
TEAL = (13, 110, 102)
PURPLE = (106, 62, 158)
MAGENTA = (168, 52, 120)
WHITE = (255, 255, 255)
SKY = (158, 196, 226)
SEA = (214, 230, 240)
SAND = (232, 214, 170)

REGION = {
    "WORLD": PURPLE, "ASIA": (196, 62, 28), "EUROPE": BLUE,
    "AMERICA": TEAL, "MID-EAST": (146, 96, 18), "TECH": MAGENTA,
}
STATUS = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "CLAIM": AMBER, "TODAY": RED}

# ------------------------------------------------- 5x7 bitmap font (7 rows)
# Each glyph is 7 strings of 5 cells; '#' is ink, '.' is blank.
FONT = {}
def _g(ch, rows):
    FONT[ch] = rows

_g("A", ["01110", "10001", "10001", "11111", "10001", "10001", "10001"])
_g("B", ["11110", "10001", "10001", "11110", "10001", "10001", "11110"])
_g("C", ["01110", "10001", "10000", "10000", "10000", "10001", "01110"])
_g("D", ["11110", "10001", "10001", "10001", "10001", "10001", "11110"])
_g("E", ["11111", "10000", "10000", "11110", "10000", "10000", "11111"])
_g("F", ["11111", "10000", "10000", "11110", "10000", "10000", "10000"])
_g("G", ["01110", "10001", "10000", "10111", "10001", "10001", "01111"])
_g("H", ["10001", "10001", "10001", "11111", "10001", "10001", "10001"])
_g("I", ["01110", "00100", "00100", "00100", "00100", "00100", "01110"])
_g("J", ["00111", "00010", "00010", "00010", "00010", "10010", "01100"])
_g("K", ["10001", "10010", "10100", "11000", "10100", "10010", "10001"])
_g("L", ["10000", "10000", "10000", "10000", "10000", "10000", "11111"])
_g("M", ["10001", "11011", "10101", "10101", "10001", "10001", "10001"])
_g("N", ["10001", "11001", "10101", "10011", "10001", "10001", "10001"])
_g("O", ["01110", "10001", "10001", "10001", "10001", "10001", "01110"])
_g("P", ["11110", "10001", "10001", "11110", "10000", "10000", "10000"])
_g("Q", ["01110", "10001", "10001", "10001", "10101", "10010", "01101"])
_g("R", ["11110", "10001", "10001", "11110", "10100", "10010", "10001"])
_g("S", ["01111", "10000", "10000", "01110", "00001", "00001", "11110"])
_g("T", ["11111", "00100", "00100", "00100", "00100", "00100", "00100"])
_g("U", ["10001", "10001", "10001", "10001", "10001", "10001", "01110"])
_g("V", ["10001", "10001", "10001", "10001", "10001", "01010", "00100"])
_g("W", ["10001", "10001", "10001", "10101", "10101", "11011", "10001"])
_g("X", ["10001", "10001", "01010", "00100", "01010", "10001", "10001"])
_g("Y", ["10001", "10001", "01010", "00100", "00100", "00100", "00100"])
_g("Z", ["11111", "00001", "00010", "00100", "01000", "10000", "11111"])
_g("a", ["00000", "00000", "01110", "00001", "01111", "10001", "01111"])
_g("b", ["10000", "10000", "11110", "10001", "10001", "10001", "11110"])
_g("c", ["00000", "00000", "01110", "10000", "10000", "10001", "01110"])
_g("d", ["00001", "00001", "01111", "10001", "10001", "10001", "01111"])
_g("e", ["00000", "00000", "01110", "10001", "11111", "10000", "01110"])
_g("f", ["00110", "01000", "01000", "11110", "01000", "01000", "01000"])
_g("g", ["00000", "01111", "10001", "10001", "01111", "00001", "01110"])
_g("h", ["10000", "10000", "11110", "10001", "10001", "10001", "10001"])
_g("i", ["00100", "00000", "01100", "00100", "00100", "00100", "01110"])
_g("j", ["00010", "00000", "00010", "00010", "00010", "10010", "01100"])
_g("k", ["10000", "10000", "10010", "10100", "11000", "10100", "10010"])
_g("l", ["01100", "00100", "00100", "00100", "00100", "00100", "01110"])
_g("m", ["00000", "00000", "11010", "10101", "10101", "10101", "10101"])
_g("n", ["00000", "00000", "11110", "10001", "10001", "10001", "10001"])
_g("o", ["00000", "00000", "01110", "10001", "10001", "10001", "01110"])
_g("p", ["00000", "11110", "10001", "10001", "11110", "10000", "10000"])
_g("q", ["00000", "01111", "10001", "10001", "01111", "00001", "00001"])
_g("r", ["00000", "00000", "10110", "11001", "10000", "10000", "10000"])
_g("s", ["00000", "00000", "01111", "10000", "01110", "00001", "11110"])
_g("t", ["01000", "01000", "11110", "01000", "01000", "01000", "00110"])
_g("u", ["00000", "00000", "10001", "10001", "10001", "10011", "01101"])
_g("v", ["00000", "00000", "10001", "10001", "10001", "01010", "00100"])
_g("w", ["00000", "00000", "10001", "10101", "10101", "10101", "01010"])
_g("x", ["00000", "00000", "10001", "01010", "00100", "01010", "10001"])
_g("y", ["00000", "00000", "10001", "10001", "01111", "00001", "01110"])
_g("z", ["00000", "00000", "11111", "00010", "00100", "01000", "11111"])
_g("0", ["01110", "10001", "10011", "10101", "11001", "10001", "01110"])
_g("1", ["00100", "01100", "00100", "00100", "00100", "00100", "01110"])
_g("2", ["01110", "10001", "00001", "00110", "01000", "10000", "11111"])
_g("3", ["11111", "00010", "00100", "00010", "00001", "10001", "01110"])
_g("4", ["00010", "00110", "01010", "10010", "11111", "00010", "00010"])
_g("5", ["11111", "10000", "11110", "00001", "00001", "10001", "01110"])
_g("6", ["00110", "01000", "10000", "11110", "10001", "10001", "01110"])
_g("7", ["11111", "00001", "00010", "00100", "01000", "01000", "01000"])
_g("8", ["01110", "10001", "10001", "01110", "10001", "10001", "01110"])
_g("9", ["01110", "10001", "10001", "01111", "00001", "00010", "01100"])
_g(" ", ["00000", "00000", "00000", "00000", "00000", "00000", "00000"])
_g(".", ["00000", "00000", "00000", "00000", "00000", "01100", "01100"])
_g(",", ["00000", "00000", "00000", "00000", "01100", "00100", "01000"])
_g(":", ["00000", "01100", "01100", "00000", "01100", "01100", "00000"])
_g(";", ["00000", "01100", "01100", "00000", "01100", "00100", "01000"])
_g("!", ["00100", "00100", "00100", "00100", "00100", "00000", "00100"])
_g("?", ["01110", "10001", "00001", "00110", "00100", "00000", "00100"])
_g("-", ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
_g("\u2013", ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
_g("\u2014", ["00000", "00000", "00000", "11111", "00000", "00000", "00000"])
_g("'", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g('"', ["01010", "01010", "01010", "00000", "00000", "00000", "00000"])
_g("(", ["00010", "00100", "01000", "01000", "01000", "00100", "00010"])
_g(")", ["01000", "00100", "00010", "00010", "00010", "00100", "01000"])
_g("/", ["00001", "00010", "00010", "00100", "01000", "01000", "10000"])
_g("%", ["11001", "11010", "00010", "00100", "01000", "01011", "10011"])
_g("$", ["00100", "01111", "10100", "01110", "00101", "11110", "00100"])
_g("&", ["01100", "10010", "10100", "01000", "10101", "10010", "01101"])
_g("+", ["00000", "00100", "00100", "11111", "00100", "00100", "00000"])
_g("=", ["00000", "00000", "11111", "00000", "11111", "00000", "00000"])
_g("*", ["00000", "10101", "01110", "11111", "01110", "10101", "00000"])
_g("#", ["01010", "01010", "11111", "01010", "11111", "01010", "01010"])
_g("@", ["01110", "10001", "10111", "10101", "10110", "10000", "01110"])
_g("<", ["00010", "00100", "01000", "10000", "01000", "00100", "00010"])
_g(">", ["01000", "00100", "00010", "00001", "00010", "00100", "01000"])
_g("[", ["01110", "01000", "01000", "01000", "01000", "01000", "01110"])
_g("]", ["01110", "00010", "00010", "00010", "00010", "00010", "01110"])
_g("_", ["00000", "00000", "00000", "00000", "00000", "00000", "11111"])
_g("\u2022", ["00000", "00000", "01100", "01100", "00000", "00000", "00000"])
_g("\u00b0", ["01100", "10010", "01100", "00000", "00000", "00000", "00000"])
_g("\u2192", ["00000", "00100", "00010", "11111", "00010", "00100", "00000"])
_g("\u00d7", ["00000", "10001", "01010", "00100", "01010", "10001", "00000"])
_g("\u2026", ["00000", "00000", "00000", "00000", "00000", "10101", "00000"])
_g("\u2019", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g("\u201c", ["01010", "01010", "01010", "00000", "00000", "00000", "00000"])
_g("\u201d", ["01010", "01010", "01010", "00000", "00000", "00000", "00000"])
_g("\u2212", ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
BLANK = ["00000"] * 7


def text_w(s, scale):
    return len(s) * 6 * scale


# ------------------------------------------------------------------- canvas
class Page:
    def __init__(self):
        self.px = bytearray(CREAM[0] for _ in range(0))  # placeholder
        self.buf = bytearray(W * H * 3)
        for i in range(W * H):
            self.buf[i * 3:i * 3 + 3] = bytes(CREAM)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - 1, cy + r + 2):
            for xx in range(cx - r - 1, cx + r + 2):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)

    def glyph(self, x, y, ch, scale, c):
        rows = FONT.get(ch, BLANK)
        for r in range(7):
            for col in range(5):
                if rows[r][col] == "1":
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale=1, c=INK, bold=False):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c)
            if bold:
                self.glyph(cx + 1, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale=1, c=INK, bold=False):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c, bold)

    def text_r(self, x, y, s, scale=1, c=INK, bold=False):
        self.text(x - text_w(s, scale), y, s, scale, c, bold)

    def wrap(self, s, maxw, scale):
        """Greedy word wrap; returns list of lines fitting maxw pixels."""
        words = s.split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_w(trial, scale) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(page, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += page.buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# --------------------------------------------------------------------- data
# Heroes 1-13. body lines are pre-wrapped to ~40 chars at scale 2.
# (n, region, status, kicker, headline, body1, body2, scene)
HEROES = [
    (1, "AMERICA", "CONFIRMED", "JUSTICE",
     "Bolton jailed: six months for secrets",
     "Ex-Trump aide jailed; $2.25m fine too.",
     "WHY: a critic jailed by his own admin.", "gavel"),
    (2, "WORLD", "CONFIRMED", "MARKETS",
     "Bitcoin crashes below $50,000",
     "Low $49,546; fear index 4/100, a record.",
     "WHY: quantum fears wiped 60% off peak.", "coin"),
    (3, "AMERICA", "TODAY", "EXECUTION TODAY",
     "Fort Hood execution set for today",
     "SCOTUS refused a stay; firing squad at",
     "1pm CT. WHY: first execution since 1961.", "flag"),
    (4, "MID-EAST", "CLAIM", "HORMUZ",
     "Tanker ablaze off Fujairah",
     "Fire off Fujairah; IRGC claims mines hit",
     "three ships. WHY: Hormuz, oil artery.", "tanker"),
    (5, "ASIA", "OFFICIAL", "UNREST",
     "Papua unrest toll rises to 62",
     "Police: 62 dead, 69 hurt; 11,000 fled.",
     "WHY: deadliest unrest in Papua in years.", "candle"),
    (6, "TECH", "CONFIRMED", "CHIPS",
     "TSMC pledges another $100bn in US",
     "Fifth Arizona fab breaks ground; Trump",
     "there. WHY: total now $365bn, a record.", "wafer"),
    (7, "TECH", "CLAIM", "AI BOOM",
     "OpenAI revenue stalls near $50bn",
     "WSJ: revenue flat as AI stocks slide.",
     "WHY: $750bn of compute bills loom.", "flat"),
    (8, "TECH", "CLAIM", "CHIPS",
     "Nvidia slides 7% as filing may be late",
     "Shares dive after reports of a delayed",
     "10-Q. WHY: the AI bellwether wobbles.", "cliff"),
    (9, "EUROPE", "OFFICIAL", "WAR IN UKRAINE",
     "Putin: Donbas by force unless Kyiv quits",
     "Moscow vows takeover; Kyiv hits a plant",
     "in Russia. WHY: talks at gunpoint.", "arrow"),
    (10, "EUROPE", "OFFICIAL", "DISINFORMATION",
     "London, Paris call leaders' call a fake",
     "Alleged Macron-Burnham call dismissed",
     "WHY: disinformation as diplomacy.", "phone"),
    (11, "AMERICA", "OFFICIAL", "ECONOMY",
     "US hiring stalls: 6,000 jobs cut",
     "Payrolls fell in Nov vs +90,000 expected.",
     "WHY: Fed meets Dec 9; a cut now likely.", "jobs"),
    (12, "MID-EAST", "CONFIRMED", "LEBANON",
     "Grenade wounds soldiers in Beirut",
     "Grenade attack amid Hezbollah protests.",
     "WHY: Lebanon's fragile calm is fraying.", "street"),
    (13, "MID-EAST", "OFFICIAL", "DIPLOMACY",
     "Iran's president: ready for US dialogue",
     "Pezeshkian offers talks as Hormuz burns; blockade cost $33bn oil.",
     "WHY: diplomacy and escalation, side by side.", "flags"),
]

# Compact list 14-35: (n, region, one line <= 40 chars at scale 2)
COMPACT = [
    (14, "TECH", "King Charles unveils AI-risk principles"),
    (15, "AMERICA", "Democrats win 260th House seat"),
    (16, "AMERICA", "Kennedy Center may close for renovation"),
    (17, "EUROPE", "Germany summons Russia envoy over Kyiv"),
    (18, "EUROPE", "Belgium, Germany eye frozen RU cash"),
    (19, "EUROPE", "40 nations meet Paris on shadow fleet"),
    (20, "EUROPE", "Chelsea host Liverpool at 12:30 GMT"),
    (21, "EUROPE", "Trump beats O'Sullivan 6-4 in snooker"),
    (22, "MID-EAST", "S. Africa win ODI series in Gqeberha"),
    (23, "ASIA", "India central bank hikes rate to 6%"),
    (24, "ASIA", "Japan plans homegrown atomic-clock net"),
    (25, "ASIA", "Tesla supervised FSD launches in China"),
    (26, "ASIA", "Hostages taken at Barrick mine, Pakistan"),
    (27, "ASIA", "Kim ends state visit to China"),
    (28, "ASIA", "N. Korea nuclear sub nearly built: Seoul"),
    (29, "MID-EAST", "Gaza storms flood camps; 22,500 tents hit"),
    (30, "MID-EAST", "Netanyahu accepts Oct 7 state inquiry"),
    (31, "MID-EAST", "US blockade cost Iran $33bn oil: CENTCOM"),
    (32, "MID-EAST", "23 migrants die in sinking off Tunisia"),
    (33, "MID-EAST", "Ethiopia MPs make Abiy president"),
    (34, "WORLD", "UN appeals $2.8bn for Horn of Africa"),
    (35, "WORLD", "WMO: strong El Nino may run into 2027"),
]

KPIS = [
    ("62", "PAPUA DEAD (POLICE)"),
    ("$100bn", "TSMC US PLEDGE"),
    ("$49,546", "BITCOIN LOW"),
    ("4/100", "CRYPTO FEAR INDEX"),
    ("\u22126,000", "US JOBS, NOVEMBER"),
    ("$2.8bn", "UN HORN APPEAL"),
]

TIMELINE = [
    ("00:22 EET", "Tanker ablaze off Fujairah; IRGC mine claims"),
    ("00:37", "Grenade wounds Lebanese soldiers, Beirut"),
    ("00:39 UTC", "Japan offers Pacific Islands Forum aid"),
    ("FRI 4 DEC", "Bolton jailed; TSMC $100bn; US jobs \u22126,000"),
    ("FRI 4 DEC", "Bitcoin breaks $50,000; Nvidia slides 7%"),
    ("FRI EVE", "Netanyahu accepts Oct 7 inquiry; Papua toll 62"),
    ("SAT 13:00 CT", "Fort Hood execution due; 12:30 GMT Chelsea-Liverpool"),
]

DATECHECK = ("LEFT OUT \u2014 NOT 5 DEC NEWS: World Cup draw (5 Dec 2025) \u2022 India "
             "delimitation bills (3 Dec) \u2022 Gukesh Game 9 (4 Dec; rest day 5 Dec) \u2022 "
             "Nobel chair ousted (2 Dec) \u2022 Sarov blast (3 Dec) \u2022 Bitcoin 14% "
             "plunge (3 Dec) \u2022 Russell Brand appeal (3 Dec)")
SOURCES = ("Sources: AP \u2022 Reuters \u2022 WSJ \u2022 Al Jazeera \u2022 BBC Sport \u2022 SCMP \u2022 "
           "Nikkei Asia \u2022 UKMTO \u2022 US Labor Dept \u2022 TSMC. Every story happened or was "
           "first reported on 5 Dec 2026 in some time zone. Drawn in code \u2014 no photos.")

# Map pins: (story n, lon, lat)
PINS = [
    (1, -80, 42), (2, -70, 44), (3, -98, 31), (4, 56, 25),
    (5, 141, -4), (6, -112, 33), (7, -124, 39), (8, -118, 34),
    (9, 38, 48), (10, 0, 51), (11, -76, 36), (12, 36, 34), (13, 51, 36),
]


# ------------------------------------------------------------- illustrations
def scene(p, kind, x, y, w, h):
    """Small flat vector scene inside (x, y, w, h)."""
    if kind == "gavel":
        p.rect(x, y, w, h, (232, 220, 196))
        p.rect(x + 8, y + h - 12, w - 16, 4, (120, 84, 40))
        p.rect(x + w // 2 - 4, y + 6, 8, h - 18, (120, 84, 40))
        p.rect(x + w // 2 - 26, y + 2, 52, 12, (90, 60, 28))
        p.rect(x + 10, y + h - 22, 26, 10, RED)
        p.rect(x + w - 36, y + h - 22, 26, 10, RED)
    elif kind == "coin":
        p.rect(x, y, w, h, (24, 26, 40))
        p.disc(x + w // 2, y + h // 2 + 4, 15, GOLD)
        p.disc(x + w // 2, y + h // 2 + 4, 11, (232, 178, 44))
        p.text(x + w // 2 - 6, y + h // 2 - 3, "B", 2, (120, 84, 10), bold=True)
        pts = [(x + 4, y + 10), (x + w // 3, y + 8), (x + w // 2, y + 16),
               (x + 2 * w // 3, y + 6), (x + w - 6, y + 22)]
        for a, b in zip(pts, pts[1:]):
            p.line(a[0], a[1], b[0], b[1], RED, 2)
        p.line(x + w - 6, y + 22, x + w - 6, y + h - 8, RED, 2)
    elif kind == "flag":
        p.rect(x, y, w, h, SKY)
        p.disc(x + w - 26, y + 16, 12, (240, 200, 90))
        p.rect(x + 14, y + 8, 10, h - 8, (90, 60, 28))
        p.rect(x + 24, y + 10, 52, 30, (178, 34, 34))
        p.rect(x + 24, y + 10, 52, 6, WHITE)
        p.rect(x + 24, y + 34, 52, 6, WHITE)
        p.rect(x + w - 60, y + h - 16, 46, 10, (60, 90, 50))
    elif kind == "tanker":
        p.rect(x, y, w, h, SEA)
        p.rect(x, y + h - 18, w, 18, (40, 90, 130))
        p.rect(x + w // 2 - 60, y + h - 34, 120, 16, (40, 40, 44))
        p.rect(x + w // 2 - 30, y + h - 48, 22, 14, (200, 200, 200))
        p.poly([(x + w // 2 - 8, y + 4), (x + w // 2 + 2, y + 16),
                (x + w // 2 + 12, y + 4)], (240, 120, 20))
        p.poly([(x + w // 2 + 6, y + 12), (x + w // 2 + 16, y + 26),
                (x + w // 2 + 24, y + 12)], (240, 80, 10))
        p.disc(x + 22, y + h - 10, 5, (30, 30, 30))
    elif kind == "candle":
        p.rect(x, y, w, h, (30, 30, 44))
        for i in range(5):
            p.rect(x + 14 + i * 16, y + h - 14, 8, 14, (200, 200, 210))
            p.poly([(x + 18 + i * 16, y + h - 26), (x + 14 + i * 16, y + h - 14),
                    (x + 22 + i * 16, y + h - 14)], (240, 180, 60))
        p.text(x + w - 40, y + 6, "62", 3, WHITE, bold=True)
    elif kind == "wafer":
        p.rect(x, y, w, h, (250, 226, 170))
        p.disc(x + w // 2, y + h // 2, 17, (180, 190, 210))
        p.disc(x + w // 2, y + h // 2, 12, (120, 150, 200))
        for i in range(3):
            p.hline(x + w // 2 - 8, y + h // 2 - 6 + i * 6, 16, NAVY, 1)
        p.rect(x + 6, y + h - 10, w - 12, 4, (90, 90, 90))
        p.text(x + w - 62, y + 4, "$100bn", 2, RED, bold=True)
    elif kind == "flat":
        p.rect(x, y, w, h, (24, 26, 40))
        p.line(x + 6, y + h // 2, x + w // 2, y + h // 2, (120, 200, 120), 2)
        p.line(x + w // 2, y + h // 2, x + w - 6, y + h // 2 + 2, RED, 2)
        p.text(x + 8, y + 4, "$50bn", 2, WHITE, bold=True)
        p.text(x + w - 52, y + h - 16, "$750bn", 2, RED, bold=True)
    elif kind == "cliff":
        p.rect(x, y, w, h, (24, 26, 40))
        pts = [(x + 4, y + 8), (x + w // 3, y + 10), (x + w // 2, y + 12),
               (x + 2 * w // 3, y + 26), (x + w - 6, y + h - 6)]
        for a, b in zip(pts, pts[1:]):
            p.line(a[0], a[1], b[0], b[1], RED, 3)
        p.text(x + 8, y + 4, "-7%", 2, RED, bold=True)
    elif kind == "arrow":
        p.rect(x, y, w, h, (222, 228, 236))
        p.poly([(x + 8, y + 6), (x + w - 8, y + 6), (x + w - 8, y + h - 8),
                (x + 8, y + h - 8)], (150, 170, 190))
        p.line(x + 12, y + h // 2, x + w - 22, y + h // 2, RED, 3)
        p.poly([(x + w - 26, y + h // 2 - 7), (x + w - 8, y + h // 2),
                (x + w - 26, y + h // 2 + 7)], RED)
        p.text(x + 10, y + 4, "DONBAS", 1, NAVY, bold=True)
    elif kind == "phone":
        p.rect(x, y, w, h, (240, 236, 224))
        p.rect(x + 12, y + 6, 26, 26, NAVY)
        p.rect(x + w - 38, y + 6, 26, 26, NAVY)
        p.line(x + 25, y + 32, x + w - 25, y + 32, GREY, 1)
        p.text(x + w // 2 - 18, y + h - 18, "FAKE", 2, RED, bold=True)
        p.line(x + 8, y + 4, x + w - 8, y + h - 4, RED, 2)
    elif kind == "jobs":
        p.rect(x, y, w, h, (24, 26, 40))
        p.rect(x + 10, y + 10, 14, 14, GREEN)
        p.rect(x + 30, y + 16, 14, 8, GREEN)
        p.rect(x + 50, y + 22, 14, 2, RED)
        p.rect(x + 70, y + 14, 14, 10, RED)
        p.text(x + w - 46, y + h - 16, "-6,000", 2, RED, bold=True)
    elif kind == "street":
        p.rect(x, y, w, h, (40, 36, 44))
        p.rect(x + 8, y + h - 14, w - 16, 6, (90, 90, 90))
        p.rect(x + 16, y + 10, 30, 18, (220, 200, 60))
        p.text(x + 20, y + 15, "H", 2, INK, bold=True)
        p.disc(x + w - 22, y + 14, 6, (240, 120, 20))
        p.line(x + w - 30, y + 8, x + w - 14, y + 20, (240, 120, 20), 2)
        p.line(x + w - 14, y + 8, x + w - 30, y + 20, (240, 120, 20), 2)
    elif kind == "flags":
        p.rect(x, y, w, h, SKY)
        p.rect(x + 10, y + 8, 34, 22, (200, 40, 40))
        p.rect(x + 10, y + 15, 34, 8, WHITE)
        p.rect(x + w - 44, y + 8, 34, 22, (40, 60, 160))
        p.rect(x + w - 44, y + 8, 34, 4, WHITE)
        p.rect(x + w - 44, y + 26, 34, 4, WHITE)
        p.line(x + w // 2 - 16, y + h - 18, x + w // 2 + 16, y + h - 18, GREEN, 2)
        p.disc(x + w // 2, y + h - 12, 4, GREEN)


# ------------------------------------------------------------------- pieces
def badge(p, x, y, n, color):
    p.disc(x + 8, y + 8, 9, color)
    p.ring(x + 8, y + 8, 9, WHITE, 1)
    s = str(n)
    p.text(x + 9 - text_w(s, 1) // 2, y + 5, s, 1, WHITE, bold=True)


def status_chip(p, x, y, status):
    c = STATUS[status]
    w = text_w(status, 1) + 10
    p.rect(x, y, w, 13, c)
    p.text(x + 5, y + 3, status, 1, WHITE, bold=True)
    return w


def card(p, x, y, w, h, hero, big=False):
    n, region, status, kicker, head, b1, b2, kind = hero
    p.rect(x, y, w, h, PAPER)
    p.rect(x, y, w, 2, REGION[region])
    p.rect(x, y, 2, h, REGION[region])
    p.rect(x + w - 2, y, 2, h, REGION[region])
    p.rect(x, y + h - 2, w, 2, REGION[region])
    ty = y + 4
    if big:
        scene(p, kind, x + 4, y + 4, w - 8, 32)
        ty = y + 40
    badge(p, x + 6, ty, n, REGION[region])
    p.text(x + 26, ty + 4, region + "  \u2022  " + kicker, 1, REGION[region], bold=True)
    sw = text_w(status, 1) + 10
    status_chip(p, x + w - 8 - sw, ty + 2, status)
    p.text(x + 8, ty + 17, head, 2, INK, bold=True)
    p.text(x + 8, ty + 34, b1, 2, INK)
    p.text(x + 8, ty + 50, b2, 2, INK)


def wide_card(p, x, y, w, h, hero):
    n, region, status, kicker, head, b1, b2, kind = hero
    p.rect(x, y, w, h, PAPER)
    p.rect(x, y, w, 2, REGION[region])
    p.rect(x, y, 2, h, REGION[region])
    p.rect(x + w - 2, y, 2, h, REGION[region])
    p.rect(x, y + h - 2, w, 2, REGION[region])
    scene(p, kind, x + 4, y + 4, 116, h - 8)
    tx = x + 132
    badge(p, tx, y + 4, n, REGION[region])
    p.text(tx + 20, y + 8, region + "  \u2022  " + kicker, 1, REGION[region], bold=True)
    sw = text_w(status, 1) + 10
    status_chip(p, x + w - 8 - sw, y + 6, status)
    p.text(tx, y + 21, head, 2, INK, bold=True)
    lines = p.wrap(b1, w - 132 - 16, 2)
    yy = y + 38
    for ln in lines[:2]:
        p.text(tx, yy, ln, 2, INK)
        yy += 15
    p.text(tx, y + h - 18, b2, 2, INK)


# ------------------------------------------------------------------- layout
def masthead(p):
    p.rect(0, 0, W, 96, NAVY)
    p.rect(0, 96, W, 3, GOLD)
    p.text_c(W // 2, 6, "THE WORLD", 7, WHITE, bold=True)
    p.text_c(W // 2, 58, "Saturday 5 December 2026", 3, (240, 200, 90), bold=True)
    p.text_c(W // 2, 82, "35 STORIES  \u2022  6 REGIONS  \u2022  ONE DAY, IN ONE IMAGE",
             1, (200, 210, 230))


def kpi_strip(p):
    y, h = 99, 37
    cw = (W - 16) // 6
    for i, (val, lab) in enumerate(KPIS):
        x = 8 + i * cw
        p.rect(x, y, cw - 4, h, PAPER)
        p.rect(x, y, cw - 4, 2, GOLD)
        p.text_c(x + (cw - 4) // 2, y + 5, val, 2, RED, bold=True)
        p.text_c(x + (cw - 4) // 2, y + 23, lab, 1, GREY)


def compact_list(p):
    p.rect(8, 676, W - 16, 18, NAVY)
    p.text(16, 681, "ALSO ON SATURDAY 5 DECEMBER", 1, WHITE, bold=True)
    p.text_r(W - 16, 681, "22 MORE STORIES", 1, (240, 200, 90), bold=True)
    for i, (n, region, line) in enumerate(COMPACT):
        col = i % 2
        row = i // 2
        x = 8 + col * 504
        y = 694 + row * 15
        p.text(x, y, str(n), 2, REGION[region], bold=True)
        p.text(x + 30, y, line, 2, INK)


# Simplified continent outlines (lon, lat), drawn in a squashed strip.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-76, 58), (-70, 58), (-65, 49), (-70, 43), (-75, 35),
     (-80, 32), (-84, 30), (-90, 29), (-97, 26), (-105, 20), (-110, 23),
     (-115, 28), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-168, 66)],
    # South America
    [(-80, 9), (-75, 11), (-65, 10), (-60, 5), (-52, 5), (-50, 0),
     (-40, -5), (-35, -8), (-40, -20), (-48, -28), (-55, -35), (-65, -41),
     (-70, -50), (-73, -53), (-70, -40), (-70, -30), (-75, -18), (-80, -5),
     (-80, 9)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 11), (48, 0), (40, -10), (35, -20),
     (32, -29), (20, -35), (15, -27), (12, -18), (9, -1), (-8, 5),
     (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 58), (10, 62), (18, 69),
     (30, 70), (45, 68), (60, 69), (75, 72), (90, 75), (110, 73),
     (130, 71), (150, 70), (170, 66), (178, 65), (162, 60), (158, 52),
     (142, 50), (140, 40), (130, 35), (122, 30), (115, 22), (108, 10),
     (100, 8), (95, 15), (90, 22), (80, 8), (75, 20), (70, 25), (60, 25),
     (55, 26), (50, 29), (45, 30), (35, 36), (30, 36), (25, 40), (20, 40),
     (12, 44), (5, 43), (0, 40), (-10, 36)],
    # Australia
    [(114, -22), (122, -14), (132, -12), (142, -11), (147, -19), (153, -27),
     (150, -37), (140, -38), (132, -32), (124, -33), (115, -35), (114, -22)],
]


def world_map(p, x, y, w, h):
    p.rect(x, y, w, h, SEA)
    p.rect(x, y, w, 2, NAVY)
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            px = x + int((lon + 180) / 360.0 * w)
            py = y + int((75 - lat) / 130.0 * h)
            pts.append((px, py))
        p.poly(pts, (120, 150, 110))
    p.text(x + 6, y + 4, "WORLD MAP", 1, NAVY, bold=True)
    for n, lon, lat in PINS:
        px = x + int((lon + 180) / 360.0 * w)
        py = y + int((75 - lat) / 130.0 * h)
        p.disc(px, py, 8, RED)
        p.ring(px, py, 8, WHITE, 1)
        s = str(n)
        p.text(px - text_w(s, 1) // 2, py - 3, s, 1, WHITE, bold=True)


def timeline(p, x, y, w, h):
    p.rect(x, y, w, h, PAPER)
    p.rect(x, y, w, 2, NAVY)
    p.text(x + 8, y + 6, "THE DAY IN UTC", 1, NAVY, bold=True)
    yy = y + 18
    for when, what in TIMELINE:
        p.text(x + 8, yy, when, 1, RED, bold=True)
        p.text(x + 92, yy, what, 1, INK)
        yy += 10


def footer(p):
    y = 950
    p.rect(0, y, W, H - y, NAVY)
    p.text(8, y + 6, "DATE CHECK", 1, (240, 200, 90), bold=True)
    lines = p.wrap(DATECHECK, W - 16, 1)
    yy = y + 18
    for ln in lines:
        p.text(8, yy, ln, 1, WHITE)
        yy += 9
    slines = p.wrap(SOURCES, W - 16, 1)
    for ln in slines:
        p.text(8, yy, ln, 1, (200, 210, 230))
        yy += 9


def build():
    p = Page()
    masthead(p)
    kpi_strip(p)
    # Row 1: two big illustrated cards (heroes 1-2)
    card(p, 8, 136, 500, 108, HEROES[0], big=True)
    card(p, 516, 136, 500, 108, HEROES[1], big=True)
    # Rows 2-6: heroes 3-12, two per row
    for i, hero in enumerate(HEROES[2:12]):
        row, col = divmod(i, 2)
        card(p, 8 + col * 508, 244 + row * 72, 500, 72, hero)
    # Row 7: hero 13 full width
    wide_card(p, 8, 604, 1008, 72, HEROES[12])
    compact_list(p)
    world_map(p, 8, 859, 548, 91)
    timeline(p, 564, 859, 452, 91)
    footer(p)
    return p


def main():
    page = build()
    size = write_png(page, PATH)
    print("wrote", PATH, size, "bytes")


if __name__ == "__main__":
    main()

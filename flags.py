#!/usr/bin/env python3
"""Size-aware national flags for the World Cup 2026 Pixoo display.

Each flag is a function taking a Canvas; everything is drawn in fractional
coordinates so it renders crisply at 16x16 (or 32/64 if you upgrade).
The color LAYOUT carries recognition at low resolution; emblems are
simplified to a clear silhouette.
"""

import math
from PIL import Image, ImageDraw

# palette
RED = (221, 17, 17)
DKRED = (140, 0, 0)
MAROON = (120, 0, 36)
WHITE = (240, 240, 240)
BLUE = (0, 56, 168)
NAVY = (0, 30, 95)
ROYAL = (0, 82, 204)
SKY = (110, 180, 235)
GREEN = (0, 130, 55)
DKGREEN = (0, 85, 40)
YELLOW = (255, 210, 0)
GOLD = (235, 180, 0)
BLACK = (18, 18, 18)
ORANGE = (255, 110, 0)
BROWN = (120, 70, 20)


class Canvas:
    def __init__(self, size=16, bg=BLACK):
        self.s = size
        self.img = Image.new("RGB", (size, size), bg)
        self.d = ImageDraw.Draw(self.img)

    def _p(self, f):
        return f * (self.s - 1)

    def fill(self, c):
        self.d.rectangle([0, 0, self.s, self.s], fill=c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle([self._p(x0), self._p(y0), self._p(x1), self._p(y1)],
                         fill=c)

    def hbands(self, parts):
        tot = sum(w for _, w in parts)
        y = 0
        for i, (c, w) in enumerate(parts):
            h = self.s - y if i == len(parts) - 1 else round(self.s * w / tot)
            self.d.rectangle([0, y, self.s, y + h], fill=c)
            y += h

    def vbands(self, parts):
        tot = sum(w for _, w in parts)
        x = 0
        for i, (c, w) in enumerate(parts):
            w_ = self.s - x if i == len(parts) - 1 else round(self.s * w / tot)
            self.d.rectangle([x, 0, x + w_, self.s], fill=c)
            x += w_

    def plus_cross(self, c, t=0.28):
        th = self.s * t
        m = (self.s - th) / 2
        self.d.rectangle([m, self.s * 0.08, m + th, self.s * 0.92], fill=c)
        self.d.rectangle([self.s * 0.08, m, self.s * 0.92, m + th], fill=c)

    def edge_cross(self, c, t=0.22, ox=0.0):
        th = self.s * t
        cx = (self.s - th) / 2 + self.s * ox
        cy = (self.s - th) / 2
        self.d.rectangle([cx, 0, cx + th, self.s], fill=c)
        self.d.rectangle([0, cy, self.s, cy + th], fill=c)

    def nordic(self, c, inner=None, t=0.22, ox=-0.12):
        self.edge_cross(c, t, ox)
        if inner:
            th = self.s * t
            cx = (self.s - th) / 2 + self.s * ox
            cy = (self.s - th) / 2
            it = th * 0.4
            self.d.rectangle([cx + th / 2 - it / 2, 0,
                              cx + th / 2 + it / 2, self.s], fill=inner)
            self.d.rectangle([0, cy + th / 2 - it / 2,
                              self.s, cy + th / 2 + it / 2], fill=inner)

    def saltire(self, c, t=0.16):
        th = max(1, self.s * t)
        for w in range(-int(th), int(th) + 1):
            self.d.line([(0, 0 + w), (self.s, self.s + w)], fill=c)
            self.d.line([(0, self.s + w), (self.s, 0 + w)], fill=c)

    def disc(self, cx, cy, r, c):
        x, y, rr = self._p(cx), self._p(cy), self.s * r
        self.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c)

    def ring(self, cx, cy, r, c, w=None):
        x, y, rr = self._p(cx), self._p(cy), self.s * r
        self.d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=c,
                       width=max(1, int((w or 0.06) * self.s)))

    def _poly(self, pts, c):
        self.d.polygon([(self._p(px), self._p(py)) for px, py in pts], fill=c)

    def diamond(self, cx, cy, r, c):
        self._poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], c)

    def triangle_hoist(self, c, depth=0.5):
        self._poly([(0, 0), (depth, 0.5), (0, 1)], c)

    def star(self, cx, cy, r, c, pts=5, rot=-math.pi / 2):
        pp = []
        for i in range(pts * 2):
            rad = r if i % 2 == 0 else r * 0.42
            a = rot + i * math.pi / pts
            pp.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self._poly(pp, c)

    def crescent(self, cx, cy, r, c, bg):
        self.disc(cx, cy, r, c)
        self.disc(cx + r * 0.45, cy, r * 0.85, bg)


# ----------------------------------------------------------- flags

def germany(c): c.hbands([(BLACK, 1), (RED, 1), (GOLD, 1)])
def france(c): c.vbands([(NAVY, 1), (WHITE, 1), (RED, 1)])
def netherlands(c): c.hbands([(RED, 1), (WHITE, 1), (BLUE, 1)])
def belgium(c): c.vbands([(BLACK, 1), (YELLOW, 1), (RED, 1)])
def italy(c): c.vbands([(GREEN, 1), (WHITE, 1), (RED, 1)])
def ivory_coast(c): c.vbands([(ORANGE, 1), (WHITE, 1), (GREEN, 1)])
def austria(c): c.hbands([(RED, 1), (WHITE, 1), (RED, 1)])
def colombia(c): c.hbands([(YELLOW, 2), (BLUE, 1), (RED, 1)])
def ecuador(c): c.hbands([(YELLOW, 2), (BLUE, 1), (RED, 1)]); c.disc(0.5, 0.5, 0.08, BLUE)


def argentina(c):
    c.hbands([(SKY, 1), (WHITE, 1), (SKY, 1)])
    c.star(0.5, 0.5, 0.14, GOLD, pts=8, rot=0)


def england(c): c.fill(WHITE); c.edge_cross(RED, 0.18)
def switzerland(c): c.fill(RED); c.plus_cross(WHITE, 0.26)
def scotland(c): c.fill(NAVY); c.saltire(WHITE, 0.12)
def sweden(c): c.fill(BLUE); c.nordic(YELLOW)
def norway(c): c.fill(RED); c.nordic(WHITE, inner=NAVY)
def japan(c): c.fill(WHITE); c.disc(0.5, 0.5, 0.22, RED)


def korea(c):
    c.fill(WHITE)
    c.disc(0.5, 0.5, 0.2, RED)
    c.d.rectangle([c._p(0.3), c._p(0.5), c._p(0.7), c._p(0.72)], fill=BLUE)
    c.disc(0.5, 0.5, 0.2, RED) if False else None
    c.disc(0.5, 0.4, 0.1, RED)
    c.disc(0.5, 0.6, 0.1, BLUE)


def spain(c):
    c.hbands([(RED, 1), (YELLOW, 2), (RED, 1)])
    c.rect(0.2, 0.4, 0.32, 0.6, DKRED)


def morocco(c): c.fill(RED); c.star(0.5, 0.5, 0.22, GREEN)
def senegal(c): c.vbands([(GREEN, 1), (YELLOW, 1), (RED, 1)]); c.star(0.5, 0.5, 0.13, GREEN)
def ghana(c): c.hbands([(RED, 1), (GOLD, 1), (GREEN, 1)]); c.star(0.5, 0.5, 0.13, BLACK)


def algeria(c):
    c.vbands([(GREEN, 1), (WHITE, 1)])
    c.crescent(0.56, 0.5, 0.18, RED, WHITE)
    c.star(0.72, 0.5, 0.1, RED)


def tunisia(c):
    c.fill(RED)
    c.disc(0.5, 0.5, 0.26, WHITE)
    c.crescent(0.52, 0.5, 0.16, RED, WHITE)
    c.star(0.6, 0.5, 0.08, RED)


def turkiye(c):
    c.fill(RED)
    c.crescent(0.42, 0.5, 0.2, WHITE, RED)
    c.star(0.62, 0.5, 0.1, WHITE)


def brazil(c):
    c.fill(GREEN)
    c.diamond(0.5, 0.5, 0.42, YELLOW)
    c.disc(0.5, 0.5, 0.16, BLUE)


def mexico(c):
    c.vbands([(DKGREEN, 1), (WHITE, 1), (RED, 1)])
    c.disc(0.5, 0.5, 0.09, BROWN)


def canada(c):
    c.vbands([(RED, 1), (WHITE, 2), (RED, 1)])
    pts = [(0.5, 0.2), (0.56, 0.4), (0.66, 0.36), (0.6, 0.5), (0.72, 0.56),
           (0.56, 0.58), (0.58, 0.74), (0.5, 0.64), (0.42, 0.74),
           (0.44, 0.58), (0.28, 0.56), (0.4, 0.5), (0.34, 0.36),
           (0.44, 0.4)]
    c._poly(pts, RED)


def usa(c):
    c.hbands([(RED, 1), (WHITE, 1), (RED, 1), (WHITE, 1), (RED, 1),
              (WHITE, 1), (RED, 1)])
    c.rect(0, 0, 0.42, 0.46, NAVY)
    for yi in range(3):
        for xi in range(4):
            c.disc(0.06 + xi * 0.11, 0.08 + yi * 0.16, 0.025, WHITE)


def australia(c):
    c.fill(NAVY)
    c.rect(0, 0, 0.42, 0.46, NAVY)
    c.edge_cross(WHITE, 0.05, ox=-0.29)
    c.star(0.7, 0.62, 0.1, WHITE)
    c.star(0.2, 0.78, 0.06, WHITE)


def new_zealand(c):
    c.fill(NAVY)
    c.edge_cross(WHITE, 0.05, ox=-0.29)
    for x, y in [(0.66, 0.34), (0.82, 0.5), (0.66, 0.7), (0.74, 0.52)]:
        c.star(x, y, 0.05, RED)


def uruguay(c):
    c.hbands([(WHITE, 1), (BLUE, 1), (WHITE, 1), (BLUE, 1), (WHITE, 1),
              (BLUE, 1), (WHITE, 1), (BLUE, 1), (WHITE, 1)])
    c.rect(0, 0, 0.44, 0.44, WHITE)
    c.star(0.22, 0.22, 0.12, GOLD, pts=8, rot=0)


def croatia(c):
    c.hbands([(RED, 1), (WHITE, 1), (BLUE, 1)])
    s = c.s
    for yi in range(3):
        for xi in range(5):
            col = RED if (xi + yi) % 2 == 0 else WHITE
            x = int(s * (0.32 + xi * 0.075))
            y = int(s * (0.4 + yi * 0.08))
            c.d.rectangle([x, y, x + max(1, s // 14), y + max(1, s // 14)],
                          fill=col)


def portugal(c):
    c.vbands([(DKGREEN, 2), (RED, 3)])
    c.disc(0.4, 0.5, 0.1, GOLD)
    c.disc(0.4, 0.5, 0.05, RED)


def qatar(c):
    c.fill(MAROON)
    c.rect(0, 0, 0.28, 1, WHITE)
    for i in range(0, c.s, max(2, c.s // 8)):
        c.d.polygon([(c._p(0.28), i), (c._p(0.36), i + c.s // 16),
                     (c._p(0.28), i + c.s // 8)], fill=WHITE)


def haiti(c):
    c.hbands([(NAVY, 1), (RED, 1)])
    c.rect(0.36, 0.36, 0.64, 0.64, WHITE)


def saudi(c):
    c.fill(GREEN)
    c.rect(0.15, 0.45, 0.85, 0.55, WHITE)
    c.rect(0.3, 0.3, 0.7, 0.42, WHITE)


def iran(c): c.hbands([(GREEN, 1), (WHITE, 1), (RED, 1)]); c.disc(0.5, 0.5, 0.05, RED)
def iraq(c): c.hbands([(RED, 1), (WHITE, 1), (BLACK, 1)]); c.rect(0.36, 0.46, 0.64, 0.54, GREEN)
def egypt(c): c.hbands([(RED, 1), (WHITE, 1), (BLACK, 1)]); c.star(0.5, 0.5, 0.1, GOLD)


def jordan(c):
    c.hbands([(BLACK, 1), (WHITE, 1), (GREEN, 1)])
    c.triangle_hoist(RED, 0.5)
    c.star(0.16, 0.5, 0.07, WHITE, pts=7)


def dr_congo(c):
    c.fill(ROYAL)
    c.d.line([(0, c.s), (c.s, 0)], fill=YELLOW, width=max(2, c.s // 8))
    c.d.line([(0, c.s), (c.s, 0)], fill=RED, width=max(1, c.s // 16))
    c.star(0.16, 0.16, 0.08, YELLOW)


def panama(c):
    c.fill(WHITE)
    c.rect(0.5, 0, 1, 0.5, RED)
    c.rect(0, 0.5, 0.5, 1, BLUE)
    c.star(0.25, 0.25, 0.1, BLUE)
    c.star(0.75, 0.75, 0.1, RED)


def uzbekistan(c):
    c.hbands([(ROYAL, 1), (WHITE, 1), (GREEN, 1)])
    c.crescent(0.2, 0.18, 0.08, WHITE, ROYAL)


def czechia(c):
    c.hbands([(WHITE, 1), (RED, 1)])
    c.triangle_hoist(NAVY, 0.55)


def south_africa(c):
    c.hbands([(RED, 2), (WHITE, 1), (BLUE, 2)])
    c.rect(0, 0.33, 1, 0.66, GREEN)
    c._poly([(0, 0), (0.42, 0.5), (0, 1)], BLACK)
    c._poly([(0, 0.12), (0.3, 0.5), (0, 0.88)], GOLD)
    c._poly([(0, 0.2), (0.22, 0.5), (0, 0.8)], GREEN)


def bosnia(c):
    c.fill(ROYAL)
    c._poly([(0.32, 0), (0.78, 0), (0.32, 1)], YELLOW)
    for i in range(4):
        c.star(0.34 + i * 0.13, 0.2 + i * 0.2, 0.05, WHITE)


def paraguay(c):
    c.hbands([(RED, 1), (WHITE, 1), (BLUE, 1)])
    c.star(0.5, 0.5, 0.1, GOLD)


def cape_verde(c):
    c.fill(ROYAL)
    c.rect(0, 0.55, 1, 0.62, WHITE)
    c.rect(0, 0.62, 1, 0.69, RED)
    c.rect(0, 0.69, 1, 0.76, WHITE)
    for i in range(10):
        a = i * 2 * math.pi / 10
        c.star(0.38 + 0.16 * math.cos(a), 0.5 + 0.16 * math.sin(a), 0.025,
               YELLOW)


def curacao(c):
    c.fill(NAVY)
    c.rect(0, 0.66, 1, 0.78, YELLOW)
    c.star(0.18, 0.2, 0.07, WHITE)
    c.star(0.3, 0.34, 0.05, WHITE)


def qatar_(c): qatar(c)


REG = {
    "germany": germany, "france": france, "netherlands": netherlands,
    "belgium": belgium, "italy": italy, "ivory coast": ivory_coast,
    "cote d'ivoire": ivory_coast, "austria": austria, "colombia": colombia,
    "ecuador": ecuador, "argentina": argentina, "england": england,
    "switzerland": switzerland, "scotland": scotland, "sweden": sweden,
    "norway": norway, "japan": japan, "korea republic": korea,
    "south korea": korea, "korea": korea, "spain": spain, "morocco": morocco,
    "senegal": senegal, "ghana": ghana, "algeria": algeria, "tunisia": tunisia,
    "turkiye": turkiye, "turkey": turkiye, "brazil": brazil, "mexico": mexico,
    "canada": canada, "usa": usa, "united states": usa, "australia": australia,
    "new zealand": new_zealand, "uruguay": uruguay, "croatia": croatia,
    "portugal": portugal, "qatar": qatar, "haiti": haiti, "saudi arabia": saudi,
    "iran": iran, "iraq": iraq, "egypt": egypt, "jordan": jordan,
    "dr congo": dr_congo, "democratic republic of the congo": dr_congo,
    "panama": panama, "uzbekistan": uzbekistan, "czechia": czechia,
    "czech republic": czechia, "south africa": south_africa, "bosnia": bosnia,
    "bosnia and herzegovina": bosnia, "paraguay": paraguay,
    "cape verde": cape_verde, "curacao": curacao,
}


def get_flag(name, size=16):
    fn = REG.get(name.strip().lower())
    if fn is None:
        return None
    c = Canvas(size)
    fn(c)
    return c.img


if __name__ == "__main__":
    seen, uniq = set(), []
    for n, fn in REG.items():
        if fn not in seen:
            seen.add(fn); uniq.append(n)
    S = 16
    scale = 12
    cols = 7
    rows = (len(uniq) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (S * scale + 6) + 6,
                              rows * (S * scale + 18) + 6), (50, 50, 50))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(uniq):
        big = get_flag(n, S).resize((S * scale, S * scale), Image.NEAREST)
        x = 6 + (i % cols) * (S * scale + 6)
        y = 6 + (i // cols) * (S * scale + 18)
        sheet.paste(big, (x, y))
        d.text((x, y + S * scale + 3), n[:12], fill=(230, 230, 230))
    sheet.save("/tmp/pixoo_flags.png")
    print(f"{len(uniq)} flags -> /tmp/pixoo_flags.png")

#!/usr/bin/env python3
"""VAI / BRASIL!!! idle chant animations (size-aware)."""

import math
from PIL import Image

import font5

GREEN = (0, 185, 85)
YELLOW = (255, 221, 0)


def build_vai(size=16, n=12):
    """'VAI' centered, bouncing in a wave, flashing green/yellow."""
    glyphs = [("V", 0), ("A", 1), ("I", 2)]
    cw = 4                                  # 3px glyph + 1 gap
    total = len(glyphs) * cw - 1
    ox = (size - total) // 2
    oy = (size - 5) // 2
    frames = []
    for f in range(n):
        img = Image.new("RGB", (size, size), (0, 0, 0))
        for li, (ch, gi) in enumerate(glyphs):
            dy = round((size / 8.0) * math.sin(2 * math.pi * f / n + li * 1.8))
            col = YELLOW if (f + li) % 2 == 0 else GREEN
            g = font5.FONT[ch]
            for gy, row in enumerate(g):
                for gx, c in enumerate(row):
                    if c == "X":
                        x, y = ox + gi * cw + gx, oy + gy + dy
                        if 0 <= x < size and 0 <= y < size:
                            img.putpixel((x, y), col)
        frames.append(img)
    return frames


def build_brasil(size=16, text="BRASIL!!!", step=2):
    """Scrolling marquee; letters yellow, '!' green."""
    cols = []
    for ch in text:
        g = font5.FONT[ch]
        color = GREEN if ch == "!" else YELLOW
        for cx in range(len(g[0])):
            cols.append(([g[r][cx] == "X" for r in range(5)], color))
        cols.append(([False] * 5, color))
    width = len(cols)
    y = (size - 5) // 2
    frames = []
    off = size
    while off > -width:
        img = Image.new("RGB", (size, size), (0, 0, 0))
        for ci, (bits, color) in enumerate(cols):
            x = off + ci
            if 0 <= x < size:
                for r in range(5):
                    if bits[r]:
                        img.putpixel((x, y + r), color)
        frames.append(img)
        off -= step
    return frames

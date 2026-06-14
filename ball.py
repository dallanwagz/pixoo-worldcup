#!/usr/bin/env python3
"""Adidas Trionda (2026 World Cup ball) as a true-3D spinning sphere.

Size-aware: renders at any N x N. Each pixel is projected onto the sphere,
rotated about a tilted axis, and sampled from a fixed 3-color texture
(red/blue/green host-nation waves on a white ball).
"""

import math
from PIL import Image

TILT = math.radians(20)
AXIS = (math.cos(TILT), math.sin(TILT), 0.0)
A_HUB = math.radians(62)
A_MAX = math.radians(150)
SWIRL = math.radians(62)
LIGHT = (-0.46, -0.52, 0.72)

WHITE = (244, 244, 244)
WAVE = [(230, 30, 42), (17, 90, 224), (0, 168, 84)]
SEAM = (70, 70, 78)


def _rotate(v, phi, a):
    vx, vy, vz = v
    ax, ay, az = a
    c, s = math.cos(phi), math.sin(phi)
    dot = vx * ax + vy * ay + vz * az
    cx = ay * vz - az * vy
    cy = az * vx - ax * vz
    cz = ax * vy - ay * vx
    k = dot * (1 - c)
    return (vx * c + cx * s + ax * k,
            vy * c + cy * s + ay * k,
            vz * c + cz * s + az * k)


def _texture(p):
    alpha = math.acos(max(-1.0, min(1.0, p[1])))
    if alpha >= A_MAX:
        return None, False
    beta = math.atan2(p[0], p[2])
    half = A_HUB * (1.0 - alpha / A_MAX) ** 0.6
    best, edge = None, half
    for i in range(3):
        center = i * 2 * math.pi / 3 + SWIRL * alpha
        d = abs((beta - center + math.pi) % (2 * math.pi) - math.pi)
        if d < half:
            best = i
            edge = min(edge, half - d)
    return best, (best is not None and edge < math.radians(7))


def frame(size, theta):
    img = Image.new("RGB", (size, size), (0, 0, 0))
    c = (size - 1) / 2
    rad = size / 2 * 0.98
    for sy in range(size):
        for sx in range(size):
            x, y = (sx - c) / rad, (sy - c) / rad
            d2 = x * x + y * y
            if d2 > 1.0:
                continue
            z = math.sqrt(1.0 - d2)
            wi, seam = _texture(_rotate((x, y, z), -theta, AXIS))
            base = WHITE if wi is None else WAVE[wi]
            lam = max(0.0, x * LIGHT[0] + y * LIGHT[1] + z * LIGHT[2])
            b = 0.55 + 0.50 * lam
            if lam > 0.93:
                base = tuple(round(base[i] + (255 - base[i]) * 0.55)
                             for i in range(3))
            if seam:
                base = SEAM
            img.putpixel((sx, sy), tuple(round(min(255, v * b)) for v in base))
    return img


def build(size=16, n=24, rev=1):
    """n frames, `rev` full revolutions (seamless loop)."""
    return [frame(size, 2 * math.pi * rev * t / n) for t in range(n)]

# -*- coding: utf-8 -*-
"""Reproducible generator for Mesozoic Evolution missing art assets.

Generates:
  1. 17 missing civilization node silhouette icons in game/data/img/n_<id>.png
     - Exact 156x156 RGBA PNG
     - Pure black RGB (0, 0, 0) on every pixel (alpha carries silhouette)
     - Passes tools/check_node_bg.py with exit code 0
  2. 4 missing crisis 3:1 illustrations in game/data/img/:
     - ete.jpg  (201 Ma End-Triassic CAMP volcanism)
     - toae.jpg (183 Ma Toarcian oceanic anoxia & Karoo eruptions)
     - jkle.jpg (145 Ma Jurassic-Cretaceous cooling & sea-level drop)
     - oae2.jpg (94 Ma Cenomanian-Turonian OAE2 super-greenhouse & anoxic sea)
     - Exact 900x300 RGB JPEG, quality 82 (~25-60 KB each)
  3. Desktop/Steam app icons from game/data/icon-src.jpg:
     - desktop/assets/icon.png (512x512 RGBA PNG)
     - desktop/assets/icon.ico (multi-size 16/32/48/64/128/256 Windows ICO)

Usage:
    python tools/gen_missing_art.py
    python tools/gen_missing_art.py --only nodes
    python tools/gen_missing_art.py --only crises
    python tools/gen_missing_art.py --only icons
    python tools/gen_missing_art.py --contact-sheet path/to/sheet.png
"""
import argparse
import math
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy.ndimage import gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, 'game', 'data', 'img')
ICON_SRC = os.path.join(ROOT, 'game', 'data', 'icon-src.jpg')
DESKTOP_ASSETS = os.path.join(ROOT, 'desktop', 'assets')

NODE_SIZE = 156
SS_SCALE = 4
SS_SIZE = NODE_SIZE * SS_SCALE  # 624x624 supersampled artboard

CRISIS_W = 900
CRISIS_H = 300
CRISIS_SS = 2

ICO_SIZES = [256, 128, 64, 48, 32, 16]

CIV_NODE_IDS = [
    '工具使用',
    '火种保存',
    '社会学习',
    '语言',
    '熟食',
    '叙事',
    '文化累积',
    '艺术与葬仪',
    '定居',
    '驯化',
    '冶炼',
    '计数与记录',
    '天象观测',
    '行星防御',
    '深空拦截',
    '计算体',
    '飞升',
]


# ============================================================================
# Part 1: Vector / Woodcut Silhouette Engine (0..100 normalized artboard)
# ============================================================================

def _catmull_rom(pts, closed=True, steps=14):
    """Interpolate smooth Catmull-Rom spline points from control points."""
    n = len(pts)
    if n < 3:
        return list(pts)
    out = []
    if closed:
        def get(i):
            return pts[i % n]
        rng = range(n)
    else:
        def get(i):
            return pts[max(0, min(n - 1, i))]
        rng = range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        for s in range(steps):
            t = s / float(steps)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    if not closed:
        out.append(pts[-1])
    return out


def _bezier_cubic(p0, p1, p2, p3, steps=24):
    out = []
    for i in range(steps + 1):
        t = i / float(steps)
        u = 1.0 - t
        x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        out.append((x, y))
    return out


def _rot_pt(x, y, cx, cy, deg):
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    return (cx + dx * c - dy * s, cy + dx * s + dy * c)


class SilhouetteCanvas:
    """High-resolution alpha silhouette painter on a 0..100 artboard."""

    def __init__(self, size=SS_SIZE):
        self.size = size
        self.scale = size / 100.0
        self.img = Image.new('L', (size, size), 0)
        self.draw = ImageDraw.Draw(self.img)

    def _p(self, pt):
        return (pt[0] * self.scale, pt[1] * self.scale)

    def _pts(self, pts):
        return [self._p(p) for p in pts]

    def poly(self, pts, fill=255):
        if len(pts) >= 3:
            self.draw.polygon(self._pts(pts), fill=fill)

    def smooth_poly(self, pts, fill=255, steps=14):
        self.poly(_catmull_rom(pts, closed=True, steps=steps), fill=fill)

    def circle(self, cx, cy, r, fill=255):
        s = self.scale
        self.draw.ellipse(
            [(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
            fill=fill,
        )

    def ellipse(self, cx, cy, rx, ry, angle=0.0, fill=255, steps=48):
        pts = []
        rad = math.radians(angle)
        ca, sa = math.cos(rad), math.sin(rad)
        for i in range(steps):
            th = 2.0 * math.pi * i / steps
            lx = rx * math.cos(th)
            ly = ry * math.sin(th)
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
        self.poly(pts, fill=fill)

    def rounded_rect(self, x0, y0, x1, y1, r=2.0, angle=0.0, fill=255):
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        r = min(r, abs(x1 - x0) * 0.49, abs(y1 - y0) * 0.49)
        pts = []
        corners = [
            (x1 - r, y0 + r, -90, 0),
            (x1 - r, y1 - r, 0, 90),
            (x0 + r, y1 - r, 90, 180),
            (x0 + r, y0 + r, 180, 270),
        ]
        for ccx, ccy, a0, a1 in corners:
            for i in range(9):
                a = math.radians(a0 + (a1 - a0) * i / 8.0)
                px = ccx + r * math.cos(a)
                py = ccy + r * math.sin(a)
                if angle:
                    px, py = _rot_pt(px, py, cx, cy, angle)
                pts.append((px, py))
        self.poly(pts, fill=fill)

    def stroke(self, pts, width=3.0, fill=255, smooth=False, cap='round', closed=False):
        if smooth and len(pts) >= 3:
            pts = _catmull_rom(pts, closed=closed, steps=14)
        elif closed and len(pts) >= 2:
            pts = list(pts) + [pts[0]]
        if len(pts) < 2:
            return
        w = max(1, int(round(width * self.scale)))
        self.draw.line(self._pts(pts), fill=fill, width=w, joint='curve')
        if cap == 'round':
            rad = width * 0.5
            self.circle(pts[0][0], pts[0][1], rad, fill=fill)
            self.circle(pts[-1][0], pts[-1][1], rad, fill=fill)
            for p in pts[1:-1]:
                self.circle(p[0], p[1], rad * 0.96, fill=fill)

    def taper_stroke(self, pts, w0=4.0, w1=1.2, fill=255, smooth=True, mid_w=None, cap_start=True, cap_end=True):
        if smooth and len(pts) >= 3:
            pts = _catmull_rom(pts, closed=False, steps=16)
        n = len(pts)
        if n < 2:
            return
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            t = i / float(n - 1)
            if mid_w is not None:
                # Quadratic width curve w0 -> mid_w -> w1
                w = ((1 - t) ** 2) * w0 + 2 * (1 - t) * t * mid_w + (t ** 2) * w1
            else:
                w = w0 * (1 - t) + w1 * t
            r = w * 0.5
            if i == 0:
                dx, dy = pts[1][0] - x, pts[1][1] - y
            elif i == n - 1:
                dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            ln = math.hypot(dx, dy) or 1e-6
            nx, ny = -dy / ln, dx / ln
            left.append((x + nx * r, y + ny * r))
            right.append((x - nx * r, y - ny * r))
        self.poly(left + list(reversed(right)), fill=fill)
        if cap_start and w0 > 0.3:
            self.circle(pts[0][0], pts[0][1], w0 * 0.5, fill=fill)
        if cap_end and w1 > 0.3:
            self.circle(pts[-1][0], pts[-1][1], w1 * 0.5, fill=fill)

    def ring_arc(self, cx, cy, r, a0_deg, a1_deg, width=3.5, fill=255, taper=False, steps=44):
        pts = []
        for i in range(steps + 1):
            a = math.radians(a0_deg + (a1_deg - a0_deg) * i / float(steps))
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        if taper:
            self.taper_stroke(pts, w0=width * 0.25, w1=width * 0.25, mid_w=width * 1.15, fill=fill, smooth=False)
        else:
            self.stroke(pts, width=width, fill=fill, smooth=False, cap='round')

    def star(self, cx, cy, r_out, r_in, n=4, rot_deg=-90.0, fill=255):
        pts = []
        for i in range(n * 2):
            r = r_out if i % 2 == 0 else r_in
            a = math.radians(rot_deg + i * 180.0 / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, fill=fill)

    def render_156(self):
        """Downsample to 156x156 pure-black RGBA PNG."""
        # Slight pre-filter anti-alias + LANCZOS to 156x156
        a156 = self.img.resize((NODE_SIZE, NODE_SIZE), Image.LANCZOS)
        # Keep pure black RGB (0, 0, 0) on every single pixel
        out = Image.new('RGBA', (NODE_SIZE, NODE_SIZE), (0, 0, 0, 0))
        out.putalpha(a156)
        return out


# ---------------- 17 Civilization Node Icon Designers ----------------

def draw_tool_use(c: SilhouetteCanvas):
    """工具使用: Hafted knapped flint spear/axe + spiral shell scraper."""
    # Organic gnarled wooden shaft running diagonally lower-left to upper-right
    shaft = [(12, 87), (26, 74), (40, 61), (53, 47), (64, 36)]
    c.taper_stroke(shaft, w0=6.2, w1=7.2, mid_w=6.8, fill=255, smooth=True)
    # Small branch knot bump on wooden stick
    c.smooth_poly([(27, 67), (25, 62), (30, 62), (33, 66)], fill=255)
    # Woodcut bark grain cut lines along shaft
    c.stroke([(19, 80), (31, 69)], width=1.2, fill=0, smooth=False)
    c.stroke([(37, 63), (46, 54)], width=1.1, fill=0, smooth=False)

    # Knapped flint leaf-blade head at upper-right
    blade = [
        (51, 35), (59, 24), (72, 14), (88, 10),
        (85, 24), (76, 37), (64, 46), (55, 43),
    ]
    c.smooth_poly(blade, fill=255)
    # Conchoidal knapping flake negative-space ridges on flint blade
    c.stroke([(60, 38), (70, 28), (82, 15)], width=2.0, fill=0, smooth=True)
    c.stroke([(64, 27), (71, 20)], width=1.5, fill=0, smooth=False)
    c.stroke([(69, 36), (78, 28)], width=1.5, fill=0, smooth=False)

    # Crisscross sinew lashing collar binding flint to stick
    c.rounded_rect(47, 37, 65, 51, r=3.0, angle=-45, fill=255)
    # Crisp negative-space gaps between sinew wraps
    for off in (-3.8, 0.0, 3.8):
        p1 = _rot_pt(46, 44 + off, 56, 44, -45)
        p2 = _rot_pt(66, 44 + off, 56, 44, -45)
        c.stroke([p1, p2], width=1.6, fill=0, cap='butt')

    # Companion prehistoric scallop/shell tool at lower-right (lore: 石头、树枝和贝壳)
    shell = [
        (55, 76), (62, 64), (74, 59), (86, 63),
        (90, 74), (84, 85), (70, 88), (58, 84),
    ]
    c.smooth_poly(shell, fill=255)
    # Radiating shell flutes in negative space
    for ang in (-32, -10, 14, 36):
        rad = math.radians(ang)
        p0 = (63, 78)
        p1 = (63 + 22 * math.cos(rad), 78 + 22 * math.sin(rad))
        c.taper_stroke([p0, p1], w0=1.2, w1=2.1, fill=0, smooth=False)
    c.circle(61, 79, 2.2, fill=0)


def draw_fire_keeping(c: SilhouetteCanvas):
    """火种保存: Stone hearth bowl cradling tall leaping stylized flame and embers."""
    # Heavy stone hearth bowl at bottom
    bowl = [
        (13, 62), (87, 62), (84, 73), (75, 84),
        (60, 89), (40, 89), (25, 84), (16, 73),
    ]
    c.smooth_poly(bowl, fill=255)
    # Flat carved lip rim
    c.rounded_rect(11, 59, 89, 67, r=3.5, fill=255)
    # Ash/ember negative-space crescent band carved across the stone bowl
    c.taper_stroke([(23, 72), (38, 76), (50, 77), (62, 76), (77, 72)], w0=1.8, w1=1.8, mid_w=3.2, fill=0, smooth=True)
    # Glowing ember dots tucked beneath ash layer
    for ex, ey, er in [(36, 82, 2.1), (50, 83, 2.4), (64, 82, 2.1)]:
        c.circle(ex, ey, er, fill=0)

    # Outer leaping 3-tongue woodcut flame
    outer_flame = [
        (26, 61), (20, 48), (24, 33), (32, 25), (34, 35),
        (39, 22), (49, 9), (58, 22), (62, 33), (68, 24),
        (76, 34), (79, 49), (73, 61),
    ]
    c.smooth_poly(outer_flame, fill=255)

    # Negative-space hollow inner flame teardrop
    inner_cut = [
        (37, 57), (35, 45), (42, 32), (50, 23),
        (58, 33), (64, 45), (62, 57), (50, 59),
    ]
    c.smooth_poly(inner_cut, fill=0)

    # Solid hot ember heart inside the negative-space teardrop
    heart = [
        (44, 56), (43, 47), (50, 36), (57, 47), (56, 56),
    ]
    c.smooth_poly(heart, fill=255)

    # Rising spark droplets
    c.ellipse(27, 18, 2.2, 3.6, angle=-18, fill=255)
    c.ellipse(73, 17, 2.0, 3.2, angle=20, fill=255)
    c.circle(63, 12, 1.9, fill=255)


def draw_social_learning(c: SilhouetteCanvas):
    """社会学习: Three theropod/avian-sage heads in a learning circle with transfer arcs."""
    # Connecting circular learning ring (3 clean directional arcs positioned cleanly between the 3 heads)
    cx, cy, R = 50.0, 52.0, 33.0
    for start_deg in (-52, 68, 188):
        end_deg = start_deg + 52
        c.ring_arc(cx, cy, R, start_deg, end_deg, width=3.6, fill=255)
        # Arrowhead at end_deg
        rad = math.radians(end_deg + 3)
        ax, ay = cx + R * math.cos(rad), cy + R * math.sin(rad)
        tx, ty = -math.sin(rad), math.cos(rad)  # tangent direction
        nx, ny = math.cos(rad), math.sin(rad)   # radial outward
        tip = (ax + tx * 4.8, ay + ty * 4.8)
        b1 = (ax - tx * 4.2 + nx * 4.8, ay - ty * 4.2 + ny * 4.8)
        b2 = (ax - tx * 4.2 - nx * 4.8, ay - ty * 4.2 - ny * 4.8)
        c.poly([tip, b1, b2], fill=255)

    # Helper to draw a sleek stylized avian/theropod head bust
    def head_bust(hx, hy, facing=1, scale=1.0):
        # facing = 1 (right), -1 (left)
        s = scale
        pts = [
            (hx - 11 * s * facing, hy + 11 * s),
            (hx - 12 * s * facing, hy - 2 * s),
            (hx - 6 * s * facing, hy - 11 * s),
            (hx + 3 * s * facing, hy - 10 * s),
            (hx + 14 * s * facing, hy - 3 * s),  # beak tip
            (hx + 4 * s * facing, hy + 2 * s),
            (hx + 9 * s * facing, hy + 5 * s),   # lower jaw
            (hx + 1 * s * facing, hy + 7 * s),
            (hx + 1 * s * facing, hy + 12 * s),
        ]
        # Negative-space halo cutout so head sits cleanly over the learning circle
        c.circle(hx, hy, 12.8 * s, fill=0)
        c.smooth_poly(pts, fill=255)
        # Crisp negative-space eye
        c.circle(hx + 1.5 * s * facing, hy - 4.5 * s, 2.5 * s, fill=0)

    # Top teacher figure (facing right), lower-left and lower-right learners facing inward
    head_bust(50, 20, facing=1, scale=1.06)
    head_bust(23, 72, facing=1, scale=0.98)
    head_bust(77, 72, facing=-1, scale=0.98)

    # Shared central spark of transmitted knowledge
    c.star(50, 52, r_out=11.5, r_in=4.2, n=4, rot_deg=-90, fill=255)
    c.circle(50, 52, 2.4, fill=0)


def draw_language(c: SilhouetteCanvas):
    """语言: Vocalizing theropod/avian profile emitting dual-channel syrinx sound waves."""
    # Sleek feathered theropod/avian head profile on the left facing right with open calling beak
    head = [
        (10, 86), (11, 64), (10, 44), (14, 27), (23, 17),
        (33, 15), (39, 23), (56, 33), (42, 41),
        (36, 44), (52, 53), (38, 56), (31, 62), (30, 86),
    ]
    c.smooth_poly(head, fill=255)
    # Small back-of-crown crest feather tufts
    c.smooth_poly([(17, 22), (10, 14), (22, 16)], fill=255)
    # Crisp negative-space eye
    c.ellipse(29, 29, 4.0, 2.9, angle=-12, fill=0)
    # Dual-channel syrinx vocal chamber resonance rings carved in throat
    c.circle(21, 58, 5.0, fill=0)
    c.circle(21, 58, 2.2, fill=255)
    c.circle(21, 71, 4.0, fill=0)
    c.circle(21, 71, 1.7, fill=255)

    # Radiating dual-channel harmonic acoustic waves emerging from beak
    ox, oy = 46.0, 44.0
    for r, w, a0, a1 in [
        (14, 4.0, -44, 44),
        (24, 4.4, -48, 48),
        (35, 4.6, -50, 50),
        (45, 3.6, -42, 42),
    ]:
        c.ring_arc(ox, oy, r, a0, a1, width=w, fill=255, taper=True)

    # Secondary harmonic overtone phase dots/nodes between arcs
    for r, angs in [(19, [-22, 22]), (30, [-30, 0, 30]), (40, [-20, 20])]:
        for a in angs:
            rad = math.radians(a)
            c.circle(ox + r * math.cos(rad), oy + r * math.sin(rad), 2.3, fill=255)


def draw_cooked_food(c: SilhouetteCanvas):
    """熟食: Crossed hearth logs and flames under a round cauldron pot with curling steam."""
    # Three sinuous steam plumes rising from pot
    for sx, amp, h_top in [(34, 4.2, 12), (50, -4.5, 9), (66, 4.0, 14)]:
        pts = [
            (sx, 36),
            (sx + amp, 29),
            (sx - amp, 21),
            (sx + amp * 0.7, h_top),
        ]
        c.taper_stroke(pts, w0=4.2, w1=1.4, mid_w=3.6, fill=255, smooth=True)

    # Round clay/stone cooking cauldron
    c.ellipse(50, 54, 27, 17, fill=255)
    # Flared cauldron rim lip
    c.rounded_rect(22, 37, 78, 44, r=3.5, fill=255)
    # Side lug handles
    c.ring_arc(23, 49, 6.5, 110, 260, width=3.8, fill=255)
    c.ring_arc(77, 49, 6.5, -80, 70, width=3.8, fill=255)
    # Decorative woodcut geometric band carved in negative space across pot belly
    c.stroke([(27, 51), (73, 51)], width=2.0, fill=0)
    c.stroke([(29, 57), (71, 57)], width=1.6, fill=0)
    for zx in range(32, 70, 8):
        c.poly([(zx, 51), (zx + 4, 57), (zx + 8, 51)], fill=0)
    # Clean rim cutout line
    c.stroke([(28, 40.5), (72, 40.5)], width=1.8, fill=0)

    # Campfire flames licking under the pot (cut gap beneath pot base first)
    c.ellipse(50, 72, 24, 5, fill=0)
    for fx, fh, fw in [(34, 65, 7), (50, 62, 9), (66, 65, 7)]:
        flame = [
            (fx - fw, 82), (fx - fw * 0.7, 72), (fx, fh),
            (fx + fw * 0.7, 72), (fx + fw, 82),
        ]
        c.smooth_poly(flame, fill=255)
    # Small negative-space flame core
    c.smooth_poly([(46, 80), (50, 70), (54, 80)], fill=0)

    # Crossed wooden hearth logs at bottom
    c.stroke([(16, 89), (84, 79)], width=5.4, fill=255)
    c.stroke([(16, 79), (84, 89)], width=5.4, fill=255)
    c.stroke([(22, 84), (78, 84)], width=1.4, fill=0)


def draw_narrative(c: SilhouetteCanvas):
    """叙事: Unrolled ancient parchment scroll with acoustic song-wave melody and story lines."""
    # Main parchment sheet (slightly angled heroic composition)
    sheet = [
        (22, 22), (82, 22), (80, 48), (78, 78), (18, 78), (20, 48),
    ]
    c.smooth_poly(sheet, fill=255)

    # Top rolled cylinder (extending slightly left & right with spiral end caps)
    c.rounded_rect(14, 12, 88, 25, r=6.5, fill=255)
    c.stroke([(20, 25), (82, 25)], width=2.4, fill=0)
    # Left spiral cutout on top scroll roller
    c.circle(20.5, 18.5, 3.6, fill=0)
    c.circle(20.5, 18.5, 1.5, fill=255)
    # Right finial knob
    c.circle(89.5, 18.5, 2.8, fill=255)

    # Bottom rolled cylinder
    c.rounded_rect(12, 74, 86, 87, r=6.5, fill=255)
    c.stroke([(18, 74), (80, 74)], width=2.4, fill=0)
    c.circle(79.5, 80.5, 3.6, fill=0)
    c.circle(79.5, 80.5, 1.5, fill=255)
    c.circle(10.5, 80.5, 2.8, fill=255)

    # Carved negative-space narrative content on parchment:
    # 1) Flowing acoustic song-wave ribbon (honoring musical storytelling lore)
    wave = [
        (27, 41), (34, 33), (42, 47), (50, 32), (58, 46), (66, 34), (73, 41),
    ]
    c.stroke(wave, width=3.2, fill=0, smooth=True)
    # Small harmonic note dots above/below wave
    c.circle(34, 44, 2.1, fill=0)
    c.circle(50, 46, 2.1, fill=0)
    c.circle(66, 45, 2.1, fill=0)

    # 2) Story glyph bars below the song-wave
    c.stroke([(28, 56), (72, 56)], width=3.0, fill=0)
    c.stroke([(28, 64), (58, 64)], width=3.0, fill=0)
    # Small mythic star sigil at bottom-right of parchment
    c.star(68, 64, r_out=5.8, r_in=2.2, n=4, rot_deg=-90, fill=0)


def draw_cultural_accum(c: SilhouetteCanvas):
    """文化累积: Stacked isometric/tiered archive stone tablets with engraved glyphs."""
    # Draw 4 stacked archive slabs from bottom to top with crisp negative-space bevel separation
    # Slab helper: isometric slab polygon (top diamond + front-left face + front-right face)
    def slab(cy, w=38.0, h_top=12.0, thick=11.0, dx=0.0):
        cx = 50.0 + dx
        top = [(cx, cy - h_top), (cx + w, cy), (cx, cy + h_top), (cx - w, cy)]
        body = [
            (cx - w, cy),
            (cx, cy + h_top),
            (cx + w, cy),
            (cx + w, cy + thick),
            (cx, cy + h_top + thick),
            (cx - w, cy + thick),
        ]
        # Negative-space outline around entire slab for clean woodcut stacking
        pad = 2.6
        cut = [
            (cx, cy - h_top - pad),
            (cx + w + pad, cy - pad * 0.4),
            (cx + w + pad, cy + thick + pad),
            (cx, cy + h_top + thick + pad),
            (cx - w - pad, cy + thick + pad),
            (cx - w - pad, cy - pad * 0.4),
        ]
        c.poly(cut, fill=0)
        c.poly(top, fill=255)
        c.poly(body, fill=255)
        # Crisp bevel lines separating top surface and front edge
        c.stroke([(cx - w + 1.5, cy), (cx, cy + h_top), (cx + w - 1.5, cy)], width=2.2, fill=0)
        c.stroke([(cx, cy + h_top), (cx, cy + h_top + thick)], width=2.0, fill=0)

    slab(73, w=39, h_top=11, thick=10, dx=-2)
    slab(56, w=37, h_top=11, thick=10, dx=2)
    slab(39, w=35, h_top=11, thick=10, dx=-1)
    slab(22, w=33, h_top=11, thick=10, dx=1)

    # Engraved knowledge lines / rune ticks carved into the top tablet face
    c.stroke([(36, 22), (50, 16), (64, 22)], width=2.2, fill=0)
    c.stroke([(42, 25), (51, 21), (60, 25)], width=2.0, fill=0)
    c.circle(51, 22, 2.2, fill=0)
    # Vertical archive notch marks along front faces
    for sy in (39, 56, 73):
        for off in (-22, -14, -6):
            c.stroke([(50 + off, sy + 7), (50 + off, sy + 12)], width=1.8, fill=0)
        for off in (8, 16, 24):
            c.stroke([(50 + off, sy + 7), (50 + off, sy + 12)], width=1.8, fill=0)


def draw_art_funerary(c: SilhouetteCanvas):
    """艺术与葬仪: Ceremonial burial urn with spiral cave-art motifs and memorial star."""
    # Pedestal foot + graceful amphora urn silhouette
    urn = [
        (36, 88), (64, 88), (60, 82), (56, 79),
        (68, 69), (73, 54), (68, 41), (59, 36),
        (59, 29), (65, 25), (35, 25), (41, 29),
        (41, 36), (32, 41), (27, 54), (32, 69),
        (44, 79), (40, 82),
    ]
    c.smooth_poly(urn, fill=255)
    # Clean flat base and flared rim lip
    c.rounded_rect(34, 84, 66, 89, r=2.0, fill=255)
    c.rounded_rect(33, 24, 67, 29, r=2.2, fill=255)

    # Ceremonial scroll handles on both shoulders
    c.ring_arc(28, 43, 9.5, 95, 265, width=4.0, fill=255)
    c.ring_arc(72, 43, 9.5, -85, 85, width=4.0, fill=255)

    # Carved prehistoric cave-art motifs in negative space on urn belly
    c.stroke([(30, 47), (70, 47)], width=2.0, fill=0)
    c.stroke([(31, 63), (69, 63)], width=2.0, fill=0)
    # Three sacred spiral/chevron medallions across belly
    for mx in (38, 50, 62):
        c.circle(mx, 55, 4.3, fill=0)
        c.circle(mx, 55, 2.0, fill=255)
    # Neck ring cut
    c.stroke([(41, 33), (59, 33)], width=1.8, fill=0)

    # Memorial star / spirit flame ascending above the urn mouth
    c.star(50, 14, r_out=8.5, r_in=3.0, n=4, rot_deg=-90, fill=255)

    # Flanking prehistoric spiral rock-art glyphs in upper corners
    for sx, sign in [(18, 1), (82, -1)]:
        pts = []
        for i in range(28):
            t = i / 27.0
            a = t * 3.1 * math.pi
            r = 1.5 + t * 8.0
            pts.append((sx + sign * r * math.cos(a), 20 + r * math.sin(a)))
        c.stroke(pts, width=2.4, fill=255, smooth=False)


def draw_settlement(c: SilhouetteCanvas):
    """定居: Cluster of organic domed nest-huts on a hill with central hearth smoke."""
    # Central rising hearth smoke curl
    smoke = [(50, 34), (45, 26), (55, 19), (49, 10)]
    c.taper_stroke(smoke, w0=4.6, w1=1.6, mid_w=3.8, fill=255, smooth=True)
    c.circle(55, 13, 1.8, fill=255)

    # Left smaller nest-hut
    left_hut = [(10, 76), (13, 57), (22, 47), (33, 45), (41, 56), (42, 76)]
    c.smooth_poly(left_hut, fill=255)
    # Left hut arched doorway
    c.rounded_rect(20, 61, 31, 77, r=5.2, fill=0)

    # Right smaller nest-hut
    right_hut = [(58, 76), (59, 56), (67, 45), (78, 47), (87, 57), (90, 76)]
    c.smooth_poly(right_hut, fill=255)
    c.rounded_rect(69, 61, 80, 77, r=5.2, fill=0)

    # Central large lodge (cut halo outline first so it pops cleanly in front!)
    center_cut = [(29, 77), (31, 51), (42, 37), (50, 34), (58, 37), (69, 51), (71, 77)]
    c.smooth_poly(center_cut, fill=0)
    center_hut = [(32, 77), (34, 53), (43, 40), (50, 37), (57, 40), (66, 53), (68, 77)]
    c.smooth_poly(center_hut, fill=255)
    # Thatched roof rib cuts on central lodge
    c.stroke([(36, 52), (64, 52)], width=2.2, fill=0)
    c.stroke([(40, 44), (60, 44)], width=1.8, fill=0)
    # Central arched hearth doorway with glowing hearth stone inside
    c.rounded_rect(43, 59, 57, 78, r=7.0, fill=0)
    c.ellipse(50, 73, 3.2, 2.2, fill=255)

    # Curved settlement hill / ground foundation
    hill = [(8, 84), (25, 76), (50, 74), (75, 76), (92, 84), (90, 90), (10, 90)]
    c.smooth_poly(hill, fill=255)
    c.stroke([(16, 82), (50, 79), (84, 82)], width=2.2, fill=0, smooth=True)


def draw_domestication(c: SilhouetteCanvas):
    """驯化: Fenced wooden enclosure with tamed herbivore beast and sprouting crop."""
    # Peaceful tamed ornithischian / herbivore beast silhouette behind fence
    beast = [
        (16, 62), (18, 49), (26, 37), (39, 31), (52, 32),
        (60, 24), (67, 17), (76, 17), (80, 22), (76, 27),
        (69, 28), (64, 38), (63, 56), (62, 68), (55, 68),
        (54, 55), (38, 55), (35, 68), (28, 68), (28, 54),
        (21, 61), (12, 66),
    ]
    c.smooth_poly(beast, fill=255)
    # Gentle eye + small ear/crest notch
    c.circle(71.5, 21.5, 2.3, fill=0)
    # Cultivated two-leaf sprout rising on upper-left/right near creature
    c.taper_stroke([(84, 54), (85, 38), (83, 28)], w0=2.8, w1=1.6, fill=255, smooth=True)
    c.ellipse(78, 37, 6.0, 3.0, angle=30, fill=255)
    c.ellipse(90, 34, 5.8, 2.8, angle=-28, fill=255)

    # Foreground rustic wooden enclosure fence (cut silhouette separation first!)
    c.rounded_rect(9, 55, 91, 88, r=2.0, fill=0)
    # Two horizontal fence rails
    c.rounded_rect(10, 61, 90, 68, r=2.2, fill=255)
    c.rounded_rect(10, 75, 90, 82, r=2.2, fill=255)
    # Four vertical fence posts with tapered stakes
    for px in (18, 40, 62, 82):
        # Subtle negative-space shadow outline beside posts over rails
        c.rounded_rect(px - 5.2, 54, px + 5.2, 89, r=1.5, fill=0)
        post = [(px - 3.6, 89), (px - 3.6, 56), (px, 51), (px + 3.6, 56), (px + 3.6, 89)]
        c.poly(post, fill=255)


def draw_smelting(c: SilhouetteCanvas):
    """冶炼: Heavy blacksmith anvil struck by a tilted forge hammer with bursting sparks."""
    # Iconic blacksmith anvil at bottom
    anvil_horn = [
        (10, 56), (25, 53), (36, 53), (36, 67), (22, 64),
    ]
    c.smooth_poly(anvil_horn, fill=255)
    # Flat top face + stepped waist + flared base
    c.rounded_rect(28, 52, 84, 66, r=2.5, fill=255)
    c.poly([(36, 65), (76, 65), (69, 77), (43, 77)], fill=255)
    c.rounded_rect(26, 77, 86, 88, r=3.0, fill=255)
    # Negative-space arch cutout in anvil base + face highlight groove
    c.ellipse(56, 88, 12, 5.5, fill=0)
    c.stroke([(34, 57), (78, 57)], width=2.0, fill=0)

    # Tilted forging hammer hovering & striking from upper-right
    # Handle
    h_p0 = (86, 40)
    h_p1 = (54, 24)
    c.stroke([h_p0, h_p1], width=5.6, fill=255)
    # Heavy rectangular forge hammer head tilted perpendicular to handle
    c.rounded_rect(41, 13, 66, 30, r=3.0, angle=26, fill=255)
    # Hammer head bevel groove
    p_a = _rot_pt(45, 22, 53.5, 21.5, 26)
    p_b = _rot_pt(62, 22, 53.5, 21.5, 26)
    c.stroke([p_a, p_b], width=1.8, fill=0)

    # Molten sparks & radiant strike flare bursting at impact zone (upper-left above anvil)
    c.star(34, 41, r_out=10.5, r_in=3.4, n=4, rot_deg=-90, fill=255)
    for sx, sy, ex, ey in [
        (24, 34, 15, 26),
        (28, 25, 23, 14),
        (39, 28, 37, 17),
        (21, 44, 12, 43),
    ]:
        c.taper_stroke([(sx, sy), (ex, ey)], w0=3.4, w1=1.2, fill=255, smooth=False)
    c.circle(17, 19, 2.2, fill=255)
    c.circle(31, 11, 2.0, fill=255)


def draw_counting(c: SilhouetteCanvas):
    """计数与记录: Graduated tally abacus frame with reed-pipe crown (定音簧管)."""
    # Graduated reed-pipe flutes along the top crown (honoring 定音簧管 lore!)
    pipe_heights = [11, 14, 17, 14, 11, 15, 18]
    for idx, top_y in enumerate(pipe_heights):
        px = 23 + idx * 9
        c.rounded_rect(px - 2.6, top_y, px + 2.6, 25, r=1.8, fill=255)

    # Outer solid abacus / tally frame
    c.rounded_rect(12, 23, 88, 88, r=5.0, fill=255)
    # Inner hollow aperture
    c.rounded_rect(19, 30, 81, 81, r=2.5, fill=0)

    # 4 horizontal counting rods + distinct large oval beads in varied positions
    bead_rows = [
        (38, [27, 38, 70]),
        (50, [27, 53, 64, 75]),
        (62, [27, 38, 49, 74]),
        (74, [29, 61, 73]),
    ]
    for ry, xs in bead_rows:
        c.stroke([(19, ry), (81, ry)], width=2.4, fill=255, cap='butt')
        for bx in xs:
            # Tiny negative-space halo so adjacent beads stay crisp
            c.ellipse(bx, ry, 5.4, 5.8, fill=0)
            c.ellipse(bx, ry, 4.3, 4.8, fill=255)
            # Tiny pinhole dot in center of bead
            c.circle(bx, ry, 1.1, fill=0)


def draw_astronomy(c: SilhouetteCanvas):
    """天象观测: Ornate armillary astrolabe rings with crescent moon and stars."""
    cx, cy = 50.0, 53.0

    # Top suspension ring & finial crown
    c.circle(50, 11.5, 5.0, fill=255)
    c.circle(50, 11.5, 2.2, fill=0)
    c.rounded_rect(47, 14, 53, 21, r=1.5, fill=255)

    # Outer graduated meridian ring
    c.circle(cx, cy, 36.0, fill=255)
    c.circle(cx, cy, 29.5, fill=0)
    # Degree-tick notches incised around outer meridian ring
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        p0 = (cx + 30.2 * math.cos(rad), cy + 30.2 * math.sin(rad))
        p1 = (cx + 34.8 * math.cos(rad), cy + 34.8 * math.sin(rad))
        c.stroke([p0, p1], width=1.6, fill=0, cap='butt')

    # Diagonal celestial ecliptic ring + cross axis
    c.ellipse(cx, cy, 31.0, 12.5, angle=-32, fill=255)
    c.ellipse(cx, cy, 26.2, 8.2, angle=-32, fill=0)

    # Second counter-tilted orbital ring
    c.ellipse(cx, cy, 30.0, 10.5, angle=32, fill=255)
    c.ellipse(cx, cy, 25.4, 6.4, angle=32, fill=0)

    # Crisp celestial symbols inside the astrolabe cage (halo cutout first for clarity!):
    # Crescent moon on left-center
    c.circle(41, 50, 11.2, fill=0)
    c.circle(41, 50, 9.2, fill=255)
    c.circle(46.2, 47.2, 7.8, fill=0)
    # Radiant 4-point star on right-center
    c.star(59, 55, r_out=13.0, r_in=4.6, n=4, rot_deg=-90, fill=0)
    c.star(59, 55, r_out=10.8, r_in=3.3, n=4, rot_deg=-90, fill=255)
    # Small orbital star/planet markers
    c.circle(32, 65, 2.5, fill=255)
    c.circle(67, 40, 2.4, fill=255)

    # Bottom astrolabe pedestal stand
    c.poly([(36, 91), (64, 91), (57, 85), (43, 85)], fill=255)


def draw_planetary_defense(c: SilhouetteCanvas):
    """行星防御: Curved planetary horizon protected by an orbital deflection shield."""
    # Clean curved planetary horizon dome clipped gracefully within margins [8..92]
    # Build planetary dome polygon bounded cleanly at y=90
    dome_pts = []
    cx_p, cy_p, r_p = 50.0, 118.0, 56.0
    for i in range(49):
        a = math.radians(-136 + 92 * i / 48.0)
        px = cx_p + r_p * math.cos(a)
        py = min(90.0, cy_p + r_p * math.sin(a))
        dome_pts.append((px, py))
    dome_pts.append((86.0, 90.0))
    dome_pts.append((14.0, 90.0))
    c.poly(dome_pts, fill=255)

    # Stylized latitude/longitude meridian grid arcs carved cleanly onto planet dome
    c.ring_arc(50, 118, 46, -126, -54, width=2.0, fill=0)
    c.ring_arc(50, 118, 36, -118, -62, width=1.8, fill=0)
    c.stroke([(50, 62), (50, 90)], width=2.0, fill=0)
    c.stroke([(35, 65), (30, 90)], width=1.8, fill=0)
    c.stroke([(65, 65), (70, 90)], width=1.8, fill=0)

    # Concentric orbital defense shield dome curving protectively above the planet
    c.ring_arc(50, 114, 70, -127, -53, width=6.6, fill=255, taper=True)
    # Inner shield harmonic arc
    c.ring_arc(50, 114, 62, -118, -62, width=2.4, fill=255, taper=True)

    # Orbital satellite/deflector emitter node on upper-left of shield
    c.circle(29, 47, 5.2, fill=255)
    c.circle(29, 47, 2.2, fill=0)

    # Incoming bolide/meteor striking upper-right of the shield and glancing away
    c.taper_stroke([(89, 10), (75, 24), (65, 35)], w0=1.6, w1=8.4, fill=255, smooth=True)
    meteor = [(58, 32), (65, 26), (73, 29), (72, 38), (63, 40)]
    c.poly(meteor, fill=255)
    c.circle(66, 33, 2.0, fill=0)

    # Kinetic deflection shockwave burst at shield contact point
    c.star(60, 41, r_out=11.0, r_in=3.8, n=4, rot_deg=-45, fill=0)
    c.star(60, 41, r_out=8.0, r_in=2.4, n=4, rot_deg=-45, fill=255)

    # Deflected ricochet trajectory arrow arcing safely off to upper-left
    c.taper_stroke([(56, 35), (40, 21), (22, 15)], w0=3.2, w1=1.4, fill=255, smooth=True)
    c.poly([(15, 13), (25, 11), (23, 20)], fill=255)


def draw_deep_space_intercept(c: SilhouetteCanvas):
    """深空拦截: Craggy deep-space asteroid intercepted by a volley of sleek darts."""
    # Rugged faceted asteroid at upper-right
    rock = [
        (56, 22), (66, 13), (80, 14), (89, 25),
        (87, 40), (77, 49), (63, 48), (54, 37),
    ]
    c.poly(rock, fill=255)
    # Negative-space asteroid impact craters & fracture line
    c.circle(74, 25, 4.6, fill=0)
    c.circle(65, 35, 3.0, fill=0)
    c.circle(79, 39, 2.4, fill=0)
    # Shock fracture split where interceptors strike
    c.stroke([(55, 38), (64, 31), (70, 29)], width=2.2, fill=0, smooth=False)

    # Deflected curved trajectory dashed arc sweeping off upper-left
    for a0, a1 in [(200, 216), (224, 240), (248, 264)]:
        c.ring_arc(80, 62, 54, a0, a1, width=2.8, fill=255)
    c.poly([(50, 9), (61, 7), (56, 16)], fill=255)

    # Volley of 3 sleek delta-fin interceptor missiles streaking from lower-left!
    def missile(mx, my, ang_deg=-42.0, sc=1.0):
        # Local nose pointing +x, rotated by ang_deg
        pts_local = [
            (11 * sc, 0),          # nose tip
            (4 * sc, -3.2 * sc),
            (-5 * sc, -3.0 * sc),
            (-9 * sc, -6.5 * sc),  # top fin
            (-7 * sc, -2.0 * sc),
            (-9 * sc, 0),
            (-7 * sc, 2.0 * sc),
            (-9 * sc, 6.5 * sc),   # bottom fin
            (-5 * sc, 3.0 * sc),
            (4 * sc, 3.2 * sc),
        ]
        pts = [_rot_pt(mx + x, my + y, mx, my, ang_deg) for x, y in pts_local]
        c.poly(pts, fill=255)
        # Sleek fuselage window cutout
        p_cut = _rot_pt(mx + 2 * sc, my, mx, my, ang_deg)
        c.circle(p_cut[0], p_cut[1], 1.3 * sc, fill=0)
        # Tapered exhaust plume trailing behind missile
        t0 = _rot_pt(mx - 10 * sc, my, mx, my, ang_deg)
        t1 = _rot_pt(mx - 26 * sc, my, mx, my, ang_deg)
        c.taper_stroke([t0, t1], w0=3.4 * sc, w1=0.7 * sc, fill=255, smooth=False)

    # Lead interceptor + two flanking wingman interceptors in echelon formation
    missile(44, 52, ang_deg=-42, sc=1.15)
    missile(27, 62, ang_deg=-42, sc=0.92)
    missile(46, 74, ang_deg=-42, sc=0.92)

    # Kinetic impact flash star between lead interceptor and asteroid
    c.star(55, 42, r_out=7.8, r_in=2.4, n=4, rot_deg=0, fill=255)


def draw_computing_body(c: SilhouetteCanvas):
    """计算体: Bio-crystal harmonic hexagonal core with vascular neural circuit tendrils."""
    cx, cy = 50.0, 50.0

    # 6 radiating bio-neural circuit tendrils ending in circular synaptic/botanical buds
    for i in range(6):
        ang = math.radians(i * 60 - 90)
        ca, sa = math.cos(ang), math.sin(ang)
        # Primary radial conduit
        p0 = (cx + 18 * ca, cy + 18 * sa)
        p1 = (cx + 30 * ca, cy + 30 * sa)
        p2 = (cx + 38 * ca, cy + 38 * sa)
        c.stroke([p0, p2], width=3.8, fill=255)
        # Synaptic node bud at tip
        c.circle(p2[0], p2[1], 5.6, fill=255)
        c.circle(p2[0], p2[1], 2.3, fill=0)

        # Secondary branching organic vascular twig at +-22 deg
        for sign in (-1, 1):
            a2 = ang + math.radians(sign * 24)
            b_end = (cx + 37 * math.cos(a2), cy + 37 * math.sin(a2))
            c.taper_stroke([p1, b_end], w0=2.8, w1=1.6, fill=255, smooth=False)
            c.circle(b_end[0], b_end[1], 2.4, fill=255)

    # Outer harmonic resonance ring linking the 6 branches
    c.circle(cx, cy, 28.5, fill=0)
    c.ring_arc(cx, cy, 26.5, 0, 360, width=2.4, fill=255)

    # Central faceted hexagonal bio-crystal core
    hex_out = []
    hex_in = []
    for i in range(6):
        a = math.radians(i * 60 - 90)
        hex_out.append((cx + 21.5 * math.cos(a), cy + 21.5 * math.sin(a)))
        hex_in.append((cx + 12.0 * math.cos(a), cy + 12.0 * math.sin(a)))
    c.poly(hex_out, fill=255)
    c.poly(hex_in, fill=0)
    # Inner crystal facets & central harmonic seed
    for i in range(6):
        a = math.radians(i * 60 - 90)
        c.stroke(
            [(cx + 11.5 * math.cos(a), cy + 11.5 * math.sin(a)),
             (cx + 21.5 * math.cos(a), cy + 21.5 * math.sin(a))],
            width=1.8, fill=0,
        )
    c.circle(cx, cy, 6.2, fill=255)
    c.circle(cx, cy, 2.2, fill=0)


def draw_ascension(c: SilhouetteCanvas):
    """飞升: Radiant ascending star/seed borne aloft on sweeping feathered wings."""
    # Sweeping symmetrical feathered wings unfurling dynamically upward and outward
    def wing(sign):
        # sign = -1 (left wing), +1 (right wing)
        base = [
            (50 + sign * 6, 78),
            (50 + sign * 18, 66),
            (50 + sign * 33, 52),
            (50 + sign * 42, 30),
            (50 + sign * 38, 26),
            (50 + sign * 28, 38),
            (50 + sign * 17, 47),
            (50 + sign * 8, 56),
        ]
        c.smooth_poly(base, fill=255)
        # Layered primary feather blades extending outward with crisp negative-space notches
        feathers = [
            ((50 + sign * 22, 48), (50 + sign * 42, 30), 6.2),
            ((50 + sign * 20, 56), (50 + sign * 41, 45), 5.6),
            ((50 + sign * 18, 63), (50 + sign * 37, 58), 5.2),
            ((50 + sign * 14, 70), (50 + sign * 30, 70), 4.6),
            ((50 + sign * 10, 76), (50 + sign * 22, 80), 4.0),
        ]
        for p0, p1, w in feathers:
            c.taper_stroke([p0, p1], w0=w, w1=1.4, mid_w=w * 0.9, fill=255, smooth=False)
        # Crisp negative-space feather separation slots
        slots = [
            ((50 + sign * 25, 51), (50 + sign * 41, 39)),
            ((50 + sign * 22, 59), (50 + sign * 39, 53)),
            ((50 + sign * 18, 66), (50 + sign * 33, 65)),
            ((50 + sign * 14, 73), (50 + sign * 26, 76)),
        ]
        for s0, s1 in slots:
            c.stroke([s0, s1], width=2.0, fill=0, cap='round')

    wing(-1)
    wing(1)

    # Central ascending pillar of light / spacecraft trail rising straight up
    c.taper_stroke([(50, 90), (50, 56), (50, 34)], w0=2.2, w1=9.0, mid_w=5.8, fill=255, smooth=False)
    # Sleek negative-space core line inside ascension beam
    c.taper_stroke([(50, 84), (50, 52)], w0=1.2, w1=2.6, fill=0, smooth=False)

    # Radiant ascending star-seed at top center (cut thin halo first for crisp separation)
    c.star(50, 24, r_out=18.5, r_in=6.2, n=4, rot_deg=-90, fill=0)
    c.star(50, 24, r_out=16.0, r_in=5.0, n=4, rot_deg=-90, fill=255)
    c.circle(50, 24, 3.0, fill=0)

    # Flanking distant cosmos stars
    c.star(24, 18, r_out=5.2, r_in=1.7, n=4, rot_deg=-90, fill=255)
    c.star(76, 18, r_out=5.2, r_in=1.7, n=4, rot_deg=-90, fill=255)


NODE_DRAWERS = {
    '工具使用': draw_tool_use,
    '火种保存': draw_fire_keeping,
    '社会学习': draw_social_learning,
    '语言': draw_language,
    '熟食': draw_cooked_food,
    '叙事': draw_narrative,
    '文化累积': draw_cultural_accum,
    '艺术与葬仪': draw_art_funerary,
    '定居': draw_settlement,
    '驯化': draw_domestication,
    '冶炼': draw_smelting,
    '计数与记录': draw_counting,
    '天象观测': draw_astronomy,
    '行星防御': draw_planetary_defense,
    '深空拦截': draw_deep_space_intercept,
    '计算体': draw_computing_body,
    '飞升': draw_ascension,
}


def generate_nodes():
    os.makedirs(IMG_DIR, exist_ok=True)
    generated = []
    for nid in CIV_NODE_IDS:
        drawer = NODE_DRAWERS[nid]
        cv = SilhouetteCanvas(SS_SIZE)
        drawer(cv)
        im = cv.render_156()
        out_path = os.path.join(IMG_DIR, 'n_%s.png' % nid)
        im.save(out_path, format='PNG', optimize=True)
        generated.append(out_path)
    return generated


# ============================================================================
# Part 2: Layered Atmospheric Paleo-Disaster 3:1 Illustrations (900x300 JPG)
# ============================================================================

def _smooth_noise(h, w, gh, gw, rng):
    """Fast bicubic-upsampled smooth value noise in [0, 1]."""
    grid = rng.random((gh, gw), dtype=np.float32)
    if gh == 1 and h == 1:
        im = Image.fromarray(grid, mode='F').resize((w, 1), Image.BICUBIC)
        arr = np.asarray(im, dtype=np.float32)
    else:
        im = Image.fromarray(grid, mode='F').resize((w, h), Image.BICUBIC)
        arr = np.asarray(im, dtype=np.float32)
    mn, mx = float(arr.min()), float(arr.max())
    if mx > mn:
        arr = (arr - mn) / (mx - mn)
    return np.clip(arr, 0.0, 1.0)


def _fbm(h, w, octaves, rng, ridged=False):
    """Multi-octave fBm or ridged multifractal field in [0, 1]."""
    acc = np.zeros((h, w), dtype=np.float32)
    wsum = 0.0
    for gh, gw, wt in octaves:
        n = _smooth_noise(h, w, gh, gw, rng)
        if ridged:
            n = 1.0 - np.abs(2.0 * n - 1.0)
            n = n * n
        acc += n * wt
        wsum += wt
    return np.clip(acc / (wsum or 1.0), 0.0, 1.0)


def _warp_field(field, dx, dy, strength):
    """Domain-warp a 2D array by displacement fields dx, dy in [-1, 1]."""
    h, w = field.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sx = np.clip(xx + (dx - 0.5) * strength, 0, w - 1).astype(np.int32)
    sy = np.clip(yy + (dy - 0.5) * strength, 0, h - 1).astype(np.int32)
    return field[sy, sx]


def _color_lerp(stops, t):
    """Interpolate RGB color array from list of (pos, (r, g, b)) stops over t in [0, 1]."""
    t = np.clip(t, 0.0, 1.0)
    out = np.zeros(t.shape + (3,), dtype=np.float32)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        mask = (t >= p0) & (t <= p1) if i == len(stops) - 2 else (t >= p0) & (t < p1)
        if not np.any(mask):
            continue
        f = (t[mask] - p0) / max(1e-6, p1 - p0)
        for ch in range(3):
            out[mask, ch] = c0[ch] * (1.0 - f) + c1[ch] * f
    return out


def _draw_fern_frond(draw, bx, by, angle_deg, length, width, fill, rng, fronds=15):
    """Paint an organic Mesozoic fern or cycad frond silhouette on a PIL Draw."""
    rad = math.radians(angle_deg)
    ex = bx + length * math.cos(rad)
    ey = by + length * math.sin(rad)
    # Slightly drooping rachis spline
    mx = (bx + ex) * 0.5 + math.sin(rad) * length * 0.08
    my = (by + ey) * 0.5 + abs(math.cos(rad)) * length * 0.08 + length * 0.06
    pts = _bezier_cubic((bx, by), (mx, my), (mx, my), (ex, ey), steps=fronds + 2)
    draw.line(pts, fill=fill, width=max(2, int(width * 0.09)))
    for i in range(2, len(pts) - 1):
        t = i / float(len(pts) - 1)
        px, py = pts[i]
        dx = pts[i + 1][0] - pts[i - 1][0]
        dy = pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux
        plen = width * math.sin(t * math.pi) ** 0.72 * (0.85 + 0.3 * rng.random())
        for side in (-1, 1):
            tx = px + (nx * side * 0.85 + ux * 0.48) * plen
            ty = py + (ny * side * 0.85 + uy * 0.48) * plen
            wleaf = max(2.0, plen * 0.24)
            poly = [
                (px - ux * wleaf * 0.5, py - uy * wleaf * 0.5),
                ((px + tx) * 0.5 + ux * wleaf * 0.45, (py + ty) * 0.5 + uy * wleaf * 0.45),
                (tx, ty),
                ((px + tx) * 0.5 - ux * wleaf * 0.35, (py + ty) * 0.5 - uy * wleaf * 0.35),
            ]
            draw.polygon(poly, fill=fill)


def _draw_conifer(draw, bx, by, height, spread, fill, rng, lean=0.0):
    """Paint a rugged irregular prehistoric araucaria/conifer silhouette."""
    tx = bx + lean
    ty = by - height
    draw.polygon([
        (bx - height * 0.036, by),
        (bx + height * 0.036, by),
        (tx + height * 0.010, ty),
        (tx - height * 0.010, ty),
    ], fill=fill)
    tiers = 13
    for i in range(tiers):
        t = i / float(tiers - 1)
        y = ty + height * (0.04 + 0.80 * t)
        x = tx + (bx - tx) * (0.04 + 0.80 * t)
        for side in (-1, 1):
            asym = 1.18 if (side > 0 and lean > 0) or (side < 0 and lean < 0) else 0.78
            w = spread * asym * (0.18 + 0.92 * (t ** 0.72)) * (0.65 + 0.55 * rng.random())
            droop = w * (0.06 + 0.24 * rng.random())
            ex = x + side * w
            ey = y + droop
            # Irregular multi-tuft pine branchlet cluster
            draw.polygon([
                (x, y - 5),
                (x + side * w * 0.35, y - w * 0.14 * rng.random()),
                (x + side * w * 0.65, y - w * 0.06),
                (ex, ey),
                (x + side * w * 0.72, ey + 6 + 6 * rng.random()),
                (x + side * w * 0.38, y + w * 0.16),
                (x, y + 6),
            ], fill=fill)


def _draw_craggy_cliff(draw, x_start, x_end, y_base, y_top_fn, fill, rng, steps=42):
    """Draw an organic fractal-jagged cliff/escarpment silhouette."""
    pts = [(x_start, y_base)]
    xs = np.linspace(x_start, x_end, steps)
    jit = rng.normal(0.0, 1.0, steps)
    # Smooth jitter slightly while keeping jagged crag teeth
    jit = np.convolve(jit, [0.2, 0.6, 0.2], mode='same')
    for i, x in enumerate(xs):
        t = i / float(max(1, steps - 1))
        y = y_top_fn(t) + jit[i] * 14.0 * math.sin(t * math.pi)
        pts.append((float(x), float(y)))
    pts.append((x_end, y_base))
    draw.polygon(pts, fill=fill)


def _draw_pterosaur(draw, cx, cy, span, fill, bank_deg=0.0):
    """Paint a distant gliding Mesozoic pterosaur silhouette in the sky."""
    pts_local = [
        (-span * 0.5, -span * 0.12),
        (-span * 0.18, -span * 0.02),
        (0, -span * 0.09),
        (span * 0.08, -span * 0.04),
        (span * 0.22, -span * 0.03),
        (span * 0.5, -span * 0.14),
        (span * 0.20, span * 0.05),
        (0, span * 0.09),
        (-span * 0.22, span * 0.05),
    ]
    pts = [_rot_pt(cx + px, cy + py, cx, cy, bank_deg) for px, py in pts_local]
    draw.polygon(pts, fill=fill)


def _finalize_crisis_rgb(buf, rng, vignette_strength=0.62, grain=4.6):
    """Apply vignette, filmic tone curve, subtle painterly grain, downsample to 900x300."""
    h, w, _ = buf.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / float(w) - 0.5) * 2.0
    ny = (yy / float(h) - 0.5) * 2.0
    # Wide elliptical vignette tailored for 3:1 frame
    r2 = (nx * 0.86) ** 2 + (ny * 1.02) ** 2
    vig = np.clip(1.0 - vignette_strength * (r2 ** 1.45), 0.18, 1.0)
    buf = buf * vig[:, :, None]

    # Filmic S-curve contrast in [0, 1]
    u = np.clip(buf / 255.0, 0.0, 1.0)
    u = u * u * (3.0 - 2.0 * u) * 0.32 + u * 0.68
    buf = u * 255.0

    # Painterly micro-texture + fine film grain
    if grain > 0:
        g = rng.normal(0.0, grain, (h, w, 1)).astype(np.float32)
        buf = buf + g

    arr = np.clip(buf, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, mode='RGB')
    im = im.resize((CRISIS_W, CRISIS_H), Image.LANCZOS)
    return im


def render_ete():
    """201 Ma End-Triassic Extinction: CAMP rift volcanism, towering ash plume, magma rivers."""
    rng = np.random.default_rng(20141)
    W, H = CRISIS_W * CRISIS_SS, CRISIS_H * CRISIS_SS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    u1 = u[0]
    aspect = float(W) / float(H)  # 3.0

    # 1) Fiery brooding volcanic sky + true-aspect circular eruption furnace glow
    sky = _color_lerp([
        (0.00, (9, 7, 11)),
        (0.28, (30, 14, 14)),
        (0.55, (86, 28, 14)),
        (0.78, (176, 62, 18)),
        (1.00, (248, 146, 48)),
    ], np.clip(v * 1.12, 0.0, 1.0))

    # True circular distance from primary CAMP fissure caldera at (0.43, 0.60)
    d_main = np.sqrt(((u - 0.43) * aspect) ** 2 + (v - 0.60) ** 2)
    eruption_glow = np.exp(-d_main * 1.55)
    sky += eruption_glow[:, :, None] * np.array([255, 138, 40], dtype=np.float32) * 0.92

    # Secondary magma vent glow at right horizon (0.76, 0.64)
    d_sec = np.sqrt(((u - 0.76) * aspect) ** 2 + (v - 0.64) ** 2)
    sec_glow = np.exp(-d_sec * 1.9)
    sky += sec_glow[:, :, None] * np.array([228, 84, 24], dtype=np.float32) * 0.68

    # 2) Dramatic multi-octave domain-warped pyroclastic ash thunderhead & mushroom plume!
    wx = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    wy = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    raw_c = _fbm(H, W, [(6, 18, 0.35), (16, 46, 0.30), (38, 110, 0.22), (82, 230, 0.13)], rng)
    billow = _fbm(H, W, [(8, 24, 0.45), (22, 66, 0.35), (56, 165, 0.20)], rng, ridged=True)
    clouds = _warp_field(raw_c * 0.68 + billow * 0.32, wx, wy, strength=110.0)

    # Towering eruptive column rising from u=0.43 and mushrooming across upper sky
    col_w = 0.055 + (np.clip(0.66 - v, 0, 1) ** 1.35) * 0.48
    plume = np.exp(-((u - 0.43 - 0.06 * (0.6 - v)) / col_w) ** 2 * 1.65) * np.clip((0.68 - v) * 3.0, 0, 1)
    # Secondary billowing ash head from right vent
    plume2 = np.exp(-((u - 0.76 + 0.04 * (0.6 - v)) / (0.05 + np.clip(0.66 - v, 0, 1) * 0.26)) ** 2 * 1.9) * np.clip((0.68 - v) * 2.5, 0, 1)
    c_dens = np.clip(clouds * 0.78 + plume * 0.62 + plume2 * 0.38 - np.clip(v - 0.62, 0, 1) * 0.9, 0, 1)

    # Volumetric firelight under-lighting on cloud billows (vertical gradient catches glow from below)
    dy_c = np.clip(np.gradient(c_dens, axis=0) * 34.0, 0, 1)
    fire_light = np.clip((eruption_glow + sec_glow * 0.65) * (0.52 + 0.95 * dy_c) * (1.0 - c_dens * 0.48), 0, 1)
    cloud_col = _color_lerp([
        (0.00, (13, 10, 13)),
        (0.30, (36, 19, 17)),
        (0.62, (124, 42, 17)),
        (0.86, (232, 114, 38)),
        (1.00, (255, 206, 116)),
    ], fire_light)
    alpha_c = np.clip((c_dens - 0.20) * 1.48, 0, 0.94)
    buf = sky * (1.0 - alpha_c[:, :, None]) + cloud_col * alpha_c[:, :, None]

    # Incandescent volcanic fire-fountain erupting at base of main plume (0.43, 0.56)
    fountain = np.exp(-(((u - 0.43) * aspect / 0.13) ** 2 + ((v - 0.56) / 0.14) ** 2)) * (0.55 + 0.45 * billow)
    buf += fountain[:, :, None] * np.array([255, 165, 58], dtype=np.float32) * 0.85

    # 3) Multi-layered jagged flood-basalt rift mountain ranges with atmospheric depth
    ridge_far = _fbm(1, W, [(1, 12, 0.40), (1, 34, 0.30), (1, 88, 0.20), (1, 210, 0.10)], rng)[0]
    h_far = 0.54 + 0.12 * (ridge_far - 0.5) - 0.11 * np.exp(-((u1 - 0.43) / 0.11) ** 2) - 0.08 * np.exp(-((u1 - 0.76) / 0.13) ** 2)
    m_far = v >= h_far[None, :]
    col_far = _color_lerp([(0.0, (58, 24, 17)), (0.45, (28, 13, 12)), (1.0, (12, 8, 9))], np.clip((v - h_far[None, :]) * 4.5, 0, 1))
    rim_far = np.exp(-np.abs(v - h_far[None, :]) * 105.0) * np.clip(eruption_glow + sec_glow * 0.7, 0, 1)
    buf = np.where(m_far[:, :, None], col_far, buf)
    buf += rim_far[:, :, None] * np.array([255, 152, 52], dtype=np.float32) * 0.92

    # Second closer basalt mesa terrace framing the split valley
    ridge_mid = _fbm(1, W, [(1, 9, 0.42), (1, 26, 0.30), (1, 70, 0.18), (1, 170, 0.10)], rng)[0]
    valley_dip = 0.14 * np.exp(-((u1 - 0.47) / 0.20) ** 2)
    h_mid = 0.61 + 0.09 * (ridge_mid - 0.5) + valley_dip
    m_mid = v >= h_mid[None, :]
    rock_tex = _fbm(H, W, [(18, 48, 0.45), (48, 128, 0.35), (110, 280, 0.20)], rng, ridged=True)
    col_mid = _color_lerp([(0.0, (24, 12, 11)), (0.6, (14, 8, 9)), (1.0, (8, 5, 6))],
                          np.clip((v - h_mid[None, :]) * 4.0 + (1.0 - rock_tex) * 0.25, 0, 1))
    # Basalt ridges catch fiery orange side-light from lava floor
    col_mid += (rock_tex ** 2.2)[:, :, None] * eruption_glow[:, :, None] * np.array([92, 34, 14], dtype=np.float32) * 0.65
    buf = np.where(m_mid[:, :, None], col_mid, buf)

    # 4) Cracked Pangaea rift floor: braided glowing magma rivers & incandescent fracture web
    rift_mask = v > 0.62
    persp_x = (u - 0.45) / np.clip(v - 0.52, 0.05, 1.0)
    cracks = _fbm(H, W, [(10, 26, 0.40), (26, 68, 0.35), (64, 160, 0.25)], rng, ridged=True)
    cracks_w = _warp_field(cracks, wx, wy, strength=38.0)

    # Main meandering lava river + braided side tributary
    riv1 = 0.45 + 0.13 * np.sin((v - 0.60) * 10.5) + 0.04 * (wx - 0.5)
    riv2 = 0.56 - 0.09 * np.cos((v - 0.60) * 8.0) + 0.04 * (wy - 0.5)
    d_r1 = np.abs(u - riv1) / np.clip((v - 0.57) * 0.28, 0.008, 0.22)
    d_r2 = np.abs(u - riv2) / np.clip((v - 0.62) * 0.15, 0.006, 0.12)
    lava_main = np.exp(-(d_r1 ** 1.5) * 2.5) + 0.68 * np.exp(-(d_r2 ** 1.6) * 3.0)
    # Dark cooling basalt crust islands floating inside the molten river
    crust_cut = np.clip((cracks_w - 0.52) * 2.1, 0, 1)
    fissures = np.clip((cracks_w - 0.68) * 3.6, 0, 1) * np.exp(-(persp_x * 0.62) ** 2)
    lava_int = np.clip(lava_main * (0.55 + 0.55 * crust_cut) + fissures * 0.82, 0, 1) * np.clip((v - 0.61) * 9.5, 0, 1)

    lava_col = _color_lerp([
        (0.00, (18, 9, 9)),
        (0.25, (112, 22, 10)),
        (0.55, (226, 74, 16)),
        (0.80, (255, 174, 52)),
        (1.00, (255, 245, 198)),
    ], lava_int)
    lava_bloom = gaussian_filter(lava_int, sigma=12.0)
    buf = np.where(rift_mask[:, :, None], buf * (1.0 - lava_int[:, :, None] * 0.85) + lava_col * (lava_int[:, :, None] * 0.85), buf)
    buf += (lava_int ** 1.35)[:, :, None] * lava_col * 0.58
    buf += lava_bloom[:, :, None] * np.array([235, 86, 20], dtype=np.float32) * 0.44

    # 5) Foreground craggy basalt escarpments, windblown embers, scorched Triassic flora
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Distant fleeing pterosaur silhouettes in the glowing smoky sky
    _draw_pterosaur(dr, int(W * 0.25), int(H * 0.30), 42, (24, 12, 12, 210), bank_deg=-12)
    _draw_pterosaur(dr, int(W * 0.29), int(H * 0.25), 28, (28, 14, 13, 180), bank_deg=-6)
    _draw_pterosaur(dr, int(W * 0.63), int(H * 0.34), 34, (24, 12, 12, 190), bank_deg=14)

    # Windblown glowing embers & hot ash streaks
    for _ in range(230):
        ex = float(rng.uniform(0, W))
        ey = float(rng.uniform(0, H))
        r = float(rng.uniform(0.9, 2.8))
        a = int(rng.integers(95, 235))
        dr.ellipse([ex - r, ey - r, ex + r, ey + r],
                   fill=(255, int(rng.integers(125, 230)), int(rng.integers(45, 115)), a))
        dr.line([(ex, ey), (ex + r * 4.2, ey - r * 1.6)], fill=(255, 130, 42, a // 2), width=1)

    # Organic craggy foreground cliffs framing left & right edges
    _draw_craggy_cliff(dr, 0, int(W * 0.26), H, lambda t: H * (0.44 + 0.56 * (t ** 1.15)), (9, 6, 7, 255), rng)
    _draw_craggy_cliff(dr, int(W * 0.72), W, H, lambda t: H * (1.0 - 0.52 * (t ** 1.15)), (8, 5, 7, 255), rng)

    _draw_conifer(dr, int(W * 0.055), int(H * 0.54), int(H * 0.36), int(W * 0.036), (9, 6, 7, 255), rng, lean=16)
    _draw_conifer(dr, int(W * 0.125), int(H * 0.69), int(H * 0.27), int(W * 0.028), (10, 6, 7, 255), rng, lean=12)
    _draw_fern_frond(dr, int(W * 0.94), int(H * 0.72), -142, 195, 44, (8, 5, 6, 255), rng)
    _draw_fern_frond(dr, int(W * 0.88), int(H * 0.85), -118, 160, 38, (8, 5, 6, 255), rng)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_crisis_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.60, grain=4.2)


def render_toae():
    """183 Ma Toarcian Oceanic Anoxia: toxic emerald-sulfur Tethys sea & Karoo volcanic plumes."""
    rng = np.random.default_rng(18351)
    W, H = CRISIS_W * CRISIS_SS, CRISIS_H * CRISIS_SS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    u1 = u[0]
    aspect = float(W) / float(H)
    hor = 0.52

    # 1) Suffocating greenhouse sky: deep petrol teal -> toxic olive-ochre horizon
    sky_t = np.clip(v / hor, 0.0, 1.0)
    sky = _color_lerp([
        (0.00, (5, 14, 16)),
        (0.36, (15, 36, 34)),
        (0.70, (50, 78, 52)),
        (0.90, (132, 114, 54)),
        (1.00, (176, 128, 56)),
    ], sky_t)

    # True-aspect circular Karoo volcanic eruption glow on left horizon (u=0.22)
    d_karoo = np.sqrt(((u - 0.22) * aspect) ** 2 + (v - (hor - 0.06)) ** 2)
    karoo_glow = np.exp(-d_karoo * 1.85)
    sky += karoo_glow[:, :, None] * np.array([218, 76, 26], dtype=np.float32) * 0.86

    # True-aspect circular pale toxic sun diffusing through sulfur haze at (0.60, 0.30)
    d_sun = np.sqrt(((u - 0.60) * aspect) ** 2 + (v - 0.30) ** 2)
    sun_disc = np.exp(-(d_sun / 0.065) ** 2)
    sun_halo = np.exp(-d_sun * 2.2) * 0.62 + sun_disc * 0.95
    sky += sun_halo[:, :, None] * np.array([210, 218, 124], dtype=np.float32) * 0.72

    # Multi-layered domain-warped storm clouds + rising Karoo volcanic ash plume!
    wx = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    wy = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    cl_raw = _fbm(H, W, [(6, 16, 0.35), (16, 42, 0.30), (38, 98, 0.22), (82, 210, 0.13)], rng)
    clouds = _warp_field(cl_raw, wx, wy, strength=85.0)

    # Billowing volcanic ash plume rising from Karoo volcano (0.22) and trailing right across sky
    ash_x = 0.22 + np.clip(hor - 0.08 - v, 0, 1) * 0.68
    ash_w = 0.05 + np.clip(hor - 0.08 - v, 0, 1) * 0.32
    ash_plume = np.exp(-((u - ash_x) / ash_w) ** 2 * 1.45) * np.clip((hor - 0.06 - v) * 4.0, 0, 1) * (0.55 + 0.45 * clouds)

    c_alpha = np.clip((clouds - 0.26) * 1.28 + ash_plume * 0.55, 0, 0.88) * (v < hor + 0.03)
    c_col = _color_lerp([
        (0.00, (9, 19, 19)),
        (0.45, (30, 48, 38)),
        (0.80, (124, 120, 62)),
        (1.00, (206, 118, 52)),
    ], np.clip(sun_halo * 0.58 + karoo_glow * 0.85 * (1.0 - ash_plume * 0.4), 0, 1))
    buf = sky * (1.0 - c_alpha[:, :, None]) + c_col * c_alpha[:, :, None]

    # 2) Jagged Karoo volcanic mountain chain + far sea-stacks along horizon
    kridge = _fbm(1, W, [(1, 14, 0.42), (1, 42, 0.32), (1, 110, 0.16), (1, 240, 0.10)], rng)[0]
    volc_h = (
        hor
        - 0.105 * np.exp(-((u1 - 0.22) / 0.065) ** 2) * (0.85 + 0.30 * kridge)
        - 0.060 * np.exp(-((u1 - 0.10) / 0.085) ** 2) * (0.8 + 0.4 * kridge)
        - 0.035 * np.exp(-((u1 - 0.34) / 0.055) ** 2) * kridge
        - 0.028 * np.exp(-((u1 - 0.82) / 0.025) ** 2)  # jagged far sea-stack on right
    )
    volc_mask = (v >= volc_h[None, :]) & (v <= hor + 0.006)
    volc_col = _color_lerp([(0.0, (44, 24, 18)), (0.6, (18, 17, 17)), (1.0, (11, 14, 14))],
                           np.clip((v - volc_h[None, :]) * 14.0, 0, 1))
    buf = np.where(volc_mask[:, :, None], volc_col, buf)
    # Molten crater glow at volcano summit
    d_crater = np.sqrt(((u - 0.22) * aspect) ** 2 + (v - (hor - 0.098)) ** 2)
    buf += np.exp(-d_crater * 19.0)[:, :, None] * np.array([255, 134, 40], dtype=np.float32) * 1.05

    # 3) Turbulent dark anoxic Tethys ocean below horizon with realistic perspective wavelets!
    sea_mask = v >= hor
    sea_d = np.clip((v - hor) / (1.0 - hor), 0.0, 1.0)
    # Perspective-foreshortened multi-scale waves (finer near horizon, broader in foreground)
    w_fine = _fbm(H, W, [(42, 16, 0.30), (96, 36, 0.35), (195, 76, 0.35)], rng)
    w_broad = _fbm(H, W, [(16, 8, 0.45), (38, 18, 0.55)], rng)
    waves = w_fine * (1.0 - sea_d * 0.45) + w_broad * (0.45 + sea_d * 0.45)
    swirl = _warp_field(_fbm(H, W, [(10, 22, 0.5), (26, 60, 0.5)], rng), wx, wy, strength=95.0)

    sea_base = _color_lerp([
        (0.00, (54, 76, 54)),
        (0.22, (20, 46, 38)),
        (0.58, (10, 27, 25)),
        (1.00, (5, 13, 14)),
    ], sea_d)

    # Eerie greenish-sulfur toxic anoxic blooms & dark dead-water bands
    anox_bloom = np.clip((swirl - 0.47) * 2.6, 0, 1) * np.clip(sea_d * 1.7, 0, 1) * (0.65 + 0.35 * waves)
    sea_base += anox_bloom[:, :, None] * np.array([76, 146, 68], dtype=np.float32) * 0.65

    # Sharp sparkling horizontal wave specular glints reflecting toxic sun & Karoo volcano
    crest = np.clip((waves - 0.52) * 3.8, 0, 1) ** 1.4
    sun_col = np.exp(-((u - 0.60 + (waves - 0.5) * 0.10) / (0.032 + sea_d * 0.13)) ** 2) * (0.28 + 0.95 * crest)
    karoo_col = np.exp(-((u - 0.22 + (waves - 0.5) * 0.09) / (0.035 + sea_d * 0.11)) ** 2) * (0.25 + 0.90 * crest)
    sea_base += sun_col[:, :, None] * np.array([204, 214, 108], dtype=np.float32) * 0.85
    sea_base += karoo_col[:, :, None] * np.array([218, 86, 34], dtype=np.float32) * 0.64
    # Subtle pale scum/foam streaks drifting on anoxic sea surface
    scum = np.clip((w_fine - 0.68) * 3.5, 0, 1) * np.clip(swirl - 0.42, 0, 1) * sea_d
    sea_base += scum[:, :, None] * np.array([124, 152, 92], dtype=np.float32) * 0.55

    # Low toxic sulfidic mist band hugging horizon
    h_mist = np.exp(-((v - hor) / 0.045) ** 2) * (0.45 + 0.55 * clouds)
    buf = np.where(sea_mask[:, :, None], sea_base, buf)
    buf = buf * (1.0 - h_mist[:, :, None] * 0.42) + np.array([106, 128, 76], dtype=np.float32) * (h_mist[:, :, None] * 0.42)

    # 4) Foreground craggy dark wet coastal cliffs & lush Jurassic fern/cycad silhouettes
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    _draw_craggy_cliff(dr, int(W * 0.64), W, H, lambda t: H * (1.0 - 0.42 * (t ** 1.1)), (6, 13, 12, 255), rng)
    _draw_craggy_cliff(dr, 0, int(W * 0.22), H, lambda t: H * (0.64 + 0.36 * (t ** 1.05)), (6, 12, 12, 255), rng)

    # Jurassic fern & cycad canopy framing both coasts
    _draw_fern_frond(dr, int(W * 0.96), int(H * 0.64), -148, 235, 52, (5, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.91), int(H * 0.74), -126, 200, 44, (5, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.84), int(H * 0.84), -108, 165, 36, (5, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.04), int(H * 0.70), -34, 185, 40, (5, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.01), int(H * 0.84), -18, 155, 34, (5, 11, 10, 255), rng)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_crisis_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.60, grain=4.0)


def render_jkle():
    """145 Ma Jurassic-Cretaceous Cooling & Sea-Level Drop: frigid sky, ice halo, exposed shelf."""
    rng = np.random.default_rng(14501)
    W, H = CRISIS_W * CRISIS_SS, CRISIS_H * CRISIS_SS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    u1 = u[0]
    aspect = float(W) / float(H)
    hor = 0.53

    # 1) Cold crisp glacial twilight sky
    sky_t = np.clip(v / hor, 0.0, 1.0)
    sky = _color_lerp([
        (0.00, (5, 12, 20)),
        (0.35, (14, 34, 48)),
        (0.70, (44, 86, 106)),
        (0.92, (124, 170, 184)),
        (1.00, (178, 204, 210)),
    ], sky_t)

    # True-aspect circular cold polar sun + subtle 22-deg ice-crystal sun-dog halo!
    sx, sy = 0.67, 0.36
    d_sun = np.sqrt(((u - sx) * aspect) ** 2 + (v - sy) ** 2)
    sun_disc = np.exp(-(d_sun / 0.055) ** 2)
    sun_core = sun_disc * 1.15 + np.exp(-d_sun * 2.4) * 0.52
    ice_halo = np.exp(-((d_sun - 0.31) / 0.032) ** 2) * 0.22
    # Two faint parhelia (sun dogs) on left & right of halo ring
    d_dog_l = np.sqrt(((u - (sx - 0.31 / aspect)) * aspect) ** 2 + ((v - sy) * 1.35) ** 2)
    d_dog_r = np.sqrt(((u - (sx + 0.31 / aspect)) * aspect) ** 2 + ((v - sy) * 1.35) ** 2)
    sundogs = (np.exp(-d_dog_l * 12.0) + np.exp(-d_dog_r * 12.0)) * 0.36

    sky += sun_core[:, :, None] * np.array([224, 240, 246], dtype=np.float32) * 0.72
    sky += (ice_halo + sundogs)[:, :, None] * np.array([158, 214, 232], dtype=np.float32)
    # Pale cold winter amber twilight strip near horizon
    twilight = np.exp(-((v - hor) / 0.065) ** 2) * np.exp(-((u - sx) / 0.42) ** 2)
    sky += twilight[:, :, None] * np.array([148, 122, 92], dtype=np.float32) * 0.30

    # Wind-sheared polar cirrus clouds
    wx = _fbm(H, W, [(5, 16, 0.65), (14, 42, 0.35)], rng)
    cirrus_raw = _fbm(H, W, [(10, 8, 0.38), (26, 18, 0.34), (62, 46, 0.28)], rng)
    cirrus = _warp_field(cirrus_raw, wx, wx, strength=75.0)
    c_alpha = np.clip((cirrus - 0.38) * 1.38, 0, 0.72) * (v < hor)
    c_col = _color_lerp([(0.0, (22, 48, 66)), (0.6, (106, 152, 170)), (1.0, (214, 234, 242))],
                        np.clip(sky_t * 0.68 + sun_core * 0.55, 0, 1))
    buf = sky * (1.0 - c_alpha[:, :, None]) + c_col * c_alpha[:, :, None]

    # 2) Distant snow-dusted jagged Jurassic coastal mountain bluffs
    bluff_n = _fbm(1, W, [(1, 14, 0.42), (1, 38, 0.32), (1, 104, 0.16), (1, 230, 0.10)], rng)[0]
    bluff_h = hor - 0.14 * np.clip(0.58 - u1, 0, 1) * (0.62 + 0.72 * bluff_n) - 0.032 * np.exp(-((u1 - 0.48) / 0.09) ** 2) * (0.6 + 0.6 * bluff_n)
    bluff_m = (v >= bluff_h[None, :]) & (v <= hor + 0.01)
    bluff_d = np.clip((v - bluff_h[None, :]) * 14.0, 0, 1)
    bluff_col = _color_lerp([(0.0, (124, 158, 172)), (0.28, (36, 58, 72)), (1.0, (14, 26, 38))], bluff_d)
    buf = np.where(bluff_m[:, :, None], bluff_col, buf)

    # 3) Lower half: Realistic exposed ribbed carbonate tidal shelf (left/center) + retreating sea (right)
    ground = v >= hor
    gd = np.clip((v - hor) / (1.0 - hor), 0.0, 1.0)

    # Organic receding shoreline meandering from center-horizon to lower-right
    shore_n = _fbm(H, W, [(8, 14, 0.55), (22, 38, 0.30), (54, 96, 0.15)], rng)
    shore_u = 0.52 + 0.32 * (gd ** 0.85) + 0.065 * np.sin(gd * 5.8 + 0.5) + 0.09 * (shore_n - 0.5)
    is_sea = (u > shore_u) & ground
    is_shelf = (u <= shore_u) & ground

    # Retreating frigid sea with crisp perspective wavelets & cold solar reflection
    w_sea = _fbm(H, W, [(36, 14, 0.35), (84, 34, 0.35), (175, 72, 0.30)], rng)
    sea_col = _color_lerp([
        (0.0, (54, 92, 108)),
        (0.32, (20, 48, 64)),
        (0.72, (9, 24, 36)),
        (1.0, (5, 13, 22)),
    ], gd)
    crest = np.clip((w_sea - 0.52) * 3.6, 0, 1) ** 1.4
    sun_ref = np.exp(-((u - sx + (w_sea - 0.5) * 0.09) / (0.038 + gd * 0.14)) ** 2) * (0.30 + 0.95 * crest)
    sea_col += sun_ref[:, :, None] * np.array([204, 232, 242], dtype=np.float32) * 0.88

    # Realistic exposed rocky limestone shelf & drained reef flats (multi-octave ridged rock + wet silt)
    shelf_rock = _fbm(H, W, [(22, 16, 0.35), (56, 42, 0.35), (130, 96, 0.30)], rng, ridged=True)
    shelf_pool_n = _fbm(H, W, [(16, 12, 0.50), (42, 30, 0.30), (96, 72, 0.20)], rng)
    shelf_col = _color_lerp([
        (0.00, (86, 118, 128)),
        (0.28, (46, 72, 82)),
        (0.65, (20, 36, 48)),
        (1.00, (9, 18, 28)),
    ], np.clip(gd * 0.78 + (1.0 - shelf_rock) * 0.32, 0, 1))
    # Pale frost-dusted carbonate rock ridges catching cold twilight
    ridge_hi = np.clip((shelf_rock - 0.56) * 2.8, 0, 1) * (1.0 - gd * 0.32)
    shelf_col += ridge_hi[:, :, None] * np.array([124, 164, 178], dtype=np.float32) * 0.55

    # Organic irregular shallow mirror tide pools trapped on drained continental shelf!
    pool_f = np.clip((0.40 - shelf_pool_n) * 4.8, 0, 1) * is_shelf * np.clip((gd - 0.06) * 6.0, 0, 1)
    pool_sky = np.array([138, 184, 198], dtype=np.float32) * (0.55 + 0.45 * np.exp(-((u - sx) / 0.45) ** 2))[:, :, None]
    shelf_col = shelf_col * (1.0 - pool_f[:, :, None] * 0.74) + pool_sky * (pool_f[:, :, None] * 0.74)

    # Crisp frothy white surf edge where the retreating sea laps the exposed shelf
    foam = np.exp(-((u - shore_u) / 0.009) ** 2) * (0.45 + 0.55 * w_sea) * ground
    buf = np.where(is_sea[:, :, None], sea_col, buf)
    buf = np.where(is_shelf[:, :, None], shelf_col, buf)
    buf += foam[:, :, None] * np.array([204, 232, 240], dtype=np.float32) * 0.82

    # Freezing sea-mist drifting low over the exposed shelf
    mist = np.exp(-((v - hor - 0.015) / 0.05) ** 2) * (0.45 + 0.55 * shore_n)
    buf = buf * (1.0 - mist[:, :, None] * 0.40) + np.array([154, 192, 204], dtype=np.float32) * (mist[:, :, None] * 0.40)

    # 4) Foreground craggy frost-rimmed cliffs, wind-bent conifers, drifting snow/frost mist
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Exposed weathered sea-stack reefs rising naturally out of the drained tidal shelf
    for rx, ry, rw, rh in [(int(W * 0.34), int(H * 0.67), 48, 22), (int(W * 0.44), int(H * 0.78), 66, 26)]:
        _draw_craggy_cliff(
            dr, rx - rw, rx + rw, ry,
            lambda t, _ry=ry, _rh=rh: _ry - _rh * (math.sin(t * math.pi) ** 0.75) * (0.75 + 0.35 * math.sin(t * 7.0)),
            (13, 25, 36, 225), rng, steps=18,
        )
        # Soft watery base mist/reflection beneath sea-stack
        dr.ellipse([rx - rw * 1.15, ry - 4, rx + rw * 1.15, ry + 7], fill=(92, 136, 152, 55))

    # Drifting snow/ice-crystal flurries slanting across wind
    for _ in range(210):
        px = float(rng.uniform(0, W))
        py = float(rng.uniform(0, H))
        r = float(rng.uniform(0.9, 2.4))
        a = int(rng.integers(55, 165))
        dr.ellipse([px - r, py - r, px + r, py + r], fill=(216, 240, 248, a))
        dr.line([(px, py), (px - r * 3.2, py + r * 1.1)], fill=(198, 230, 244, a // 2), width=1)

    # Organic craggy foreground rock ledges + rugged wind-swept Jurassic conifers
    _draw_craggy_cliff(dr, 0, int(W * 0.27), H, lambda t: H * (0.48 + 0.52 * (t ** 1.12)), (7, 14, 21, 255), rng)
    _draw_craggy_cliff(dr, int(W * 0.75), W, H, lambda t: H * (1.0 - 0.30 * (t ** 1.15)), (6, 13, 19, 255), rng)

    _draw_conifer(dr, int(W * 0.055), int(H * 0.58), int(H * 0.38), int(W * 0.036), (7, 14, 21, 255), rng, lean=24)
    _draw_conifer(dr, int(W * 0.135), int(H * 0.72), int(H * 0.28), int(W * 0.028), (8, 16, 23, 255), rng, lean=20)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_crisis_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.58, grain=3.6)


def render_oae2():
    """94 Ma Cenomanian-Turonian OAE2: super-greenhouse god rays, drowned islands, dark anoxic sea."""
    rng = np.random.default_rng(94501)
    W, H = CRISIS_W * CRISIS_SS, CRISIS_H * CRISIS_SS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    u1 = u[0]
    aspect = float(W) / float(H)
    hor = 0.49

    # 1) Scorching super-greenhouse sky: deep emerald-teal zenith -> oppressive amber-gold CO2 haze
    sky_t = np.clip(v / hor, 0.0, 1.0)
    sky = _color_lerp([
        (0.00, (5, 16, 17)),
        (0.32, (19, 46, 36)),
        (0.68, (80, 98, 48)),
        (0.90, (176, 146, 62)),
        (1.00, (230, 188, 90)),
    ], sky_t)

    # True-aspect circular blinding super-greenhouse sun at (0.50, 0.24)
    sx, sy = 0.50, 0.24
    d_sun = np.sqrt(((u - sx) * aspect) ** 2 + (v - sy) ** 2)
    sun_disc = np.exp(-(d_sun / 0.068) ** 2)
    sun_glow = np.exp(-d_sun * 1.95) * 0.68 + sun_disc * 1.25
    sky += sun_glow[:, :, None] * np.array([255, 226, 138], dtype=np.float32) * 0.88

    # Natural-aspect volumetric crepuscular god rays piercing thick CO2 cloud deck!
    ang = np.arctan2(v - sy, (u - sx) * aspect)
    ray_pat = (
        0.5
        + 0.26 * np.sin(ang * 11.0 + 0.3)
        + 0.16 * np.sin(ang * 23.0 - 1.2)
        + 0.10 * np.sin(ang * 39.0 + 2.0)
    )
    rays = (np.clip(ray_pat, 0, 1) ** 2.2) * np.exp(-d_sun * 0.95) * np.clip((v - sy + 0.05) * 4.2, 0, 1)

    # Boiling humid super-greenhouse cloud ceiling + distant dark Caribbean LIP plume on far left
    wx = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    wy = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    cl_raw = _fbm(H, W, [(6, 16, 0.35), (16, 42, 0.30), (38, 100, 0.22), (84, 215, 0.13)], rng)
    clouds = _warp_field(cl_raw, wx, wy, strength=90.0)
    cloud_hole = 1.0 - np.exp(-d_sun * 2.8) * 0.72
    c_alpha = np.clip((clouds - 0.24) * 1.38 * cloud_hole, 0, 0.88) * (v < hor + 0.04)
    c_col = _color_lerp([
        (0.00, (7, 20, 20)),
        (0.45, (30, 54, 42)),
        (0.78, (148, 136, 66)),
        (1.00, (246, 216, 128)),
    ], np.clip(sun_glow * 0.82 * (1.0 - clouds * 0.38), 0, 1))
    buf = sky * (1.0 - c_alpha[:, :, None]) + c_col * c_alpha[:, :, None]
    buf += rays[:, :, None] * np.array([244, 208, 110], dtype=np.float32) * 0.44

    # 2) Rugged drowned Cretaceous volcanic archipelago peaks breaking the highstand horizon
    isl_n = _fbm(1, W, [(1, 16, 0.40), (1, 44, 0.32), (1, 112, 0.18), (1, 240, 0.10)], rng)[0]
    isl_h = (
        hor
        - 0.072 * np.exp(-((u1 - 0.21) / 0.075) ** 2) * (0.65 + 0.75 * isl_n)
        - 0.042 * np.exp(-((u1 - 0.31) / 0.040) ** 2) * (0.6 + 0.7 * isl_n)
        - 0.058 * np.exp(-((u1 - 0.79) / 0.085) ** 2) * (0.62 + 0.72 * isl_n)
    )
    isl_m = (v >= isl_h[None, :]) & (v <= hor + 0.006)
    isl_col = _color_lerp([(0.0, (28, 44, 34)), (0.6, (14, 26, 24)), (1.0, (8, 18, 18))],
                          np.clip((v - isl_h[None, :]) * 18.0, 0, 1))
    buf = np.where(isl_m[:, :, None], isl_col, buf)

    # 3) Flooded highstand Cenomanian-Turonian sea: black-shale anoxic depths + blinding sun path
    sea_m = v >= hor
    sd = np.clip((v - hor) / (1.0 - hor), 0.0, 1.0)
    w_fine = _fbm(H, W, [(40, 16, 0.32), (92, 36, 0.36), (188, 76, 0.32)], rng)
    w_broad = _fbm(H, W, [(16, 8, 0.45), (38, 18, 0.55)], rng)
    waves = w_fine * (1.0 - sd * 0.42) + w_broad * (0.42 + sd * 0.42)
    anox_swirl = _warp_field(_fbm(H, W, [(10, 22, 0.5), (26, 58, 0.5)], rng), wx, wy, strength=95.0)

    sea_col = _color_lerp([
        (0.00, (78, 92, 56)),
        (0.18, (22, 48, 40)),
        (0.52, (7, 25, 26)),
        (1.00, (3, 11, 13)),
    ], sd)

    # Toxic emerald-teal chemocline upwelling eddies & dark black-shale anoxic pools
    eddy = np.clip((anox_swirl - 0.48) * 2.7, 0, 1) * np.clip(sd * 1.8, 0, 1) * (0.62 + 0.38 * waves)
    sea_col += eddy[:, :, None] * np.array([38, 132, 98], dtype=np.float32) * 0.65
    dead_zone = np.clip((0.40 - anox_swirl) * 2.5, 0, 1) * sd
    sea_col *= (1.0 - dead_zone[:, :, None] * 0.58)

    # Incandescent sparkling sunlit path across highstand sea wavelets
    crest = np.clip((waves - 0.50) * 3.6, 0, 1) ** 1.45
    glint = np.exp(-((u - 0.50 + (waves - 0.5) * 0.10) / (0.04 + sd * 0.16)) ** 2) * (0.30 + 0.98 * crest)
    sea_col += glint[:, :, None] * np.array([252, 214, 112], dtype=np.float32) * 0.94

    # Thick steaming warm mist right at horizon
    steam = np.exp(-((v - hor) / 0.045) ** 2) * (0.5 + 0.5 * clouds)
    buf = np.where(sea_m[:, :, None], sea_col, buf)
    buf = buf * (1.0 - steam[:, :, None] * 0.45) + np.array([192, 168, 94], dtype=np.float32) * (steam[:, :, None] * 0.45)

    # 4) Flooded craggy limestone shoals & lush Cretaceous ferns/angiosperm silhouettes framing frame
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Distant gliding Cretaceous pterosaurs soaring through the sunlit haze
    _draw_pterosaur(dr, int(W * 0.35), int(H * 0.27), 36, (34, 46, 34, 185), bank_deg=-10)
    _draw_pterosaur(dr, int(W * 0.66), int(H * 0.31), 30, (34, 46, 34, 175), bank_deg=11)

    # Submerged jagged drowned reef islet rising out of left-midground floodwater
    _draw_craggy_cliff(
        dr, int(W * 0.20), int(W * 0.33), int(H * 0.76),
        lambda t: int(H * 0.76) - int(H * 0.11) * (math.sin(t * math.pi) ** 0.85) * (0.75 + 0.35 * math.cos(t * 6.0)),
        (6, 15, 15, 235), rng, steps=22,
    )
    # Soft feathered water reflection and gentle surf mist along drowned islet base
    dr.ellipse([int(W * 0.19), int(H * 0.745), int(W * 0.34), int(H * 0.785)], fill=(78, 114, 88, 48))
    dr.ellipse([int(W * 0.21), int(H * 0.755), int(W * 0.32), int(H * 0.772)], fill=(142, 174, 114, 52))

    # Organic craggy foreground flooded banks + rich Cretaceous fern canopy framing edges
    _draw_craggy_cliff(dr, 0, int(W * 0.21), H, lambda t: H * (0.62 + 0.38 * (t ** 1.1)), (4, 11, 11, 255), rng)
    _draw_craggy_cliff(dr, int(W * 0.78), W, H, lambda t: H * (1.0 - 0.40 * (t ** 1.1)), (4, 11, 11, 255), rng)

    _draw_fern_frond(dr, int(W * 0.02), int(H * 0.68), -32, 235, 52, (4, 10, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.06), int(H * 0.85), -54, 195, 44, (4, 10, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.11), int(H * 0.94), -72, 155, 36, (4, 10, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.98), int(H * 0.65), -148, 240, 54, (4, 10, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.93), int(H * 0.82), -124, 200, 44, (4, 10, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.86), int(H * 0.94), -106, 155, 36, (4, 10, 10, 255), rng)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_crisis_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.60, grain=4.0)


CRISIS_RENDERERS = {
    'ete': render_ete,
    'toae': render_toae,
    'jkle': render_jkle,
    'oae2': render_oae2,
}


def generate_crises():
    os.makedirs(IMG_DIR, exist_ok=True)
    generated = []
    for cid, fn in CRISIS_RENDERERS.items():
        im = fn()
        assert im.size == (CRISIS_W, CRISIS_H), 'Unexpected crisis size: %s' % (im.size,)
        out_path = os.path.join(IMG_DIR, '%s.jpg' % cid)
        im.save(out_path, format='JPEG', quality=82, optimize=True, progressive=True)
        generated.append(out_path)
    return generated


# ============================================================================
# Part 3: Desktop / Steam App Icons (icon.png 512x512 + multi-res icon.ico)
# ============================================================================

def _rounded_mask(size, radius_ratio=0.185):
    """4x supersampled anti-aliased rounded-square alpha mask."""
    big = size * 4
    r = int(round(big * radius_ratio))
    m = Image.new('L', (big, big), 0)
    dr = ImageDraw.Draw(m)
    dr.rounded_rectangle([0, 0, big - 1, big - 1], radius=r, fill=255)
    return m.resize((size, size), Image.LANCZOS)


def generate_desktop_icons():
    if not os.path.isfile(ICON_SRC):
        raise FileNotFoundError('Missing icon source: %s' % ICON_SRC)
    os.makedirs(DESKTOP_ASSETS, exist_ok=True)

    src = Image.open(ICON_SRC).convert('RGB')
    # Ensure square center crop if source is non-square
    sw, sh = src.size
    side = min(sw, sh)
    left = (sw - side) // 2
    top = (sh - side) // 2
    src = src.crop((left, top, left + side, top + side))

    # Build clean 512x512 RGBA master icon with rounded corners & subtle holographic rim
    base512 = src.resize((512, 512), Image.LANCZOS)
    base512 = ImageEnhance.Contrast(base512).enhance(1.06)
    base512 = ImageEnhance.Sharpness(base512).enhance(1.12)
    base512 = base512.convert('RGBA')

    # Subtle outer dark bevel & moss-teal inner hairline accent
    rim = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    rdr = ImageDraw.Draw(rim)
    r_big = int(round(1024 * 0.185))
    rdr.rounded_rectangle([4, 4, 1019, 1019], radius=r_big, outline=(7, 14, 17, 215), width=10)
    rdr.rounded_rectangle([14, 14, 1009, 1009], radius=max(1, r_big - 10), outline=(120, 230, 190, 92), width=4)
    rim512 = rim.resize((512, 512), Image.LANCZOS)
    base512 = Image.alpha_composite(base512, rim512)
    base512.putalpha(_rounded_mask(512, radius_ratio=0.185))

    png_path = os.path.join(DESKTOP_ASSETS, 'icon.png')
    base512.save(png_path, format='PNG', optimize=True)

    # Build crisp per-size mipmaps for multi-resolution Windows ICO (16/32/48/64/128/256)
    mips = []
    for sz in ICO_SIZES:
        mip = base512.resize((sz, sz), Image.LANCZOS)
        if sz <= 48:
            # Gentle clarity boost for tiny taskbar/Explorer icon readability
            rgb = ImageEnhance.Sharpness(mip.convert('RGB')).enhance(1.22)
            a = mip.getchannel('A')
            mip = rgb.convert('RGBA')
            mip.putalpha(a)
        mips.append(mip)

    ico_path = os.path.join(DESKTOP_ASSETS, 'icon.ico')
    mips[0].save(
        ico_path,
        format='ICO',
        sizes=[(s, s) for s in ICO_SIZES],
        append_images=mips[1:],
    )

    # Verify ICO header embeds all 6 exact resolutions
    raw = open(ico_path, 'rb').read()
    _res, _type, count = struct.unpack('<HHH', raw[:6])
    found = []
    for i in range(count):
        off = 6 + i * 16
        bw, bh = raw[off], raw[off + 1]
        found.append((256 if bw == 0 else bw, 256 if bh == 0 else bh))
    expected = [(s, s) for s in ICO_SIZES]
    if sorted(found) != sorted(expected):
        raise RuntimeError('ICO size mismatch: got %s expected %s' % (found, expected))

    return [png_path, ico_path]


# ============================================================================
# Optional Contact Sheet Generator (for visual QA into scratch folder)
# ============================================================================

def build_contact_sheet(out_path):
    """Render a visual review contact sheet of all 17 civ silhouettes on light+teal swatches."""
    cols = 6
    rows = math.ceil(len(CIV_NODE_IDS) / float(cols))
    cell = 176
    pad = 12
    w = cols * cell + pad * 2
    h = rows * cell + pad * 2
    sheet = Image.new('RGB', (w, h), (16, 30, 32))
    dr = ImageDraw.Draw(sheet)
    for idx, nid in enumerate(CIV_NODE_IDS):
        r, c_i = divmod(idx, cols)
        x0 = pad + c_i * cell + 10
        y0 = pad + r * cell + 10
        # Alternating light parchment and teal-owned card swatches so both contrast modes are tested
        bg_col = (232, 236, 226) if idx % 2 == 0 else (58, 224, 198)
        dr.rounded_rectangle([x0, y0, x0 + NODE_SIZE - 1, y0 + NODE_SIZE - 1], radius=14, fill=bg_col)
        im = Image.open(os.path.join(IMG_DIR, 'n_%s.png' % nid)).convert('RGBA')
        sheet.paste(im, (x0, y0), im)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser(description='Generate missing art assets for Mesozoic Evolution.')
    ap.add_argument('--only', choices=['nodes', 'crises', 'icons', 'all'], default='all')
    ap.add_argument('--contact-sheet', default='', help='Optional path to save 17-node visual QA sheet')
    args = ap.parse_args()

    if args.only in ('nodes', 'all'):
        paths = generate_nodes()
        print('Generated %d civilization node icons:' % len(paths))
        for p in paths:
            print('  %-28s %5.1f KB' % (os.path.basename(p), os.path.getsize(p) / 1024.0))

    if args.only in ('crises', 'all'):
        paths = generate_crises()
        print('Generated %d crisis 3:1 illustrations:' % len(paths))
        for p in paths:
            im = Image.open(p)
            print('  %-16s %dx%d  %5.1f KB' % (os.path.basename(p), im.size[0], im.size[1], os.path.getsize(p) / 1024.0))

    if args.only in ('icons', 'all'):
        paths = generate_desktop_icons()
        print('Generated %d desktop app icons:' % len(paths))
        for p in paths:
            print('  %-16s %6.1f KB' % (os.path.basename(p), os.path.getsize(p) / 1024.0))

    if args.contact_sheet:
        sp = build_contact_sheet(args.contact_sheet)
        print('Saved contact sheet:', sp)

    return 0


if __name__ == '__main__':
    sys.exit(main())

# -*- coding: utf-8 -*-
"""Reproducible generator for Wave 2 Clade Art assets (Pseudosuchia, Pterosauria, Mammaliaformes).

Generates 6 assets in game/data/img/:
  1. 3 clade badge silhouette icons (exact 200x200 RGBA PNG, pure black RGB (0,0,0),
     transparent alpha silhouette matching clade_ornith.png and clade_sauropod.png so
     index.html CSS `filter: brightness(0) invert(1)` renders crisp glowing white emblems):
     - game/data/img/clade_pseudo.png  (Pseudosuchia / armored rauisuchian-crocodylomorph)
     - game/data/img/clade_ptero.png   (Pterosauria / soaring crested pterosaur wingspread)
     - game/data/img/clade_mammal.png  (Mammaliaformes / agile nocturnal Mesozoic mammal)
  2. 3 clade card 3:1 paleo-illustrations (exact 900x300 RGB JPEG, quality 82):
     - game/data/img/clade_pseudo_pic.jpg  (Triassic riverbank marsh, armored rauisuchian & crocodylomorph)
     - game/data/img/clade_ptero_pic.jpg   (Dramatic coastal sea-cliffs, soaring backlit pterosaurs)
     - game/data/img/clade_mammal_pic.jpg  (Moonlit conifer forest floor, nocturnal mammaliaforms beneath giant shadows)

Usage:
    python tools/gen_clade_art.py
    python tools/gen_clade_art.py --only badges
    python tools/gen_clade_art.py --only pics
    python tools/gen_clade_art.py --qa-sheet path/to/qa_sheet.png
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, 'game', 'data', 'img')

BADGE_SIZE = 200
BADGE_SS = 4
BADGE_SS_SIZE = BADGE_SIZE * BADGE_SS  # 800x800 supersampled artboard

PIC_W = 900
PIC_H = 300
PIC_SS = 2
SS_W = PIC_W * PIC_SS  # 1800
SS_H = PIC_H * PIC_SS  # 600


# ============================================================================
# Shared Vector / Spline Geometry Utilities
# ============================================================================

def _catmull_rom(pts, closed=True, steps=16):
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
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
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
        x = (u ** 3) * p0[0] + 3.0 * (u ** 2) * t * p1[0] + 3.0 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3.0 * (u ** 2) * t * p1[1] + 3.0 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        out.append((x, y))
    return out


def _rot_pt(x, y, cx, cy, deg):
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    return (cx + dx * c - dy * s, cy + dx * s + dy * c)


def _scale_pts(pts, ox, oy, sx, sy=None, flip_x=False, rot_deg=0.0):
    """Map normalized/local points into target image space."""
    if sy is None:
        sy = sx
    out = []
    for px, py in pts:
        x = (-px if flip_x else px) * sx
        y = py * sy
        if rot_deg:
            x, y = _rot_pt(x, y, 0.0, 0.0, rot_deg)
        out.append((ox + x, oy + y))
    return out


def _draw_taper_poly(draw, pts, w0, w1, mid_w=None, fill=255, smooth=True, steps=18):
    """Draw a smooth variable-width tapered ribbon polygon on a PIL ImageDraw."""
    sm = _catmull_rom(pts, closed=False, steps=steps) if (smooth and len(pts) >= 3) else list(pts)
    n = len(sm)
    if n < 2:
        return
    left, right = [], []
    for i, (x, y) in enumerate(sm):
        t = i / float(n - 1)
        if mid_w is not None:
            wt = ((1.0 - t) ** 2) * w0 + 2.0 * (1.0 - t) * t * mid_w + (t ** 2) * w1
        else:
            wt = w0 * (1.0 - t) + w1 * t
        r = wt * 0.5
        dx = sm[min(n - 1, i + 1)][0] - sm[max(0, i - 1)][0]
        dy = sm[min(n - 1, i + 1)][1] - sm[max(0, i - 1)][1]
        ln = math.hypot(dx, dy) or 1e-6
        nx, ny = -dy / ln, dx / ln
        left.append((x + nx * r, y + ny * r))
        right.append((x - nx * r, y - ny * r))
    draw.polygon(left + list(reversed(right)), fill=fill)


class SilhouetteCanvas:
    """High-resolution alpha silhouette painter on a 0..100 normalized artboard."""

    def __init__(self, size=BADGE_SS_SIZE):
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

    def smooth_poly(self, pts, fill=255, steps=16):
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

    def stroke(self, pts, width=3.0, fill=255, smooth=False, cap='round', closed=False):
        if smooth and len(pts) >= 3:
            pts = _catmull_rom(pts, closed=closed, steps=16)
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

    def taper_stroke(self, pts, w0=4.0, w1=1.2, fill=255, smooth=True, mid_w=None,
                     cap_start=True, cap_end=True):
        if smooth and len(pts) >= 3:
            pts = _catmull_rom(pts, closed=False, steps=18)
        n = len(pts)
        if n < 2:
            return
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            t = i / float(n - 1)
            if mid_w is not None:
                w = ((1.0 - t) ** 2) * w0 + 2.0 * (1.0 - t) * t * mid_w + (t ** 2) * w1
            else:
                w = w0 * (1.0 - t) + w1 * t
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

    def render_badge(self, out_size=BADGE_SIZE):
        """Downsample to exact 200x200 pure-black RGBA PNG."""
        alpha = self.img.resize((out_size, out_size), Image.LANCZOS)
        out = Image.new('RGBA', (out_size, out_size), (0, 0, 0, 0))
        out.putalpha(alpha)
        return out


# ============================================================================
# Part 1: 3 Clade Badge Silhouettes (200x200 RGBA PNG, pure black RGB)
# ============================================================================

def draw_badge_pseudo(c: SilhouetteCanvas):
    """clade_pseudo.png: Fierce armored Pseudosuchian (rauisuchian/crocodylomorph) emblem."""
    # Balanced heraldic archosaur profile (spans ~14..88 x 16..84 for crisp 40x40 parity)
    # 1) Powerful arched neck + armored muscular torso
    body = [
        (56, 28), (47, 27), (37, 30), (28, 37), (23, 47),
        (24, 56), (32, 58), (43, 56), (54, 53), (62, 44),
        (63, 35),
    ]
    c.smooth_poly(body, fill=255)

    # 2) Sculpted fierce crocodilian/rauisuchian skull with angular snout & roaring gape
    upper_skull = [
        (53, 29), (58, 21.5), (64, 19), (70, 21.5), (78, 22),
        (86, 23.5), (89.5, 26), (88, 29.5), (81, 30.2), (72, 30.2),
        (63, 32), (57, 35),
    ]
    c.poly(upper_skull, fill=255)
    # Subtle smooth crown and nostril boss
    c.circle(86.8, 24.8, 2.0, fill=255)
    c.smooth_poly([(58, 22), (64, 18.0), (70, 20.5), (65, 24)], fill=255)

    # Lower jaw angled down cleanly in aggressive snap
    lower_jaw = [
        (57, 35), (65, 34), (75, 36.5), (84.5, 39.5), (85.5, 42.5),
        (80, 44.2), (69, 43), (59, 41.5), (54, 39),
    ]
    c.smooth_poly(lower_jaw, fill=255)

    # Crisp interlocking predator teeth (firmly rooted inside jawlines)
    for tx, ty, tw, th in [(70, 28.5, 2.2, 4.8), (75.5, 28.5, 2.1, 5.0),
                           (81, 28.5, 2.0, 4.6), (85.2, 28.0, 1.7, 3.6)]:
        c.poly([(tx - tw * 0.55, ty), (tx + tw * 0.55, ty), (tx - 0.2, ty + th)], fill=255)
    for tx, ty, tw, th in [(72.5, 37.5, 2.0, 4.4), (78, 38.8, 1.9, 4.3), (82.8, 40.0, 1.7, 3.6)]:
        c.poly([(tx - tw * 0.5, ty), (tx + tw * 0.5, ty), (tx + 0.4, ty - th)], fill=255)

    # 3) Sweeping muscular armored tail curving gracefully beneath legs
    tail_spine = [
        (26, 50), (18, 57), (14.5, 66), (19, 75), (31, 81),
        (48, 83), (65, 81.5), (78, 76.5), (84, 72),
    ]
    c.taper_stroke(tail_spine, w0=12.5, w1=1.6, mid_w=7.0, fill=255, smooth=True)

    # 4) Athletic pillar-erect forelimb & hindlimb with real knee/ankle articulation & 3-toed claws
    fore_leg = [
        (52, 47), (59.5, 46), (60.5, 55), (59, 63), (64.5, 67.5),
        (62, 70), (55, 69), (53, 64), (54, 56), (49.5, 51),
    ]
    c.smooth_poly(fore_leg, fill=255)
    c.poly([(61, 66), (69.5, 68), (62, 70)], fill=255)
    c.poly([(58, 68), (65.5, 71.8), (57, 70.5)], fill=255)

    hind_leg = [
        (29, 46), (37.5, 46), (39.5, 55), (35.5, 62), (37, 67),
        (43, 69.5), (40.5, 72), (32.5, 71), (29.5, 66), (31.5, 58), (26.5, 53),
    ]
    c.smooth_poly(hind_leg, fill=255)
    c.poly([(39, 68), (47, 70.5), (39.5, 72)], fill=255)
    c.poly([(35, 70), (42.5, 73.8), (34.5, 72.5)], fill=255)

    # 5) Tightly rooted dorsal osteoderm scutes strictly along neck, back & upper hip-tail curve (ZERO gaps!)
    scute_spine = _catmull_rom(
        [(54, 28), (45, 28), (36, 31), (28, 38), (21, 48), (16.5, 58), (15.5, 67), (21, 75)],
        closed=False, steps=10,
    )
    for idx in range(4, len(scute_spine) - 3, 7):
        px, py = scute_spine[idx]
        dx = scute_spine[idx + 1][0] - scute_spine[idx - 1][0]
        dy = scute_spine[idx + 1][1] - scute_spine[idx - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = dy / ln, -dx / ln
        if nx * (px - 44.0) + ny * (py - 56.0) < 0:
            nx, ny = -nx, -ny
        t = idx / float(len(scute_spine))
        h = 5.6 * (1.0 - 0.35 * t)
        w = 3.5 * (1.0 - 0.25 * t)
        tx, ty = dx / ln, dy / ln
        # Sink base 2.8 units INTO body so scutes weld seamlessly with zero slivers!
        bx, by = px - nx * 2.8, py - ny * 2.8
        base1 = (bx - tx * w, by - ty * w)
        base2 = (bx + tx * w, by + ty * w)
        tip = (px + nx * h - tx * w * 0.25, py + ny * h - ty * w * 0.25)
        c.poly([base1, tip, base2], fill=255)

    # 6) Crisp minimal negative-space accents (fierce slit eye + subtle jawline angle cut)
    c.ellipse(64.5, 23.6, 2.8, 1.7, angle=-14, fill=0)
    # Subtle dorsal scute ridge line accent along shoulder (clean woodcut groove)
    c.taper_stroke([(35, 38), (44, 35), (52, 36)], w0=1.2, w1=1.2, mid_w=2.1, fill=0, smooth=True)


def draw_badge_ptero(c: SilhouetteCanvas):
    """clade_ptero.png: Razor-sleek soaring crested Pterosaur wingspread emblem."""
    # Dynamic diagonal glide: graceful falcate swept wings, crisp Pteranodon crest, zero pinched neck!
    # 1) Upper-left sweeping wing: straight/arched bony 4th-finger spar -> sharp pointed wingtip -> concave patagium
    wing_u = [
        (54, 41),   # shoulder root
        (46, 29),   # humerus
        (37, 19),   # prominent wrist joint
        (23, 22),   # elongated 4th wing-finger spar
        (9.5, 31),  # sharp swept falcate wingtip!
        (17, 33.5), # crisp trailing curve near tip
        (28, 37.5), # deeply concave scalloped patagium
        (37, 45),   # inner wing membrane
        (41, 56),   # attachment at hip/ankle
        (49, 51),
    ]
    c.poly(_catmull_rom(wing_u, closed=True, steps=16), fill=255)
    # Sharp leading-edge wingtip reinforcement so tip stays razor-crisp
    c.poly([(36.5, 18.5), (21, 22), (9.5, 31.2), (18, 32.5), (36, 25)], fill=255)
    # Iconic 3-clawed wing-thumb spur projecting cleanly from wrist
    c.poly([(39, 20), (35.5, 11.5), (33, 20.5)], fill=255)
    c.poly([(36, 20), (31.5, 13.5), (31, 21.5)], fill=255)

    # 2) Lower-right sweeping wing: sleek mirror falcate blade curving down-right
    wing_d = [
        (56, 43),   # shoulder
        (68, 45.5), # humerus
        (78, 49.5), # wrist joint
        (82.5, 66), # 4th wing finger spar
        (86, 86.5), # sharp swept lower wingtip
        (77.5, 79), # trailing edge near tip
        (66.5, 69), # graceful concave scalloped patagium
        (54.5, 62), # inner wing membrane
        (44, 60.5), # hip/ankle attachment
        (49, 52),
    ]
    c.poly(_catmull_rom(wing_d, closed=True, steps=16), fill=255)
    c.poly([(77.5, 49), (82.5, 65), (86.2, 86.5), (78.5, 78), (73, 54)], fill=255)
    # Wrist wing-thumb claw spur on lower wing
    c.poly([(77, 48.5), (84.5, 45), (79.5, 52.5)], fill=255)
    c.poly([(78.5, 50.5), (84.5, 49), (80, 54.5)], fill=255)

    # 3) Robust smooth torso & S-arched aerodynamic neck welded seamlessly to head (zero pinch!)
    torso_neck = [
        (38.5, 59), (42, 48), (49, 39), (56.5, 31.5), (61.5, 26),
        (68.5, 27), (63.5, 36.5), (56.5, 47.5), (48.5, 57), (42.5, 62.5),
    ]
    c.smooth_poly(torso_neck, fill=255)

    # 4) Iconic sweeping Pteranodon crested skull + long tapered toothless beak
    head = [
        (46.5, 12.5),  # crisp backward-sweeping aerodynamic cranial crest tip
        (58, 17.0),
        (67, 20.5),    # skull crown
        (78, 18.0),
        (91.5, 14.0),  # razor-pointed beak tip
        (80.5, 23.0),
        (70.5, 27.5),  # lower jaw line
        (62.5, 33.0),  # smooth throat blend into neck
        (57.5, 28.5),
        (59.0, 23.5),
        (52.5, 18.5),
    ]
    c.poly(head, fill=255)

    # 5) Sleek tucked trailing hindlegs smoothly flaring into small webbed feet (no detached triangles!)
    leg1 = [(41.5, 57), (35, 64), (27, 72.5), (22.5, 76.5), (27.5, 76.5), (29.5, 74.5), (37, 66.5), (44, 59.5)]
    leg2 = [(44.5, 59.5), (38.5, 67.5), (32.5, 76.5), (29, 81.5), (34, 80.5), (35.5, 78), (41.5, 69.5), (47.5, 61.5)]
    c.poly(leg1, fill=255)
    c.poly(leg2, fill=255)

    # 6) Clean negative-space eye cutout (centered cleanly beneath skull brow ridge)
    c.circle(67.2, 23.9, 1.9, fill=0)


def draw_badge_mammal(c: SilhouetteCanvas):
    """clade_mammal.png: Agile nocturnal Mesozoic Mammaliaform with sleek tapering S-tail & rounded ear."""
    # Clean, graceful Morganucodon / Eomaia profile (no arbitrary body stripes, sleek tapering tail!)
    # 1) Lithe arched furred torso + rounded nimble haunches
    body = [
        (61, 41), (52, 38), (41, 40), (32, 47), (28, 56),
        (31, 65), (40, 67), (50, 63), (59, 60), (65, 53),
        (66, 46),
    ]
    c.smooth_poly(body, fill=255)

    # 2) Slender pointed mammalian muzzle & expressive head profile facing right
    head = [
        (58, 41.5), (63, 35), (71, 33), (80, 36.5), (89, 41),
        (89.5, 43.2), (82.5, 46.8), (74, 48.5), (66, 49.5), (60, 48),
    ]
    c.smooth_poly(head, fill=255)
    c.circle(88.8, 41.8, 1.5, fill=255)

    # 3) Iconic rounded external mammalian ears (pinnae)
    c.ellipse(70.5, 31.5, 3.6, 5.8, angle=16, fill=255)
    c.ellipse(64.5, 31.5, 4.5, 7.2, angle=-14, fill=255)
    # Crisp negative-space inner ear cup
    c.ellipse(65.2, 32.0, 1.9, 3.6, angle=-14, fill=0)

    # 4) Alert round nocturnal eye cutout
    c.circle(75.8, 39.2, 2.4, fill=0)

    # 5) Nimble agile grasping forelimbs with splayed delicate toes
    fore_front = [
        (60, 54), (66, 59), (72, 66.5), (77.5, 71), (75.5, 73.5),
        (70, 72), (65.5, 67), (59.5, 62), (56, 57),
    ]
    c.smooth_poly(fore_front, fill=255)
    c.poly([(73.5, 70), (81.5, 71.8), (74.5, 73.2)], fill=255)
    c.poly([(71.5, 71.8), (78.5, 75.5), (70.5, 74)], fill=255)

    # Rear foreleg mid-stride
    c.taper_stroke([(56, 57), (57.5, 66), (62.5, 73)], w0=5.6, w1=2.8, fill=255, smooth=True)
    c.poly([(61.5, 71.8), (68, 74.2), (60.5, 74.6)], fill=255)

    # 6) Coiled muscular hindleg & elongated agile plantigrade foot
    hind_thigh = [
        (32, 48), (41, 50.5), (42.5, 60.5), (36, 67.5), (28, 66.5), (26.5, 57.5),
    ]
    c.smooth_poly(hind_thigh, fill=255)
    c.taper_stroke([(34.5, 63), (30.5, 71), (42.5, 76)], w0=6.2, w1=3.0, fill=255, smooth=True)
    c.poly([(40.5, 74.6), (49.5, 76.5), (40.5, 78.2)], fill=255)
    c.poly([(38.5, 76.2), (46.5, 79.8), (37.5, 78.6)], fill=255)

    # 7) Sleek, gracefully tapering S-curved mammalian tail arching high above back (pointed tip, no ball!)
    tail_pts = [
        (30, 56), (20.5, 60.5), (13.5, 53), (12.0, 39.5),
        (17.5, 25.5), (29.5, 18.5), (43.5, 19.5), (53.5, 25.0),
    ]
    c.taper_stroke(tail_pts, w0=8.8, w1=1.4, mid_w=5.2, fill=255, smooth=True, cap_end=True)


BADGE_DRAWERS = {
    'clade_pseudo': draw_badge_pseudo,
    'clade_ptero': draw_badge_ptero,
    'clade_mammal': draw_badge_mammal,
}


def generate_badges():
    os.makedirs(IMG_DIR, exist_ok=True)
    out_paths = []
    for name, fn in BADGE_DRAWERS.items():
        cv = SilhouetteCanvas(BADGE_SS_SIZE)
        fn(cv)
        im = cv.render_badge(BADGE_SIZE)
        path = os.path.join(IMG_DIR, '%s.png' % name)
        im.save(path, format='PNG', optimize=True)
        out_paths.append(path)
    return out_paths


# ============================================================================
# Part 2: Layered Atmospheric Painting Engine (1800x600 -> 900x300 RGB JPEG)
# ============================================================================

def _smooth_noise(h, w, gh, gw, rng):
    """Fast bicubic-upsampled smooth value noise in [0, 1]."""
    grid = rng.random((gh, gw), dtype=np.float32)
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
    """Domain-warp a 2D array by displacement fields dx, dy in [0, 1]."""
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


def _draw_fern_frond(draw, bx, by, angle_deg, length, width, fill, rng, fronds=16):
    """Paint an organic Mesozoic fern or cycad frond silhouette on a PIL Draw."""
    rad = math.radians(angle_deg)
    ex = bx + length * math.cos(rad)
    ey = by + length * math.sin(rad)
    mx = (bx + ex) * 0.5 + math.sin(rad) * length * 0.08
    my = (by + ey) * 0.5 + abs(math.cos(rad)) * length * 0.08 + length * 0.06
    pts = _bezier_cubic((bx, by), (mx, my), (mx, my), (ex, ey), steps=fronds + 2)
    draw.line(pts, fill=fill, width=max(2, int(width * 0.085)))
    for i in range(2, len(pts) - 1):
        t = i / float(len(pts) - 1)
        px, py = pts[i]
        dx = pts[i + 1][0] - pts[i - 1][0]
        dy = pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux
        plen = width * (math.sin(t * math.pi) ** 0.72) * (0.85 + 0.3 * rng.random())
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


def _draw_horsetail(draw, bx, by, height, fill, rng, lean=0.0):
    """Paint a classic Triassic riparian horsetail (Equisetum) stalk with whorled needle tufts."""
    tx = bx + lean
    ty = by - height
    draw.line([(bx, by), (tx, ty)], fill=fill, width=max(2, int(height * 0.024)))
    nodes = 6
    for i in range(1, nodes + 1):
        t = i / float(nodes + 0.5)
        nx = bx + (tx - bx) * t
        ny = by + (ty - by) * t
        spread = height * (0.18 - 0.09 * t) * (0.8 + 0.4 * rng.random())
        for side in (-1, 1):
            for ang_off in (-16, 0, 18):
                rad = math.radians((-40 + ang_off) if side > 0 else (-140 - ang_off))
                ex = nx + spread * math.cos(rad)
                ey = ny + spread * math.sin(rad)
                draw.line([(nx, ny), (ex, ey)], fill=fill, width=2)


def _draw_sedge_tuft(draw, bx, by, height, fill, rng, blades=9):
    """Paint an arching clump of Triassic marsh sedge / riparian grass blades."""
    for _ in range(blades):
        ang = math.radians(float(rng.uniform(-128, -52)))
        blen = height * float(rng.uniform(0.55, 1.05))
        bend = float(rng.uniform(-0.35, 0.35)) * blen
        ex = bx + blen * math.cos(ang) + bend
        ey = by + blen * math.sin(ang) + abs(bend) * 0.25
        mx = bx + blen * 0.5 * math.cos(ang) + bend * 0.3
        my = by + blen * 0.55 * math.sin(ang)
        pts = _bezier_cubic((bx, by), (mx, my), (mx + bend * 0.3, my), (ex, ey), steps=10)
        _draw_taper_poly(draw, pts, w0=5.0, w1=0.8, fill=fill, smooth=False)


def _draw_conifer(draw, bx, by, height, spread, fill, rng, lean=0.0, tiers=13):
    """Paint a rugged irregular prehistoric araucaria/conifer silhouette."""
    tx = bx + lean
    ty = by - height
    draw.polygon([
        (bx - height * 0.036, by),
        (bx + height * 0.036, by),
        (tx + height * 0.010, ty),
        (tx - height * 0.010, ty),
    ], fill=fill)
    for i in range(tiers):
        t = i / float(max(1, tiers - 1))
        y = ty + height * (0.04 + 0.80 * t)
        x = tx + (bx - tx) * (0.04 + 0.80 * t)
        for side in (-1, 1):
            asym = 1.18 if (side > 0 and lean > 0) or (side < 0 and lean < 0) else 0.78
            w = spread * asym * (0.18 + 0.92 * (t ** 0.72)) * (0.65 + 0.55 * rng.random())
            droop = w * (0.06 + 0.24 * rng.random())
            ex = x + side * w
            ey = y + droop
            draw.polygon([
                (x, y - 5),
                (x + side * w * 0.35, y - w * 0.14 * rng.random()),
                (x + side * w * 0.65, y - w * 0.06),
                (ex, ey),
                (x + side * w * 0.72, ey + 6 + 6 * rng.random()),
                (x + side * w * 0.38, y + w * 0.16),
                (x, y + 6),
            ], fill=fill)


def _draw_hanging_moss(draw, x0, y0, length, fill, rng):
    """Paint delicate gnarled hanging canopy moss / conifer foliage drape."""
    pts = [(x0, y0)]
    cx, cy = x0, y0
    segs = 6
    for i in range(1, segs + 1):
        cx += float(rng.uniform(-7, 7))
        cy += length / float(segs)
        pts.append((cx, cy))
    _draw_taper_poly(draw, pts, w0=9.0, w1=1.2, mid_w=5.0, fill=fill, smooth=True, steps=8)


def _draw_craggy_cliff(draw, x_start, x_end, y_base, y_top_fn, fill, rng, steps=48, jag=14.0):
    """Draw an organic fractal-jagged cliff/escarpment silhouette."""
    pts = [(x_start, y_base)]
    xs = np.linspace(x_start, x_end, steps)
    jit = rng.normal(0.0, 1.0, steps)
    jit = np.convolve(jit, [0.18, 0.64, 0.18], mode='same')
    for i, x in enumerate(xs):
        t = i / float(max(1, steps - 1))
        y = y_top_fn(t) + jit[i] * jag * math.sin(t * math.pi)
        pts.append((float(x), float(y)))
    pts.append((x_end, y_base))
    draw.polygon(pts, fill=fill)


def _shade_creature(buf, mask_im, base_col, lit_col, rim_col, light_dir=(-0.7, -0.7),
                    tex_field=None, tex_amp=0.22, rim_shift=4, rim_strength=0.90,
                    rim_blur=1.6, ambient_haze=0.0, haze_col=(20, 42, 40),
                    subsurf_mask=None, subsurf_col=(240, 170, 75), subsurf_strength=0.0,
                    subsurf_blur=6.0, shadow_mask=None, shadow_strength=0.45, shadow_blur=5.0,
                    normal_blur=6.5):
    """Composite a 3D-sculpted, directionally rim-lit mask cleanly onto RGB float buffer.

    Supports optional internal anatomical occlusion (shadow_mask) and feathered subsurface
    backlighting (subsurf_mask) so creatures and geological forms read like real digital paintings.
    """
    a = np.asarray(mask_im, dtype=np.float32) / 255.0
    if float(a.max()) < 1e-3:
        return buf

    ln = math.hypot(light_dir[0], light_dir[1]) or 1.0
    lx, ly = light_dir[0] / ln, light_dir[1] / ln

    dist = distance_transform_edt(a > 0.35).astype(np.float32)
    dist_s = gaussian_filter(dist, sigma=normal_blur)
    gy, gx = np.gradient(dist_s)
    gn = np.sqrt(gx * gx + gy * gy) + 1e-4
    nx = -gx / gn
    ny = -gy / gn
    ndotl = np.clip((nx * lx + ny * ly) * 0.72 + 0.30, 0.0, 1.0)
    if normal_blur > 10.0:
        ndotl = gaussian_filter(ndotl, sigma=normal_blur * 0.65)
    vol = np.clip(dist_s / max(12.0, float(dist_s.max()) * 0.48), 0.0, 1.0)

    # Organic directional rim-light (modulated by tex_field so it never looks like a neon wire!)
    rim = np.zeros_like(a)
    if rim_strength > 0.0 and rim_shift > 0:
        sx = int(round(-lx * rim_shift))
        sy = int(round(-ly * rim_shift))
        shifted = np.roll(np.roll(a, sy, axis=0), sx, axis=1)
        rim = np.clip(a - shifted, 0.0, 1.0)
        rim = gaussian_filter(rim, sigma=rim_blur) * a
        # Attenuate rim naturally where edge faces away or has surface breaks
        rim *= np.clip(ndotl * 1.15 + 0.15, 0.0, 1.0)
        if tex_field is not None:
            rim *= (0.62 + 0.58 * tex_field)

    base_arr = np.array(base_col, dtype=np.float32)[None, None, :]
    lit_arr = np.array(lit_col, dtype=np.float32)[None, None, :]
    rim_arr = np.array(rim_col, dtype=np.float32)[None, None, :]

    shade_t = np.clip(ndotl * (0.42 + 0.58 * vol), 0.0, 1.0)
    if tex_field is not None:
        shade_t = np.clip(shade_t + (tex_field - 0.5) * tex_amp, 0.0, 1.0)

    col = base_arr * (1.0 - shade_t[:, :, None]) + lit_arr * shade_t[:, :, None]

    # Optional internal anatomical crease/limb occlusion shadows
    if shadow_mask is not None and shadow_strength > 0.0:
        sh = gaussian_filter(np.asarray(shadow_mask, dtype=np.float32) / 255.0, sigma=shadow_blur) * a
        col *= (1.0 - sh[:, :, None] * shadow_strength)

    # Optional soft backlit subsurface glow (e.g. thin pterosaur patagium wings!)
    if subsurf_mask is not None and subsurf_strength > 0.0:
        ss = gaussian_filter(np.asarray(subsurf_mask, dtype=np.float32) / 255.0, sigma=subsurf_blur) * a
        ss = np.clip(ss * 1.15, 0.0, 1.0)
        if tex_field is not None:
            ss *= (0.72 + 0.42 * tex_field)
        col = col * (1.0 - ss[:, :, None] * subsurf_strength * 0.72) + (
            np.array(subsurf_col, dtype=np.float32)[None, None, :] * (ss[:, :, None] * subsurf_strength)
        )

    if rim_strength > 0.0:
        col = col + rim[:, :, None] * rim_arr * rim_strength

    if ambient_haze > 0.0:
        hz = np.array(haze_col, dtype=np.float32)[None, None, :]
        col = col * (1.0 - ambient_haze) + hz * ambient_haze

    return buf * (1.0 - a[:, :, None]) + col * a[:, :, None]


def _paint_glowing_eye(buf, cx, cy, r_eye, iris_col=(246, 178, 52), slit=False):
    """Paint an iconic luminous amber paleo-eye with dark pupil & tiny white catchlight."""
    h, w, _ = buf.shape
    x0 = max(0, int(cx - r_eye * 4.5))
    x1 = min(w, int(cx + r_eye * 4.5) + 1)
    y0 = max(0, int(cy - r_eye * 4.5))
    y1 = min(h, int(cy + r_eye * 4.5) + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    d = np.sqrt(dx * dx + dy * dy)

    socket = np.clip(1.0 - (d / (r_eye * 1.65)) ** 2, 0.0, 1.0)
    buf[y0:y1, x0:x1] *= (1.0 - socket[:, :, None] * 0.65)

    halo = np.exp(-((d / (r_eye * 2.1)) ** 2)) * 0.38
    disc = np.clip((r_eye - d) * 1.4, 0.0, 1.0)
    iris_arr = np.array(iris_col, dtype=np.float32)[None, None, :]
    buf[y0:y1, x0:x1] = buf[y0:y1, x0:x1] * (1.0 - disc[:, :, None]) + iris_arr * disc[:, :, None]
    buf[y0:y1, x0:x1] += halo[:, :, None] * iris_arr

    if slit:
        dp = np.sqrt((dx / (r_eye * 0.24)) ** 2 + (dy / (r_eye * 0.72)) ** 2)
    else:
        dp = d / (r_eye * 0.56)
    pupil = np.clip((1.0 - dp) * 2.2, 0.0, 1.0)
    buf[y0:y1, x0:x1] *= (1.0 - pupil[:, :, None] * 0.94)

    dc = np.sqrt((dx + r_eye * 0.28) ** 2 + (dy + r_eye * 0.28) ** 2)
    glint = np.clip((r_eye * 0.28 - dc) * 2.5, 0.0, 1.0)
    buf[y0:y1, x0:x1] += glint[:, :, None] * np.array([255, 252, 236], dtype=np.float32)
    return buf


def _finalize_card_rgb(buf, rng, vignette_strength=0.50, grain=3.4):
    """Apply wide 3:1 vignette, filmic contrast curve, fine painterly grain, and resize to 900x300."""
    h, w, _ = buf.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / float(w) - 0.5) * 2.0
    ny = (yy / float(h) - 0.5) * 2.0
    r2 = (nx * 0.84) ** 2 + (ny * 0.98) ** 2
    vig = np.clip(1.0 - vignette_strength * (r2 ** 1.48), 0.22, 1.0)
    buf = buf * vig[:, :, None]

    u = np.clip(buf / 255.0, 0.0, 1.0)
    u = u * u * (3.0 - 2.0 * u) * 0.28 + u * 0.72
    buf = u * 255.0

    if grain > 0:
        buf = buf + rng.normal(0.0, grain, (h, w, 1)).astype(np.float32)

    arr = np.clip(buf, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, mode='RGB')
    return im.resize((PIC_W, PIC_H), Image.LANCZOS)


# ----------------------------------------------------------------------------
# Illustration 1: clade_pseudo_pic.jpg (Pseudosuchia - Triassic River Marsh)
# ----------------------------------------------------------------------------

def _build_rauisuchian_mask(w, h):
    """Draw anatomically grounded stalking Postosuchus / Prestosuchus silhouette + internal shadow mask."""
    m = Image.new('L', (w, h), 0)
    sh = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(m)
    sdr = ImageDraw.Draw(sh)

    def spoly(draw_obj, pts, fill=255):
        draw_obj.polygon(_catmull_rom(pts, closed=True, steps=16), fill=fill)

    # Dynamic stalking pose on right marsh terrace (x: 800..1690, y: 215..480), head lowered forward!
    # 1) Far limbs (painted into BOTH body mask AND internal occlusion shadow mask so they recede in depth!)
    far_hind = [(1215, 345), (1254, 355), (1260, 405), (1285, 456), (1256, 464), (1244, 458), (1222, 408), (1202, 374)]
    far_fore = [(1058, 340), (1088, 346), (1096, 398), (1106, 444), (1076, 454), (1068, 446), (1068, 398), (1046, 366)]
    spoly(dr, far_hind)
    spoly(dr, far_fore)
    spoly(sdr, far_hind)
    spoly(sdr, far_fore)

    # 2) Long heavy muscular sweeping armored tail with gentle S-flow
    tail_pts = [(1245, 316), (1345, 326), (1448, 352), (1548, 386), (1638, 412), (1710, 412)]
    _draw_taper_poly(dr, tail_pts, w0=66, w1=9, mid_w=32)

    # 3) Natural athletic archosaur torso: muscular shoulder hump, deep chest, tucked flank/pelvis
    torso = [
        (968, 286), (1028, 256), (1098, 252), (1186, 260), (1266, 290),
        (1272, 336), (1212, 366), (1142, 360), (1076, 368), (1010, 356),
        (966, 330),
    ]
    spoly(dr, torso)
    # Subtle belly & hip-crease occlusion shadow inside torso
    spoly(sdr, [(1020, 336), (1105, 348), (1215, 352), (1245, 332), (1210, 368), (1070, 368), (1000, 354)])

    # 4) Angular sculpted Postosuchus / Rauisuchian predator skull (flat brow, angular snout, crisp jaws!)
    # Sculpted polygonal archosaur cranium (sharp flat-topped predatory silhouette, not a sock puppet!)
    upper_head = [
        (992, 272), (966, 240), (936, 224), (912, 226), (882, 232),
        (842, 242), (812, 255), (806, 267), (824, 276), (866, 275),
        (910, 279), (944, 292), (976, 298),
    ]
    dr.polygon(upper_head, fill=255)
    # Angular supraorbital crest & nostril ridge
    dr.polygon([(906, 227), (934, 217), (962, 227), (936, 238)], fill=255)
    dr.polygon([(808, 255), (826, 244), (848, 243), (820, 265)], fill=255)

    # Muscular angular lower jaw parted in a menacing low snarl
    lower_jaw = [
        (964, 295), (924, 290), (874, 298), (830, 307), (818, 317),
        (838, 326), (886, 323), (940, 320), (984, 320),
    ]
    dr.polygon(lower_jaw, fill=255)
    # Dark throat shadow inside mouth gape
    sdr.polygon([(920, 286), (966, 292), (966, 314), (918, 304)], fill=255)

    # Crisp serrated ziphodont teeth (varied natural lengths along maxilla & dentary)
    for tx, ty, th in [(825, 273, 12), (841, 273, 15), (858, 273, 14), (875, 274, 13), (892, 275, 11), (908, 276, 9)]:
        dr.polygon([(tx - 3.6, ty - 2), (tx + 3.6, ty - 2), (tx + 1.2, ty + th)], fill=255)
    for tx, ty, th in [(834, 306, 10), (852, 302, 12), (870, 298, 11), (888, 295, 9)]:
        dr.polygon([(tx - 3.2, ty + 2), (tx + 3.2, ty + 2), (tx - 1.0, ty - th)], fill=255)

    # 5) Articulated pillar-erect near hindlimb (real femur thigh -> bent knee -> muscular calf -> ankle -> splayed toes!)
    hind_near = [
        (1148, 286), (1218, 292), (1235, 344), (1202, 386), (1216, 424),
        (1188, 464), (1142, 472), (1126, 466), (1158, 450), (1174, 418),
        (1154, 378), (1134, 338),
    ]
    spoly(dr, hind_near)
    dr.polygon([(1150, 462), (1116, 474), (1158, 475)], fill=255)
    dr.polygon([(1174, 464), (1146, 478), (1184, 474)], fill=255)

    # 6) Articulated near forelimb (muscular shoulder -> elbow bend -> forearm -> clawed forefoot!)
    fore_near = [
        (1002, 298), (1054, 304), (1062, 356), (1038, 396), (1026, 442),
        (992, 462), (968, 464), (972, 452), (1000, 434), (1008, 392),
        (1008, 350), (988, 326),
    ]
    spoly(dr, fore_near)
    dr.polygon([(982, 454), (952, 466), (988, 467)], fill=255)
    dr.polygon([(1000, 456), (978, 470), (1008, 466)], fill=255)

    # 7) Dense, sleek, overlapping armored dorsal osteoderm plates (classic Pseudosuchia keel!)
    ridge_pts = _catmull_rom(
        [(970, 250), (1016, 258), (1076, 253), (1146, 255), (1218, 272),
         (1296, 300), (1388, 326), (1484, 356), (1578, 388)],
        closed=False, steps=9,
    )
    for idx in range(2, len(ridge_pts) - 2, 3):
        px, py = ridge_pts[idx]
        dx = ridge_pts[idx + 1][0] - ridge_pts[idx - 1][0]
        dy = ridge_pts[idx + 1][1] - ridge_pts[idx - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = dy / ln, -dx / ln
        if ny > 0:
            nx, ny = -nx, -ny
        t = idx / float(len(ridge_pts))
        sc_h = 10.5 * (1.0 - 0.42 * t)
        sc_w = 10.0 * (1.0 - 0.30 * t)
        tx, ty = dx / ln, dy / ln
        # Low sleek swept-back armor keels rooted firmly into back
        dr.polygon([
            (px - tx * sc_w, py - ty * sc_w + 5),
            (px + nx * sc_h + tx * sc_w * 0.35, py + ny * sc_h + ty * sc_w * 0.35),
            (px + tx * sc_w, py + ty * sc_w + 5),
        ], fill=255)

    return m, sh, (926, 244)


def _build_water_croc_mask(w, h):
    """Draw a semi-aquatic armored crocodylomorph gliding half-submerged in the left-midground river."""
    m = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(m)

    # Low streamlined crocodilian snout + orbital ridge + armored back breaking glassy river surface
    snout = [
        (510, 434), (566, 424), (626, 422), (656, 426), (664, 433),
        (652, 439), (582, 442), (508, 444),
    ]
    dr.polygon(_catmull_rom(snout, closed=True, steps=14), fill=255)
    dr.ellipse([522, 412, 556, 437], fill=255)
    dr.ellipse([644, 419, 662, 431], fill=255)

    back_line = [
        (268, 441), (318, 433), (374, 429), (434, 426), (486, 425), (528, 428),
        (528, 444), (266, 445),
    ]
    dr.polygon(_catmull_rom(back_line, closed=True, steps=12), fill=255)
    for sx, sh in [(294, 8), (314, 10), (336, 12), (358, 13), (380, 14), (402, 14),
                   (424, 14), (446, 13), (468, 12), (490, 11)]:
        dr.polygon([(sx - 8, 434), (sx + 1, 434 - sh), (sx + 8, 434)], fill=255)

    return m, (542, 423)


def render_clade_pseudo_pic():
    """clade_pseudo_pic.jpg: Triassic riverbank archosaur marsh in misty emerald-amber twilight."""
    rng = np.random.default_rng(22811)
    W, H = SS_W, SS_H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    u1 = u[0]
    aspect = float(W) / float(H)
    hor = 0.50

    # 1) Atmospheric emerald-amber Triassic twilight sky
    sky_t = np.clip(v / hor, 0.0, 1.0)
    sky = _color_lerp([
        (0.00, (5, 17, 18)),
        (0.32, (13, 39, 36)),
        (0.66, (44, 78, 56)),
        (0.88, (152, 114, 54)),
        (1.00, (226, 162, 76)),
    ], sky_t)

    sx, sy = 0.33, 0.41
    d_sun = np.sqrt(((u - sx) * aspect) ** 2 + (v - sy) ** 2)
    sun_disc = np.exp(-(d_sun / 0.068) ** 2)
    sun_glow = np.exp(-d_sun * 1.55) * 0.72 + sun_disc * 1.15
    sky += sun_glow[:, :, None] * np.array([255, 198, 96], dtype=np.float32) * 0.85

    # Diagonal golden crepuscular sunbeams slanting across river mist
    ang = np.arctan2(v - sy, (u - sx) * aspect)
    ray_pat = 0.5 + 0.28 * np.sin(ang * 10.0 + 0.6) + 0.16 * np.sin(ang * 21.0 - 0.9)
    rays = (np.clip(ray_pat, 0, 1) ** 2.3) * np.exp(-d_sun * 0.85) * np.clip((v - sy + 0.14) * 3.2, 0, 1)

    wx = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    wy = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    cl_raw = _fbm(H, W, [(6, 16, 0.36), (16, 44, 0.32), (38, 104, 0.20), (80, 210, 0.12)], rng)
    clouds = _warp_field(cl_raw, wx, wy, strength=88.0)

    c_alpha = np.clip((clouds - 0.28) * 1.35, 0, 0.82) * (v < hor + 0.03)
    c_col = _color_lerp([
        (0.00, (9, 24, 24)),
        (0.45, (28, 58, 48)),
        (0.78, (152, 118, 60)),
        (1.00, (246, 198, 108)),
    ], np.clip(sun_glow * 0.78 * (1.0 - clouds * 0.35), 0, 1))
    buf = sky * (1.0 - c_alpha[:, :, None]) + c_col * c_alpha[:, :, None]
    buf += rays[:, :, None] * np.array([248, 196, 102], dtype=np.float32) * 0.34

    # 2) Distant Triassic forested hills & organic clustered conifer treeline receding in fog
    r_far = _fbm(1, W, [(1, 12, 0.42), (1, 34, 0.32), (1, 96, 0.16), (1, 220, 0.10)], rng)[0]
    h_far = hor - 0.13 * (0.25 + 0.75 * r_far) * (1.0 - 0.62 * np.exp(-((u1 - 0.33) / 0.20) ** 2))
    m_far = (v >= h_far[None, :]) & (v <= hor + 0.01)
    col_far = _color_lerp([(0.0, (44, 68, 54)), (0.55, (20, 42, 38)), (1.0, (13, 31, 30))],
                          np.clip((v - h_far[None, :]) * 12.0, 0, 1))
    col_far += np.exp(-((u - sx) / 0.24) ** 2)[:, :, None] * np.array([78, 58, 28], dtype=np.float32) * 0.55
    buf = np.where(m_far[:, :, None], col_far, buf)

    # Organic overlapping distant forested groves (clustered left & right headlands, clear sunlit river channel!)
    far_ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fdr = ImageDraw.Draw(far_ov)
    groves = [
        # Left forested headland
        (0.03, 0.17, 0.022), (0.06, 0.21, 0.024), (0.085, 0.14, 0.018), (0.11, 0.19, 0.021),
        (0.145, 0.13, 0.016), (0.175, 0.11, 0.015),
        # Right distant misty pine bank
        (0.57, 0.11, 0.015), (0.60, 0.14, 0.017), (0.635, 0.12, 0.015),
        (0.74, 0.15, 0.019), (0.77, 0.20, 0.022), (0.80, 0.16, 0.018), (0.835, 0.13, 0.016),
        (0.89, 0.18, 0.021), (0.925, 0.22, 0.024), (0.96, 0.17, 0.020),
    ]
    for tx, th, sp in groves:
        _draw_conifer(fdr, int(W * tx), int(H * (hor + 0.014)), int(H * th), int(W * sp),
                      (16, 36, 33, 185), rng, lean=float(rng.uniform(-7, 7)), tiers=10)
    far_ov = far_ov.filter(ImageFilter.GaussianBlur(radius=1.0))
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    buf = np.asarray(Image.alpha_composite(im_tmp.convert('RGBA'), far_ov).convert('RGB'), dtype=np.float32)

    # 3) Wide shimmering Triassic marsh river
    sea_m = v >= hor
    sd = np.clip((v - hor) / (1.0 - hor), 0.0, 1.0)
    w_fine = _fbm(H, W, [(42, 16, 0.34), (96, 36, 0.36), (186, 76, 0.30)], rng)
    w_broad = _fbm(H, W, [(16, 8, 0.45), (38, 18, 0.55)], rng)
    waves = w_fine * (1.0 - sd * 0.40) + w_broad * (0.40 + sd * 0.40)

    river_col = _color_lerp([
        (0.00, (74, 96, 66)),
        (0.24, (20, 52, 44)),
        (0.62, (9, 30, 28)),
        (1.00, (5, 16, 17)),
    ], sd)
    crest = np.clip((waves - 0.49) * 3.6, 0, 1) ** 1.35
    sun_ref = np.exp(-((u - sx + (waves - 0.5) * 0.11) / (0.045 + sd * 0.18)) ** 2) * (0.30 + 0.96 * crest)
    river_col += sun_ref[:, :, None] * np.array([248, 188, 92], dtype=np.float32) * 0.90
    river_col += np.clip((waves - 0.55) * 2.5, 0, 1)[:, :, None] * np.array([42, 108, 86], dtype=np.float32) * 0.38
    buf = np.where(sea_m[:, :, None], river_col, buf)

    # 4) Raised wet mossy Triassic riverbank terrace on right-center supporting our hero Rauisuchian
    bank_noise = _fbm(1, W, [(1, 14, 0.5), (1, 44, 0.35), (1, 110, 0.15)], rng)[0]
    bank_v = 0.72 + 0.28 * np.exp(-np.clip((u1 - 0.44) / 0.16, 0, 5) ** 1.5) - 0.055 * np.clip((u1 - 0.55) / 0.45, 0, 1) + 0.022 * (bank_noise - 0.5)
    bank_mask = (v >= bank_v[None, :]) & (u > 0.43)
    bank_tex = _fbm(H, W, [(24, 24, 0.4), (64, 64, 0.35), (140, 140, 0.25)], rng, ridged=True)
    bd = np.clip((v - bank_v[None, :]) / 0.32, 0, 1)
    bank_col = _color_lerp([
        (0.00, (42, 62, 40)),
        (0.28, (18, 34, 24)),
        (0.75, (9, 19, 15)),
        (1.00, (5, 11, 10)),
    ], np.clip(bd * 0.75 + (1.0 - bank_tex) * 0.28, 0, 1))
    bank_rim = np.exp(-np.abs(v - bank_v[None, :]) * 42.0) * (u > 0.44) * (0.55 + 0.45 * bank_tex)
    bank_col += (bank_tex ** 1.8)[:, :, None] * np.array([58, 80, 38], dtype=np.float32) * (1.0 - bd[:, :, None]) * 0.5
    buf = np.where(bank_mask[:, :, None], bank_col, buf)
    buf += bank_rim[:, :, None] * np.array([152, 134, 68], dtype=np.float32) * 0.38

    # Low glowing emerald-gold river mist drifting over horizon
    mist_w = _warp_field(cl_raw, wx, wy, strength=65.0)
    h_mist = np.exp(-((v - hor - 0.02) / 0.068) ** 2) * (0.45 + 0.55 * mist_w)
    buf = buf * (1.0 - h_mist[:, :, None] * 0.44) + np.array([148, 148, 92], dtype=np.float32) * (h_mist[:, :, None] * 0.44)

    # 5) Semi-aquatic Crocodylomorph gliding across left-midground river + golden V-wake ripples
    croc_mask, croc_eye = _build_water_croc_mask(W, H)
    wake_d = np.sqrt(((u - 0.30) * aspect / 0.60) ** 2 + ((v - 0.74) / 0.036) ** 2)
    wake_ring = np.exp(-((wake_d - 1.0) / 0.16) ** 2) * (0.45 + 0.55 * waves) * (v > 0.71)
    wake_v = np.exp(-((np.abs(v - 0.73 - (0.37 - u) * 0.22) / 0.010) ** 2)) * (u < 0.37) * (u > 0.11)
    buf += (wake_ring * 0.55 + wake_v * 0.45)[:, :, None] * np.array([218, 192, 114], dtype=np.float32) * 0.55

    croc_arr = np.asarray(croc_mask, dtype=np.float32) / 255.0
    croc_ref = np.zeros_like(croc_arr)
    waterline_y = 444
    for dy_r in range(1, 38):
        if waterline_y + dy_r < H and waterline_y - dy_r >= 0:
            croc_ref[waterline_y + dy_r] = croc_arr[waterline_y - dy_r] * (1.0 - dy_r / 38.0)
    croc_ref = gaussian_filter(croc_ref, sigma=(1.2, 5.5))
    buf *= (1.0 - croc_ref[:, :, None] * 0.55)

    scale_tex = _fbm(H, W, [(48, 96, 0.55), (110, 220, 0.45)], rng, ridged=True)
    buf = _shade_creature(
        buf, croc_mask,
        base_col=(8, 19, 17), lit_col=(28, 58, 44), rim_col=(244, 186, 86),
        light_dir=(-0.45, -0.89), tex_field=scale_tex, tex_amp=0.28,
        rim_shift=4, rim_strength=0.88, rim_blur=1.5,
        ambient_haze=0.14, haze_col=(52, 76, 58),
    )
    buf = _paint_glowing_eye(buf, croc_eye[0], croc_eye[1], 4.0, iris_col=(250, 178, 48), slit=True)

    # 6) Hero Armored Rauisuchian (Postosuchus) stalking boldly along right marsh terrace!
    raui_mask, raui_sh, raui_eye = _build_rauisuchian_mask(W, H)
    # Soft grounded ambient shadow beneath paws on wet riverbank
    sh_d = np.sqrt(((u - 0.62) * aspect / 0.72) ** 2 + ((v - 0.785) / 0.042) ** 2)
    buf *= (1.0 - np.exp(-sh_d * sh_d * 1.4)[:, :, None] * 0.62)

    buf = _shade_creature(
        buf, raui_mask,
        base_col=(6, 15, 14), lit_col=(30, 56, 40), rim_col=(255, 194, 88),
        light_dir=(-0.82, -0.57), tex_field=scale_tex, tex_amp=0.34,
        rim_shift=5, rim_strength=1.05, rim_blur=1.5,
        ambient_haze=0.05, haze_col=(42, 62, 46),
        shadow_mask=raui_sh, shadow_strength=0.55,
    )
    buf = _paint_glowing_eye(buf, raui_eye[0], raui_eye[1], 6.0, iris_col=(252, 176, 46), slit=True)

    # 7) Foreground marsh mist, sedge tufts overlapping paws, horsetails, ferns & dusk fireflies
    low_mist = np.exp(-((v - 0.80) / 0.085) ** 2) * (0.35 + 0.65 * mist_w) * (u > 0.25)
    buf = buf * (1.0 - low_mist[:, :, None] * 0.24) + np.array([112, 138, 92], dtype=np.float32) * (low_mist[:, :, None] * 0.24)

    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Small marsh sedge clumps along right bank slightly overlapping the rauisuchian's feet for grounding!
    for sx_u, sy_u, sh_u in [(0.52, 0.82, 0.10), (0.61, 0.83, 0.09), (0.69, 0.81, 0.11), (0.78, 0.80, 0.12)]:
        _draw_sedge_tuft(dr, int(W * sx_u), int(H * sy_u), int(H * sh_u), (8, 19, 15, 220), rng, blades=8)

    # Warm glowing twilight pollen / fireflies drifting over the marsh
    for _ in range(52):
        fx = float(rng.uniform(W * 0.08, W * 0.92))
        fy = float(rng.uniform(H * 0.16, H * 0.88))
        r = float(rng.uniform(1.2, 2.8))
        a = int(rng.integers(75, 195))
        dr.ellipse([fx - r * 2.2, fy - r * 2.2, fx + r * 2.2, fy + r * 2.2], fill=(246, 194, 88, a // 4))
        dr.ellipse([fx - r, fy - r, fx + r, fy + r], fill=(255, 224, 134, a))

    # Foreground dark marsh framing ledges, Triassic horsetails & ferns on far left & right
    _draw_craggy_cliff(dr, 0, int(W * 0.18), H, lambda t: H * (0.64 + 0.36 * (t ** 1.1)), (5, 13, 12, 255), rng, jag=10.0)
    _draw_craggy_cliff(dr, int(W * 0.84), W, H, lambda t: H * (1.0 - 0.38 * (t ** 1.15)), (5, 12, 11, 255), rng, jag=10.0)

    for hx, hy, hh, ln in [(0.04, 0.95, 0.44, 14), (0.075, 0.98, 0.36, 18), (0.115, 1.0, 0.30, 22),
                           (0.91, 0.98, 0.38, -16), (0.955, 0.95, 0.46, -12)]:
        _draw_horsetail(dr, int(W * hx), int(H * hy), int(H * hh), (5, 12, 11, 255), rng, lean=ln)

    _draw_fern_frond(dr, int(W * 0.01), int(H * 0.72), -26, 225, 48, (4, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.04), int(H * 0.88), -48, 185, 40, (4, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.99), int(H * 0.70), -152, 225, 48, (4, 11, 10, 255), rng)
    _draw_fern_frond(dr, int(W * 0.94), int(H * 0.88), -130, 175, 38, (4, 11, 10, 255), rng)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_card_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.52, grain=3.5)


# ----------------------------------------------------------------------------
# Illustration 2: clade_ptero_pic.jpg (Pterosauria - Coastal Sea-Cliffs)
# ----------------------------------------------------------------------------

def _build_pterosaur_masks(w, h, cx, cy, scale, bank_deg=0.0, flip_x=False):
    """Build (full_mask, translucent_patagium_mask) for a razor-sleek soaring crested Pterosaur."""
    full_m = Image.new('L', (w, h), 0)
    mem_m = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(full_m)
    mdr = ImageDraw.Draw(mem_m)

    def mp(pts):
        return _scale_pts(pts, cx, cy, scale, scale, flip_x=flip_x, rot_deg=bank_deg)

    def spoly(draw_obj, pts, fill=255):
        draw_obj.polygon(_catmull_rom(mp(pts), closed=True, steps=16), fill=fill)

    # Razor-sleek Pteranodon aerodynamics: sharp swept 4th-finger wing spars & deeply arched concave patagium!
    # 1) Upper-left sweeping wing (slender leading spar tapering to sharp falcate tip!)
    wing_u = [
        (8, -10), (-20, -44), (-64, -90), (-154, -84), (-254, -52),
        (-210, -40), (-136, -24), (-78, -6), (-42, 22), (-12, 12),
    ]
    dr.polygon(_catmull_rom(mp(wing_u), closed=True, steps=16), fill=255)
    # Sharpen the leading edge & wingtip so it sweeps like an albatross blade (not a blunt paddle!)
    dr.polygon(mp([(-64, -91), (-152, -84), (-258, -50), (-212, -41), (-68, -68)]), fill=255)
    # Trailing backlit patagium membrane (stays strictly behind thick leading-edge wing bone!)
    mem_u = [
        (-58, -54), (-126, -64), (-212, -48), (-180, -38), (-118, -24), (-68, -8), (-40, 14), (-22, 2),
    ]
    spoly(mdr, mem_u)
    # Crisp 3-clawed wrist wing-thumb spur
    dr.polygon(mp([(-58, -85), (-52, -109), (-69, -91)]), fill=255)
    dr.polygon(mp([(-66, -88), (-66, -107), (-77, -91)]), fill=255)

    # 2) Lower-right sweeping wing (dynamic foreshortened blade banking across ocean!)
    wing_d = [
        (16, 4), (62, 18), (112, 34), (176, 86), (232, 148),
        (182, 124), (118, 82), (58, 52), (-6, 34), (4, 16),
    ]
    dr.polygon(_catmull_rom(mp(wing_d), closed=True, steps=16), fill=255)
    dr.polygon(mp([(112, 33), (178, 84), (236, 150), (186, 122), (104, 52)]), fill=255)
    mem_d = [
        (60, 32), (114, 54), (186, 114), (154, 102), (100, 72), (50, 46), (2, 30), (18, 18),
    ]
    spoly(mdr, mem_d)
    # Wrist wing-thumb spur on lower wing
    dr.polygon(mp([(108, 32), (129, 22), (116, 41)]), fill=255)

    # 3) Sleek torso, graceful curved neck & crisp Pteranodon crested head
    torso = [
        (-42, 24), (-18, 6), (10, -10), (36, -24), (48, -32),
        (54, -22), (24, 6), (-6, 26), (-32, 34),
    ]
    spoly(dr, torso)

    head = [
        (-22, -74),  # sleek razor backward Pteranodon cranial crest
        (18, -55),
        (48, -42),   # crown
        (96, -47),
        (164, -56),  # sharp long slender toothless beak
        (110, -32),
        (66, -24),   # jaw angle
        (40, -15),   # smooth throat join
        (30, -26),
        (34, -38),
        (4, -54),
    ]
    dr.polygon(mp(head), fill=255)

    # 4) Compact tucked trailing hindlimbs with webbed tips
    leg1 = [(-30, 22), (-58, 44), (-84, 64), (-92, 70), (-78, 68), (-52, 50), (-24, 30)]
    leg2 = [(-20, 28), (-44, 52), (-68, 76), (-74, 83), (-62, 79), (-38, 58), (-14, 34)]
    dr.polygon(mp(leg1), fill=255)
    dr.polygon(mp(leg2), fill=255)

    return full_m, mem_m


def render_clade_ptero_pic():
    """clade_ptero_pic.jpg: Dramatic coastal sea-cliffs with soaring backlit pterosaurs across teal-gold sky."""
    rng = np.random.default_rng(22812)
    W, H = SS_W, SS_H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    u1 = u[0]
    aspect = float(W) / float(H)
    hor = 0.62

    # 1) Expansive luminous coastal teal-gold sky
    sky_t = np.clip(v / hor, 0.0, 1.0)
    sky = _color_lerp([
        (0.00, (5, 22, 29)),
        (0.28, (14, 54, 62)),
        (0.58, (46, 114, 108)),
        (0.84, (176, 164, 102)),
        (1.00, (244, 198, 106)),
    ], sky_t)

    sx, sy = 0.61, 0.40
    d_sun = np.sqrt(((u - sx) * aspect) ** 2 + (v - sy) ** 2)
    sun_disc = np.exp(-(d_sun / 0.072) ** 2)
    sun_glow = np.exp(-d_sun * 1.45) * 0.72 + sun_disc * 1.25
    sky += sun_glow[:, :, None] * np.array([255, 224, 140], dtype=np.float32) * 0.90

    ang = np.arctan2(v - sy, (u - sx) * aspect)
    ray_pat = 0.5 + 0.26 * np.sin(ang * 9.0 + 0.5) + 0.16 * np.sin(ang * 19.0 - 1.1)
    rays = (np.clip(ray_pat, 0, 1) ** 2.2) * np.exp(-d_sun * 0.78) * np.clip((v - sy + 0.25) * 2.5, 0, 1)

    wx = _fbm(H, W, [(5, 16, 0.55), (14, 42, 0.30), (34, 96, 0.15)], rng)
    wy = _fbm(H, W, [(5, 16, 0.55), (14, 42, 0.30), (34, 96, 0.15)], rng)
    cl_raw = _fbm(H, W, [(6, 14, 0.36), (16, 36, 0.32), (38, 88, 0.20), (80, 190, 0.12)], rng)
    clouds = _warp_field(cl_raw, wx, wy, strength=85.0)
    sky_clear = 1.0 - np.exp(-d_sun * 2.4) * 0.65
    c_alpha = np.clip((clouds - 0.32) * 1.38 * sky_clear, 0, 0.80) * (v < hor + 0.02)
    c_col = _color_lerp([
        (0.00, (11, 34, 42)),
        (0.42, (36, 86, 86)),
        (0.76, (186, 164, 96)),
        (1.00, (254, 226, 148)),
    ], np.clip(sun_glow * 0.82 * (1.0 - clouds * 0.30) + sky_t * 0.22, 0, 1))
    buf = sky * (1.0 - c_alpha[:, :, None]) + c_col * c_alpha[:, :, None]
    buf += rays[:, :, None] * np.array([252, 222, 134], dtype=np.float32) * 0.34

    # 2) Distant silhouetted Mesozoic coastal islands & sea-stacks along horizon
    isl_n = _fbm(1, W, [(1, 14, 0.42), (1, 40, 0.32), (1, 108, 0.16), (1, 240, 0.10)], rng)[0]
    isl_h = (
        hor
        - 0.11 * np.exp(-((u1 - 0.36) / 0.055) ** 2) * (0.6 + 0.7 * isl_n)
        - 0.065 * np.exp(-((u1 - 0.44) / 0.032) ** 2) * (0.7 + 0.6 * isl_n)
        - 0.095 * np.exp(-((u1 - 0.85) / 0.085) ** 2) * (0.65 + 0.65 * isl_n)
    )
    isl_m = (v >= isl_h[None, :]) & (v <= hor + 0.008)
    isl_col = _color_lerp([(0.0, (42, 86, 82)), (0.6, (20, 52, 54)), (1.0, (13, 36, 40))],
                          np.clip((v - isl_h[None, :]) * 14.0, 0, 1))
    buf = np.where(isl_m[:, :, None], isl_col, buf)

    # 3) Deep jewel-teal Tethys ocean with perspective swells & glowing golden sun-path
    sea_m = v >= hor
    sd = np.clip((v - hor) / (1.0 - hor), 0.0, 1.0)
    w_fine = _fbm(H, W, [(44, 18, 0.34), (98, 38, 0.36), (192, 78, 0.30)], rng)
    w_broad = _fbm(H, W, [(16, 8, 0.45), (38, 18, 0.55)], rng)
    waves = w_fine * (1.0 - sd * 0.38) + w_broad * (0.38 + sd * 0.38)

    sea_col = _color_lerp([
        (0.00, (78, 128, 118)),
        (0.22, (20, 74, 78)),
        (0.58, (9, 40, 48)),
        (1.00, (4, 18, 25)),
    ], sd)
    crest = np.clip((waves - 0.49) * 3.8, 0, 1) ** 1.4
    sun_ref = np.exp(-((u - sx + (waves - 0.5) * 0.11) / (0.042 + sd * 0.18)) ** 2) * (0.34 + 1.0 * crest)
    sea_col += sun_ref[:, :, None] * np.array([255, 218, 124], dtype=np.float32) * 0.96
    foam_w = np.clip((w_fine - 0.68) * 3.6, 0, 1) * (0.35 + 0.65 * sd)
    sea_col += foam_w[:, :, None] * np.array([154, 218, 214], dtype=np.float32) * 0.42
    buf = np.where(sea_m[:, :, None], sea_col, buf)

    spray_mist = np.exp(-((v - hor) / 0.05) ** 2) * (0.45 + 0.55 * clouds)
    buf = buf * (1.0 - spray_mist[:, :, None] * 0.44) + np.array([178, 206, 174], dtype=np.float32) * (spray_mist[:, :, None] * 0.44)

    # 4) Distant soaring pterosaur flock riding rising ocean thermals
    flock_specs = [
        (W * 0.51, H * 0.19, 0.14, -12, False, 0.56),
        (W * 0.57, H * 0.13, 0.10, -8, True, 0.64),
        (W * 0.72, H * 0.17, 0.13, 14, True, 0.54),
        (W * 0.44, H * 0.29, 0.11, -18, False, 0.58),
        (W * 0.80, H * 0.28, 0.12, 10, True, 0.54),
    ]
    for fx, fy, fsc, fbk, ffl, fhaze in flock_specs:
        fm, fmem = _build_pterosaur_masks(W, H, fx, fy, fsc, bank_deg=fbk, flip_x=ffl)
        buf = _shade_creature(
            buf, fm,
            base_col=(18, 46, 52), lit_col=(48, 96, 94), rim_col=(255, 224, 140),
            light_dir=(sx - fx / W, sy - fy / H),
            rim_shift=2, rim_strength=0.55,
            ambient_haze=fhaze, haze_col=(154, 182, 144),
            subsurf_mask=fmem, subsurf_col=(244, 198, 104), subsurf_strength=0.45,
            subsurf_blur=2.0,
        )

    # 5) Natural geological stratified coastal sea-cliffs (sculpted sunlit rock strata, NO artificial neon outline!)
    strata = _fbm(H, W, [(42, 10, 0.45), (96, 22, 0.35), (180, 48, 0.20)], rng, ridged=True)
    crag_tex = _fbm(H, W, [(14, 32, 0.45), (38, 86, 0.35), (96, 210, 0.20)], rng, ridged=True)
    rock_tex = np.clip(strata * 0.52 + crag_tex * 0.48, 0.0, 1.0)

    # Organic stepped coastal escarpment on left (two overlapping geological cliff depth tiers!)
    cliff_l_far = Image.new('L', (W, H), 0)
    clf_dr = ImageDraw.Draw(cliff_l_far)
    _draw_craggy_cliff(
        clf_dr, 0, int(W * 0.27), H,
        lambda t: H * (0.28 + 0.72 * (t ** 1.15)) - 18.0 * math.sin(t * 9.0) * math.sin(t * math.pi),
        255, rng, steps=64, jag=18.0,
    )
    buf = _shade_creature(
        buf, cliff_l_far,
        base_col=(12, 32, 36), lit_col=(48, 82, 74), rim_col=(236, 196, 118),
        light_dir=(0.90, -0.44), tex_field=rock_tex, tex_amp=0.55,
        rim_shift=3, rim_strength=0.38, rim_blur=2.2,
        ambient_haze=0.22, haze_col=(96, 134, 122),
    )

    cliff_l_near = Image.new('L', (W, H), 0)
    cln_dr = ImageDraw.Draw(cliff_l_near)
    _draw_craggy_cliff(
        cln_dr, 0, int(W * 0.21), H,
        lambda t: H * (0.14 + 0.86 * (t ** 1.45)) - 22.0 * math.sin(t * 6.5) * math.sin(t * math.pi),
        255, rng, steps=60, jag=17.0,
    )
    buf = _shade_creature(
        buf, cliff_l_near,
        base_col=(6, 17, 21), lit_col=(30, 56, 52), rim_col=(232, 188, 108),
        light_dir=(0.88, -0.46), tex_field=rock_tex, tex_amp=0.52,
        rim_shift=3, rim_strength=0.40, rim_blur=2.0,
    )

    # Organic stratified coastal sea-stack headland on right (no neon wireframe edge!)
    cliff_r_m = Image.new('L', (W, H), 0)
    cr_dr = ImageDraw.Draw(cliff_r_m)
    _draw_craggy_cliff(
        cr_dr, int(W * 0.78), W, H,
        lambda t: H * (1.0 - 0.66 * (t ** 0.88)) - 24.0 * math.sin(t * 5.8) * math.sin(t * math.pi),
        255, rng, steps=54, jag=17.0,
    )
    buf = _shade_creature(
        buf, cliff_r_m,
        base_col=(6, 17, 21), lit_col=(32, 58, 54), rim_col=(236, 192, 110),
        light_dir=(-0.86, -0.50), tex_field=rock_tex, tex_amp=0.52,
        rim_shift=3, rim_strength=0.42, rim_blur=2.0,
    )

    # Crashing white-turquoise ocean surf foaming organically against sea-cliff bases!
    surf_l = np.exp(-((u - 0.21) / 0.08) ** 2) * np.exp(-((v - 0.88) / 0.07) ** 2) * (0.4 + 0.6 * waves)
    surf_r = np.exp(-((u - 0.81) / 0.07) ** 2) * np.exp(-((v - 0.84) / 0.06) ** 2) * (0.4 + 0.6 * waves)
    buf += (surf_l + surf_r)[:, :, None] * np.array([196, 232, 226], dtype=np.float32) * 0.65

    # 6) Midground companion Pterosaur gliding across right-center sunbeams
    wing_tex = _fbm(H, W, [(42, 84, 0.55), (105, 210, 0.45)], rng)
    p2_m, p2_mem = _build_pterosaur_masks(W, H, W * 0.73, H * 0.37, 0.46, bank_deg=14.0, flip_x=True)
    buf = _shade_creature(
        buf, p2_m,
        base_col=(11, 29, 34), lit_col=(36, 74, 72), rim_col=(255, 222, 132),
        light_dir=(-0.65, -0.76), tex_field=wing_tex, tex_amp=0.22,
        rim_shift=3, rim_strength=0.85, rim_blur=1.4,
        ambient_haze=0.24, haze_col=(154, 178, 138),
        subsurf_mask=p2_mem, subsurf_col=(248, 186, 86), subsurf_strength=0.72, subsurf_blur=4.5,
    )

    # 7) FOREGROUND HERO SOARING PTEROSAUR banking across the golden-teal thermal bay!
    p1_m, p1_mem = _build_pterosaur_masks(W, H, W * 0.41, H * 0.44, 1.04, bank_deg=-8.0, flip_x=False)
    buf = _shade_creature(
        buf, p1_m,
        base_col=(6, 17, 21), lit_col=(24, 52, 54), rim_col=(255, 218, 122),
        light_dir=(0.82, -0.57), tex_field=wing_tex, tex_amp=0.25,
        rim_shift=4, rim_strength=0.98, rim_blur=1.5,
        ambient_haze=0.04, haze_col=(120, 152, 128),
        subsurf_mask=p1_mem, subsurf_col=(244, 172, 68), subsurf_strength=0.82, subsurf_blur=7.5,
    )
    p1_eye = _scale_pts([(46, -37)], W * 0.41, H * 0.44, 1.04, 1.04, flip_x=False, rot_deg=-8.0)[0]
    buf = _paint_glowing_eye(buf, p1_eye[0], p1_eye[1], 4.5, iris_col=(255, 198, 72), slit=False)

    # 8) Wind-bent coastal conifers, cliff-edge ferns & sunlit airborne sea-spray motes
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    for _ in range(72):
        px = float(rng.uniform(0, W))
        py = float(rng.uniform(H * 0.12, H * 0.94))
        r = float(rng.uniform(1.0, 2.4))
        a = int(rng.integers(45, 145))
        dr.ellipse([px - r, py - r, px + r, py + r], fill=(238, 240, 206, a))

    _draw_conifer(dr, int(W * 0.032), int(H * 0.25), int(H * 0.24), int(W * 0.028), (6, 16, 19, 255), rng, lean=22)
    _draw_conifer(dr, int(W * 0.072), int(H * 0.36), int(H * 0.19), int(W * 0.022), (7, 18, 21, 255), rng, lean=20)
    _draw_fern_frond(dr, int(W * 0.01), int(H * 0.48), -18, 175, 36, (5, 14, 17, 255), rng)
    _draw_fern_frond(dr, int(W * 0.01), int(H * 0.72), -34, 215, 44, (5, 14, 17, 255), rng)
    _draw_fern_frond(dr, int(W * 0.99), int(H * 0.56), -145, 195, 40, (5, 14, 17, 255), rng)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_card_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.48, grain=3.4)


# ----------------------------------------------------------------------------
# Illustration 3: clade_mammal_pic.jpg (Mammaliaformes - Moonlit Forest Floor)
# ----------------------------------------------------------------------------

def _build_giant_dino_bg_mask(w, h):
    """Draw a graceful, awe-inspiring colossal sauropod shadow looming softly in left-midground fog."""
    m = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(m)

    # Graceful colossal Brachiosaurid/Diplodocid archosaur towering over the tiny nocturnal clearing
    # Sweeping massive arched torso & shoulders
    body = [
        (240, 172), (330, 134), (445, 108), (555, 114), (622, 152),
        (612, 232), (510, 266), (382, 264), (275, 224),
    ]
    dr.polygon(_catmull_rom(body, closed=True, steps=16), fill=255)

    # Natural tapered columnar legs with subtle muscular knee/ankle contours descending into forest fog
    hind_far = [(285, 206), (350, 208), (344, 336), (355, 476), (304, 476), (298, 344)]
    hind_near = [(356, 224), (434, 224), (430, 346), (416, 478), (362, 478), (366, 350)]
    fore_near = [(518, 192), (596, 192), (602, 332), (586, 478), (534, 478), (532, 338)]
    for leg in (hind_far, hind_near, fore_near):
        dr.polygon(_catmull_rom(leg, closed=True, steps=14), fill=255)

    # Immense soaring gracefully curved sauropod neck disappearing into moonlit pine canopy
    _draw_taper_poly(dr, [(565, 148), (628, 106), (696, 48), (748, -14)], w0=92, w1=42, mid_w=64)
    # Immense sweeping whip-like tail trailing left into deep conifer shadow
    _draw_taper_poly(dr, [(275, 182), (168, 202), (60, 228), (-20, 250)], w0=74, w1=22, mid_w=46)

    return m


def _build_mammal_mask(w, h, cx, cy, scale=1.0, flip_x=False, pose='alert'):
    """Draw high-detail agile fuzzy Mesozoic Mammaliaform (Morganucodon / Eomaia) + occlusion shadow mask."""
    m = Image.new('L', (w, h), 0)
    sh = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(m)
    sdr = ImageDraw.Draw(sh)

    def mp(pts):
        return _scale_pts(pts, cx, cy, scale, scale, flip_x=flip_x)

    def spoly(draw_obj, pts, fill=255):
        draw_obj.polygon(_catmull_rom(mp(pts), closed=True, steps=16), fill=fill)

    if pose == 'alert':
        # Facing left (-x) perched alertly on moonlit mossy fallen log, gazing up at glowing amber moth!
        # 1) Far limbs tucked naturally behind (shaded in shadow mask for 3D leg separation!)
        far_fore = [(-44, 18), (-56, 42), (-74, 62), (-82, 64), (-74, 52), (-58, 36), (-50, 14)]
        spoly(dr, far_fore)
        spoly(sdr, far_fore)

        # 2) Gracefully tapering furry S-curved mammalian tail sweeping behind and curling upward
        tail_sm = mp([(66, 22), (124, 24), (176, 4), (212, -32), (222, -68), (204, -92)])
        _draw_taper_poly(dr, tail_sm, w0=24 * scale, w1=4.5 * scale, mid_w=13 * scale)

        # 3) Lithe arched fuzzy body & muscular coiled haunch
        spoly(dr, [
            (-62, -20), (-26, -42), (20, -40), (62, -20), (80, 14),
            (64, 46), (22, 48), (-22, 38), (-54, 26), (-72, 4),
        ])
        # Soft ventral belly shadow
        spoly(sdr, [(-46, 20), (8, 34), (58, 36), (60, 48), (16, 48), (-42, 32)])

        # 4) Inquisitive tilted head, pointed sensitive snout & alert rounded pinna ears!
        spoly(dr, [
            (-50, -14), (-66, -42), (-94, -52), (-126, -42), (-150, -28),
            (-152, -19), (-128, -8), (-100, -4), (-72, 4), (-50, 6),
        ])
        for ex, ey, erx, ery, ang in [(-74, -55, 12.5, 20, 14), (-90, -54, 9.5, 16, -10)]:
            epts = []
            rad = math.radians(ang)
            ca, sa = math.cos(rad), math.sin(rad)
            for k in range(32):
                th = 2.0 * math.pi * k / 32.0
                lx, ly = erx * math.cos(th), ery * math.sin(th)
                epts.append((ex + lx * ca - ly * sa, ey + lx * sa + ly * ca))
            dr.polygon(mp(epts), fill=255)
        # Inner ear shadow cup
        spoly(sdr, [(-72, -52), (-78, -62), (-70, -64), (-66, -54)])

        # 5) Nimble near forelimb with bent wrist gripping the mossy bark!
        _draw_taper_poly(dr, mp([(-34, 16), (-42, 42), (-62, 66)]), w0=20 * scale, w1=9 * scale)
        for tx, ty in [(-68, 67), (-61, 70), (-54, 69)]:
            p0 = mp([(tx, ty)])[0]
            dr.ellipse([p0[0] - 4 * scale, p0[1] - 2.6 * scale, p0[0] + 4 * scale, p0[1] + 2.6 * scale], fill=255)

        # 6) Coiled muscular hindleg & elongated agile mammal foot
        spoly(dr, [(22, 4), (62, 10), (66, 44), (44, 62), (16, 56), (12, 30)])
        _draw_taper_poly(dr, mp([(42, 42), (48, 62), (12, 70)]), w0=21 * scale, w1=10 * scale)

        eye_pos = mp([(-106, -31)])[0]
        whisker_base = mp([(-140, -21)])[0]
        return m, sh, eye_pos, whisker_base
    else:
        # Second agile mammaliaform scampering right (+x) along left root
        tail_sm = mp([(-56, 16), (-106, 24), (-148, 8), (-170, -24), (-162, -56)])
        _draw_taper_poly(dr, tail_sm, w0=19 * scale, w1=4 * scale, mid_w=11 * scale)
        spoly(dr, [
            (-62, -10), (-24, -32), (22, -30), (58, -12), (66, 16),
            (44, 36), (-8, 38), (-52, 28), (-70, 10),
        ])
        spoly(dr, [
            (42, -12), (60, -34), (90, -38), (124, -24), (136, -13),
            (118, -2), (86, 6), (52, 12),
        ])
        for ex, ey, erx, ery, ang in [(64, -40, 10.5, 17, -14), (78, -38, 8.5, 14, 10)]:
            epts = []
            rad = math.radians(ang)
            ca, sa = math.cos(rad), math.sin(rad)
            for k in range(28):
                th = 2.0 * math.pi * k / 28.0
                lx, ly = erx * math.cos(th), ery * math.sin(th)
                epts.append((ex + lx * ca - ly * sa, ey + lx * sa + ly * ca))
            dr.polygon(mp(epts), fill=255)
        _draw_taper_poly(dr, mp([(42, 14), (62, 36), (86, 50)]), w0=17 * scale, w1=8 * scale)
        _draw_taper_poly(dr, mp([(-34, 22), (-44, 46), (-16, 54)]), w0=19 * scale, w1=9 * scale)
        eye_pos = mp([(96, -21)])[0]
        whisker_base = mp([(126, -13)])[0]
        return m, sh, eye_pos, whisker_base


def render_clade_mammal_pic():
    """clade_mammal_pic.jpg: Moonlit Mesozoic conifer forest floor, nocturnal mammaliaforms beneath giant shadows."""
    rng = np.random.default_rng(22813)
    W, H = SS_W, SS_H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / float(W)
    v = yy / float(H)
    aspect = float(W) / float(H)

    # 1) Deep velvety midnight-emerald & indigo-teal Mesozoic night forest atmosphere
    sky = _color_lerp([
        (0.00, (3, 10, 16)),
        (0.35, (7, 24, 31)),
        (0.72, (13, 40, 44)),
        (1.00, (6, 20, 22)),
    ], v)

    mx, my = 0.65, 0.16
    d_moon = np.sqrt(((u - mx) * aspect) ** 2 + (v - my) ** 2)
    moon_disc = np.exp(-(d_moon / 0.056) ** 2.6)
    moon_halo = np.exp(-d_moon * 1.85) * 0.64 + np.exp(-d_moon * 0.80) * 0.30 + moon_disc * 1.38
    sky += moon_halo[:, :, None] * np.array([156, 228, 228], dtype=np.float32) * 0.78

    wx = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    wy = _fbm(H, W, [(6, 18, 0.55), (16, 48, 0.30), (36, 108, 0.15)], rng)
    mist_raw = _fbm(H, W, [(6, 16, 0.38), (16, 42, 0.32), (38, 100, 0.20), (80, 210, 0.10)], rng)
    mist = _warp_field(mist_raw, wx, wy, strength=90.0)
    buf = sky * (1.0 - mist[:, :, None] * 0.24) + np.array([30, 74, 76], dtype=np.float32) * (mist[:, :, None] * 0.24)

    # Soft distant background misty pine silhouettes (blurred gently so they sit far in atmospheric fog!)
    bg_ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bdr = ImageDraw.Draw(bg_ov)
    for tx, th, sp, ln in [
        (0.08, 0.82, 0.045, -10), (0.19, 0.72, 0.038, 6), (0.43, 0.78, 0.042, -8),
        (0.55, 0.68, 0.036, 9), (0.76, 0.84, 0.048, -12), (0.87, 0.74, 0.040, 8),
    ]:
        _draw_conifer(bdr, int(W * tx), int(H * 0.86), int(H * th), int(W * sp),
                      (7, 21, 26, 155), rng, lean=ln, tiers=11)
    bg_ov = bg_ov.filter(ImageFilter.GaussianBlur(radius=2.2))
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    buf = np.asarray(Image.alpha_composite(im_tmp.convert('RGBA'), bg_ov).convert('RGB'), dtype=np.float32)

    # 2) Distant looming colossal sauropod shadow towering silently in left-midground forest mist!
    giant_m = _build_giant_dino_bg_mask(W, H).filter(ImageFilter.GaussianBlur(radius=2.6))
    buf = _shade_creature(
        buf, giant_m,
        base_col=(6, 18, 22), lit_col=(15, 36, 40), rim_col=(136, 214, 212),
        light_dir=(0.78, -0.62), rim_shift=4, rim_strength=0.38, rim_blur=2.4,
        ambient_haze=0.56, haze_col=(20, 52, 56),
    )

    # 3) Midground towering ancient conifer trunks & organic feathered canopy foliage (NO straight ruler edges!)
    bark_tex = _fbm(H, W, [(14, 72, 0.55), (36, 180, 0.45)], rng, ridged=True)
    trunks_m = Image.new('L', (W, H), 0)
    tdr = ImageDraw.Draw(trunks_m)
    trunk_specs = [
        (0.045, 0.088, -16),
        (0.18, 0.038, -8),
        (0.47, 0.034, 7),
        (0.84, 0.050, 14),
        (0.955, 0.092, 20),
    ]
    for tx_u, tw_u, lean_px in trunk_specs:
        bx = int(W * tx_u)
        bw = int(W * tw_u)
        tdr.polygon([
            (bx - bw * 0.90, H),
            (bx - bw * 0.46, int(H * 0.66)),
            (bx - bw * 0.36 + lean_px, 0),
            (bx + bw * 0.36 + lean_px, 0),
            (bx + bw * 0.46, int(H * 0.66)),
            (bx + bw * 0.92, H),
        ], fill=255)
    # Organic conifer boughs & hanging moss curtains arching naturally from top corners (leaving open moon break!)
    for bx_u, by_u, ang_d, flen, fw in [
        (0.0, 0.04, 18, 420, 95), (0.04, 0.14, 10, 380, 82), (0.16, 0.02, 26, 360, 78),
        (0.32, -0.02, 38, 280, 64), (1.0, 0.06, 162, 390, 90), (0.94, 0.16, 170, 330, 76),
        (0.82, 0.0, 146, 260, 62),
    ]:
        _draw_fern_frond(tdr, int(W * bx_u), int(H * by_u), ang_d, flen, fw, 255, rng, fronds=14)
    for mx_u, my_u, mlen in [(0.11, 0.15, 95), (0.21, 0.12, 82), (0.28, 0.09, 70),
                             (0.82, 0.12, 86), (0.90, 0.16, 98)]:
        _draw_hanging_moss(tdr, int(W * mx_u), int(H * my_u), mlen, 255, rng)

    buf = _shade_creature(
        buf, trunks_m,
        base_col=(4, 12, 15), lit_col=(16, 38, 39), rim_col=(148, 220, 214),
        light_dir=(0.45, -0.89), tex_field=bark_tex, tex_amp=0.38,
        rim_shift=4, rim_strength=0.42, rim_blur=2.0,
        ambient_haze=0.14, haze_col=(16, 40, 44),
    )

    # 4) Broad dreamy diagonal volumetric moonlight shafts slanting gracefully down through the conifer clearing!
    ang_m = np.arctan2(v - my, (u - mx) * aspect)
    # Soft wide beam envelope slanting down-left across hero clearing (no harsh narrow laser cones!)
    beam_env = np.exp(-((ang_m - 1.86) / 0.56) ** 2)
    beam_ribs = 0.55 + 0.24 * np.sin(ang_m * 9.0 + 0.3) + 0.15 * np.sin(ang_m * 17.0 - 1.1) + 0.08 * np.sin(ang_m * 29.0)
    shafts = (np.clip(beam_ribs, 0, 1) ** 1.35) * beam_env * np.exp(-d_moon * 0.40) * (0.62 + 0.38 * mist)
    shafts = gaussian_filter(shafts, sigma=5.0)
    buf += shafts[:, :, None] * np.array([138, 224, 218], dtype=np.float32) * 0.50

    floor_mist = np.exp(-((v - 0.72) / 0.12) ** 2) * (0.4 + 0.6 * mist)
    buf = buf * (1.0 - floor_mist[:, :, None] * 0.32) + np.array([54, 112, 112], dtype=np.float32) * (floor_mist[:, :, None] * 0.32)

    # 5) Painterly mossy forest floor & gnarled fallen conifer log (NO harsh neon wireframe rim!)
    moss_tex = _fbm(H, W, [(18, 28, 0.42), (48, 82, 0.36), (120, 200, 0.22)], rng, ridged=True)
    log_m = Image.new('L', (W, H), 0)
    ldr = ImageDraw.Draw(log_m)
    _draw_craggy_cliff(
        ldr, 0, W, H,
        lambda t: H * (0.79 + 0.045 * math.sin(t * 6.0) - 0.055 * math.exp(-((t - 0.58) / 0.20) ** 2)),
        255, rng, steps=64, jag=9.0,
    )
    # Sweeping mossy fallen log supporting hero mammaliaform
    log_pts = [
        (W * 0.34, H * 0.96), (W * 0.46, H * 0.80), (W * 0.58, H * 0.74),
        (W * 0.71, H * 0.75), (W * 0.85, H * 0.84), (W * 0.94, H * 0.98),
        (W * 0.94, H), (W * 0.30, H),
    ]
    ldr.polygon(_catmull_rom(log_pts, closed=True, steps=16), fill=255)
    # Left gnarled mossy root supporting second agile mammal
    root_l = [
        (W * 0.14, H * 0.98), (W * 0.23, H * 0.83), (W * 0.35, H * 0.81),
        (W * 0.44, H * 0.89), (W * 0.44, H), (W * 0.10, H),
    ]
    ldr.polygon(_catmull_rom(root_l, closed=True, steps=14), fill=255)

    # Gentle organic moon-dappled moss shading (soft low rim_strength so log looks velvety & mossy!)
    buf = _shade_creature(
        buf, log_m,
        base_col=(4, 13, 14), lit_col=(24, 62, 50), rim_col=(118, 204, 184),
        light_dir=(0.25, -0.97), tex_field=moss_tex, tex_amp=0.52,
        rim_shift=4, rim_strength=0.34, rim_blur=3.0,
    )
    # Dappled moonlight pool illuminating mossy top of fallen log under shafts
    log_a = np.asarray(log_m, dtype=np.float32) / 255.0
    dapple = np.exp(-(((u - 0.58) / 0.20) ** 2 + ((v - 0.76) / 0.055) ** 2)) * (0.5 + 0.5 * moss_tex) * log_a
    dapple2 = np.exp(-(((u - 0.31) / 0.10) ** 2 + ((v - 0.82) / 0.04) ** 2)) * (0.5 + 0.5 * moss_tex) * log_a
    buf += (dapple * 0.45 + dapple2 * 0.28)[:, :, None] * np.array([116, 204, 182], dtype=np.float32)

    # 6) Hero Nocturnal Mammaliaforms (cool silver moonlight on back + warm amber moth glow on face!)
    fur_tex = _fbm(H, W, [(60, 120, 0.55), (140, 280, 0.45)], rng)

    m2_mask, m2_sh, m2_eye, _ = _build_mammal_mask(W, H, W * 0.31, H * 0.74, scale=0.72, pose='scamper')
    sh_m2 = np.exp(-(((u - 0.31) * aspect / 0.24) ** 2 + ((v - 0.82) / 0.025) ** 2))
    buf *= (1.0 - sh_m2[:, :, None] * 0.52)
    buf = _shade_creature(
        buf, m2_mask,
        base_col=(7, 16, 20), lit_col=(32, 58, 58), rim_col=(176, 240, 234),
        light_dir=(0.72, -0.69), tex_field=fur_tex, tex_amp=0.28,
        rim_shift=4, rim_strength=0.92, rim_blur=1.4,
        ambient_haze=0.10, haze_col=(28, 66, 68),
        shadow_mask=m2_sh, shadow_strength=0.45,
    )
    buf = _paint_glowing_eye(buf, m2_eye[0], m2_eye[1], 4.2, iris_col=(252, 188, 66), slit=False)

    # FOREGROUND HERO MAMMALIAFORM perched on moonlit mossy log, watching the glowing amber moth!
    m1_mask, m1_sh, m1_eye, m1_wh = _build_mammal_mask(W, H, W * 0.62, H * 0.66, scale=1.08, pose='alert')
    sh_m1 = np.exp(-(((u - 0.61) * aspect / 0.34) ** 2 + ((v - 0.77) / 0.032) ** 2))
    buf *= (1.0 - sh_m1[:, :, None] * 0.60)
    buf = _shade_creature(
        buf, m1_mask,
        base_col=(7, 15, 19), lit_col=(36, 62, 60), rim_col=(192, 246, 238),
        light_dir=(0.28, -0.96), tex_field=fur_tex, tex_amp=0.32,
        rim_shift=5, rim_strength=1.08, rim_blur=1.6,
        shadow_mask=m1_sh, shadow_strength=0.28, shadow_blur=18.0,
        normal_blur=24.0,
    )
    # Warm amber bounce light from the nearby fluttering nocturnal moth caressing the hero's snout & chest!
    moth_x, moth_y = 0.47, 0.51
    d_moth = np.sqrt(((u - moth_x) * aspect) ** 2 + (v - moth_y) ** 2)
    m1_a = np.asarray(m1_mask, dtype=np.float32) / 255.0
    moth_bounce = np.exp(-d_moth * 3.8) * m1_a
    buf += moth_bounce[:, :, None] * np.array([255, 178, 68], dtype=np.float32) * 0.48

    buf = _paint_glowing_eye(buf, m1_eye[0], m1_eye[1], 6.4, iris_col=(255, 190, 62), slit=False)

    # 7) Delicate silver whiskers, glowing nocturnal moths, moss grass tufts & rich foreground ferns
    im_tmp = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), mode='RGB')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Small mossy tufts & tiny forest sprouts grounding the mammals along the fallen log!
    for gx_u, gy_u, gh_u in [(0.42, 0.83, 0.065), (0.55, 0.78, 0.055), (0.68, 0.78, 0.06), (0.77, 0.82, 0.07)]:
        _draw_sedge_tuft(dr, int(W * gx_u), int(H * gy_u), int(H * gh_u), (8, 22, 20, 210), rng, blades=6)

    wx0, wy0 = m1_wh
    for ang_d, wlen in [(164, 34), (178, 40), (192, 32)]:
        rad = math.radians(ang_d)
        dr.line([(wx0, wy0), (wx0 + wlen * math.cos(rad), wy0 + wlen * math.sin(rad))],
                fill=(196, 240, 232, 175), width=2)

    def draw_glow_moth(mx_p, my_p, sc, tilt):
        for rad_g, alp in [(44 * sc, 24), (26 * sc, 48), (13 * sc, 92)]:
            dr.ellipse([mx_p - rad_g, my_p - rad_g, mx_p + rad_g, my_p + rad_g],
                       fill=(255, 188, 68, alp))
        w1 = _scale_pts([(0, 0), (-16, -20), (-26, -10), (-14, 4)], mx_p, my_p, sc, sc, rot_deg=tilt)
        w2 = _scale_pts([(0, 0), (14, -22), (24, -12), (12, 4)], mx_p, my_p, sc, sc, rot_deg=tilt)
        w3 = _scale_pts([(0, 2), (-14, 6), (-10, 18), (0, 10)], mx_p, my_p, sc, sc, rot_deg=tilt)
        w4 = _scale_pts([(0, 2), (14, 6), (10, 18), (0, 10)], mx_p, my_p, sc, sc, rot_deg=tilt)
        for wp in (w1, w2, w3, w4):
            dr.polygon(_catmull_rom(wp, closed=True, steps=8), fill=(252, 194, 78, 238))
        dr.ellipse([mx_p - 2.5 * sc, my_p - 6 * sc, mx_p + 2.5 * sc, my_p + 8 * sc], fill=(64, 34, 14, 242))

    draw_glow_moth(W * moth_x, H * moth_y, 1.04, -14)
    draw_glow_moth(W * 0.77, H * 0.42, 0.70, 18)

    for _ in range(95):
        px = float(rng.uniform(W * 0.05, W * 0.95))
        py = float(rng.uniform(H * 0.06, H * 0.92))
        r = float(rng.uniform(0.9, 2.5))
        a = int(rng.integers(60, 190))
        is_warm = rng.random() < 0.36
        col = (255, 208, 104, a) if is_warm else (164, 240, 232, a)
        dr.ellipse([px - r * 2.0, py - r * 2.0, px + r * 2.0, py + r * 2.0], fill=col[:3] + (a // 4,))
        dr.ellipse([px - r, py - r, px + r, py + r], fill=col)

    _draw_fern_frond(dr, int(W * 0.02), int(H * 0.72), -24, 245, 52, (4, 11, 13, 255), rng)
    _draw_fern_frond(dr, int(W * 0.06), int(H * 0.94), -52, 225, 48, (4, 11, 13, 255), rng)
    _draw_fern_frond(dr, int(W * 0.14), int(H * 1.02), -70, 180, 40, (4, 11, 13, 255), rng)
    _draw_fern_frond(dr, int(W * 0.98), int(H * 0.70), -154, 245, 54, (4, 11, 13, 255), rng)
    _draw_fern_frond(dr, int(W * 0.93), int(H * 0.94), -128, 215, 46, (4, 11, 13, 255), rng)
    _draw_fern_frond(dr, int(W * 0.85), int(H * 1.02), -108, 175, 38, (4, 11, 13, 255), rng)

    im_comp = Image.alpha_composite(im_tmp.convert('RGBA'), ov).convert('RGB')
    return _finalize_card_rgb(np.asarray(im_comp, dtype=np.float32), rng, vignette_strength=0.48, grain=3.4)


PIC_RENDERERS = {
    'clade_pseudo_pic': render_clade_pseudo_pic,
    'clade_ptero_pic': render_clade_ptero_pic,
    'clade_mammal_pic': render_clade_mammal_pic,
}


def generate_pics():
    os.makedirs(IMG_DIR, exist_ok=True)
    out_paths = []
    for name, fn in PIC_RENDERERS.items():
        im = fn()
        assert im.size == (PIC_W, PIC_H), 'Unexpected card size: %s' % (im.size,)
        assert im.mode == 'RGB', 'Unexpected card mode: %s' % im.mode
        path = os.path.join(IMG_DIR, '%s.jpg' % name)
        im.save(path, format='JPEG', quality=82, optimize=True, progressive=True)
        out_paths.append(path)
    return out_paths


# ============================================================================
# Visual QA Contact Sheet (for offline review into scratch folder)
# ============================================================================

def build_qa_sheet(out_path):
    """Render a side-by-side comparison of all 6 clade badges (raw + simulated CSS glow) and 3 new cards."""
    all_badges = ['tl_mid', 'clade_ornith', 'clade_sauropod', 'clade_pseudo', 'clade_ptero', 'clade_mammal']
    sheet_w = 960
    sheet_h = 1280
    sheet = Image.new('RGB', (sheet_w, sheet_h), (8, 20, 21))
    dr = ImageDraw.Draw(sheet)

    cell_w = sheet_w // 6
    for idx, bname in enumerate(all_badges):
        p = os.path.join(IMG_DIR, '%s.png' % bname)
        if not os.path.isfile(p):
            continue
        im = Image.open(p).convert('RGBA')
        x0 = idx * cell_w + 15
        dr.rounded_rectangle([x0, 14, x0 + 130, 144], radius=10, fill=(230, 236, 228))
        raw_s = im.resize((120, 120), Image.LANCZOS)
        sheet.paste(raw_s, (x0 + 5, 19), raw_s)

        bx0, by0 = x0 + 15, 160
        dr.rounded_rectangle([bx0, by0, bx0 + 100, by0 + 100], radius=12, fill=(12, 30, 29),
                             outline=(140, 200, 182), width=2)
        alpha_80 = im.getchannel('A').resize((80, 80), Image.LANCZOS)
        glow_a = alpha_80.filter(ImageFilter.GaussianBlur(radius=4))
        glow_im = Image.new('RGBA', (80, 80), (140, 238, 206, 0))
        glow_im.putalpha(glow_a)
        white_im = Image.new('RGBA', (80, 80), (245, 255, 250, 0))
        white_im.putalpha(alpha_80)
        sheet.paste(glow_im, (bx0 + 10, by0 + 10), glow_im)
        sheet.paste(white_im, (bx0 + 10, by0 + 10), white_im)

    for idx, cname in enumerate(['clade_pseudo_pic', 'clade_ptero_pic', 'clade_mammal_pic']):
        p = os.path.join(IMG_DIR, '%s.jpg' % cname)
        if not os.path.isfile(p):
            continue
        im = Image.open(p).convert('RGB')
        y0 = 285 + idx * 324
        dr.rectangle([28, y0 - 2, 932, y0 + 302], outline=(127, 174, 156), width=2)
        sheet.paste(im, (30, y0))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser(description='Generate Wave 2 Clade Art (badges and 3:1 card pics).')
    ap.add_argument('--only', choices=['badges', 'pics', 'all'], default='all')
    ap.add_argument('--qa-sheet', default='', help='Optional path to save visual QA comparison sheet')
    args = ap.parse_args()

    if args.only in ('badges', 'all'):
        paths = generate_badges()
        print('Generated %d clade badge PNGs:' % len(paths))
        for p in paths:
            im = Image.open(p)
            print('  %-20s %dx%d %-4s %5.1f KB' % (os.path.basename(p), im.size[0], im.size[1], im.mode,
                                                   os.path.getsize(p) / 1024.0))

    if args.only in ('pics', 'all'):
        paths = generate_pics()
        print('Generated %d clade card 3:1 JPEGs:' % len(paths))
        for p in paths:
            im = Image.open(p)
            print('  %-24s %dx%d %-4s %5.1f KB' % (os.path.basename(p), im.size[0], im.size[1], im.mode,
                                                    os.path.getsize(p) / 1024.0))

    if args.qa_sheet:
        sp = build_qa_sheet(args.qa_sheet)
        print('Saved QA sheet:', sp)

    return 0


if __name__ == '__main__':
    sys.exit(main())

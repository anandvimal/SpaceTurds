"""
Procedurally drawn sprites for Space Turds.

Everything is drawn at SS-times resolution then smooth-scaled down, which gives
clean anti-aliased edges without shipping any extra image files.
"""
import math
import random

import pygame

SS = 3  # supersampling factor

PALETTES = {
    # outline, base, light, highlight
    "normal": ((58, 32, 12), (128, 76, 32), (164, 104, 50), (214, 160, 100)),
    "stinky": ((34, 52, 14), (96, 120, 36), (128, 156, 52), (190, 220, 110)),
    "armored": ((50, 30, 14), (112, 68, 30), (146, 94, 46), (200, 150, 96)),
    "golden": ((120, 76, 0), (226, 166, 20), (252, 206, 60), (255, 246, 190)),
    "mega": ((40, 10, 6), (110, 44, 24), (146, 64, 36), (206, 120, 90)),
}
TURD_SIZES = {"normal": 62, "stinky": 56, "armored": 74, "golden": 60, "mega": 120}


def _finish(surf, size):
    """Downscale a supersampled surface and crop it to its visible pixels."""
    small = pygame.transform.smoothscale(surf, size)
    box = small.get_bounding_rect(min_alpha=8)
    return small.subsurface(box).copy()


class _Pen(object):
    """Draw with coordinates given as fractions of the canvas size."""

    def __init__(self, surf):
        self.s = surf
        self.S = surf.get_width()

    def p(self, fx, fy):
        return (int(fx * self.S), int(fy * self.S))

    def n(self, f):
        return max(1, int(f * self.S))

    def ell(self, color, cx, cy, rx, ry, width=0):
        r = pygame.Rect(0, 0, int(2 * rx * self.S), int(2 * ry * self.S))
        r.center = self.p(cx, cy)
        pygame.draw.ellipse(self.s, color, r, self.n(width) if width else 0)

    def circ(self, color, cx, cy, r, width=0):
        pygame.draw.circle(self.s, color, self.p(cx, cy), self.n(r), self.n(width) if width else 0)

    def poly(self, color, pts, width=0):
        pygame.draw.polygon(self.s, color, [self.p(x, y) for x, y in pts], self.n(width) if width else 0)

    def line(self, color, pts, width):
        pygame.draw.lines(self.s, color, False, [self.p(x, y) for x, y in pts], self.n(width))

    def arc(self, color, cx, cy, rx, ry, a0, a1, width):
        r = pygame.Rect(0, 0, int(2 * rx * self.S), int(2 * ry * self.S))
        r.center = self.p(cx, cy)
        pygame.draw.arc(self.s, color, r, a0, a1, self.n(width))


def _sparkle(pen, color, cx, cy, r):
    pen.poly(color, [(cx, cy - r), (cx + r * 0.25, cy - r * 0.25), (cx + r, cy),
                     (cx + r * 0.25, cy + r * 0.25), (cx, cy + r), (cx - r * 0.25, cy + r * 0.25),
                     (cx - r, cy), (cx - r * 0.25, cy - r * 0.25)])


def make_turd(kind):
    size = TURD_SIZES[kind]
    S = size * SS
    surf = pygame.Surface((S, S), pygame.SRCALPHA)
    pen = _Pen(surf)
    out, base, light, hi = PALETTES[kind]
    o = 0.03  # outline thickness

    # back-to-front tiers of the swirl: (cx, cy, rx, ry)
    tiers = [(0.50, 0.80, 0.45, 0.15), (0.50, 0.63, 0.35, 0.13), (0.50, 0.475, 0.25, 0.11)]

    # stink lines sit behind the body
    if kind == "stinky":
        for sx in (0.14, 0.86, 0.5):
            pts = [(sx + 0.04 * math.sin(i * 1.3), 0.40 - i * 0.05) for i in range(6)]
            if sx == 0.5:
                pts = [(x, y - 0.12) for x, y in pts]
            pen.line((150, 210, 70), pts, 0.022)

    # tip curl
    tip = [(0.40, 0.42), (0.47, 0.29), (0.56, 0.22), (0.64, 0.24), (0.58, 0.30), (0.60, 0.42)]
    pen.poly(out, tip)
    pen.poly(out, tip, o * 1.6)
    pen.poly(light, [(x * 0.9 + 0.05, y * 0.9 + 0.045) for x, y in tip])

    for cx, cy, rx, ry in tiers:
        pen.ell(out, cx, cy, rx + o, ry + o)
        pen.ell(base, cx, cy, rx, ry)
        pen.ell(light, cx - rx * 0.05, cy - ry * 0.28, rx * 0.86, ry * 0.62)
        pen.ell(hi, cx - rx * 0.45, cy - ry * 0.45, rx * 0.22, ry * 0.22)

    # face (on the middle tier)
    ey, ex1, ex2, er = 0.60, 0.40, 0.60, 0.07
    if kind == "mega":
        er = 0.075
    if kind == "golden":
        # sunglasses
        pen.line(out, [(0.30, 0.585), (0.70, 0.585)], 0.02)
        for ex in (ex1, ex2):
            r = pygame.Rect(0, 0, pen.n(0.17), pen.n(0.1))
            r.center = pen.p(ex, ey)
            pygame.draw.rect(surf, (15, 15, 20), r, border_radius=pen.n(0.035))
            pen.line((255, 255, 255), [(ex - 0.05, ey - 0.02), (ex - 0.02, ey - 0.035)], 0.012)
    else:
        for ex in (ex1, ex2):
            pen.circ(out, ex, ey, er + 0.015)
            pen.circ((255, 255, 255), ex, ey, er)
            pupil = (200, 20, 20) if kind == "mega" else (20, 14, 10)
            pen.circ(pupil, ex + (0.01 if ex == ex1 else -0.01), ey + 0.028, er * 0.48)
            pen.circ((255, 255, 255), ex - 0.012, ey + 0.012, er * 0.16)
        if kind == "stinky":  # droopy lids
            for ex in (ex1, ex2):
                lid = pygame.Rect(0, 0, pen.n(2 * (er + 0.02)), pen.n(er + 0.02))
                lid.bottomleft = pen.p(ex - er - 0.02, ey - 0.005)
                pygame.draw.rect(surf, base, lid)
                pen.line(out, [(ex - er - 0.01, ey), (ex + er + 0.01, ey)], 0.018)
        if kind in ("armored", "mega"):  # angry brows
            w = 0.03 if kind == "mega" else 0.022
            pen.line(out, [(ex1 - 0.08, ey - 0.10), (ex1 + 0.06, ey - 0.055)], w)
            pen.line(out, [(ex2 + 0.08, ey - 0.10), (ex2 - 0.06, ey - 0.055)], w)

    # mouth (on the bottom tier)
    my = 0.775
    if kind == "mega":
        mouth = [(0.36, my - 0.03), (0.64, my - 0.03), (0.60, my + 0.06), (0.40, my + 0.06)]
        pen.poly((40, 0, 0), mouth)
        teeth = []
        for i in range(7):
            x = 0.37 + i * 0.04
            teeth += [(x, my - 0.03), (x + 0.02, my + 0.01)]
        teeth.append((0.63, my - 0.03))
        pen.poly((250, 250, 240), teeth)
        pen.poly(out, mouth, 0.012)
    elif kind == "stinky":
        pen.line(out, [(0.40 + i * 0.04, my + (0.012 if i % 2 else -0.012)) for i in range(6)], 0.018)
    elif kind == "armored":
        pen.line(out, [(0.42, my + 0.015), (0.50, my - 0.01), (0.58, my + 0.015)], 0.02)
    else:
        pen.ell((60, 20, 10), 0.50, my, 0.08, 0.045)
        pen.ell((220, 90, 90), 0.50, my + 0.018, 0.045, 0.02)
        pen.arc(out, 0.50, my - 0.01, 0.09, 0.055, math.pi, 2 * math.pi, 0.015)

    # accessories
    if kind == "armored":  # steel helmet over the top tier
        steel, steel_hi, steel_dk = (150, 158, 176), (214, 222, 236), (70, 74, 90)
        pen.ell(steel_dk, 0.5, 0.43, 0.30, 0.20)
        pen.ell(steel, 0.5, 0.425, 0.28, 0.18)
        pen.ell(steel_hi, 0.44, 0.37, 0.12, 0.06)
        band = pygame.Rect(0, 0, pen.n(0.62), pen.n(0.06))
        band.center = pen.p(0.5, 0.50)
        pygame.draw.rect(surf, steel_dk, band, border_radius=pen.n(0.02))
        pygame.draw.rect(surf, steel, band.inflate(-pen.n(0.02), -pen.n(0.02)), border_radius=pen.n(0.02))
        for i in range(5):
            pen.circ(steel_hi, 0.27 + i * 0.115, 0.50, 0.012)
        pen.poly(steel_dk, [(0.47, 0.25), (0.53, 0.25), (0.5, 0.18)])
    if kind == "golden":
        for cx, cy, r in ((0.15, 0.32, 0.07), (0.85, 0.42, 0.06), (0.78, 0.18, 0.045), (0.22, 0.62, 0.04)):
            _sparkle(pen, (255, 255, 220), cx, cy, r)
    if kind == "mega":  # crown
        gold, gold_dk = (250, 200, 40), (150, 100, 0)
        crown = [(0.33, 0.32), (0.33, 0.14), (0.41, 0.22), (0.50, 0.08), (0.59, 0.22), (0.67, 0.14), (0.67, 0.32)]
        pen.poly(gold_dk, crown)
        pen.poly(gold, [(x, y + 0.012) for x, y in crown])
        pen.poly(gold_dk, crown, 0.01)
        for gx, gc in ((0.41, (220, 40, 60)), (0.50, (60, 140, 255)), (0.59, (40, 200, 90))):
            pen.circ(gc, gx, 0.265, 0.025)

    return _finish(surf, (size, size))


def flash_of(img):
    return pygame.mask.from_surface(img).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))


def rotations(img, angles):
    return [pygame.transform.rotozoom(img, a, 1.0) for a in angles]


# ---------------------------------------------------------------------------
# Power-ups
# ---------------------------------------------------------------------------
def _glow(radius, color, strength=1.0):
    """Additive radial glow on black (blit with BLEND_RGB_ADD)."""
    surf = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -1):
        k = (1 - r / float(radius)) ** 2 * strength
        c = tuple(min(255, int(ch * k)) for ch in color)
        pygame.draw.circle(surf, c, (radius, radius), r)
    return surf


def make_powerup(kind, color):
    size = 40
    S = size * SS
    surf = pygame.Surface((S, S), pygame.SRCALPHA)
    pen = _Pen(surf)
    dark = tuple(c // 4 for c in color)
    pen.circ(color, 0.5, 0.5, 0.48)
    pen.circ(dark, 0.5, 0.5, 0.42)
    pen.circ(tuple(min(255, c // 3 + 30) for c in color), 0.5, 0.45, 0.36)
    ic = (255, 255, 255)
    if kind == "triple":
        for dx, ang in ((-0.16, -0.35), (0.0, 0.0), (0.16, 0.35)):
            cx, cy = 0.5 + dx, 0.52
            tip = (cx + math.sin(ang) * 0.2, cy - math.cos(ang) * 0.2)
            pen.line(ic, [(cx, cy + 0.1), tip], 0.05)
            pen.circ(color, tip[0], tip[1], 0.045)
    elif kind == "rapid":
        pen.poly(ic, [(0.56, 0.20), (0.34, 0.54), (0.48, 0.54), (0.42, 0.80), (0.66, 0.44), (0.52, 0.44)])
    elif kind == "shield":
        pen.poly(ic, [(0.5, 0.2), (0.72, 0.3), (0.68, 0.58), (0.5, 0.78), (0.32, 0.58), (0.28, 0.3)])
        pen.poly(color, [(0.5, 0.3), (0.63, 0.36), (0.6, 0.56), (0.5, 0.67)])
    elif kind == "slowmo":
        pen.poly(ic, [(0.32, 0.22), (0.68, 0.22), (0.5, 0.5)])
        pen.poly(ic, [(0.32, 0.78), (0.68, 0.78), (0.5, 0.5)])
        pen.line(ic, [(0.28, 0.21), (0.72, 0.21)], 0.04)
        pen.line(ic, [(0.28, 0.79), (0.72, 0.79)], 0.04)
        pen.poly(color, [(0.4, 0.74), (0.6, 0.74), (0.5, 0.62)])
    elif kind == "nuke":
        pen.circ((250, 220, 40), 0.5, 0.5, 0.27)
        for a in (90, 210, 330):
            pts = [(0.5, 0.5)]
            for d in range(-30, 31, 10):
                rad = math.radians(a + d)
                pts.append((0.5 + math.cos(rad) * 0.25, 0.5 - math.sin(rad) * 0.25))
            pen.poly((20, 20, 20), pts)
        pen.circ((250, 220, 40), 0.5, 0.5, 0.075)
        pen.circ((20, 20, 20), 0.5, 0.5, 0.05)
    elif kind == "life":
        pen.circ(ic, 0.39, 0.42, 0.13)
        pen.circ(ic, 0.61, 0.42, 0.13)
        pen.poly(ic, [(0.27, 0.47), (0.73, 0.47), (0.5, 0.76)])
    pen.ell((255, 255, 255, 90), 0.42, 0.26, 0.17, 0.07)
    return pygame.transform.smoothscale(surf, (size, size))


def make_heart(size, color, outline=(40, 0, 10)):
    S = size * SS
    surf = pygame.Surface((S, S), pygame.SRCALPHA)
    pen = _Pen(surf)
    for c, grow in ((outline, 0.06), (color, 0.0)):
        pen.circ(c, 0.31, 0.38, 0.22 + grow)
        pen.circ(c, 0.69, 0.38, 0.22 + grow)
        pen.poly(c, [(0.09 - grow, 0.45), (0.91 + grow, 0.45), (0.5, 0.9 + grow)])
    pen.ell((255, 255, 255, 140), 0.30, 0.30, 0.09, 0.06)
    return pygame.transform.smoothscale(surf, (size, size))


# ---------------------------------------------------------------------------
# Shots / effects / background
# ---------------------------------------------------------------------------
def make_bullet(color=(255, 90, 50), core=(255, 245, 200)):
    """Additive-blend plasma bolt on black."""
    w, h = 14, 30
    surf = pygame.Surface((w * SS, h * SS))
    pen_r = pygame.Rect(0, 0, w * SS, h * SS)
    for i in range(6, 0, -1):
        k = i / 6.0
        c = tuple(int(ch * (1 - k) ** 1.5) for ch in color)
        pygame.draw.ellipse(surf, c, pen_r.inflate(-int(w * SS * (1 - k) * 0.9), -int(h * SS * (1 - k) * 0.6)))
    core_r = pygame.Rect(0, 0, int(w * SS * 0.3), int(h * SS * 0.7))
    core_r.center = pen_r.center
    pygame.draw.ellipse(surf, core, core_r)
    return pygame.transform.smoothscale(surf, (w, h))


def make_glow(radius, color):
    return _glow(radius, color)


def make_background(w, h, seed=7):
    rng = random.Random(seed)
    bg = pygame.Surface((w, h))
    for y in range(h):
        k = y / float(h)
        bg.fill((int(6 + 10 * k), int(4 + 4 * k), int(20 + 18 * k)), (0, y, w, 1))
    # nebula: soft blobs painted small then blown up (cheap blur)
    small = pygame.Surface((w // 8, h // 8))
    for _ in range(22):
        col = rng.choice([(120, 40, 160), (40, 70, 170), (160, 50, 110), (30, 110, 140)])
        r = rng.randint(6, 18)
        cx, cy = rng.randint(0, w // 8), rng.randint(0, h // 8)
        peak = rng.uniform(0.10, 0.22)
        blob = pygame.Surface((r * 2, r * 2))
        for rr in range(r, 0, -1):  # soft radial falloff
            k = peak * (1 - rr / float(r)) ** 1.5
            pygame.draw.circle(blob, tuple(int(c * k) for c in col), (r, r), rr)
        small.blit(blob, (cx - r, cy - r), special_flags=pygame.BLEND_RGB_ADD)
    neb = small
    for size in ((w // 4, h // 4), (w // 2, h // 2), (w, h)):
        neb = pygame.transform.smoothscale(neb, size)
    bg.blit(neb, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    # a distant planet
    pr = 70
    planet = pygame.Surface((pr * 2 * SS, pr * 2 * SS), pygame.SRCALPHA)
    pen = _Pen(planet)
    pen.circ((70, 50, 110), 0.5, 0.5, 0.5)
    pen.circ((96, 72, 150), 0.44, 0.44, 0.42)
    pen.circ((120, 96, 180), 0.38, 0.36, 0.25)
    for i in range(4):
        pen.ell((84, 62, 130), 0.5, 0.3 + i * 0.13, 0.46 - abs(i - 1.5) * 0.06, 0.025)
    pen.circ((10, 6, 24, 150), 0.68, 0.64, 0.44)
    planet = pygame.transform.smoothscale(planet, (pr * 2, pr * 2))
    planet.set_alpha(150)
    bg.blit(planet, (w - 190, 90))
    return bg


# ---------------------------------------------------------------------------
# Ugly aliens (the turd factories)
# ---------------------------------------------------------------------------
ALIEN_SKINS = [
    # skin, dark, light
    ((126, 168, 58), (62, 92, 26), (176, 210, 100)),   # sickly green
    ((150, 96, 170), (84, 46, 104), (198, 152, 212)),  # bruise purple
    ((196, 178, 72), (112, 96, 28), (232, 218, 136)),  # old mustard
    ((214, 132, 144), (132, 62, 80), (246, 184, 190)), # raw ham
]


def make_alien(variant, size, strain=False, crown=False):
    """An ugly alien. Same variant gives the same face; strain=True is the pushing frame."""
    rng = random.Random(variant * 7919 + 13)
    skin, dark, light = ALIEN_SKINS[variant % len(ALIEN_SKINS)]
    if strain:  # going red in the face
        skin = (min(255, skin[0] + 50), max(0, skin[1] - 25), max(0, skin[2] - 25))
    S = size * SS
    surf = pygame.Surface((S, S), pygame.SRCALPHA)
    pen = _Pen(surf)

    # tentacles
    for i in range(5):
        x0 = 0.27 + i * 0.115
        wig = 0.06 if strain else 0.035
        pts = [(x0 + wig * math.sin(j * 1.2 + i * 2.1), 0.66 + j * 0.055) for j in range(6)]
        pen.line(dark, pts, 0.055)
        pen.line(skin, pts, 0.032)
        pen.circ(skin, pts[-1][0], pts[-1][1], 0.022)

    # antenna with a spare eyeball on it
    ax = 0.5 + rng.uniform(-0.14, 0.14)
    pen.line(dark, [(0.5, 0.32), (ax, 0.18), (ax + 0.06, 0.10)], 0.03)
    pen.circ(dark, ax + 0.06, 0.09, 0.065)
    pen.circ((236, 232, 196), ax + 0.06, 0.09, 0.048)
    pen.circ((20, 0, 0), ax + 0.07 + rng.uniform(-0.02, 0.02), 0.10, 0.022)

    # lumpy body
    lumps = [(0.5, 0.5, 0.40, 0.26)]
    for _ in range(6):
        r = rng.uniform(0.08, 0.14)
        lumps.append((rng.uniform(0.2, 0.8), rng.uniform(0.33, 0.66), r, r * rng.uniform(0.8, 1.1)))
    for cx, cy, rx, ry in lumps:
        pen.ell(dark, cx, cy, rx + 0.03, ry + 0.03)
    for cx, cy, rx, ry in lumps:
        pen.ell(skin, cx, cy, rx, ry)
    pen.ell(light, 0.40, 0.36, 0.20, 0.08)
    pen.ell((255, 255, 255, 110), 0.34, 0.33, 0.07, 0.03)

    # warts, one with hairs
    warts = [(rng.uniform(0.18, 0.82), rng.uniform(0.32, 0.7), rng.uniform(0.018, 0.035)) for _ in range(5)]
    for wx, wy, wr in warts:
        pen.circ(dark, wx, wy, wr + 0.008)
        pen.circ(light, wx - 0.004, wy - 0.004, wr)
    hx, hy, _ = warts[0]
    for k in range(3):
        pen.line((30, 20, 10), [(hx, hy), (hx - 0.04 + k * 0.04, hy - 0.06 - (k % 2) * 0.02)], 0.008)

    # mismatched eyes
    n_eyes = rng.choice([1, 2, 3, 3, 4])
    eyes = []
    for i in range(n_eyes):
        ex = 0.5 + (i - (n_eyes - 1) / 2.0) * 0.17 + rng.uniform(-0.03, 0.03)
        eyes.append((ex, rng.uniform(0.38, 0.47), rng.uniform(0.055, 0.1)))
    bloodshot = rng.randrange(n_eyes)
    for i, (ex, ey, er) in enumerate(eyes):
        pen.circ(dark, ex, ey, er + 0.018)
        if strain:  # squeezed shut  > <
            pen.circ(skin, ex, ey, er)
            d = er * 0.7
            pen.line((30, 10, 10), [(ex - d, ey - d * 0.6), (ex + d * 0.2, ey), (ex - d, ey + d * 0.6)]
                     if ex < 0.5 else [(ex + d, ey - d * 0.6), (ex - d * 0.2, ey), (ex + d, ey + d * 0.6)], 0.02)
            continue
        pen.circ((238, 232, 186), ex, ey, er)
        if i == bloodshot:
            for a in range(6):
                ang = a * 1.05 + 0.3
                pen.line((210, 40, 40), [(ex + math.cos(ang) * er * 0.95, ey + math.sin(ang) * er * 0.95),
                                         (ex + math.cos(ang + 0.3) * er * 0.5, ey + math.sin(ang + 0.3) * er * 0.5)],
                         0.008)
        ang = rng.uniform(0, math.tau)
        px, py = ex + math.cos(ang) * er * 0.4, ey + math.sin(ang) * er * 0.4
        pen.circ((15, 10, 10), px, py, er * rng.uniform(0.3, 0.5))
        pen.circ((255, 255, 255), px - er * 0.12, py - er * 0.12, er * 0.12)

    # mouth
    my = 0.58
    if strain:
        r = pygame.Rect(0, 0, pen.n(0.34), pen.n(0.07))
        r.center = pen.p(0.5, my)
        pygame.draw.rect(surf, (245, 240, 210), r, border_radius=pen.n(0.02))
        for k in range(1, 6):
            x = r.left + r.width * k // 6
            pygame.draw.line(surf, (60, 30, 20), (x, r.top), (x, r.bottom), pen.n(0.008))
        pygame.draw.rect(surf, (60, 20, 10), r, pen.n(0.012), border_radius=pen.n(0.02))
        for sx in (0.2, 0.8):  # flushed cheeks + sweat
            pen.ell((240, 80, 80, 120), sx, 0.52, 0.06, 0.035)
        for dx, dy in ((0.14, 0.30), (0.86, 0.33), (0.78, 0.24)):
            pen.poly((140, 210, 255), [(dx, dy - 0.04), (dx + 0.02, dy), (dx - 0.02, dy)])
            pen.circ((140, 210, 255), dx, dy + 0.005, 0.02)
    else:
        tilt = rng.uniform(-0.03, 0.03)
        mouth = [(0.30, my - tilt), (0.70, my + tilt), (0.60, my + 0.08), (0.42, my + 0.07)]
        pen.poly((70, 10, 20), mouth)
        pen.poly(dark, mouth, 0.014)
        for k in range(rng.randint(2, 3)):  # snaggle teeth
            tx = rng.uniform(0.36, 0.62)
            pen.poly((240, 226, 150), [(tx - 0.02, my - 0.005), (tx + 0.025, my - 0.002), (tx + 0.004, my + 0.05)])
        dx = 0.62 if rng.random() < 0.5 else 0.38  # drool
        pen.line((170, 230, 220), [(dx, my + 0.06), (dx + 0.005, my + 0.13)], 0.018)
        pen.circ((170, 230, 220), dx + 0.005, my + 0.14, 0.022)

    if crown:
        gold, gold_dk = (250, 200, 40), (150, 100, 0)
        c = [(0.30, 0.28), (0.30, 0.10), (0.40, 0.19), (0.50, 0.04), (0.60, 0.19), (0.70, 0.10), (0.70, 0.28)]
        pen.poly(gold_dk, c)
        pen.poly(gold, [(x, y + 0.012) for x, y in c])
        for gx, gc in ((0.40, (220, 40, 60)), (0.50, (60, 140, 255)), (0.60, (40, 200, 90))):
            pen.circ(gc, gx, 0.235, 0.022)

    return pygame.transform.smoothscale(surf, (size, size))

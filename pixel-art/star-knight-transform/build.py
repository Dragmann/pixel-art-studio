#!/usr/bin/env python3
"""Star-knight transformation. Every pixel is placed by this script (no image AI).

Usage: python3 build.py      -> out/ (sheet, frames, json, gif) + work/ (review boards)
No eyes are drawn (user decision). The cape forms in the F17 burst.
Coordinates are canvas pixels. Feet baseline y=88, body centre x=40, light top-left.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "scripts")]   # pixelstudio.py: beside this file or in the repo
from pixelstudio import Sprite

W = H = 96
BASE_Y, CENTER_X, TOP_Y = 88, 40, 41

PAL = {
    "K": "#1A1F33", "N": "#2E3A59",                    # outline / navy
    "H": "#F7F8FC", "h": "#C9CDE0", "j": "#8F94B5",    # hair
    "S": "#F0D2C4", "s": "#B98A8C",                    # skin
    "W": "#FFFFFF", "w": "#D5DEE8", "v": "#98A8BE",    # suit
    "G": "#E2B04A", "g": "#8F6428",                    # gold
    "A": "#E6EEF7", "a": "#A3B5CF", "b": "#62769B",    # armour
    "C": "#BFF3FF", "c": "#62C8FF", "B": "#2878E0",    # starlight / sword
}
LAYERS = ["fx_back", "cape", "far_leg", "near_leg", "far_arm", "body", "far_arm_front", "head",
          "sword", "near_arm", "guard", "fx_front"]


# ------------------------------------------------------------------ helpers
class Part(dict):
    """{(x, y): palette letter}. Drawn onto a layer with an automatic 1px outline."""

    def stamp(self, x0, y0, rows):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "_":
                    self.pop((x0 + dx, y0 + dy), None)
                elif ch != ".":
                    self[(x0 + dx, y0 + dy)] = ch
        return self

    def seg(self, p, q, r0, r1, shade):
        """Tapered limb segment. shade(d, e) -> letter; d = px from p, e = -1 lit .. +1 dark."""
        (x0, y0), (x1, y1) = p, q
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        if nx * -0.75 + ny * -0.66 > 0:      # make the normal point away from the light
            nx, ny = -nx, -ny
        R = int(max(r0, r1) + 2)
        for y in range(int(min(y0, y1)) - R, int(max(y0, y1)) + R + 1):
            for x in range(int(min(x0, x1)) - R, int(max(x0, x1)) + R + 1):
                d = (x - x0) * ux + (y - y0) * uy
                t = min(max(d, 0), L)
                r = r0 + (r1 - r0) * t / L
                if math.hypot(x - x0 - ux * t, y - y0 - uy * t) <= r:
                    e = ((x - x0) * nx + (y - y0) * ny) / max(r, .5)
                    self[(x, y)] = shade(t, e)
        return self


def despike(part):
    """Drop 1px nubs that round limb caps leave on the contour."""
    for q in [q for q in part if sum((q[0] + dx, q[1] + dy) in part for dx, dy in
                                     ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2]:
        del part[q]


def put(s, layer, part, line="K"):
    """Paint a part + outline. Over existing art the outline softens to navy."""
    s.layer(layer)
    edge = {(x + dx, y + dy) for (x, y) in part
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(part)
    if line:
        for x, y in edge:
            s.px(x, y, PAL[line])
    for (x, y), ch in part.items():
        s.px(x, y, PAL[ch])


def joint(a, b, l1, l2, bend):
    """Two-bone IK: the joint between a and b with fixed bone lengths."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    D = min(math.hypot(dx, dy), l1 + l2 - .01)
    k = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(l1 * l1 - k * k, 0)) * bend
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    return a[0] + ux * k - uy * h, a[1] + uy * k + ux * h


def tone(lit, mid, dark, a=-.15, b=.5):
    return lambda e: lit if e < a else mid if e < b else dark


# ------------------------------------------------------------------ legs
THIGH, SHIN = 11.35, 11.35
HIP = {"near": 38, "far": 43}


def leg(s, side, foot, st, hip_y=62.5):
    near = side == "near"
    hip = (HIP[side], hip_y)
    ankle = (foot, 85)
    knee = joint(hip, ankle, THIGH, SHIN, -1)
    suit = tone("W", "w", "v") if near else tone("w", "w", "v", -.2, .2)
    steel = tone("A", "a", "b", -.1, .55) if near else tone("a", "a", "b", -.2, .2)
    p = Part()
    if st["greaves"]:
        p.seg(hip, knee, 2.8, 2.3, lambda d, e: steel(e))
        p.seg(knee, ankle, 2.3, 1.8, lambda d, e: steel(e))
        kx, ky = round(knee[0]), round(knee[1])
        p.stamp(kx - 2, ky - 2, [".GGG.", "GAAaG", ".GaG.", "..g.."] if near else
                                [".ggg.", "GaabG", ".gbg.", "..g.."])
    else:
        p.seg(hip, knee, 2.8, 2.1, lambda d, e: suit(e))
        p.seg(knee, ankle, 2.1, 1.8, lambda d, e: suit(e))
    despike(p)
    fx = foot
    if st["boots"]:
        p.stamp(fx - (2 if near else 3), 80, [
            ".GGGGG...",
            ".AAaab...",
            "AAaab....",
            "AAaab....",
            "AAaaG....",
            "AAaaaG...",
            "AAaaaaab.",
            "bbbbbbbbb"] if near else [
            "ggggg....",
            "aaabb....",
            ".aaab....",
            ".aaab....",
            ".aaabg...",
            ".aaaabg..",
            ".aaaaabb.",
            ".bbbbbbbb"])
    else:
        p.stamp(fx - 3, 84, [
            "..vvvv..." if near else "..vvvvv..",
            "..NNNN..." if near else "..NNNNN..",
            "..NbNNN..",
            "..NNNNNN."])
    put(s, side + "_leg", p)


# ------------------------------------------------------------------ torso
SUIT = [  # x0 = 35, y0 = 49
    "....WssssW..",
    ".WWNWWsWWNw.",
    "WWWNGWKWGNwv",
    "WWWWNWKWNwwv",
    "WWWWNKWKNwwv",
    "WWWNwKWKwNwv",
    "WWWNwWWWwNwv",
    ".WWWNKWKNwwv",
    ".WWWNKWKNwv.",
    "..WWWNKNwwv.",
    "..WWWwNwwwv.",
    "..wWWWGwwv..",
    ".WWWWwNwwwv.",
    "WWWWwwKvwwwv",
    "NNNNNNKNNNNN",
]
CUIRASS = [  # x0 = 34, y0 = 49
    "......sss.....",
    "....GGsssGGG..",
    "..AAAAGGcAaa..",
    ".AAAAAAAcaaab.",
    ".AAAAAccWccab.",
    ".AAAAAAAcaaab.",
    ".AAAAAAAcaaab.",
    ".aAAAAAAaaaab.",
    ".gaAAAAAaaabg.",
    "..GgaAAAaagG..",
    "...bGGGGGGb...",
    "...AAAAaaab...",
    "...bbbbbbbb...",
    "..GGGGGGGGGG..",
    "..AAAaGAaGab..",
    ".AAAAaGAaGaab.",
    ".GGGGgKGKgGGg.",
]


# jacket hem lifted by the starlight: {lift: (x0, y0, rows)} replaces the lowest SUIT rows
HEM = {
    1: (33, 61, [".WWWWWWwNwwwwwv.",
                 "NWWWWwwwKvwwwwvN",
                 ".NNNNNNNKNNNNNN."]),
    2: (32, 59, ["NW...WWWwNwwwv..wN",
                 "..NWWwWWWGwwwwvN..",
                 ".NWWWWWWwNwwwwvvN.",
                 "..NNWWWwwKvwwwNN..",
                 "....NNNNNKNNNN...."]),
}


def body(s, st, lift=0):
    p = Part()
    if st["cuirass"]:
        p.stamp(34, 49, CUIRASS)
    elif lift:
        x0, y0, rows = HEM[lift]
        p.stamp(35, 49, SUIT[:y0 - 49]).stamp(x0, y0, rows)
    else:
        p.stamp(35, 49, SUIT)
    put(s, "body", p)


# ------------------------------------------------------------------ cape
def cape(s, sway, lift):
    """Navy cape with a gold hem, hung from the pauldrons behind the body.
    Same cloth in every frame; only sway (px the hem trails left) and lift (px the
    trailing corner rises) change."""
    p = Part()
    for x in range(8, 52):
        for y in range(50, 86):
            v = (y - 50) / 31.0
            left = 34 - 4.5 * v - sway * v ** 1.6
            right = 46 + 2.2 * v - sway * .12 * v
            if not left <= x <= right:
                continue
            u = (x - left) / (right - left)          # 0 trailing edge .. 1 far edge
            bottom = 81 - lift * (1 - u) ** 1.5 + (1 if .2 < u < .42 or .62 < u < .8 else 0)
            if y > bottom:
                continue
            if y > bottom - 1:
                ch = "G" if u < .6 else "g"
            elif u < .1:
                ch = "b"
            elif .3 < u < .4 or .56 < u < .64 or .8 < u < .9:
                ch = "K"
            else:
                ch = "N"
            p[(x, y)] = ch
    despike(p)
    put(s, "cape", p)


# ------------------------------------------------------------------ head
HAIR = [  # x0 = 37, y0 = 41; small round head, faces right, no eyes drawn
    "...KKKK...",
    ".KKHHHHK..",
    "KHHHHHhHK.",
    "KHHhHHHHhK",
    "KHhHHhHHHK",
    "KHhjHHSSK.",
    ".KjsSHSSK.",
    "..KKSSSK..",
    "...KssK...",
]
HELM = [  # same face pixels as HAIR
    "...KKKK...",
    ".KKAAAGK..",
    "KAAAAGCGK.",
    "KAAAAaGabK",
    "KGAGGGGGGK",
    "KAGbHHSSK.",
    ".KaGSHSSK.",
    "..KKSSSK..",
    "...KKKK...",
]


HAIR_TOP = {      # hair lifted by the starlight; face rows are shared with HAIR
    1: (40, [".....K....", "...KKHKK..", ".KKHHHHK.."]),
    2: (39, ["..K..K....", ".KHKKHKK..", "KHHKHHKHK.", "KHHHHHHHHK"]),
}


def head(s, st, dy=0, lift=0):
    p = Part().stamp(37, 41 + dy, HELM if st["helm"] else HAIR)
    if lift and not st["helm"]:
        p.stamp(37, HAIR_TOP[lift][0] + dy, HAIR_TOP[lift][1])
    put(s, "head", p, line=None)


# ------------------------------------------------------------------ arms
UPPER, FORE = 8.6, 8.0
SHOULDER = {"near": (36, 53), "far": (46, 53)}
FIST = {"near": [".WW.", "WWWw", "WWwv", ".wv."], "far": [".ww.", "wwwv", "wwvv", ".vv."]}
GFIST = {"near": [".AA.", "AAab", "Aaab", ".bb."], "far": [".aa.", "aaab", "aabb", ".bb."]}


TOUCH = ["WWW.", "WWWw", "WWWw", ".ww."]       # left hand laid on the tie
GRIP = ["AAAa", "Abbb", "AAaa", "abbb"]        # fingers wrapped round the hilt


def arm(s, side, hand, st, bend, grip=False, front=False):
    near = side == "near"
    sh = SHOULDER[side]
    el = joint(sh, hand, UPPER, FORE, bend)
    cloth = tone("W", "w", "v") if near else tone("w", "w", "v", -.2, .2)
    steel = tone("A", "a", "b", -.1, .5) if near else tone("a", "a", "b", -.2, .2)
    layer = side + ("_arm_front" if front else "_arm")
    p = Part()
    if st["arms"]:
        p.seg(sh, el, 2.3, 2.0, lambda d, e: steel(e))
    else:
        p.seg(sh, el, 2.3, 1.9, lambda d, e: cloth(e))
    if st["gaunt"]:
        p.seg(el, hand, 2.1, 2.2, lambda d, e: ("G" if near else "g" if e < .35 else "b") if 0 <= d < 1.1 else steel(e))
    else:
        p.seg(el, hand, 1.8, 1.9,
              lambda d, e: "N" if FORE - 2.9 < d < FORE - 1.7 else cloth(e))
    despike(p)
    p.stamp(round(hand[0]) - 1, round(hand[1]) - 1, TOUCH if front and not st["gaunt"] else GRIP if grip else (GFIST if st["gaunt"] else FIST)[side])
    put(s, layer, p)
    if st["arms"]:                       # pauldron over the shoulder
        q = Part().stamp(sh[0] - (4 if near else 3), sh[1] - 3, [
            "..AAAA.",
            ".AAAAaa",
            "AAAAaab",
            "AAAaabb",
            "GGGGGgg",
            ".Aaabb.",
        ] if near else [
            "..aaaa.",
            ".aaaaab",
            "aaaaabb",
            "ggggggg",
            ".aabbb.",
        ])
        put(s, layer, q)


# ------------------------------------------------------------------ sword
def sword(s, hand, deg):
    """30px long: 1 pommel + 5 grip + 2 guard + 22 blade. Hand sits mid-grip."""
    ux, uy = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
    at = lambda d, n=0: (hand[0] + ux * d - uy * n, hand[1] + uy * d + ux * n)
    blade = Part()
    for i in range(0, 41):                       # half-pixel steps, 2px wide core
        x, y = at(4 + i / 2)
        x, y = round(x), round(y)
        blade[(x, y)] = "W"
        if i < 38:
            blade[(x + 1, y)] = "c"
    put(s, "sword", blade, "B")
    hilt = Part().seg(at(-3), at(2), .6, .6, lambda d, e: "N")
    x, y = at(-4)
    hilt[(round(x), round(y))] = "G"
    put(s, "sword", hilt)
    guard = Part()                               # crossguard sits in front of the fist
    for i in range(-6, 7):
        x, y = at(3, i / 2)
        guard[(round(x), round(y))] = "g" if i > 4 else "G"
    x, y = at(3)
    guard[(round(x), round(y))] = "C"
    put(s, "guard", guard)


# ------------------------------------------------------------------ starlight
def star(s, layer, x, y, r):
    """Four-point sparkle; r = arm length."""
    s.layer(layer)
    for i in range(r, 0, -1):
        c = PAL["C" if i < r else "c"]
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            s.px(x + dx, y + dy, c)
    s.px(x, y, PAL["W"])


# ------------------------------------------------------------------ frames
STATE0 = dict(boots=0, greaves=0, cuirass=0, arms=0, gaunt=0, helm=0)
STAND = (35, 45)          # near / far ankle x
GUARD = (32, 49)
BACK_FAR = (41, 61.5)     # left hand held behind the back (hidden by the torso)
REST_NEAR, REST_FAR = (30, 68), (48.5, 68)


def state(*on):
    return {k: int(k in on) for k in STATE0}


FULL = state(*STATE0)


def pose(s, st, feet=STAND, near=REST_NEAR, far=REST_FAR, nb=1, fb=-1, blade=None,
         hip_y=62.5, bow=0, lift=0, far_front=False, cloak=None):
    for l in LAYERS:
        s.layer(l)
    if cloak:
        cape(s, *cloak)
    leg(s, "far", feet[1], st, hip_y)
    leg(s, "near", feet[0], st, hip_y)
    arm(s, "far", far, st, fb, front=far_front)
    body(s, st, lift)
    head(s, st, bow, lift)
    if blade is not None:
        sword(s, (round(near[0]), round(near[1])), blade)
    arm(s, "near", near, st, nb, grip=blade is not None)


def stars(s, *pts, layer="fx_back"):
    for x, y, r in pts:
        star(s, layer, x, y, r)


def ribbon(s, y0, y1, phase, turn=12.0):
    """Starlight band winding up the body from y0 (low) to y1 (high).
    sin(angle) > 0 passes in front of the body, < 0 passes behind it."""
    n = int((y0 - y1) / turn * 90) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        y = y0 + (y1 - y0) * t
        a = phase + (y0 - y) / turn * 2 * math.pi
        r = 12.5 if y > 66 else 12.5 + (66 - y) * .3 if y > 56 else 15.5 - max(0, 52 - y) * .5
        x, yy = round(CENTER_X + r * math.cos(a)), round(y + 5.0 * math.sin(a))
        thin = t < .08 or t > .94
        if math.sin(a) >= 0:
            s.layer("fx_front")
            for d, c in enumerate("C" if thin else "cWB"):
                s.px(x, yy + d, PAL[c])
        else:
            s.layer("fx_back")
            for d, c in enumerate("c" if thin else "cB"):
                s.px(x, yy + d, PAL[c])


def ghost(s, x0, y0, rows, layer, keep=""):
    """An armour part drawn as light before it exists: white contour, blue body, pale trim."""
    p = {(x0 + i, y0 + j): ch for j, r in enumerate(rows) for i, ch in enumerate(r)
         if ch not in ".K" + keep}
    s.layer(layer)
    for (x, y), ch in p.items():
        gaps = [q for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q not in p]
        s.px(x, y, PAL["W" if gaps else "C" if ch in "GcW" else "c"])
        for q in gaps:
            if not keep or s.get(q[0], q[1], composite=True) != tuple(bytes.fromhex("F0D2C4")) + (255,):
                s.px(q[0], q[1], PAL["B"])
    for x, y in p:                                  # contour wins over neighbouring halo
        if any(q not in p for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            s.px(x, y, PAL["W"])


def rays(s, layer, cx, cy, spec):
    """spec: (degrees, inner radius, outer radius). One pixel per step, no kinks."""
    s.layer(layer)
    for deg, r0, r1 in spec:
        ux, uy = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
        m = max(abs(ux), abs(uy))
        n0, n1 = round(r0 * m), round(r1 * m)
        for n in range(n0, n1 + 1):
            k = (n - n0) / max(n1 - n0, 1)
            s.px(round(cx + ux / m * n), round(cy + uy / m * n),
                 PAL["C" if k < .35 else "c" if k < .7 else "B"])


def flare(s, layer, x, y, r):
    """Large four-point star with a solid concave body and a blue rim (reads on white)."""
    p = {(x + i, y + j) for i in range(-r, r + 1) for j in range(-r, r + 1)
         if abs(i) ** .62 + abs(j) ** .62 <= r ** .62 + .01}
    s.layer(layer)
    for a, b in p:
        for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if q not in p:
                s.px(q[0], q[1], PAL["B" if abs(q[0] - x) + abs(q[1] - y) <= r else "c"])
    for a, b in p:
        d = abs(a - x) + abs(b - y)
        s.px(a, b, PAL["W" if d <= r * .6 else "C"])


BRIGHT = dict(K="B", N="B", b="c", v="c", j="c", g="c", a="C", w="C", h="C", G="C", s="C",
              A="W", H="W", S="W", W="W", C="W", c="W", B="c")


def brighten(s):
    """F17 only: every body pixel moves to the light ramp."""
    look = {tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)): k for k, v in PAL.items()}
    for l in LAYERS:
        if l.startswith("fx"):
            continue
        s.layer(l)
        for y in range(H):
            for x in range(W):
                c = s.get(x, y)
                if c:
                    s.px(x, y, PAL[BRIGHT[look[c[:3]]]])


ARC = (42, 53)                       # slash trail centre


def trail(s, a0, a1, broken=False):
    """Crescent from a0 (tail, thin) to a1 (blade, wide), clockwise."""
    s.layer("fx_back")
    for y in range(H):
        for x in range(W):
            dx, dy = x - ARC[0], ARC[1] - y
            r, a = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
            if not a1 <= a <= a0:
                continue
            k = (a0 - a) / (a0 - a1)                 # 0 tail .. 1 blade
            w = 1 + 10 * k ** 1.3
            if broken:
                w *= .45
                if int((a + 40) // 9) % 3 == 0:
                    continue
            d = 35.7 - r
            if 0 <= d < w:
                q = d / w
                s.px(x, y, PAL["c" if q < .14 else "W" if q < .5 and not broken else "c" if q < .8 else "B"])


# ---- the 24 frames -------------------------------------------------------
TIE = (43, 56)
BOOTS = state("boots")
GREAVES = state("boots", "greaves")
CHEST = state("boots", "greaves", "cuirass")
ARMS = state("boots", "greaves", "cuirass", "arms")
GAUNT = state("boots", "greaves", "cuirass", "arms", "gaunt")
REACH = (50, 61.4)


def f01(s):
    pose(s, state(), far=BACK_FAR)


def f02(s):
    pose(s, state(), far=BACK_FAR, bow=1)


def f03(s):
    pose(s, state(), far=TIE, far_front=True, bow=1)


def f04(s):
    pose(s, state(), far=TIE, far_front=True)
    flare(s, "fx_front", 41, 54, 5)
    stars(s, (52, 47, 1), (29, 50, 1))


def f05(s):
    pose(s, state(), far=TIE, far_front=True)
    ribbon(s, 81, 73, -.6)
    star(s, "fx_front", 41, 54, 2)
    stars(s, (25, 82, 1), (56, 78, 1))


def f06(s):
    pose(s, state(), far=(48.5, 63), far_front=False)
    ribbon(s, 80, 60, .4)
    stars(s, (23, 72, 1), (57, 66, 2), (58, 82, 1))


def f07(s):
    pose(s, state(), near=(29.5, 67.5), far=(49.5, 67.5), lift=1)
    ribbon(s, 80, 49, 2.1)
    stars(s, (21, 60, 2), (60, 54, 1), (58, 74, 1), (22, 80, 1))


def f08(s):
    pose(s, state(), near=(29, 67), far=(50, 67), lift=2)
    ribbon(s, 72, 34, 6.1)
    stars(s, (22, 48, 1), (59, 42, 2), (60, 64, 1), (21, 70, 1), (47, 30, 1))


def f09(s):
    pose(s, BOOTS, near=(29.5, 67.5), far=(49.5, 67.5), lift=1)
    stars(s, (28, 78, 2), (54, 80, 2), (24, 86, 1), (57, 70, 1))
    star(s, "fx_front", 41, 80, 1)


def f10(s):
    pose(s, GREAVES)
    stars(s, (27, 74, 2), (54, 72, 2), (25, 82, 1), (56, 62, 1))
    star(s, "fx_front", 41, 70, 1)


def f11(s):
    pose(s, GREAVES)
    ghost(s, 34, 49, CUIRASS, "fx_front")
    rays(s, "fx_back", 42, 53, [(0, 15, 26), (180, 15, 26), (90, 16, 28), (45, 16, 24), (135, 16, 24)])
    flare(s, "fx_front", 42, 54, 5)


def f12(s):
    pose(s, CHEST)
    stars(s, (27, 58, 2), (56, 50, 2), (54, 76, 1), (24, 74, 1))


def f13(s):
    pose(s, ARMS)
    stars(s, (26, 50, 2), (54, 48, 2), (24, 60, 1), (57, 60, 1))


def f14(s):
    pose(s, GAUNT)
    stars(s, (24, 66, 2), (55, 66, 2), (26, 76, 1), (57, 56, 1))


def f15(s):
    pose(s, GAUNT)
    ghost(s, 37, 41, HELM, "fx_front", keep="SHj")
    stars(s, (31, 40, 2), (52, 40, 2), (41, 34, 2))


def f16(s):
    pose(s, FULL)
    stars(s, (33, 38, 1), (51, 44, 2))
    star(s, "fx_front", 43, 43, 2)


def f17(s):
    pose(s, FULL, cloak=(11, 9))
    brighten(s)
    rays(s, "fx_back", 41, 62, [(a, 14, 32 if i % 2 else 25) for i, a in enumerate(range(10, 361, 20))
                                if not 215 < a < 325])
    stars(s, (12, 50, 2), (71, 45, 2), (22, 32, 2), (60, 30, 2), (10, 68, 1), (74, 64, 1), (41, 25, 2))


def f18(s):
    pose(s, FULL, cloak=(8, 5), near=REACH)
    hx, hy = 54, 60
    rays(s, "fx_front", hx, hy, [        # streaks: pale head towards the hand, blue tail out
        (0, 8, 12), (45, 8, 13), (90, 9, 13), (-45, 8, 13),
        (22, 16, 23), (68, 16, 23), (-22, 16, 23), (112, 20, 26)])
    stars(s, (76, 48, 1), (64, 34, 1), (72, 76, 1), layer="fx_front")
    flare(s, "fx_front", hx, hy, 3)


def f19(s):
    pose(s, FULL, cloak=(5, 2), near=REACH)
    s.layer("sword")
    for y in range(36, 60):
        for x, c in zip(range(49, 52), "cWc" if y > 37 else ".C."):
            if c != ".":
                s.px(x, y, PAL[c])
    star(s, "fx_front", 50, 59, 3)
    stars(s, (56, 40, 1), (45, 34, 1), (58, 52, 1))


def f20(s):
    pose(s, FULL, cloak=(3, 0), near=REACH, blade=90)
    stars(s, (57, 44, 2), (46, 34, 1), (58, 56, 1))


def f21(s):
    pose(s, FULL, cloak=(2, 0), near=(33, 38), nb=-1, blade=135)
    stars(s, (26, 18, 1), (12, 32, 1))


def f22(s):
    pose(s, FULL, cloak=(13, 9), feet=GUARD, near=(50, 62), far=(48.5, 68.5), blade=-26.57, hip_y=63)
    trail(s, 128, -29)


def f23(s):
    pose(s, FULL, cloak=(9, 5), feet=GUARD, near=(50, 62), far=(48.5, 68.5), blade=18.43, hip_y=63)
    trail(s, 85, -30, broken=True)
    stars(s, (56, 28, 1), (67, 46, 1), (66, 74, 1))


def f24(s):
    pose(s, FULL, cloak=(5, 1), feet=GUARD, near=(49, 63), far=(48.5, 68.5), blade=45, hip_y=63)


MS = [200, 100, 100, 120, 70, 70, 70, 70, 80, 80, 60, 100,
      80, 80, 60, 120, 60, 100, 80, 120, 100, 50, 80, 400]
FRAMES = [globals()["f%02d" % i] for i in range(1, 25)]
COLS, ROWS = 6, 4
BODY_LAYERS = [l for l in LAYERS if not l.startswith("fx") and l not in ("sword", "guard")]


def main():
    from PIL import Image
    out, work = os.path.join(HERE, "out"), os.path.join(HERE, "work")
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    os.makedirs(work, exist_ok=True)
    s = Sprite(W, H, palette=list(PAL.values()))
    for i, (fn, ms) in enumerate(zip(FRAMES, MS), 1):
        if i > 1:
            s.add_frame(copy=False)
        fn(s)
        s.set_duration(ms)
    ims = [s.composite(i) for i in range(1, 25)]
    sheet = Image.new("RGBA", (W * COLS, H * ROWS), (0, 0, 0, 0))
    meta = []
    for i, im in enumerate(ims):
        x, y = i % COLS * W, i // COLS * H
        sheet.paste(im, (x, y))
        name = "transform_%02d.png" % (i + 1)
        im.save(os.path.join(out, "frames", name))
        meta.append({"index": i + 1, "filename": name, "frame": {"x": x, "y": y, "w": W, "h": H},
                     "duration": MS[i]})
    sheet.save(os.path.join(out, "transform_sheet.png"))
    with open(os.path.join(out, "transform.json"), "w", encoding="utf-8") as f:
        json.dump({"frames": meta, "meta": {
            "image": "transform_sheet.png", "size": {"w": sheet.width, "h": sheet.height},
            "columns": COLS, "rows": ROWS, "frameCount": 24, "totalDuration": sum(MS), "loop": False,
            "pivot": {"x": CENTER_X, "y": BASE_Y}, "palette": list(PAL.values())}}, f, indent=2)
    gif(ims, os.path.join(out, "transform_preview.gif"))
    for tag, bg in (("dark", (18, 20, 34)), ("light", (245, 245, 245)), ("mid", (58, 68, 78))):
        b = Image.new("RGBA", sheet.size, bg + (255,))
        b.alpha_composite(sheet)
        b.convert("RGB").resize((sheet.width * 4, sheet.height * 4), 0).save(
            os.path.join(work, "sheet_%s@4x.png" % tag))
    check(s, out)


def gif(ims, path):
    """4x, plays once (no loop extension), flat dark ground, exact palette."""
    from PIL import Image
    cols = [(18, 20, 34)] + [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in PAL.values()]
    idx = {c: i for i, c in enumerate(cols)}
    fs = []
    for im in ims:
        p = Image.new("P", im.size, 0)
        p.putpalette([v for c in cols for v in c] + [0] * (768 - 3 * len(cols)))
        for y in range(H):
            for x in range(W):
                c = im.getpixel((x, y))
                if c[3]:
                    p.putpixel((x, y), idx[c[:3]])
        fs.append(p.resize((W * 4, H * 4), 0))
    fs[0].save(path, save_all=True, append_images=fs[1:], duration=MS, optimize=False, disposal=1)


def check(s, out):
    """Spec checks, run on the exported files (foot line also per body layer)."""
    from PIL import Image
    allowed = {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in PAL.values()}
    files = sorted(os.listdir(os.path.join(out, "frames")))
    off = semi = edge = 0
    sizes, feet, tops = set(), set(), set()
    for n, name in enumerate(files, 1):
        im = Image.open(os.path.join(out, "frames", name)).convert("RGBA")
        sizes.add(im.size)
        for y in range(im.height):
            for x in range(im.width):
                c = im.getpixel((x, y))
                off += c[3] > 0 and c[:3] not in allowed
                semi += 0 < c[3] < 255
                edge += c[3] > 0 and (x in (0, W - 1) or y in (0, H - 1))
        box = [s.frames[n - 1].cels[l].getbbox() for l in ("near_leg", "far_leg")]
        feet.add(tuple(b[3] - 1 for b in box))
        tops.add(s.frames[n - 1].cels["head"].getbbox()[1])
    g = Image.open(os.path.join(out, "transform_preview.gif"))
    ms = []
    for i in range(g.n_frames):
        g.seek(i)
        ms.append(g.info["duration"])
    print("frames=%d sizes=%s off_palette=%d semi_alpha=%d edge_px=%d" % (len(files), sizes, off, semi, edge))
    print("feet_y(near,far)=%s head_top=%s" % (feet, sorted(tops)))
    print("gif frames=%d size=%s total=%dms durations_ok=%s loop=%s" % (
        g.n_frames, g.size, sum(ms), ms == MS, g.info.get("loop")))


if __name__ == "__main__":
    main()

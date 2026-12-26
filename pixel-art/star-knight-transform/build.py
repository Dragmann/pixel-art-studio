#!/usr/bin/env python3
"""Star-knight transformation. Every pixel is placed by this script (no image AI).

Usage: python3 build.py            -> key frames (F01, F12, F20, F24) for approval
Coordinates are canvas pixels. Feet baseline y=88, body centre x=40, light top-left.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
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
LAYERS = ["fx_back", "far_leg", "near_leg", "far_arm", "body", "far_arm_front", "head",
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
THIGH, SHIN = 10.35, 10.35
HIP = {"near": 37.5, "far": 43.5}


def leg(s, side, foot, st, hip_y=65):
    near = side == "near"
    hip = (HIP[side], hip_y)
    ankle = (foot, 85)
    knee = joint(hip, ankle, THIGH, SHIN, -1)
    suit = tone("W", "w", "v") if near else tone("w", "w", "v", -.2, .2)
    steel = tone("A", "a", "b", -.1, .55) if near else tone("a", "a", "b", -.2, .2)
    p = Part()
    if st["greaves"]:
        p.seg(hip, knee, 3.0, 2.5, lambda d, e: steel(e))
        p.seg(knee, ankle, 2.6, 1.9, lambda d, e: steel(e))
        kx, ky = round(knee[0]), round(knee[1])
        p.stamp(kx - 2, ky - 2, [".GGG.", "GAAaG", ".GaG.", "..g.."] if near else
                                [".ggg.", "GaabG", ".gbg.", "..g.."])
    else:
        p.seg(hip, knee, 3.0, 2.4, lambda d, e: suit(e))
        p.seg(knee, ankle, 2.4, 2.0, lambda d, e: suit(e))
    despike(p)
    fx = foot
    if st["boots"]:
        p.stamp(fx - 2, 80, [
            ".GGGGG...",
            ".AAaab...",
            "..Aab....",
            "..Aab....",
            "..AaaG...",
            "..AAaaG..",
            "..AAaaab.",
            "..bbbbbbb"] if near else [
            ".ggggg...",
            ".aaabb...",
            "..aab....",
            "..aab....",
            "..aabg...",
            "..aaabg..",
            "..aaaabb.",
            "..bbbbbbb"])
    else:
        p.stamp(fx - 3, 84, [
            "..vvvv...",
            "..NNNN...",
            "..NbNNN..",
            "..NNNNNN."])
    put(s, side + "_leg", p)


# ------------------------------------------------------------------ torso
SUIT = [  # x0 = 35, y0 = 49
    "....WssswW..",
    ".WWNWsssWNw.",
    "WWWNWWsWWNwv",
    "WWWNWGKWGNwv",
    "WWWWNKWKNwwv",
    "WWWNwKWKwNwv",
    "WWWNwWWWwNwv",
    "WWWWNKWKNwwv",
    "WWWWNKWKNwwv",
    ".WWWWNKNwwv.",
    ".WWWWwNwwwv.",
    ".wWWWWNwwwv.",
    ".wWWWWGwwwv.",
    ".WWWWWNwwwv.",
    ".WWWWWNwwwvv",
    "WWWWWwNwwwwv",
    "WWWWWwNvwwwv",
    "WWWWww.vwwwv",
    "NNNNNN.NNNNN",
]
CUIRASS = [  # x0 = 34, y0 = 49
    "......sss.....",
    "....GGsssGGG..",
    "..AAAAGGcAaa..",
    ".AAAAAAAcaaab.",
    ".AAAAAccWccab.",
    ".AAAAAAAcaaab.",
    ".AAAAAAAcaaab.",
    ".AAAAAAaaaabb.",
    ".aAAAAAAaaaab.",
    ".gaAAAAAaaabg.",
    "..GgaAAAaagG..",
    "...bGGGGGGb...",
    "...AAAAaaab...",
    "...bbbbbbbb...",
    "..GGGGGGGGGG..",
    "..AAAaGAaGab..",
    ".AAAAaGAaGaab.",
    ".AAAAaGAaGaab.",
    ".GGGGg.G.gGGg.",
]


def body(s, st):
    p = Part()
    if st["cuirass"]:
        p.stamp(34, 49, CUIRASS)
    else:
        p.stamp(35, 49, SUIT)
    put(s, "body", p)


# ------------------------------------------------------------------ head
HAIR = [  # x0 = 34, y0 = 41; faces right, no eyes drawn
    "....KKKKKK...",
    "..KKHHHHHHK..",
    ".KHHHHHHHHHK.",
    ".KHHHhHHHHhHK",
    "KHHhHHHhHHHhK",
    "KHhHhHhHHhHjK",
    ".KHhjsSSHSSSK",
    "KHhjKsSShSSSK",
    "KhKjKsSSSSSK.",
    ".K..KKsssKK..",
]
HELM = [  # same face pixels as HAIR
    "....KKKKKK...",
    "..KKAAAAGAK..",
    ".KAAAAAGCGaK.",
    ".KAAAAAaGaabK",
    "KGAAAGGGGGGGK",
    "KAGAGHhHHhHjK",
    ".KAaGsSSHSSSK",
    ".KaabGSShSSSK",
    "..KKabGSSSSK.",
    "...KKKKKKKK..",
]


def head(s, st, dy=0):
    p = Part().stamp(34, 41 + dy, HELM if st["helm"] else HAIR)
    put(s, "head", p, line=None)


# ------------------------------------------------------------------ arms
UPPER, FORE = 8.6, 8.0
SHOULDER = {"near": (36, 53), "far": (46, 53)}
FIST = {"near": [".WW.", "WWWw", "WWwv", ".wv."], "far": [".ww.", "wwwv", "wwvv", ".vv."]}
GFIST = {"near": [".AA.", "AAab", "Aaab", ".bb."], "far": [".aa.", "aaab", "aabb", ".bb."]}


GRIP = ["AAAa", "Abbb", "AAaa", "abbb"]        # fingers wrapped round the hilt


def arm(s, side, hand, st, bend, grip=False, front=False, out=0):
    near = side == "near"
    sh = (SHOULDER[side][0] + (-out if near else out), SHOULDER[side][1])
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
        p.seg(el, hand, 2.1, 2.2, lambda d, e: ("G" if near else "g") if 0 <= d < 1.1 else steel(e))
    else:
        p.seg(el, hand, 1.8, 1.9,
              lambda d, e: "N" if FORE - 2.9 < d < FORE - 1.7 else cloth(e))
    despike(p)
    p.stamp(round(hand[0]) - 1, round(hand[1]) - 1, GRIP if grip else (GFIST if st["gaunt"] else FIST)[side])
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
GUARD = (32, 48)
UPRIGHT = (37, 44)         # suit: straight legs, heels under the hips
HANG_NEAR, HANG_FAR = (34.6, 69.58), (47.4, 69.58)
REST_NEAR, REST_FAR = (33, 69), (47.5, 68.5)


def state(*on):
    return {k: int(k in on) for k in STATE0}


FULL = state(*STATE0)


def pose(s, st, feet=STAND, near=REST_NEAR, far=REST_FAR, nb=1, fb=-1, blade=None, hip_y=65, far_front=False):
    for l in LAYERS:
        s.layer(l)
    leg(s, "far", feet[1], st, hip_y)
    leg(s, "near", feet[0], st, hip_y)
    arm(s, "far", far, st, fb, front=far_front, out=int(far_front))
    body(s, st)
    head(s, st)
    if blade is not None:
        sword(s, (round(near[0]), round(near[1])), blade)
    arm(s, "near", near, st, nb, grip=blade is not None, out=int(far_front))


def upright(s, st, **kw):
    """Untransformed stance: legs straight, both arms hanging alike."""
    pose(s, st, **{**dict(feet=UPRIGHT, near=HANG_NEAR, far=HANG_FAR, hip_y=64.4, far_front=True), **kw})


def f01(s):
    upright(s, state())


def f12(s):
    pose(s, state("boots", "greaves", "cuirass"))
    for x, y, r in ((27, 58, 2), (56, 50, 2), (54, 76, 1), (24, 74, 1)):
        star(s, "fx_back", x, y, r)


def f20(s):
    pose(s, FULL, near=(50, 61.4), nb=1, blade=90)
    for x, y, r in ((57, 44, 2), (46, 34, 1), (58, 56, 1)):
        star(s, "fx_back", x, y, r)


def f24(s):
    pose(s, FULL, feet=GUARD, near=(49, 63), nb=1, far=(48.5, 68.5), fb=-1, blade=45)


KEYS = {1: (f01, 200), 12: (f12, 100), 20: (f20, 120), 24: (f24, 400)}


def main():
    out = os.path.join(HERE, "out", "keys")
    os.makedirs(out, exist_ok=True)
    s = Sprite(W, H, palette=list(PAL.values()))
    for i, (n, (fn, ms)) in enumerate(KEYS.items(), 1):
        if i > 1:
            s.add_frame(copy=False)
        fn(s)
        s.set_duration(ms)
        s.save_png(os.path.join(out, "transform_%02d.png" % n), frame=i)
        s.save_png(os.path.join(out, "transform_%02d@8x.png" % n), frame=i, scale=8)
    board(out)
    check(out)
    return s


def board(out):
    """2x2 approval board, 8x: F01 F12 / F20 F24 on a flat dark ground (not a game asset)."""
    from PIL import Image
    b = Image.new("RGB", (2 * W * 8, 2 * H * 8), (58, 68, 78))
    for i, n in enumerate(KEYS):
        im = Image.open(os.path.join(out, "transform_%02d@8x.png" % n)).convert("RGBA")
        b.paste(im, (i % 2 * W * 8, i // 2 * H * 8), im)
    b.save(os.path.join(out, "keyframes_8x.png"))


def check(out):
    """Spec checks on the exported 1x PNGs."""
    from PIL import Image
    allowed = {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in PAL.values()}
    for n in KEYS:
        im = Image.open(os.path.join(out, "transform_%02d.png" % n))
        px = {(x, y): im.getpixel((x, y)) for x in range(im.width) for y in range(im.height)}
        op = {q: c for q, c in px.items() if c[3]}
        ink = [q for q, c in op.items() if c[:3] == (0x1A, 0x1F, 0x33)]
        print("F%02d size=%s off_palette=%d semi_alpha=%d body_y=%d..%d edge_px=%d" % (
            n, im.size, sum(c[:3] not in allowed for c in op.values()),
            sum(0 < c[3] < 255 for c in px.values()),
            min(y for _, y in ink), max(y for _, y in ink),
            sum(x in (0, W - 1) or y in (0, H - 1) for x, y in op)))


if __name__ == "__main__":
    main()

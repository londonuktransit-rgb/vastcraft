"""Parametric mob geometry + matching entity skins for VastCraft Bedrock.

Builds Bedrock geometry JSON (box-UV cubes packed on a 128x128 sheet) and
paints the skin with the same UV layout, so model and texture always agree.
"""
from texlib import Px, paint_cube, paint_eyes, rng_for, mul, add


class Geo:
    def __init__(self, ident, sheet=128):
        self.ident = ident
        self.sheet = sheet
        self.bones = []
        self.cubes = []
        self.u = 0
        self.v = 0
        self.row_h = 0

    def _uv(self, w, h, d):
        fw, fh = 2 * (int(w) + int(d)), int(d) + int(h)
        if self.u + fw > self.sheet:
            self.u = 0
            self.v += self.row_h + 1
            self.row_h = 0
        uv = (self.u, self.v)
        self.u += fw + 1
        self.row_h = max(self.row_h, fh)
        assert self.v + fh <= self.sheet, f"UV overflow in {self.ident}"
        return uv

    def bone(self, name, pivot, parent=None, rotation=None):
        b = dict(name=name, pivot=pivot)
        if parent:
            b["parent"] = parent
        if rotation:
            b["rotation"] = rotation
        b["_cubes"] = []
        self.bones.append(b)
        return len(self.bones) - 1

    def cube(self, bi, origin, size, kind="fur", inflate=0.0):
        uv = self._uv(size[0], size[1], size[2])
        c = dict(origin=origin, size=size, uv=list(uv), kind=kind)
        if inflate:
            c["inflate"] = inflate
        self.bones[bi]["_cubes"].append(c)
        self.cubes.append(c)
        return c

    def to_json(self):
        bones = []
        for b in self.bones:
            out = {k: v for k, v in b.items() if k != "_cubes"}
            out["cubes"] = [
                {k: v for k, v in c.items() if k != "kind"} for c in b["_cubes"]
            ]
            bones.append(out)
        return {
            "format_version": "1.12.0",
            "minecraft:geometry": [{
                "description": {
                    "identifier": self.ident,
                    "texture_width": self.sheet,
                    "texture_height": self.sheet,
                    "visible_bounds_width": 4,
                    "visible_bounds_height": 4,
                    "visible_bounds_offset": [0, 1.5, 0],
                },
                "bones": bones,
            }],
        }

    def paint(self, base, key, head_cube=None, accents=None):
        px = Px(self.sheet, key)
        r = rng_for(key)
        accents = accents or {}
        for c in self.cubes:
            kind = c["kind"]
            col = accents.get(kind, base)
            u, v = c["uv"]
            w, h, d = c["size"]
            paint_cube(px, u, v, w, h, d, col, kind, r)
        if head_cube is not None:
            u, v = head_cube["uv"]
            w, h, d = head_cube["size"]
            paint_eyes(px, u, v, w, h, d, big=True)
        return px


def quadruped(ident, antlers=False, tusks=False, hump=False, spines=False,
              leg_h=10, body=(8, 8, 14), head=6):
    g = Geo(ident)
    bw, bh, bd = body
    body_b = g.bone("body", [0, leg_h + bh / 2, 0])
    g.cube(body_b, [-bw / 2, leg_h, -bd / 2], [bw, bh, bd])
    if hump:
        g.cube(body_b, [-bw / 2, leg_h + bh, -bd / 2], [bw, 3, bd * 0.45])
    if spines:
        for i in range(5):
            z = -bd / 2 + 1 + i * (bd - 2) / 4
            g.cube(body_b, [-1, leg_h + bh, z], [2, 2, 1], kind="spine")
    legs = {}
    for name, x, z in (("leg_fl", 1, -bd / 2 + 1), ("leg_fr", -4, -bd / 2 + 1),
                       ("leg_bl", 1, bd / 2 - 4), ("leg_br", -4, bd / 2 - 4)):
        lb = g.bone(name, [x + 1.5, leg_h, z + 1.5], parent="body")
        g.cube(lb, [x, 0, z], [3, leg_h, 3])
        legs[name] = lb
    head_b = g.bone("head", [0, leg_h + bh, -bd / 2])
    hc = g.cube(head_b, [-head / 2, leg_h + bh - 2, -bd / 2 - head], [head, head, head])
    g.cube(head_b, [-1.5, leg_h + bh - 2, -bd / 2 - head - 3], [3, 3, 3], kind="snout")
    g.cube(head_b, [-head / 2, leg_h + bh - 2 + head, -bd / 2 - head + 1], [1, 2, 1], kind="ear")
    g.cube(head_b, [head / 2 - 1, leg_h + bh - 2 + head, -bd / 2 - head + 1], [1, 2, 1], kind="ear")
    if antlers:
        for sx, nm in ((-1, "antler_l"), (1, "antler_r")):
            ab = g.bone(nm, [sx * 2, leg_h + bh + head, -bd / 2 - head / 2], parent="head")
            g.cube(ab, [sx * 2 - 0.5, leg_h + bh + head - 2, -bd / 2 - head / 2], [1, 6, 1], kind="bone")
            g.cube(ab, [sx * 2 - 0.5, leg_h + bh + head + 1, -bd / 2 - head / 2 - 3], [1, 1, 3], kind="bone")
            g.cube(ab, [sx * 2 - 0.5, leg_h + bh + head + 3, -bd / 2 - head / 2 + 1], [1, 1, 3], kind="bone")
    if tusks:
        g.cube(head_b, [-2.5, leg_h + bh - 3, -bd / 2 - head - 2], [1, 3, 1], kind="bone")
        g.cube(head_b, [1.5, leg_h + bh - 3, -bd / 2 - head - 2], [1, 3, 1], kind="bone")
    tail_b = g.bone("tail", [0, leg_h + bh - 1, bd / 2])
    g.cube(tail_b, [-1, leg_h + bh - 3, bd / 2], [2, 2, 4])
    return g, hc


def bird(ident, big_tail=False):
    g = Geo(ident)
    body_b = g.bone("body", [0, 7, 0])
    g.cube(body_b, [-3, 4, -4], [6, 6, 9])
    head_b = g.bone("head", [0, 10, -4], parent="body")
    hc = g.cube(head_b, [-2, 10, -8], [4, 4, 4])
    g.cube(head_b, [-1, 10, -11], [2, 1, 3], kind="beak")
    if big_tail:
        g.cube(head_b, [-0.5, 9, -8], [1, 2, 1], kind="wattle")
    for sx, nm in ((-1, "wing_l"), (1, "wing_r")):
        wb = g.bone(nm, [sx * 3, 9, -2], parent="body")
        g.cube(wb, [sx * 3 - (1 if sx > 0 else 0), 5, -3], [1, 4, 7])
    tail_b = g.bone("tail", [0, 9, 5], parent="body")
    if big_tail:
        g.cube(tail_b, [-3, 8, 5], [6, 6, 1], kind="fan")
    else:
        g.cube(tail_b, [-2, 8, 5], [4, 2, 4])
    for sx, nm in ((-1, "leg_l"), (1, "leg_r")):
        lb = g.bone(nm, [sx * 1.5, 4, 0], parent="body")
        g.cube(lb, [sx * 1.5 - 0.5, 0, -0.5], [1, 4, 1], kind="beak")
        g.cube(lb, [sx * 1.5 - 1, 0, -2], [2, 1, 2], kind="beak")
    return g, hc


def golem(ident, spikes=False, branches=False):
    g = Geo(ident)
    body_b = g.bone("body", [0, 19, 0])
    g.cube(body_b, [-6, 12, -4], [12, 14, 8], kind="bark" if branches else "ice")
    head_b = g.bone("head", [0, 26, 0], parent="body")
    hc = g.cube(head_b, [-4, 26, -4], [8, 8, 8], kind="bark" if branches else "ice")
    for sx, nm in ((-1, "arm_l"), (1, "arm_r")):
        ab = g.bone(nm, [sx * 8, 24, 0], parent="body")
        g.cube(ab, [sx * 8 - 2, 8, -2], [4, 16, 4], kind="bark" if branches else "ice")
    for sx, nm in ((-1, "leg_l"), (1, "leg_r")):
        lb = g.bone(nm, [sx * 3.5, 12, 0])
        g.cube(lb, [sx * 3.5 - 2.5, 0, -2.5], [5, 12, 5], kind="bark" if branches else "ice")
    if branches:
        for sx in (-1, 1):
            bb = g.bone("branch_" + ("l" if sx < 0 else "r"), [sx * 5, 26, 0], parent="body")
            g.cube(bb, [sx * 5 - 0.5, 26, -0.5], [1, 6, 1], kind="bark")
            g.cube(bb, [sx * 5 - 2, 31, -2], [4, 3, 4], kind="leaf")
        g.cube(head_b, [-1, 34, -1], [2, 4, 2], kind="bark")
        g.cube(head_b, [-3, 37, -3], [6, 3, 6], kind="leaf")
    if spikes:
        for sx in (-1, 1):
            g.cube(body_b, [sx * 5 - 1, 26, -1], [2, 5, 2], kind="spike")
        g.cube(head_b, [-1, 34, -1], [2, 4, 2], kind="spike")
        g.cube(body_b, [-2, 17, -5], [4, 4, 1], kind="core")
    return g, hc


def warlord(ident):
    g = Geo(ident)
    body_b = g.bone("body", [0, 18, 0])
    g.cube(body_b, [-5, 12, -2.5], [10, 12, 5], kind="armor")
    head_b = g.bone("head", [0, 24, 0], parent="body")
    hc = g.cube(head_b, [-4, 24, -4], [8, 8, 8])
    g.cube(head_b, [-5, 30, -1], [1, 4, 2], kind="horn")
    g.cube(head_b, [4, 30, -1], [1, 4, 2], kind="horn")
    for sx, nm in ((-1, "arm_l"), (1, "arm_r")):
        ab = g.bone(nm, [sx * 6.5, 22, 0], parent="body")
        g.cube(ab, [sx * 6.5 - 1.5, 8, -1.5], [3, 14, 3])
        g.cube(ab, [sx * 6.5 - 2.5, 21, -2.5], [5, 3, 5], kind="armor")
    arm_r = next(b for b in g.bones if b["name"] == "arm_r")
    bi = g.bones.index(arm_r)
    g.cube(bi, [5.5, 0, -1], [1, 14, 3], kind="blade")
    g.cube(bi, [4.5, 12, -2], [3, 1, 5], kind="armor")
    for sx, nm in ((-1, "leg_l"), (1, "leg_r")):
        lb = g.bone(nm, [sx * 2.5, 12, 0])
        g.cube(lb, [sx * 2.5 - 2, 0, -2], [4, 12, 4], kind="armor")
    return g, hc


SPECIES = {
    "deer":        dict(build=lambda i: quadruped(i, antlers=True, leg_h=11),
                        accents={"bone": (214, 200, 172), "snout": (120, 90, 64), "ear": (150, 108, 70)}),
    "boar":        dict(build=lambda i: quadruped(i, tusks=True, leg_h=8, body=(9, 8, 13)),
                        accents={"bone": (236, 230, 212), "snout": (150, 104, 96), "ear": (80, 58, 42)}),
    "brown_bear":  dict(build=lambda i: quadruped(i, leg_h=8, body=(11, 10, 15), head=7),
                        accents={"snout": (160, 128, 92), "ear": (90, 62, 38)}),
    "bison":       dict(build=lambda i: quadruped(i, hump=True, leg_h=10, body=(11, 10, 16), head=7),
                        accents={"snout": (70, 50, 34), "ear": (70, 50, 34)}),
    "moose":       dict(build=lambda i: quadruped(i, antlers=True, leg_h=13, body=(9, 9, 16), head=7),
                        accents={"bone": (206, 192, 164), "snout": (110, 88, 66), "ear": (80, 62, 46)}),
    "badger":      dict(build=lambda i: quadruped(i, leg_h=5, body=(7, 6, 11), head=5),
                        accents={"snout": (200, 196, 190), "ear": (60, 58, 54)}, striped=True),
    "hedgehog":    dict(build=lambda i: quadruped(i, spines=True, leg_h=3, body=(7, 5, 9), head=4),
                        accents={"spine": (86, 66, 46), "snout": (180, 150, 116), "ear": (120, 96, 68)}),
    "dire_wolf":   dict(build=lambda i: quadruped(i, leg_h=10, body=(8, 8, 15), head=6),
                        accents={"snout": (56, 56, 62), "ear": (46, 46, 52)}, red_eyes=True),
    "duck":        dict(build=lambda i: bird(i), head_rgb=(40, 110, 70),
                        accents={"beak": (230, 180, 60)}),
    "turkey":      dict(build=lambda i: bird(i, big_tail=True),
                        accents={"beak": (220, 170, 60), "wattle": (210, 60, 50), "fan": (100, 70, 50)}),
    "ancient_treant": dict(build=lambda i: golem(i, branches=True),
                        accents={"leaf": (96, 150, 70), "bark": (96, 76, 50)}, boss=True),
    "frost_colossus": dict(build=lambda i: golem(i, spikes=True),
                        accents={"spike": (200, 235, 255), "core": (120, 220, 255), "ice": (150, 200, 235)}, boss=True),
    "infernal_warlord": dict(build=lambda i: warlord(i),
                        accents={"armor": (50, 40, 40), "horn": (226, 214, 190), "blade": (60, 46, 70)},
                        boss=True, ember_eyes=True),
}


def build_species(eid, base_rgb):
    spec = SPECIES[eid]
    ident = f"geometry.vc.{eid}"
    g, hc = spec["build"](ident)
    accents = dict(spec.get("accents", {}))
    if "head_rgb" in spec:
        head_cubes = [c for c in g.bones[next(i for i, b in enumerate(g.bones) if b["name"] == "head")]["_cubes"]]
        for c in head_cubes:
            if c["kind"] == "fur":
                c["kind"] = "headcol"
        accents["headcol"] = spec["head_rgb"]
    px = g.paint(base_rgb, f"entity_{eid}", head_cube=hc, accents=accents)
    if spec.get("striped"):
        u, v = hc["uv"]
        w, h, d = hc["size"]
        fx, fy = u + d, v + d
        cx = fx + w // 2
        for y in range(fy, fy + h):
            px.set(cx, y, (236, 234, 228))
        for y in range(fy + 1, fy + h - 1):
            px.set(cx - 1, y, (40, 38, 36))
            px.set(cx + 1, y, (40, 38, 36))
    if spec.get("red_eyes") or spec.get("ember_eyes"):
        col = (255, 90, 40) if spec.get("ember_eyes") else (220, 60, 50)
        u, v = hc["uv"]
        w, h, d = hc["size"]
        fx, fy = u + d, v + d
        ey = fy + max(1, h // 3)
        px.set(fx + 1, ey, col)
        px.set(fx + w - 2, ey, col)
        px.set(fx + 1, ey - 1, col)
        px.set(fx + w - 2, ey - 1, col)
    return g, px

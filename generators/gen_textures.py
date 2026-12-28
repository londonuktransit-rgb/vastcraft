"""Generate every PNG for the VastCraft Bedrock packs + vanilla retexture pack."""
import os
import json
from PIL import Image
import catalog as C
from texlib import (Px, draw_tool, draw_armor, draw_material, draw_produce,
                    draw_meat, draw_butchery, draw_meal, draw_block, ramp, mul, add)
from geo import build_species

ROOT = os.path.join(os.path.dirname(__file__), "..", "bedrock")
BP = os.path.join(ROOT, "VastCraft_BP")
RP = os.path.join(ROOT, "VastCraft_RP")
RETEX = os.path.join(os.path.dirname(__file__), "..", "retexture", "VastCraft_Retexture_RP")


def ensure(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def save(px, path):
    ensure(path)
    px.save(path)


def block_tex_map():
    faces = {}
    jobs = {}

    def job(name, spec, key=None):
        jobs[name] = (spec, key or name)

    for b in C.BLOCKS:
        bid, spec, shape = b["id"], b["tex"], b.get("shape", "cube")
        t = spec["type"]
        if shape in ("stairs", "slab", "fence", "fence_gate", "wall"):
            base = b["base"]
            faces[bid] = {"*": f"vc_{base}"}
            continue
        if t == "log":
            side, top = f"vc_{bid}", f"vc_{bid}_top"
            job(side, spec)
            job(top, dict(spec, type="logtop", rgb=spec.get("top", spec["rgb"])))
            if bid.endswith("_wood"):
                faces[bid] = {"*": side}
            else:
                faces[bid] = {"up": top, "down": top, "side": side}
            continue
        if shape == "door":
            job(f"vc_{bid}", dict(spec, top=False))
            job(f"vc_{bid}_top", dict(spec, top=True))
            faces[bid] = {"*": f"vc_{bid}"}
            faces[bid + "_top"] = {"*": f"vc_{bid}_top"}
            continue
        if shape == "crop":
            for s in range(4):
                job(f"vc_{bid}_stage{s}", dict(spec, stage=s))
            faces[bid] = {"*": f"vc_{bid}_stage3"}
            continue
        if t == "butcher":
            job(f"vc_{bid}", dict(spec, top=False))
            job(f"vc_{bid}_top", dict(spec, top=True))
            faces[bid] = {"up": f"vc_{bid}_top", "down": f"vc_{bid}", "side": f"vc_{bid}"}
            continue
        if t in ("cheesewheel", "bale"):
            job(f"vc_{bid}", dict(spec, top=False))
            job(f"vc_{bid}_top", dict(spec, top=True))
            faces[bid] = {"up": f"vc_{bid}_top", "down": f"vc_{bid}_top", "side": f"vc_{bid}"}
            continue
        job(f"vc_{bid}", spec)
        faces[bid] = {"*": f"vc_{bid}"}
    return faces, jobs


def gen_block_textures():
    faces, jobs = block_tex_map()
    for name, (spec, key) in jobs.items():
        px = Px(16, key)
        draw_block(px, spec, key)
        save(px, os.path.join(RP, "textures", "blocks", "vc", name + ".png"))
    return faces


def draw_item(it):
    px = Px(16, "item_" + it["id"])
    t = it["tex"]
    kind = t["type"]
    if kind in ("sword", "pickaxe", "axe", "shovel", "hoe", "spear", "dagger",
                "warhammer", "scythe", "katana", "battleaxe", "knife"):
        draw_tool(px, kind, t["rgb"])
    elif kind in ("helmet", "chestplate", "leggings", "boots"):
        draw_armor(px, kind, t["rgb"])
    elif kind == "produce":
        draw_produce(px, t["shape"], t["rgb"])
    elif kind == "meat":
        draw_meat(px, t["rgb"], t["cooked"])
    elif kind == "butchery":
        draw_butchery(px, t["shape"], t["rgb"])
    elif kind == "meal":
        draw_meal(px, t["shape"], t["rgb"])
    else:
        draw_material(px, kind, t["rgb"])
    return px


def gen_item_textures():
    for it in C.ITEMS:
        save(draw_item(it), os.path.join(RP, "textures", "items", "vc", f"vc_{it['id']}.png"))


def gen_entity_textures():
    geos = {}
    for e in C.ENTITIES:
        g, px = build_species(e["id"], e["rgb"])
        save(px, os.path.join(RP, "textures", "entity", "vc", e["id"] + ".png"))
        geos[e["id"]] = g
    return geos


def armor_layer(mat, rgb, layer):
    from texlib import paint_cube, rng_for
    px = Px(64, f"armor_{mat}_{layer}")
    px.im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px.p = px.im.load()
    px.s = 64
    r = rng_for(f"armor_{mat}_{layer}")
    if layer == 1:
        paint_cube(px, 0, 0, 8, 8, 8, rgb, "metal", r)
        paint_cube(px, 16, 16, 8, 12, 4, rgb, "metal", r)
        paint_cube(px, 40, 16, 4, 12, 4, rgb, "metal", r)
    else:
        paint_cube(px, 0, 16, 4, 12, 4, rgb, "metal", r)
        paint_cube(px, 16, 0, 4, 6, 4, mul(rgb, 0.8), "metal", r)
    out = Px(64, "x")
    out.im = px.im.crop((0, 0, 64, 32))
    return out


def gen_armor_layers():
    for mat in C.ARMOR_MATERIALS:
        rgb = C.MATERIALS[mat]["rgb"]
        for layer in (1, 2):
            px = armor_layer(mat, rgb, layer)
            save(px, os.path.join(RP, "textures", "models", "armor", f"vc_{mat}_layer_{layer}.png"))


def pack_icon(path, variant="main"):
    px = Px(16, "icon_" + variant)
    px.rect(0, 0, 15, 15, (24, 28, 38))
    grass = Px(16, "icon_grass")
    draw_block(grass, dict(type="stone", rgb=(120, 160, 80)), "icon_grass")
    for y in range(10, 16):
        for x in range(0, 6):
            px.set(x, y, grass.get(x, y)[:3])
    draw_tool(px, "sword", (158, 166, 176))
    px.set(14, 1, (255, 220, 120))
    big = px.im.resize((256, 256), Image.NEAREST)
    ensure(path)
    big.save(path)


VANILLA_MATS = {"wood": (134, 96, 58), "stone": (136, 136, 136), "iron": (216, 216, 216),
                "golden": (250, 210, 80), "diamond": (92, 220, 210), "netherite": (96, 84, 90)}
VANILLA_TOOLS = ["sword", "pickaxe", "axe", "shovel", "hoe"]
VANILLA_ARMOR_MATS = {"leather": (160, 100, 50), "chainmail": (150, 156, 164), "iron": (216, 216, 216),
                      "golden": (250, 210, 80), "diamond": (92, 220, 210), "netherite": (96, 84, 90)}
VANILLA_FOOD = {
    "apple": ("produce", "round", (214, 48, 40)), "apple_golden": ("produce", "round", (250, 210, 80)),
    "bread": ("meal", "bread", (214, 164, 90)), "beef_raw": ("meat", (196, 74, 74), False),
    "beef_cooked": ("meat", (150, 92, 54), True), "porkchop_raw": ("meat", (226, 120, 120), False),
    "porkchop_cooked": ("meat", (190, 120, 80), True), "chicken_raw": ("meat", (236, 170, 160), False),
    "chicken_cooked": ("meat", (200, 140, 80), True), "mutton_raw": ("meat", (206, 84, 84), False),
    "mutton_cooked": ("meat", (160, 100, 60), True), "fish_raw": ("meat", (140, 160, 200), False),
    "fish_cooked": ("meat", (180, 140, 90), True), "salmon_raw": ("meat", (226, 110, 90), False),
    "salmon_cooked": ("meat", (210, 130, 90), True), "carrot": ("produce", "bulb", (240, 140, 40)),
    "golden_carrot": ("produce", "bulb", (250, 210, 80)), "potato": ("produce", "round", (214, 180, 120)),
    "potato_baked": ("produce", "round", (190, 140, 80)), "beetroot": ("produce", "round", (170, 40, 60)),
    "melon": ("produce", "berry", (220, 80, 70)), "cookie": ("meal", "bread", (190, 130, 70)),
    "pumpkin_pie": ("meal", "pie", (230, 150, 60)), "mushroom_stew": ("meal", "bowl", (170, 120, 90)),
    "rabbit_stew": ("meal", "bowl", (190, 130, 80)),
}
VANILLA_MISC = {
    "diamond": ("gem", (92, 220, 210)), "emerald": ("gem", (60, 200, 90)),
    "iron_ingot": ("ingot", (216, 216, 216)), "gold_ingot": ("ingot", (250, 210, 80)),
    "netherite_ingot": ("ingot", (96, 84, 90)), "copper_ingot": ("ingot", (198, 112, 74)),
    "coal": ("raw", (50, 48, 46)), "charcoal": ("raw", (60, 54, 48)), "flint": ("shard", (70, 66, 62)),
    "stick": ("antler", (128, 92, 52)), "leather": ("hide", (160, 100, 50)),
    "feather": ("fur", (230, 230, 230)), "bone": ("antler", (232, 226, 205)),
    "string": ("fur", (220, 220, 220)), "gunpowder": ("dust", (90, 90, 90)),
    "wheat": ("grain", (220, 190, 90)), "amethyst_shard": ("shard", (158, 110, 214)),
}
VANILLA_BLOCKS = {
    "stone": ("stone", (128, 128, 130)), "cobblestone": ("stone", (118, 118, 120)),
    "cobblestone_mossy": ("stone", (104, 122, 100)), "dirt": ("stone", (134, 96, 60)),
    "grass_top": ("leaves", (120, 170, 80)), "grass_side": ("stone", (134, 96, 60)),
    "sand": ("stone", (220, 206, 160)), "gravel": ("stone", (130, 124, 120)),
    "planks_oak": ("planks", (178, 140, 88)), "planks_spruce": ("planks", (120, 88, 54)),
    "planks_birch": ("planks", (206, 192, 144)), "planks_jungle": ("planks", (170, 120, 84)),
    "planks_acacia": ("planks", (180, 100, 60)), "planks_big_oak": ("planks", (70, 46, 28)),
    "log_oak": ("log", (110, 86, 54)), "log_oak_top": ("logtop", (178, 140, 88)),
    "brick": ("bricks", (160, 90, 70)), "glass": ("glass", (190, 214, 226)),
    "bookshelf": ("crate", (160, 122, 74)), "crafting_table_top": ("butcher", (170, 130, 90)),
    "crafting_table_front": ("crate", (160, 122, 74)), "furnace_front_off": ("stone", (110, 110, 112)),
    "iron_block": ("metal", (216, 216, 216)), "gold_block": ("metal", (250, 210, 80)),
    "diamond_block": ("metal", (92, 220, 210)), "emerald_block": ("metal", (60, 200, 90)),
    "copper_block": ("metal", (198, 112, 74)),
    "coal_ore": ("ore", (50, 48, 46)), "iron_ore": ("ore", (200, 170, 140)),
    "gold_ore": ("ore", (250, 210, 80)), "diamond_ore": ("ore", (92, 220, 210)),
    "emerald_ore": ("ore", (60, 200, 90)), "redstone_ore": ("ore", (220, 40, 40)),
    "lapis_ore": ("ore", (50, 80, 190)), "copper_ore": ("ore", (198, 112, 74)),
    "obsidian": ("flintblock", (40, 30, 56)), "bedrock": ("stone", (70, 70, 72)),
    "netherrack": ("stone", (120, 60, 56)), "soul_sand": ("stone", (90, 70, 56)),
    "glowstone": ("amber", (240, 200, 110)), "deepslate": ("stone", (74, 74, 78)),
}


def gen_retexture():
    n = 0
    for mat, rgb in VANILLA_MATS.items():
        for kind in VANILLA_TOOLS:
            px = Px(16, f"van_{mat}_{kind}")
            draw_tool(px, kind, rgb)
            save(px, os.path.join(RETEX, "textures", "items", f"{mat}_{kind}.png"))
            n += 1
    for mat, rgb in VANILLA_ARMOR_MATS.items():
        for slot in ("helmet", "chestplate", "leggings", "boots"):
            px = Px(16, f"van_{mat}_{slot}")
            draw_armor(px, slot, rgb)
            save(px, os.path.join(RETEX, "textures", "items", f"{mat}_{slot}.png"))
            n += 1
    for name, (t, shape, rgb) in VANILLA_FOOD.items():
        px = Px(16, "van_" + name)
        if t == "produce":
            draw_produce(px, shape, rgb)
        elif t == "meat":
            draw_meat(px, shape, rgb)
        else:
            draw_meal(px, shape, rgb)
        save(px, os.path.join(RETEX, "textures", "items", name + ".png"))
        n += 1
    for name, (t, rgb) in VANILLA_MISC.items():
        px = Px(16, "van_" + name)
        draw_material(px, t, rgb)
        save(px, os.path.join(RETEX, "textures", "items", name + ".png"))
        n += 1
    for name, (t, rgb) in VANILLA_BLOCKS.items():
        px = Px(16, "vanb_" + name)
        spec = dict(type=t, rgb=rgb)
        if t == "ore":
            spec["deep"] = False
        if t == "butcher":
            spec["top"] = True
        draw_block(px, spec, "vanb_" + name)
        save(px, os.path.join(RETEX, "textures", "blocks", name + ".png"))
        if name == "grass_top":
            save(px, os.path.join(RETEX, "textures", "blocks", "grass_block_top.png"))
        if name == "grass_side":
            save(px, os.path.join(RETEX, "textures", "blocks", "grass_block_side.png"))
        n += 1
    return n


def main():
    faces = gen_block_textures()
    gen_item_textures()
    geos = gen_entity_textures()
    gen_armor_layers()
    pack_icon(os.path.join(BP, "pack_icon.png"))
    pack_icon(os.path.join(RP, "pack_icon.png"))
    pack_icon(os.path.join(RETEX, "pack_icon.png"), "retex")
    n = gen_retexture()
    with open(os.path.join(os.path.dirname(__file__), "block_faces.json"), "w") as f:
        json.dump(faces, f)
    print(f"block textures: {len(set(t for fs in faces.values() for t in fs.values()))}")
    print(f"item textures: {len(C.ITEMS)}")
    print(f"entity skins: {len(geos)}")
    print(f"vanilla retextures: {n}")
    return geos


if __name__ == "__main__":
    main()

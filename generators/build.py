"""Package VastCraft into installable Bedrock files + a showcase sheet.

Run after gen_textures.py and gen_bedrock.py. Outputs to ../deliverables.
"""
import os
import zipfile
import json
from PIL import Image
import catalog as C

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, ".."))
BP = os.path.join(ROOT, "bedrock", "VastCraft_BP")
RP = os.path.join(ROOT, "bedrock", "VastCraft_RP")
RX = os.path.join(ROOT, "retexture", "VastCraft_Retexture_RP")
OUT = os.path.join(ROOT, "deliverables")
os.makedirs(OUT, exist_ok=True)


def zipdir(src, zf, arc_prefix=""):
    for root, _, files in os.walk(src):
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, src)
            arc = os.path.join(arc_prefix, rel) if arc_prefix else rel
            zf.write(full, arc)


def package():
    addon = os.path.join(OUT, "VastCraft.mcaddon")
    with zipfile.ZipFile(addon, "w", zipfile.ZIP_DEFLATED) as z:
        zipdir(BP, z, "VastCraft_BP")
        zipdir(RP, z, "VastCraft_RP")
    bp_only = os.path.join(OUT, "VastCraft_BP.mcpack")
    with zipfile.ZipFile(bp_only, "w", zipfile.ZIP_DEFLATED) as z:
        zipdir(BP, z)
    rp_only = os.path.join(OUT, "VastCraft_RP.mcpack")
    with zipfile.ZipFile(rp_only, "w", zipfile.ZIP_DEFLATED) as z:
        zipdir(RP, z)
    retex = os.path.join(OUT, "VastCraft_Retexture.mcpack")
    with zipfile.ZipFile(retex, "w", zipfile.ZIP_DEFLATED) as z:
        zipdir(RX, z)
    return [addon, bp_only, rp_only, retex]


def showcase():
    RPtex = os.path.join(RP, "textures")
    groups = {
        "WEAPONS": ["steel_sword", "titanium_warhammer", "steel_scythe", "silver_katana", "dragonspine", "stormcaller", "emberfang", "soulreaper"],
        "ARMOR": ["steel_helmet", "steel_chestplate", "titanium_leggings", "ruby_boots", "ruby_helmet", "silver_chestplate"],
        "FOOD": ["tomato", "corn", "burger", "sushi_roll", "fruit_pie", "ham", "raw_ribs", "cheese_slice", "dumplings", "chowder"],
        "BUTCHERY": ["carcass", "raw_brisket", "cooked_tenderloin", "raw_bacon", "sausage", "jerky", "meat_skewer", "steel_knife"],
        "BLOCKS": ["maple_planks", "ruby_ore", "marble_bricks", "butcher_block_top", "crate", "amber_block", "cheese_wheel_top", "thatch"],
        "NATURE": ["bluebell", "lavender", "blueberry_bush", "morel", "tomato_crop_stage3", "maple_sapling", "meadow_grass", "chanterelle"],
        "MATERIALS": ["steel_ingot", "ruby", "sapphire", "jade", "titanium_ingot", "antler", "tusk", "treant_heart", "frost_core", "infernal_ember"],
    }
    cell = 48
    pad = 26
    width = 10 * cell
    height = sum(pad + ((len(v) + 9) // 10) * cell for v in groups.values()) + 40
    sheet = Image.new("RGBA", (width, height), (22, 24, 30, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    y = 8
    d.text((8, y), "VASTCRAFT  -  331 new things for Minecraft Bedrock", fill=(240, 220, 120))
    y += 24
    for g, ids in groups.items():
        d.text((8, y + 4), g, fill=(150, 200, 255))
        y += pad
        for i, iid in enumerate(ids):
            p = f"{RPtex}/items/vc/vc_{iid}.png"
            if not os.path.exists(p):
                p = f"{RPtex}/blocks/vc/vc_{iid}.png"
            if not os.path.exists(p):
                continue
            im = Image.open(p).resize((cell, cell), Image.NEAREST)
            x = (i % 10) * cell
            sheet.paste(im, (x, y + (i // 10) * cell), im)
        y += ((len(ids) + 9) // 10) * cell
    sheet.save(os.path.join(OUT, "VastCraft_showcase.png"))


def content_list():
    lines = ["# VastCraft content manifest", ""]
    cats = {}
    for it in C.ITEMS:
        cats.setdefault(it["cat"], []).append(it["name"])
    for b in C.BLOCKS:
        cats.setdefault("blocks:" + b["cat"], []).append(b["name"])
    for e in C.ENTITIES:
        cats.setdefault("mobs", []).append(e["name"] + (" (BOSS)" if e["behavior"] == "boss" else ""))
    total = 0
    for cat, names in cats.items():
        lines.append(f"## {cat} ({len(names)})")
        lines.append(", ".join(names))
        lines.append("")
        total += len(names)
    lines.insert(1, f"Total: {total} new things")
    with open(os.path.join(OUT, "CONTENT.md"), "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    files = package()
    showcase()
    content_list()
    for f in files:
        print(f"{os.path.basename(f)}  {os.path.getsize(f)//1024} KB")
    print("showcase + CONTENT.md written")

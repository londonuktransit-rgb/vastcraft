# VastCraft — 331 new things for Minecraft Bedrock

A huge content add-on: **more weapons, food, blocks, nature, animals, bosses, and a full
butchery system**, plus a realistic-shaded retexture of 137 vanilla items & blocks.
Everything keeps Minecraft's blocky 16x16 look, but with richer shading, grain and outlines.

> Java Edition was scoped out for now — this release is **Bedrock only** (`.mcaddon`).
> The generator architecture is edition-agnostic, so a Java/NeoForge port can be added later.

## What's inside (331 new things)

| Category | Count | Highlights |
|---|---|---|
| Tools & weapons | 80 | 10 material tiers x 5 tools, 6 special weapon types, 6 glowing legendaries |
| Armor | 16 | Steel / Silver / Titanium / Ruby sets |
| Butchery | 18 | Carcasses, ribs, brisket, tenderloin, bacon, sausage, jerky, knives |
| Food & meals | 65 | 19 crops/fruits, 14 meats, 18 cooked meals |
| Materials | 24 | Ingots, gems, hides, antlers, boss hearts |
| Blocks | 116 | Ores, 3 wood sets, 4 stone families, doors/trapdoors/stairs/slabs/fences, decor |
| Nature | 25 | 8 flowers, 4 mushrooms, 4 berry bushes, grasses, 7 crops |
| Mobs | 10 | Deer, Boar, Brown Bear, Bison, Duck, Turkey, Moose, Badger, Hedgehog, Dire Wolf |
| Bosses | 3 | **Ancient Treant, Frost Colossus, Infernal Warlord** |
| Spawn eggs + sigils | 16 | Summon every mob; craft sigils to summon bosses |

Plus **243 recipes**, loot tables, natural animal spawns, and gameplay scripts.

## Install (Bedrock / Windows / mobile / console)

1. Download **VastCraft.mcaddon** from the [Releases](../../releases) page (or the CI artifact).
2. Double-click the `.mcaddon` (or open it with Minecraft). Minecraft imports both packs.
3. Create/edit a world -> **Behavior Packs** -> activate *VastCraft Behavior* ->
   **Resource Packs** -> activate *VastCraft Resources*.
4. The add-on uses stable `@minecraft/server 1.14.0` — no Beta APIs toggle needed.
   World must be Bedrock **1.21.0 or newer**.
5. (Optional) Activate *VastCraft Vanilla Retexture* in Resource Packs to retexture vanilla.
6. Load the world. Type `/give @s vastcraft:steel_sword` or browse the creative tabs.

> If your platform hides file imports, rename `.mcaddon` -> `.zip`, extract, and drop the two
> folders into `com.mojang/behavior_packs/` and `com.mojang/resource_packs/`.

## Gameplay guide

- **Butchery:** animals drop carcasses/meat. **Sneak + use a knife** with a carcass in your
  inventory to break it into prime cuts. Cook cuts in a furnace/smoker/campfire.
- **Bosses:** craft a **Treant / Frost / Infernal Sigil**, then use it to summon the boss.
  Each drops a unique heart/core/ember used to craft a **legendary weapon**.
- **Farming:** plant crops on farmland; they grow over time or with bone meal. Berry bushes
  are harvested by right-click. Bone meal a sapling to grow a full tree.
- **Doors / trapdoors / fence gates** open and close on right-click.
- **Cheese wheel:** right-click to take slices (8 slices per wheel).

## Regenerate everything from source

All textures and JSON are produced deterministically by the generators (Python + Pillow):

```bash
pip install -r requirements.txt
python generators/gen_textures.py   # paints every PNG
python generators/gen_bedrock.py    # writes all pack JSON + manifests
python generators/build.py          # zips .mcaddon / .mcpack + showcase + content list
```

Outputs land in `deliverables/`. Re-running reproduces byte-identical textures (seeded RNG).
The GitHub Actions workflow does this automatically and attaches the packs to a Release.

## Repository layout

```
generators/            Python source of truth
  catalog.py           every item/block/mob definition
  texlib.py            procedural 16x16 pixel-art engine
  geo.py               parametric mob models + matching UV skins
  gen_textures.py      renders all PNGs
  gen_bedrock.py       writes all pack JSON
  build.py             packages installable files
  uuids.json           stable pack UUIDs (committed for world compatibility)
bedrock/VastCraft_BP/scripts/main.js   gameplay scripts
.github/workflows/build.yml            CI that regenerates + releases the packs
```

## License

MIT — see `LICENSE`. Textures and code are original, generated procedurally for this project.

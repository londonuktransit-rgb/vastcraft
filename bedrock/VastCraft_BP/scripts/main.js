import { world, system, ItemStack, BlockPermutation, EquipmentSlot } from "@minecraft/server";

const NS = "vastcraft:";
const SIGILS = {
  "vastcraft:treant_sigil": "vastcraft:ancient_treant",
  "vastcraft:frost_sigil": "vastcraft:frost_colossus",
  "vastcraft:infernal_sigil": "vastcraft:infernal_warlord",
};
const KNIVES = ["vastcraft:bone_knife", "vastcraft:flint_knife", "vastcraft:steel_knife", "vastcraft:silver_knife"];
const CUTS = ["vastcraft:raw_ribs", "vastcraft:raw_brisket", "vastcraft:raw_tenderloin", "vastcraft:raw_bacon", "vastcraft:ground_meat"];
const DOORS = ["maple_door", "willow_door", "pine_door"];
const GATES = ["maple_fence_gate", "willow_fence_gate", "pine_fence_gate"];
const TRAPS = ["maple_trapdoor", "willow_trapdoor", "pine_trapdoor"];
const BUSHES = {
  "vastcraft:blueberry_bush": "vastcraft:blueberry",
  "vastcraft:raspberry_bush": "vastcraft:raspberry",
  "vastcraft:blackberry_bush": "vastcraft:blackberry",
  "vastcraft:cranberry_bush": "vastcraft:cranberry",
};
const WOODS = ["maple", "willow", "pine"];
const bushCooldown = new Map();

function mainhand(player) {
  const eq = player.getComponent("minecraft:equippable");
  return eq ? eq.getEquipment(EquipmentSlot.Mainhand) : undefined;
}
function setMainhand(player, stack) {
  const eq = player.getComponent("minecraft:equippable");
  if (eq) eq.setEquipment(EquipmentSlot.Mainhand, stack);
}
function consumeMainhand(player) {
  const s = mainhand(player);
  if (!s) return;
  if (s.amount > 1) { s.amount -= 1; setMainhand(player, s); }
  else setMainhand(player, undefined);
}
function give(player, id, n) {
  const inv = player.getComponent("minecraft:inventory").container;
  inv.addItem(new ItemStack(id, n));
}
function countItem(player, id) {
  const inv = player.getComponent("minecraft:inventory").container;
  let n = 0;
  for (let i = 0; i < inv.size; i++) { const s = inv.getItem(i); if (s && s.typeId === id) n += s.amount; }
  return n;
}
function removeItem(player, id, n) {
  const inv = player.getComponent("minecraft:inventory").container;
  for (let i = 0; i < inv.size && n > 0; i++) {
    const s = inv.getItem(i);
    if (s && s.typeId === id) {
      const take = Math.min(s.amount, n);
      n -= take;
      if (s.amount - take <= 0) inv.setItem(i, undefined);
      else { s.amount -= take; inv.setItem(i, s); }
    }
  }
}
function damageKnife(player) {
  const s = mainhand(player);
  if (!s) return;
  const dur = s.getComponent("minecraft:durability");
  if (dur) {
    dur.damage += 1;
    if (dur.damage >= dur.maxDurability) { setMainhand(player, undefined); player.dimension.playSound("random.break", player.location); }
    else setMainhand(player, s);
  }
}

world.afterEvents.itemUse.subscribe((ev) => {
  const player = ev.source;
  const stack = ev.itemStack;
  if (!stack) return;
  const id = stack.typeId;
  if (SIGILS[id]) {
    const dir = player.getViewDirection();
    const loc = { x: player.location.x + dir.x * 3, y: player.location.y, z: player.location.z + dir.z * 3 };
    try {
      player.dimension.spawnEntity(SIGILS[id], loc);
      consumeMainhand(player);
      world.sendMessage("§c§l" + player.name + " has summoned a great evil!");
      player.dimension.playSound("mob.enderdragon.growl", player.location);
    } catch (e) { player.sendMessage("§cThe sigil fizzles (need open space)."); }
    return;
  }
  if (KNIVES.includes(id)) {
    if (!player.isSneaking) return;
    if (countItem(player, "vastcraft:carcass") <= 0) {
      player.sendMessage("§7Sneak-use the knife with a carcass in your inventory to butcher it.");
      return;
    }
    removeItem(player, "vastcraft:carcass", 1);
    const rolls = 2 + Math.floor(Math.random() * 3);
    for (let i = 0; i < rolls; i++) give(player, CUTS[Math.floor(Math.random() * CUTS.length)], 1);
    damageKnife(player);
    player.dimension.playSound("mob.sheep.shear", player.location);
    player.sendMessage("§aYou butcher the carcass into prime cuts.");
  }
});

world.beforeEvents.playerInteractWithBlock.subscribe((ev) => {
  const { player, block, itemStack } = ev;
  if (!block) return;
  const id = block.typeId;
  const short = id.replace(NS, "");
  const isDoor = DOORS.includes(short);
  const isTop = DOORS.some((d) => short === d + "_top");
  const isGate = GATES.includes(short);
  const isTrap = TRAPS.includes(short);
  if (isDoor || isTop || isGate || isTrap) {
    ev.cancel = true;
    system.run(() => {
      const open = !block.permutation.getState("vastcraft:open");
      block.setPermutation(block.permutation.withState("vastcraft:open", open));
      if (isDoor) {
        const top = block.above();
        if (top && top.typeId === id + "_top") top.setPermutation(top.permutation.withState("vastcraft:open", open));
      }
      if (isTop) {
        const bot = block.below();
        if (bot && bot.typeId === id.replace("_top", "")) bot.setPermutation(bot.permutation.withState("vastcraft:open", open));
      }
      player.dimension.playSound(open ? "random.door_open" : "random.door_close", block.location);
    });
    return;
  }
  if (itemStack && itemStack.typeId === "minecraft:bone_meal") {
    if (short.endsWith("_crop")) {
      ev.cancel = true;
      system.run(() => {
        const age = block.permutation.getState("vastcraft:age");
        if (age < 3) {
          block.setPermutation(block.permutation.withState("vastcraft:age", Math.min(3, age + 1 + Math.floor(Math.random() * 2))));
          consumeBone(player);
          player.dimension.playSound("item.bone_meal.use", block.location);
        }
      });
      return;
    }
    if (WOODS.some((wd) => short === wd + "_sapling")) {
      ev.cancel = true;
      system.run(() => { growTree(block, short.replace("_sapling", "")); consumeBone(player); });
      return;
    }
  }
  if (BUSHES[id]) {
    ev.cancel = true;
    system.run(() => {
      const now = system.currentTick;
      const key = player.id + id;
      if (bushCooldown.has(key) && now - bushCooldown.get(key) < 40) return;
      bushCooldown.set(key, now);
      give(player, BUSHES[id], 2 + Math.floor(Math.random() * 3));
      player.dimension.playSound("random.pop", block.location);
    });
    return;
  }
  if (id === "vastcraft:cheese_wheel") {
    ev.cancel = true;
    system.run(() => {
      give(player, "vastcraft:cheese_slice", 1);
      const k = "cheese_" + block.x + "_" + block.y + "_" + block.z;
      const bites = (world.getDynamicProperty(k) || 0) + 1;
      player.dimension.playSound("random.eat", block.location);
      if (bites >= 8) { block.setType("minecraft:air"); world.setDynamicProperty(k, undefined); }
      else world.setDynamicProperty(k, bites);
    });
  }
});

function consumeBone(player) {
  const s = mainhand(player);
  if (s && s.typeId === "minecraft:bone_meal") {
    if (s.amount > 1) { s.amount -= 1; setMainhand(player, s); } else setMainhand(player, undefined);
  }
}

function growTree(block, wood) {
  const dim = block.dimension;
  const x = block.x, y = block.y, z = block.z;
  const h = 5 + Math.floor(Math.random() * 3);
  const log = BlockPermutation.resolve("vastcraft:" + wood + "_log");
  const leaf = BlockPermutation.resolve("vastcraft:" + wood + "_leaves");
  block.setType("minecraft:air");
  for (let i = 0; i < h; i++) { const b = dim.getBlock({ x, y: y + i, z }); if (b) b.setPermutation(log); }
  const top = y + h;
  for (let dy = -2; dy <= 1; dy++) {
    const r = dy >= 0 ? 1 : 2;
    for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
      if (Math.abs(dx) === r && Math.abs(dz) === r && Math.random() < 0.5) continue;
      const b = dim.getBlock({ x: x + dx, y: top + dy, z: z + dz });
      if (b && b.typeId === "minecraft:air") b.setPermutation(leaf);
    }
  }
  dim.playSound("item.bone_meal.use", block.location);
}

world.afterEvents.playerBreakBlock.subscribe((ev) => {
  const { block, brokenBlockPermutation, player, dimension } = ev;
  const id = brokenBlockPermutation.typeId;
  const short = id.replace(NS, "");
  if (short.endsWith("_crop")) {
    const age = brokenBlockPermutation.getState("vastcraft:age");
    const crop = short.replace("_crop", "");
    const n = age >= 3 ? 2 + Math.floor(Math.random() * 2) : 1;
    dimension.spawnItem(new ItemStack("vastcraft:" + crop, n), { x: block.x + 0.5, y: block.y + 0.5, z: block.z + 0.5 });
    return;
  }
  if (DOORS.includes(short)) {
    const top = block.above();
    if (top && top.typeId === id + "_top") top.setType("minecraft:air");
  }
  if (DOORS.some((d) => short === d + "_top")) {
    const bot = block.below();
    if (bot && bot.typeId === id.replace("_top", "")) bot.setType("minecraft:air");
  }
});

world.afterEvents.playerPlaceBlock.subscribe((ev) => {
  const { block } = ev;
  const short = block.typeId.replace(NS, "");
  if (DOORS.includes(short)) {
    const top = block.above();
    if (top && top.typeId === "minecraft:air") {
      top.setPermutation(BlockPermutation.resolve("vastcraft:" + short + "_top", { "vastcraft:open": false }));
    }
  }
});

system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    const dim = player.dimension;
    for (let i = 0; i < 8; i++) {
      const x = Math.floor(player.location.x) + Math.floor(Math.random() * 40) - 20;
      const z = Math.floor(player.location.z) + Math.floor(Math.random() * 40) - 20;
      const y = Math.floor(player.location.y) + Math.floor(Math.random() * 8) - 4;
      const b = dim.getBlock({ x, y, z });
      if (b && b.typeId.endsWith("_crop") && b.typeId.startsWith(NS)) {
        const age = b.permutation.getState("vastcraft:age");
        if (age < 3 && Math.random() < 0.3) b.setPermutation(b.permutation.withState("vastcraft:age", age + 1));
      }
    }
  }
}, 100);

world.afterEvents.entityDie.subscribe((ev) => {
  const e = ev.deadEntity;
  if (e.typeId === "vastcraft:ancient_treant" || e.typeId === "vastcraft:frost_colossus" || e.typeId === "vastcraft:infernal_warlord") {
    world.sendMessage("§6§lThe " + e.typeId.replace(NS, "").replace(/_/g, " ") + " has been vanquished!");
    e.dimension.playSound("ui.toast.challenge_complete", e.location);
  }
});

world.afterEvents.worldInitialize.subscribe(() => {
  console.warn("[VastCraft] loaded: 331 new things ready.");
});

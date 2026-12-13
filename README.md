# Dragon's Edge

A *How to Train Your Dragon* modpack built around [Book of Dragons](https://www.curseforge.com/minecraft/mc-mods/book-of-dragons). Explore a wild world, bond with dragons, and build a village worth coming home to.

| | |
|---|---|
| **Minecraft** | 1.21.1 |
| **Mod loader** | NeoForge 21.1.268 |
| **Mods** | 183 |
| **Recommended RAM** | 8 GB |
| **Pack version** | 0.2.0 |

## The goal

You start with nothing on the edge of an untamed world. The pack has two pillars:

- **Exploration** — the world is worth travelling. Towers, sky villages, overhauled towns and dungeons give you reasons to head out, and dragons are how you eventually get there.
- **Building a home** — everything you find feeds back into a village of your own: farms, fisheries, traders, storage, stables for your dragons.

There is no tech tree, no gear grind and no rush. Progress is measured by how far you have flown and what you have built.

## What's in the pack

**Dragons** — Book of Dragons (with FAUNA Engine) is the centrepiece. Naturalist, Critters and Companions and Friends & Foes fill out the rest of the wildlife.

**Exploration** — Terralith terrain, Towers of the Wild, Sky Villages, Towns and Towers, Simply Houses, YUNG's Better structures (dungeons, mineshafts, strongholds, temples, monuments, fortresses, witch huts), Better Archeology, When Dungeons Arise. Small Ships for crossing the sea before you can fly, and Lootr so every player gets their own loot. Navigation via Xaero's Minimap and World Map, Nature's Compass, Explorer's Compass and Waystones.

**Village and home** — MineColonies is the heart of village building: found a colony, recruit citizens and put them to work. Around it: Macaw's Roofs, Bridges, Doors, Windows and Paths, Handcrafted, Chipped, Storage Drawers, Supplementaries, Amendments, Comforts, Double Doors, Trading Post, Goblin Traders, Villager Names, Smarter Farmers, Open Parties and Claims, Sophisticated Backpacks.

**Farming and fishing** — Farmer's Delight, Fancy Crops, Serene Seasons, Aquaculture 2 (with Aquaculture Delight), Upgrade Aquatic, RightClickHarvest, Snad, Just Enough Breeding.

**Gear and quests** — FTB Quests for the questlines, Epic Knights for Viking-age armour and weapons, Easy Anvils, Dis-Enchanting Table, Apothic Spawners.

**Atmosphere** — Dynamic Trees, Falling Leaves, Snow! Real Magic!, AmbientSounds, Sound Physics Remastered, Distant Horizons, Iris with Complementary Reimagined + Euphoria Patches.

**Performance and quality of life** — Jade, Sodium, ModernFix, FerriteCore, ImmediatelyFast, Entity Culling, JEI, AppleSkin, Clumps, Ore Excavation, Corpse, Mouse Tweaks.

The full list is in [`modlist.html`](modlist.html).

## Questlines (planned)

Questlines will guide players without forcing an order. They will be built in FTB Quests; none are implemented yet, this is the intended shape:

1. **Landfall** — survive the first nights, set up a camp, start a farm and a fishing spot.
2. **The Book of Dragons** — find, study and tame your first dragon, then learn to fly.
3. **Cartographer** — chart the world: climb towers, reach a sky village, visit towns in each biome, clear the major structures.
4. **Founding a Village** — turn the camp into a settlement: housing, farms, a MineColonies town hall, citizens with jobs, a trading post, dragon stables.
5. **Chief** — the capstone: a thriving village, a roster of dragons, and the toughest things the world has to offer.

## Installing

1. Download or clone this repository and zip its contents (`manifest.json` at the root of the zip).
2. In the CurseForge app: **Create Custom Profile → Import**, and select the zip.
3. Launch. Mods are downloaded by CurseForge from `manifest.json`.

## Repository layout

| Path | Contents |
|---|---|
| `manifest.json` | CurseForge manifest: Minecraft version, NeoForge version, mod file IDs |
| `modlist.html` | Human-readable mod list |
| `overrides/config/` | Mod configuration |
| `overrides/shaderpacks/` | Bundled shader pack and its settings |
| `overrides/options.txt` | Default game options |
| `profileImage/` | Pack icon |

Mod jars are not stored here. Worlds, logs, caches and other per-machine files are ignored via `.gitignore`.

## Credits

All mods belong to their respective authors (see `modlist.html`). *How to Train Your Dragon* is a trademark of DreamWorks Animation; this is an unofficial fan project.

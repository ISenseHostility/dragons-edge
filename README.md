# Dragon's Edge

A *How to Train Your Dragon* modpack built around [Book of Dragons](https://www.curseforge.com/minecraft/mc-mods/book-of-dragons). Explore a wild world, bond with dragons, and build a village worth coming home to.

| | |
|---|---|
| **Minecraft** | 1.21.1 |
| **Mod loader** | NeoForge 21.1.268 |
| **Mods** | 210 |
| **Recommended RAM** | 8 GB |
| **Pack version** | 1.0.0 |

## The goal

You start with nothing on the edge of an untamed world. The pack has two pillars:

- **Exploration** — the world is worth travelling. Towers, sky villages, overhauled towns and dungeons give you reasons to head out, and dragons are how you eventually get there.
- **Building a home** — everything you find feeds back into a village of your own: farms, fisheries, traders, storage, stables for your dragons.

There is no tech tree, no gear grind and no rush. Progress is measured by how far you have flown and what you have built.

## What's in the pack

**Dragons** — Book of Dragons (with FAUNA Engine) is the centrepiece. Naturalist, Critters and Companions and Friends & Foes fill out the rest of the wildlife.

**Exploration** — Terralith and Tectonic terrain, Towers of the Wild, Sky Villages, Towns and Towers, Simply Houses, YUNG's Better structures (dungeons, mineshafts, strongholds, temples, monuments, fortresses, witch huts), Better Archeology, When Dungeons Arise. Small Ships for crossing the sea before you can fly, and Lootr so every player gets their own loot. Navigation via Xaero's Minimap and World Map, Nature's Compass, Explorer's Compass and Waystones.

**Village and home** — MineColonies is the heart of village building: found a colony, recruit citizens and put them to work, with Stylecolonies for extra building styles and TownTalk for citizen voices. Around it: Macaw's Roofs, Bridges, Doors, Windows, Paths, Stairs, Trapdoors, Fences and Lights, Handcrafted, Chipped, Storage Drawers, Supplementaries, Amendments, Comforts, Double Doors, Trading Post, Goblin Traders, Villager Names, Smarter Farmers, Open Parties and Claims, Sophisticated Backpacks.

**Farming and fishing** — Farmer's Delight, Brewin' and Chewin', Fisherman's Trap, Fancy Crops, Serene Seasons, Aquaculture 2 (with Aquaculture Delight), Upgrade Aquatic, RightClickHarvest, Snad, Just Enough Breeding.

**Gear and quests** — FTB Quests for the questlines, Epic Knights for Viking-age armour and weapons, Easy Anvils, Dis-Enchanting Table, Apothic Spawners.

**Atmosphere** — Dynamic Trees, Falling Leaves, Snow! Real Magic!, AmbientSounds, Sound Physics Remastered, Auroras, dynamic lights, Distant Horizons, Iris with Complementary Reimagined + Euphoria Patches.

**Performance and quality of life** — Lithium, Jade (with Jade Addons), Inventory Essentials, Crafting Tweaks, TrashSlot, Polymorph, Trade Cycling, Configured, Simple Voice Chat, Sodium, ModernFix, FerriteCore, ImmediatelyFast, Entity Culling, JEI, AppleSkin, Clumps, Ore Excavation, Corpse, Mouse Tweaks.

The full list is in [`modlist.html`](modlist.html).

## Questlines

Questlines guide players without forcing an order. They are built in FTB Quests and live in `overrides/config/ftbquests/quests/`.

| # | Questline | Status | What it covers |
|---|---|---|---|
| 1 | **Landfall** | Done | Survive the first nights: tools, a bed, a campfire, a farm, fishing, a kitchen. Ends with your first iron, which is what brings the travelling Hooligan merchant who sells the Book of Dragons. |
| 2 | **The Book of Dragons** | Done | Meet the Hooligans, get the Book, study dragons, find a roost, earn trust, tame your first dragon, fly and bond. Tracked through Book of Dragons' own advancements; unlocks once you have iron. |
| 3 | **Cartographer** | Done | Craft the compasses and a waystone, visit a village, five kinds of country, the towers, a sky village and the great landmarks. Optional collections for every tower type and every roost type. |
| 4 | **Founding a Village** | Done | Found a MineColonies colony: supply camp, town hall, builder, tavern and houses, then farm, fisher, restaurant, warehouse and guard tower, up to 10 citizens. Optional crafters, herders and a Hooligan trader. Building a home for your dragons is a manual checkmark, as nothing can detect it. |
| 5 | **Chief** | Done | Mastery rather than combat: tame a Night Fury and a dragon of every species, fill every Book entry, reach 50 citizens and a level 5 Town Hall. Optional collections, a barracks, and a side branch for entering the largest strongholds. |

### Side quests

Three optional chapters sit in their own group in the quest book and can be done at any time.

| Chapter | What it covers |
|---|---|
| **Hearth** | Cooking and fermenting, fishing gear, storage and home comforts. |
| **Wilds** | Spotting the world's animals, the sea, and archaeology and old ruins. |
| **Craft** | Armour and shields, enchanting and anvils, trading. |

## Installing

1. Download or clone this repository and zip its contents (`manifest.json` at the root of the zip).
2. In the CurseForge app: **Create Custom Profile → Import**, and select the zip.
3. Launch. Mods are downloaded by CurseForge from `manifest.json`.

### Recommended Java arguments

A CurseForge pack can set the memory amount but not other Java arguments, so these have to be added by hand in the launcher's Java settings for the profile. Only use them with 12 GB of RAM or more allocated: ZGC needs more headroom than the default collector, and at 8 GB the pack ran out of memory with them while Distant Horizons was generating terrain.

```
-XX:+UseZGC -XX:+ZGenerational -XX:+AlwaysPreTouch
```

## Repository layout

| Path | Contents |
|---|---|
| `manifest.json` | CurseForge manifest: Minecraft version, NeoForge version, mod file IDs |
| `modlist.html` | Human-readable mod list |
| `overrides/config/` | Mod configuration |
| `overrides/config/ftbquests/quests/` | Quest chapters and their text |
| `overrides/shaderpacks/` | Bundled shader pack and its settings |
| `overrides/options.txt` | Default game options |
| `profileImage/` | Pack icon |
| `branding/` | Icon, banner, section headers and main menu art, with the pages they are rendered from |
| `overrides/config/fancymenu/` | Custom main menu: layout, images and FancyMenu options |
| `CURSEFORGE.md` | Description for the CurseForge project page |

Mod jars are not stored here. Worlds, logs, caches and other per-machine files are ignored via `.gitignore`.

## Credits

All mods belong to their respective authors (see `modlist.html`). *How to Train Your Dragon* is a trademark of DreamWorks Animation; this is an unofficial fan project.

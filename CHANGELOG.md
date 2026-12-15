# Changelog

## 1.4.0

**Quests**
- Landfall's fishing quest counts any fish caught with any rod, Aquaculture's included. It used the vanilla Fishy Business advancement, which only counts cod, salmon, tropical fish and pufferfish.

**Dragons**
- Wild dragons take Aquaculture's closest fish as they take cod and salmon. Atlantic cod and pollock count as cod; pink salmon, rainbow trout and brown trout count as salmon. Night Fury, Hideous Zippleback, Speed Stinger, Terrible Terror and Hobgobbler take them as favourite foods or treats, and each is one more food to discover in that species' Book entry.
- Dragons eat Aquaculture's raw fish fillets.

**Pack**
- The version under the main menu buttons is no longer cut off at the bottom.

**Documentation**
- New `tools/dragon_diets.py` builds the pack's Book of Dragons species files. They replace the mod's own files, so `tools/build_modlist.py --check` fails after a Book of Dragons update until they are rebuilt.

## 1.3.0

**Pack**
- Resource packs are on from the start: Fancy Crops, Fresh Waystones Texture, Blinking Ender Eyes, Low On Fire, Icon Xaero's, Enhanced Boss Bars, Slightly Improved Font and Alternative Rain Sounds.
- Removed xali's Enchanted Books and Enchantment Glows. On 1.21.1 they need OptiFine-style custom item textures, which no mod in the pack provides.
- Removed UnionLib, which no mod in the pack uses.
- Removed a leftover entry for the Fabric API resource pack from the default options.
- The patched Complementary Reimagined shader pack is no longer shipped inside the pack, which its licence and the Euphoria Patches licence do not allow. Complementary still installs from CurseForge, and Euphoria Patcher builds the patched copy on first launch, with the same name and settings.
- New default options: windowed, automatic GUI scale, a simulation distance of 8, and music on at 50%.
- The main menu shows the pack version.
- Chat mention sounds now trigger on each player's own name. The pack had shipped a config with one fixed name.
- Recommended memory corrected to 8192 MB.
- Removed Euphoria Patcher's machine-specific data file.

**Multiplayer**
- The server starts on normal difficulty, as singleplayer does.
- The server watchdog is off (`max-tick-time=-1`), so one slow tick while terrain generates no longer stops the server.
- Each release comes with a ready-made server pack.

**Documentation**
- New [mod list](MODS.md): every mod grouped by what it does, with a note and author for each, and client-only mods marked.
- Reworked README and server guide.
- Added an MIT licence for the repository's own work.
- Links to the CurseForge page in the README, and to the GitHub repository, server guide, mod list and changelog in the CurseForge description.
- `tools/build_modlist.py --check` also fails when a resource pack, the default shader or the main menu's version no longer matches the manifest.

## 1.2.0

**Quests**
- Every quest now gives a themed reward on top of XP: dragon food and saddles in the Book of Dragons, map and travel gear in Cartographer, colony supplies in Founding a Village, and so on through all eight chapters.
- 36 gate quests offer a choice of reward from a small set.

**Recipes and loot**
- Added Open Loader and a pack datapack.
- Catfish, piranha and perch are unified on the Aquaculture fish. Strays from Naturalist and Upgrade Aquatic convert in the crafting grid.
- Supplementaries rope converts to Farmer's Delight rope, and a safety net takes either.
- Duplicate animals no longer spawn: Naturalist's catfish, piranha, jellyfish, dragonfly and snail, and Friends & Foes' crab and penguin.
- Towers, sky villages, shipwrecks, buried treasure, pillager outposts and When Dungeons Arise treasure rooms can hold roost maps, paintballs, saddles and Gronckle Iron.
- Magnum Torches need two Gronckle Iron in place of gold.
- Removed Simply Houses: version 1.1.5 does not load on NeoForge 21.1.268.
- Removed Sinytra Connector and Continuity, which were switched off, and Forgified Fabric API, which only they used.

**Multiplayer**
- Added a server pack builder (`server/build_server_pack.py`) and a server guide (`SERVER.md`).
- The server pack leaves out 46 client-only mods and ships its own settings, including `allow-flight` so dragon riders are not kicked.
- The server runs Distant Horizons and generates distant terrain for players within 128 chunks, on two throttled threads.
- Open Parties and Claims now uses FTB Teams parties, so one party shares quests and claims.

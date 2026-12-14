# Changelog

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

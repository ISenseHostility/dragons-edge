# Running a Dragon's Edge server

The pack is built for small groups: Simple Voice Chat, FTB Teams, Open Parties and Claims and MineColonies all work across players. This page covers building the server pack, starting a server, and how teams, claims and colonies fit together.

## Requirements

| | |
|---|---|
| **Java** | 21 |
| **NeoForge** | 21.1.268 |
| **Memory** | 8 GB for the server for a small group; more for larger ones |
| **Ports** | TCP 25565 (game), UDP 24454 (Simple Voice Chat) |

## Building the server pack

Mod jars are not stored in this repository, so the server pack is assembled by a script. It takes the mod list, leaves out the client-only mods listed in [`server/client-only-mods.json`](server/client-only-mods.json), and adds the pack's configuration and the server defaults from `server/overrides/`.

From an installed copy of the pack (in the CurseForge app: right-click the profile, Open Folder, and use its `mods` folder):

```bash
python3 server/build_server_pack.py --mods-dir "/path/to/instance/mods"
```

Or downloading every mod from CurseForge:

```bash
python3 server/build_server_pack.py --download
```

Either way the result is `build/DragonsEdge-Server-<version>.zip`.

Mods that the manifest marks as optional (currently Sinytra Connector and Continuity, which are switched off in the client pack) are not downloaded. With `--mods-dir`, jars the launcher has disabled are skipped the same way.

## Starting the server

1. Unzip the server pack into an empty folder.
2. Download the NeoForge 21.1.268 installer from [neoforged.net](https://neoforged.net) into that folder and install the server files:

   ```bash
   java -jar neoforge-21.1.268-installer.jar --installServer
   ```

3. Start the server once with `run.sh` (or `run.bat` on Windows). It stops and asks you to accept the Minecraft EULA: set `eula=true` in `eula.txt`.
4. Start it again. Players join with the same version of the client pack.

Memory is set in `user_jvm_args.txt` (8 GB by default).

### Settings the pack ships

`server.properties` comes with a few values set; the server fills in the rest on first start.

| Setting | Value | Why |
|---|---|---|
| `allow-flight` | `true` | Riding a dragon looks like flying to the server. With this off, riders get kicked. |
| `view-distance` | `8` | Distant Horizons draws everything beyond this, so a short view distance costs nothing visually. |
| `simulation-distance` | `6` | Keeps tick cost down. |
| `spawn-protection` | `0` | Players wash ashore at spawn and need to build there. |

## Distant Horizons

**The server runs Distant Horizons and generates distant terrain for its players.** Without it, a player on a server only sees distant terrain for places someone has already walked, and a pack about flying loses its views.

Distant generation is the heaviest thing the server does besides the game itself, so the server pack ships its own `config/DistantHorizons.toml` with limits:

| Setting | Server pack | Client pack | Effect |
|---|---|---|---|
| `maxGenerationRequestDistance` | 128 chunks | 4096 | How far around a player the server generates. 128 matches the client pack's render distance. |
| `numberOfThreads` | 2 | 4 | Threads given to distant generation. |
| `threadRunTimeRatio` | 0.5 | 0.75 | Each of those threads rests half the time. |
| `limitIfServerUnhealthy` | on | on | Generation pauses when the server falls behind. |
| `playerBandwidthLimit` | 500 KB/s | 500 | Upload cap per player. |
| `globalBandwidthLimit` | 4000 KB/s | none | Upload cap for the whole server. |

Distant terrain is stored in the world folder next to the region files and grows as players explore. It is not saved as real chunks, so it does not bloat the world itself.

To tune it:

- **A strong server** (8 or more cores): raise `numberOfThreads` to 4 and `threadRunTimeRatio` to `0.75`.
- **A weak or shared server**: set `generatorPlan = "DISABLED"`. Players still receive distant terrain for areas that have been visited, and nothing is generated ahead of them.
- **No Distant Horizons at all**: delete the Distant Horizons, Turbo for Distant Horizons and MapHorizons jars from `mods`. Clients keep working and build distant terrain only from chunks they load themselves.

Distant Horizons logs a suggestion to use ZGC. On a server with 12 GB or more, add `-XX:+UseZGC -XX:+ZGenerational` to `user_jvm_args.txt`; below that, keep the default collector.

## Teams, claims and colonies

Three mods have their own idea of a group. The pack is set up so that one group covers all three.

### One party for quests and claims

- **Quest progress belongs to the FTB Teams party.** Everyone in a party shares one quest book: a task finished by one member is finished for all. Each member still claims their own copy of every reward.
- **Open Parties and Claims uses the same parties.** The pack sets `primaryPartySystem = "ftb_teams"`, so there is one party to create, not two. Party members are trusted in each other's claims by default.
- A player who has not joined a party is a team of one, with their own quest progress and their own claims.

Create a party from the FTB Teams screen (the team button in the inventory), and invite the others. Do this early, so the whole group fills in the same quest book from the start.

### One colony per party

- A player can found one colony. The colony has its own member list, set in the town hall: **Owner, Officer, Friend, Neutral, Hostile**. It does not read FTB Teams parties, so add your party members there by hand.
- **Make every party member who builds an Officer.** The Founding a Village and Chief quests are completed by MineColonies advancements, and MineColonies only gives those to the owner and officers who are online when the colony earns them. Because quest progress is shared, one online owner or officer is enough for the whole party to get the quest. A colony whose owner is in a different party earns you nothing.
- Colony land is protected by MineColonies itself: non-members cannot build or open chests inside the colony border. You do not need to claim the same chunks with Open Parties and Claims.

### Where claims and colonies meet

MineColonies workers break and place blocks in the name of the colony's owner. Reading the two mods' code, this means:

- Inside a claim owned by the colony owner, or by a party the owner is in, workers are treated like the owner and can work.
- Inside a claim owned by someone outside that party, a worker is treated as a stranger and is blocked.

So keep other parties' claims out of your colony's border, and found colonies at least a few hundred blocks apart. This was checked by reading the code, not by playing it on a live server: if workers stall near a claim edge, that is the first thing to look at.

### Smaller points

- **Lootr** gives every player their own loot in each structure chest, so nobody arrives to an empty tower.
- **Waystones** are shared: any player can activate and use a waystone that someone else placed. Only the player who placed it can rename or remove it.
- **Corpse** keeps a dead player's items in a corpse that anyone can open, so a friend can bring your things back. On a server where that is a problem, set `only_owner = true` in `config/corpse-server.toml`.
- **Voice chat** is proximity-based. Players without a working microphone can still hear others.

## Mods left out of the server pack

47 of the pack's mods are not on the server. All are client-only: rendering and shaders (Sodium, Iris, Entity Culling, ImmediatelyFast and the entity texture mods), interface (FancyMenu, tooltips, Controlling, Catalogue, Configured), sound, and player animation mods. The full list with a reason for each is in [`server/client-only-mods.json`](server/client-only-mods.json).

Some mods that are mostly visual stay on the server because they have a server half: Distant Horizons, Xaero's Minimap and World Map, What Are They Up To, JEI and Jade.

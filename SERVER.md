<p align="center">
  <img src="branding/banner-server.gif" alt="Dragon's Edge server guide" width="100%">
</p>

<p align="center">
  <a href="https://www.minecraft.net"><img src="branding/badges/minecraft.png" alt="Minecraft 1.21.1" height="50"></a>
  <a href="https://neoforged.net"><img src="branding/badges/neoforge.png" alt="NeoForge 21.1.268" height="50"></a>
  <a href="https://adoptium.net"><img src="branding/badges/java.png" alt="Java 21" height="50"></a>
  <img src="branding/badges/memory.png" alt="8 GB of memory" height="50">
</p>

<p align="center">
  Dragon's Edge is built for small groups: voice chat, shared quests, land claims and colonies all work across players.<br>
  This page covers building the server pack, starting a server, and how teams, claims and colonies fit together.
</p>

<p align="center">
  <a href="https://github.com/ISenseHostility/dragons-edge/releases/latest"><b>Download</b></a> ·
  <a href="README.md">README</a> ·
  <a href="MODS.md">Mod list</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

<br>

<p align="center">
  <a href="#setup">Setting up</a> · <a href="#distant-horizons">Distant Horizons</a> · <a href="#teams">Teams, claims &amp; colonies</a> · <a href="#client-only">Client-only mods</a>
</p>

<br>

<a name="setup"></a>
<img src="branding/server/setup.gif" alt="Setting up" width="100%">

### Requirements

| Requirement | |
|---|---|
| **Java** | 21 |
| **NeoForge** | 21.1.268 |
| **Memory** | 8 GB for the server for a small group; more for larger ones |
| **Ports** | TCP 25565 (game), UDP 24454 (Simple Voice Chat) |

### Getting the server pack

From 1.3.0, every release comes with a ready-made server pack: on [CurseForge](https://www.curseforge.com/minecraft/modpacks/dragons-edge-riders-of-berk) among the version's files, and attached to the [GitHub release](https://github.com/ISenseHostility/dragons-edge/releases/latest). Build it yourself only for a version that is not released yet.

### Building the server pack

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

### Starting the server

1. Unzip the server pack into an empty folder.
2. Download the NeoForge 21.1.268 installer from [neoforged.net](https://neoforged.net) into that folder and install the server files:

   ```bash
   java -jar neoforge-21.1.268-installer.jar --installServer
   ```

3. Start the server once with `run.sh` (or `run.bat` on Windows). It stops and asks you to accept the Minecraft EULA: set `eula=true` in `eula.txt`.
4. Start it again. Players join with the same version of the client pack.

Memory is set in `user_jvm_args.txt` (8 GB by default). The same file tunes the default garbage collector for shorter pauses.

### An error when the server stops

Every time the server stops, Small Ships 2.0.2 logs `Cannot call getFullPath() on non-file config null at path smallships-server.toml`, followed by `Uncaught exception in server thread`. It looks like a crash, but it happens at the very end, after the worlds and players have been saved: Small Ships reads its config file again after NeoForge has already unloaded it. Nothing is lost and the next start is normal. It is a bug in Small Ships, and until a version fixes it, it can be ignored. Players get the same message in their own log when they join. They still get in and can play.

### Testing a build

`tools/test_server.sh` starts a server pack on a fresh world and checks that it comes up cleanly, as a quick test before a release:

```bash
tools/test_server.sh --accept-eula
```

It unzips `build/DragonsEdge-Server-<version>.zip` into `build/server-test`, installs NeoForge there (only the first run downloads it), waits for the server to start, checks that FTB Quests loaded every quest in the repository, stops the server and lists the errors in its log, with the known harmless ones marked. `--command "..."` runs a console command once the server is up, such as `locate structure towns_and_towers:wreckage_ocean`, and prints the answer. `--world DIR` starts from a copy of an existing world in place of a new one, to see that a world from an earlier version still opens. `--memory 6G` gives it less memory than the pack's 8 GB. `--accept-eula` is required, because the server only starts once the Minecraft EULA is accepted. It needs Java 21, Python 3, curl and unzip.

`tools/test_client.py` goes further and starts the real game on Linux, without a screen or an account, and joins that server with it:

```bash
tools/test_server.sh --accept-eula --keep
```

```bash
python3 tools/test_client.py --accept-eula
```

It follows the steps in `tools/client_test.txt`: open every chapter of the quest book, ride a dragon through two lessons, win a race, hang up the trophy, look into a dragon feeder, beat raiders on foot and from a dragon, fire a cannon, keep Dreadfall, bury a dinner, eat a floatberry, cook with the weather, finish a husk off with spikes and visit a sky track, and see that all of it counted. Then it checks that every default key arrived and that nothing crashed. The screenshots are in `build/client-test`; look through them, because a script cannot see a wrong texture. `--steps FILE` runs other steps. It needs Xvfb, xdotool and ImageMagick, and its first run downloads the game and all the mods. The client takes about 6 GB of memory on top of the server's; on a machine with 16 GB, give `test_server.sh` `--memory 5G` as well.

### Settings the pack ships

`server.properties` comes with a few values set; the server fills in the rest on first start.

| Setting | Value | Why |
|---|---|---|
| `allow-flight` | `true` | Riding a dragon looks like flying to the server. With this off, riders get kicked. |
| `view-distance` | `8` | Distant Horizons draws everything beyond this, so a short view distance costs nothing visually. |
| `simulation-distance` | `6` | Keeps tick cost down. |
| `spawn-protection` | `0` | Players wash ashore at spawn and need to build there. |
| `difficulty` | `normal` | Matches singleplayer. A vanilla server starts on easy. |
| `max-tick-time` | `-1` | Turns off the watchdog that stops the server when one tick takes over a minute, which can happen while new terrain generates. A server that really hangs then has to be restarted by hand. |

### Backups

Simple Backups saves the world as a zip every two hours while someone is online, in the `simplebackups` folder next to the world. It keeps the last six, up to 10 GB, and leaves out the Distant Horizons terrain database, which the server can generate again. An operator can make one at any time with `/simplebackups backup start`, or stop the schedule with `/simplebackups backup pause`. The settings are in `config/simplebackups-common.toml`.

To restore, stop the server, move the world folder aside and unzip a backup in its place.

### Bringing back a lost dragon

Draggle-Tail Utils keeps a copy of each tamed dragon, so one that has died or vanished can come back without restoring the whole world. An operator does it in the game, standing where the dragon should appear:

```
/draggletail restoreDragon <file>
```

Press Tab after `restoreDragon` to see the files. They are in `draggletail_dragon_backups` in the world folder and are named after the species, such as `gronckle_<id>.nbt`. The server log names the dragon and its file each time it saves one, so search the log for the dragon's name if there are several of a species.

- The copy is made when the owner right-clicks the dragon, at most once per twenty minutes of play, so the dragon comes back as it was the last time that happened. A dragon nobody has touched since 1.11.0 has no copy.
- The dragon comes back with its owner, name and training. If the old one is still alive somewhere there will be two, so make sure it is gone first.
- It has to be run by a player. The server console cannot.

### Race tracks

Super Simple Racing Rings' `/ssrr` commands work for every player, not only for operators, and the quest A Course of Your Own uses them. A player can change the start, the name and the time limit of any ring they stand in front of, on somebody else's course too. A track that has been won disappears with its prize; more of them turn up in land nobody has been to yet.

### Finding lag

spark is a profiler for when the server falls behind. As an operator, run `/spark profiler start`, play on for a few minutes, then run `/spark profiler stop`. spark answers with a link to a report that shows which mods and which parts of the world take the time. Attach that link when you report a lag problem. `/spark tps` and `/spark health` give a quick summary without a full profile.

<p align="right"><sub><a href="#top">Back to top ↑</a></sub></p>

<a name="distant-horizons"></a>
<img src="branding/server/dh.gif" alt="Distant Horizons" width="100%">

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

### Tuning it

| Your server | What to change |
|---|---|
| **Strong** (8 or more cores) | Raise `numberOfThreads` to 4 and `threadRunTimeRatio` to `0.75`. |
| **Weak or shared** | Set `generatorPlan = "DISABLED"`. Players still receive distant terrain for areas that have been visited, and nothing is generated ahead of them. |
| **No Distant Horizons at all** | Delete the Distant Horizons, Turbo for Distant Horizons and MapHorizons jars from `mods`. Clients keep working and build distant terrain only from chunks they load themselves. |

Distant Horizons logs a suggestion to use ZGC. On a server with 12 GB or more, replace the collector lines in `user_jvm_args.txt` (everything below the memory settings) with `-XX:+UseZGC -XX:+ZGenerational`; below that, keep the tuned default collector. Do not add `-XX:+DisableExplicitGC`, which many server guides suggest: Distant Horizons needs explicit collections to free the memory behind its buffers.

<p align="right"><sub><a href="#top">Back to top ↑</a></sub></p>

<a name="teams"></a>
<img src="branding/server/teams.gif" alt="Teams, claims and colonies" width="100%">

Three mods have their own idea of a group. The pack is set up so that one group covers all three.

> [!TIP]
> **The short version:** make one FTB Teams party for your whole group before anyone starts questing. Let one member found the colony, and make every member who builds an Officer in its town hall.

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

So keep other parties' claims out of your colony's border, and found colonies at least a few hundred blocks apart.

> [!NOTE]
> This was checked by reading the code, not by playing it on a live server. If workers stall near a claim edge, that is the first thing to look at.

### Smaller points

| Mod | On a server |
|---|---|
| **Lootr** | Every player gets their own loot in each structure chest, so nobody arrives to an empty tower. |
| **Waystones** | Shared: any player can activate and use a waystone that someone else placed. Only the player who placed it can rename or remove it. |
| **Corpse** | A dead player's items stay in a corpse that anyone can open, so a friend can bring your things back. Where that is a problem, set `only_owner = true` in `config/corpse-server.toml`. |
| **Simple Voice Chat** | Proximity-based. Players without a working microphone can still hear others. |

<p align="right"><sub><a href="#top">Back to top ↑</a></sub></p>

<a name="client-only"></a>
<img src="branding/server/left.gif" alt="Client-only mods" width="100%">

49 of the pack's mods are not on the server. All are client-only: rendering and shaders (Sodium, Iris, Entity Culling, ImmediatelyFast, Dynamic FPS and the entity texture mods), interface (FancyMenu, tooltips, Controlling, Catalogue, Configured), client utilities (Default Options, Crash Assistant), sound, and player animation mods. Shader packs and resource packs stay on the client too.

They are marked <sub><b>client only</b></sub> in the [mod list](MODS.md). The list the build script reads, with a reason for each mod, is [`server/client-only-mods.json`](server/client-only-mods.json).

Some mods that are mostly visual stay on the server because they have a server half: Distant Horizons, Xaero's Minimap and World Map, What Are They Up To, JEI and Jade.

<p align="right"><sub><a href="#top">Back to top ↑</a></sub></p>

<br>

<sub><em>How to Train Your Dragon</em> is a trademark of DreamWorks Animation. This is an unofficial fan project and is not affiliated with or endorsed by DreamWorks.</sub>

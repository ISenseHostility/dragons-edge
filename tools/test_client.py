#!/usr/bin/env python3
"""Start the real client on a virtual display, join the test server and take screenshots.

    tools/test_server.sh --accept-eula --keep          sets up build/server-test
    python3 tools/test_client.py --accept-eula         runs tools/client_test.txt against it
    python3 tools/test_client.py --accept-eula --steps FILE

The first run downloads Minecraft's client files from Mojang and the pack's mods from CurseForge
into build/client-cache; later runs only fetch what changed. The client plays as "Tester" without
an account, so it can only join this test server, which is set to offline mode in its own copy.

Everything the pack ships is used as it is, apart from what a machine without a graphics card
cannot keep up with: the shader and Distant Horizons are off and the view distance is short.
--shaders leaves the shader on.

A steps file has one step to a line, and "--steps -" reads them from standard input:

    server COMMAND     run a command on the server console (the player is an operator)
    book ID            open the quest book at a chapter or quest, for the player
    key KEY [N]        press a key, N times; names as xdotool has them, such as F6, e or Escape
    hold KEY SECONDS   hold a key down, or a mouse button: mouse3 to eat what is in the hand
    click BUTTON [N]   click a mouse button: 1 left, 3 right
    mine SECONDS [KEY] hold the attack button down, and KEY with it, such as w to walk along
    mouse X Y          move the pointer (in a menu)
    look DX DY         turn the view
    say TEXT           type a line into the chat
    wait SECONDS
    visit STRUCTURE    take the player, as a spectator, to the nearest structure of this kind
    await SELECTOR     wait until the server finds such an entity; fails after two minutes
    quest ID           save the world until the quest ID is complete in it; fails after 40 seconds
    expect TEXT        fail unless the server's log has TEXT since the last expect; waits up to 60 s
    shot NAME          save build/client-test/NAME.png

Exit status 0 means the client started and joined, every await, quest and expect was met, every default key in
defaultoptions/keybindings.txt arrived in the game, and nothing crashed. It needs Xvfb, xdotool,
ImageMagick, Java 21 and about 12 GB of memory, and only runs on Linux. The server takes as much
as its pack says, 8 GB, unless test_server.sh was given --memory: with 16 GB, give it --memory 5G.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "build" / "client-cache"
LAUNCHER = CACHE / "launcher"
GAME = ROOT / "build" / "client-test"
SERVER = ROOT / "build" / "server-test"
VERSIONS = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
ASSETS = "https://resources.download.minecraft.net"
MODS = "https://www.curseforge.com/api/v1/mods/{project}/files/{file}/download"
AGENT = {"User-Agent": "dragons-edge-tools"}
PLAYER = "Tester"
# Controls a mod only has in some cases, which the shipped defaults name to be on the safe side.
SOMETIMES = {"key.dhturbo.toggle", "key.dhturbo.clear_lods"}  # Turbo for Distant Horizons' demo mode
WIDTH, HEIGHT = 1600, 900


# ---------------------------------------------------------------- downloads
def fetch(url, path, sha1=None):
    if path.exists() and (sha1 is None or hashlib.sha1(path.read_bytes()).hexdigest() == sha1):
        return path
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120) as r:
                data = r.read()
            if sha1 and hashlib.sha1(data).hexdigest() != sha1:
                raise OSError("checksum does not match")
            break
        except OSError as e:
            if attempt == 3:
                sys.exit(f"could not download {url}: {e}")
            time.sleep(2 * (attempt + 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    part.rename(path)
    return path


def fetch_all(jobs):
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        return list(pool.map(lambda job: fetch(*job), jobs))


def allowed(library):
    result = "rules" not in library
    for rule in library.get("rules", []):
        if rule.get("os", {}).get("name", "linux") == "linux":
            result = rule["action"] == "allow"
    return result


def install_minecraft(minecraft, neoforge):
    """The vanilla client with its libraries and assets, and NeoForge on top."""
    versions = json.loads(fetch(VERSIONS, CACHE / "versions.json").read_text())["versions"]
    entry = next(v for v in versions if v["id"] == minecraft)
    folder = LAUNCHER / "versions" / minecraft
    vanilla = json.loads(fetch(entry["url"], folder / f"{minecraft}.json", entry["sha1"]).read_text())
    client = vanilla["downloads"]["client"]
    fetch(client["url"], folder / f"{minecraft}.jar", client["sha1"])

    index = vanilla["assetIndex"]
    objects = json.loads(fetch(index["url"], LAUNCHER / "assets" / "indexes" / f"{index['id']}.json", index["sha1"]).read_text())["objects"]
    # Music and other long sounds are most of the download and nothing here can hear them.
    wanted = {o["hash"] for n, o in objects.items() if not n.startswith("minecraft/sounds/") or o["size"] < 20000}
    jobs = [(f"{ASSETS}/{h[:2]}/{h}", LAUNCHER / "assets" / "objects" / h[:2] / h, h) for h in wanted]
    for library in vanilla["libraries"]:
        artifact = library["downloads"].get("artifact")
        if artifact and allowed(library):
            jobs.append((artifact["url"], LAUNCHER / "libraries" / artifact["path"], artifact["sha1"]))
    fetch_all(jobs)

    name = f"neoforge-{neoforge}"
    if not (LAUNCHER / "versions" / name / f"{name}.json").exists():
        print(f"Installing the NeoForge {neoforge} client into build/client-cache (first run only)")
        installer = fetch(f"https://maven.neoforged.net/releases/net/neoforged/neoforge/{neoforge}/{name}-installer.jar",
                          CACHE / f"{name}-installer.jar")
        (LAUNCHER / "launcher_profiles.json").write_text('{"profiles":{}}')
        with open(CACHE / "install.log", "w") as log:
            if subprocess.run(["java", "-jar", str(installer), "--installClient", str(LAUNCHER)], cwd=CACHE, stdout=log, stderr=log).returncode:
                sys.exit("the NeoForge installer failed: see build/client-cache/install.log")
    return vanilla, json.loads((LAUNCHER / "versions" / name / f"{name}.json").read_text())


def pack_files(manifest):
    """Every file in the manifest, kept by file id so an update only fetches what changed."""
    def one(entry):
        folder = CACHE / "files" / str(entry["fileID"])
        if folder.is_dir():
            for f in folder.iterdir():
                if not f.name.endswith(".part"):
                    return f
        url = MODS.format(project=entry["projectID"], file=entry["fileID"])
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120) as r:
                    name = urllib.parse.unquote(urllib.parse.urlparse(r.geturl()).path.rsplit("/", 1)[-1])
                    data = r.read()
                break
            except OSError as e:
                if attempt == 3:
                    sys.exit(f"could not download {url}: {e}")
                time.sleep(2 * (attempt + 1))
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (name + ".part")).write_bytes(data)
        return (folder / (name + ".part")).rename(folder / name)
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        return list(pool.map(one, manifest["files"]))


def mod_id(jar):
    with zipfile.ZipFile(jar) as z:
        if "META-INF/neoforge.mods.toml" not in z.namelist():
            return None
        found = re.search(r'modId\s*=\s*"([^"]+)"', z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace"))
        return found and found.group(1)


# ---------------------------------------------------------------- the two games
def offline_uuid(name):
    """The id a server in offline mode gives a player."""
    digest = bytearray(hashlib.md5(f"OfflinePlayer:{name}".encode()).digest())
    digest[6] = digest[6] & 0x0F | 0x30
    digest[8] = digest[8] & 0x3F | 0x80
    return digest.hex()


def replace_in(path, **values):
    """Set key=value or key:value lines, keeping the rest of the file."""
    text = path.read_text(encoding="utf-8")
    for key, value in values.items():
        key = key.replace("_", "-") if path.name == "server.properties" else key
        text, n = re.subn(rf"(?m)^(\s*{re.escape(key)}\s*[=:]\s*).*$", lambda m: m.group(1) + value, text)
        if not n:
            text += f"\n{key}{'=' if path.suffix == '.properties' else ':'}{value}\n"
    path.write_text(text, encoding="utf-8")


def make_game_folder(files, replacements, shaders):
    if GAME.exists():
        shutil.rmtree(GAME)
    shutil.copytree(ROOT / "overrides", GAME)
    swapped = {mod_id(jar): jar for jar in replacements}
    for folder in ("mods", "resourcepacks", "shaderpacks"):
        (GAME / folder).mkdir(exist_ok=True)
    for f in files:
        if f.suffix == ".jar":
            source = swapped.get(mod_id(f), f) if swapped else f
            os.symlink(source, GAME / "mods" / source.name)
        else:
            with zipfile.ZipFile(f) as z:
                shader = any(n.startswith("shaders/") for n in z.namelist())
            shutil.copy(f, GAME / ("shaderpacks" if shader else "resourcepacks") / f.name)
    replace_in(GAME / "config" / "defaultoptions" / "options.txt", renderDistance="4", simulationDistance="5", maxFps="20",
               pauseOnLostFocus="false", guiScale="2", soundCategory_master="0.0", tutorialStep="none", onboardAccessibility="false")
    if not shaders:
        replace_in(GAME / "config" / "iris.properties", enableShaders="false")
    dh = GAME / "config" / "DistantHorizons.toml"
    dh.write_text(re.sub(r"(?m)^(\s*quickEnableRendering\s*=\s*).*$", r"\1false", dh.read_text(encoding="utf-8")), encoding="utf-8")


def client_command(vanilla, neoforge, memory):
    libraries = LAUNCHER / "libraries"
    paths, seen = [], set()
    for library in neoforge["libraries"] + vanilla["libraries"]:
        if not allowed(library):
            continue
        parts = library["name"].split(":")
        key = tuple(parts[:2] + parts[3:])
        if key not in seen and library["downloads"].get("artifact"):
            seen.add(key)
            paths.append(str(libraries / library["downloads"]["artifact"]["path"]))
    # NeoForge expects the game's own jar under the name of its version, as the launcher does it.
    game = LAUNCHER / "versions" / neoforge["id"] / f"{neoforge['id']}.jar"
    if not game.exists():
        shutil.copy(LAUNCHER / "versions" / vanilla["id"] / f"{vanilla['id']}.jar", game)
    paths.append(str(game))
    natives = GAME / "natives"
    natives.mkdir(exist_ok=True)
    values = {
        "library_directory": libraries, "classpath_separator": ":", "version_name": neoforge["id"], "natives_directory": natives,
        "launcher_name": "dragons-edge-tools", "launcher_version": "1", "classpath": ":".join(paths),
        "auth_player_name": PLAYER, "game_directory": GAME, "assets_root": LAUNCHER / "assets", "assets_index_name": vanilla["assetIndex"]["id"],
        "auth_uuid": offline_uuid(PLAYER), "auth_access_token": "0", "clientid": "0", "auth_xuid": "0", "user_type": "legacy", "version_type": "release",
    }
    def fill(arguments):
        return [re.sub(r"\$\{(\w+)\}", lambda m: str(values[m.group(1)]), a) for a in arguments if isinstance(a, str)]
    return (["java", f"-Xmx{memory}"] + fill(neoforge["arguments"]["jvm"]) + fill(vanilla["arguments"]["jvm"]) + [neoforge["mainClass"]]
            + fill(vanilla["arguments"]["game"]) + fill(neoforge["arguments"]["game"])
            + ["--width", str(WIDTH), "--height", str(HEIGHT), "--quickPlayMultiplayer", "localhost"])


class Log:
    """Reads a log file as it grows."""
    def __init__(self, path):
        self.path, self.mark = path, 0

    def text(self):
        return self.path.read_text(encoding="utf-8", errors="replace") if self.path.exists() else ""

    def wait(self, pattern, seconds, process=None, since=0):
        end = time.time() + seconds
        while time.time() < end:
            found = re.compile(pattern).search(self.text(), since)
            if found:
                return found
            if process and process.poll() is not None:
                return None
            time.sleep(1)
        return None


def stop(process, seconds=60):
    if process and process.poll() is None:
        process.send_signal(signal.SIGTERM)
        try:
            process.wait(seconds)
        except subprocess.TimeoutExpired:
            process.kill()


class Run:
    def __init__(self, args):
        self.args, self.failures = args, []
        self.display = self.server = self.client = self.console = None
        self.server_log, self.client_log = Log(SERVER / "logs" / "latest.log"), Log(GAME / "logs" / "latest.log")
        self.env = dict(os.environ, DISPLAY=args.display)

    def fail(self, text):
        self.failures.append(text)
        print("  FAILED: " + text)

    def tool(self, *command):
        subprocess.run(command, env=self.env, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def running(self):
        """Whether both games are still up. Too little memory is the usual reason when one is not."""
        for name, process in (("server", self.server), ("client", self.client)):
            if process.poll() is not None:
                self.fail(f"the {name} stopped by itself, with exit status {process.returncode}")
                return False
        return True

    def command(self, text):
        self.console.write(text + "\n")
        self.console.flush()

    def start(self, command):
        self.display = subprocess.Popen(["Xvfb", self.args.display, "-screen", "0", f"{WIDTH}x{HEIGHT}x24", "+extension", "GLX"],
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        replace_in(SERVER / "server.properties", online_mode="false", view_distance="5", simulation_distance="5", enforce_secure_profile="false")
        self.server_log.path.unlink(missing_ok=True)
        self.server = subprocess.Popen(["sh", "run.sh", "nogui"], cwd=SERVER, stdin=subprocess.PIPE, text=True,
                                       stdout=open(SERVER / "console.out", "w"), stderr=subprocess.STDOUT)
        self.console = self.server.stdin
        # The client takes longer to start than the server, so both start together.
        self.client = subprocess.Popen(command, cwd=GAME, env=self.env, stdout=open(GAME / "client.out", "w"), stderr=subprocess.STDOUT)
        if not self.server_log.wait(r"Done \(", self.args.timeout, self.server):
            self.fail("the server did not start: see build/server-test/console.out")
            return False
        if not self.server_log.wait(rf"{PLAYER} joined the game", self.args.timeout, self.client):
            self.tool("import", "-window", "root", str(GAME / "not-joined.png"))
            self.fail("the client did not join: see build/client-test/client.out, logs/latest.log and not-joined.png")
            return False
        print("The client joined the server.")
        self.command(f"op {PLAYER}")
        time.sleep(self.args.settle)
        self.server_log.mark = len(self.server_log.text())
        return True

    def step(self, line):
        verb, _, rest = line.partition(" ")
        rest = rest.strip()
        words = rest.split()
        if verb == "server":
            self.command(rest)
        elif verb == "book":
            self.command(f"execute as {PLAYER} run ftbquests open_book {rest}")
            time.sleep(2)
        elif verb == "key":
            for _ in range(int(words[1]) if len(words) > 1 else 1):
                self.tool("xdotool", "key", "--delay", "150", words[0])
                time.sleep(0.3)
        elif verb == "hold":
            button = re.fullmatch(r"mouse(\d)", words[0])
            down, up, what = ("mousedown", "mouseup", button[1]) if button else ("keydown", "keyup", words[0])
            self.tool("xdotool", down, what)
            time.sleep(float(words[1]))
            self.tool("xdotool", up, what)
        elif verb == "click":
            for _ in range(int(words[1]) if len(words) > 1 else 1):
                self.tool("xdotool", "mousedown", words[0])
                time.sleep(0.15)
                self.tool("xdotool", "mouseup", words[0])
                time.sleep(0.35)
        elif verb == "mine":
            if len(words) > 1:
                self.tool("xdotool", "keydown", words[1])
                time.sleep(0.3)
            self.tool("xdotool", "mousedown", "1")
            time.sleep(float(words[0]))
            self.tool("xdotool", "mouseup", "1")
            if len(words) > 1:
                self.tool("xdotool", "keyup", words[1])
        elif verb == "mouse":
            self.tool("xdotool", "mousemove", *words)
        elif verb == "look":
            self.tool("xdotool", "mousemove_relative", "--", *words)
        elif verb == "say":
            self.tool("xdotool", "key", "t")
            time.sleep(1)
            self.tool("xdotool", "type", "--delay", "40", rest)
            self.tool("xdotool", "key", "Return")
        elif verb == "wait":
            time.sleep(float(rest))
        elif verb == "visit":
            since = len(self.server_log.text())
            self.command(f"execute at {PLAYER} run locate structure {rest}")
            found = self.server_log.wait(rf"The nearest {re.escape(rest)} is at \[(-?\d+), ~, (-?\d+)\]", 60, since=since)
            if found:
                self.command(f"gamemode spectator {PLAYER}")
                self.command(f"tp {PLAYER} {found[1]} 200 {found[2]}")
            else:
                self.fail(f"the server found no {rest}")
        elif verb == "await":
            since, end = len(self.server_log.text()), time.time() + 120
            found = None
            while not found and time.time() < end and self.running():
                self.command(f"execute if entity {rest}")
                found = self.server_log.wait(r"Test passed", 3, since=since)
            if not found:
                self.fail(f"no such entity: {rest}")
        elif verb == "quest":
            # The quest book's data is only on disk after a save.
            end, found = time.time() + 40, False
            while not found and time.time() < end and self.running():
                self.command("save-all")
                time.sleep(2)
                found = any(re.search(rf'(?ms)^\tcompleted: \{{[^}}]*\b{words[0]}\b', f.read_text(encoding="utf-8"))
                            for f in (SERVER / "world" / "ftbquests").glob("*.snbt"))
            if found:
                print(f"  ok: quest {words[0]} is complete")
            else:
                self.fail(f"not complete: quest {words[0]}")
        elif verb == "expect":
            found = self.server_log.wait(re.escape(rest), 60, since=self.server_log.mark)
            if found:
                self.server_log.mark = found.end()
                print(f"  ok: {rest}")
            else:
                self.fail(f"not in the server log: {rest}")
        elif verb == "shot":
            self.tool("import", "-window", "root", str(GAME / f"{rest}.png"))
        else:
            sys.exit(f"unknown step: {line}")
        if self.client.poll() is not None:
            self.fail(f"the client stopped at: {line}")
            return False
        return True

    def finish(self):
        stop(self.client)
        if self.server and self.server.poll() is None:
            try:
                self.command("stop")
                self.server.wait(120)
            except (subprocess.TimeoutExpired, BrokenPipeError):
                stop(self.server)
        stop(self.display)


def check_keys(run):
    """The keys the game ended up with, against the defaults the pack ships."""
    def keys(path):
        return dict(re.findall(r"(?m)^key_([^:]+):(\S+?)\r?$", path.read_text(encoding="utf-8")))
    wanted, got = keys(ROOT / "overrides" / "config" / "defaultoptions" / "keybindings.txt"), keys(GAME / "options.txt")
    wanted = {k: v for k, v in wanted.items() if k in got or k not in SOMETIMES}
    absent = sorted(k for k in wanted if k not in got)
    wrong = sorted(f"{k}: {got[k]}, not {v}" for k, v in wanted.items() if k in got and got[k] != v)
    print(f"Keys: {len(wanted) - len(absent) - len(wrong)} of {len(wanted)} defaults arrived in the game.")
    for k in wrong:
        run.fail("wrong key: " + k)
    for k in absent:
        run.fail("no such control in the game: " + k)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--accept-eula", action="store_true", help="accept the Minecraft EULA for the test copy")
    parser.add_argument("--steps", type=Path, default=ROOT / "tools" / "client_test.txt")
    parser.add_argument("--replace", type=Path, action="append", default=[], metavar="JAR",
                        help="use this jar for the mod it contains, to try a build that is not on CurseForge yet")
    parser.add_argument("--shaders", action="store_true", help="leave the shader on (very slow without a graphics card)")
    parser.add_argument("--memory", default="6G", help="for the client (default 6G)")
    parser.add_argument("--timeout", type=int, default=900, help="seconds to wait for each game to start")
    parser.add_argument("--settle", type=int, default=20, help="seconds between joining and the first step")
    parser.add_argument("--display", default=":77")
    args = parser.parse_args()
    if not args.accept_eula:
        sys.exit("This runs Minecraft, so it needs --accept-eula (https://aka.ms/MinecraftEULA).")
    for tool in ("Xvfb", "xdotool", "import", "java"):
        if not shutil.which(tool):
            sys.exit(f"{tool} is not installed")
    if not (SERVER / "run.sh").exists():
        sys.exit("no test server: run tools/test_server.sh --accept-eula --keep first")

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    vanilla, neoforge = install_minecraft(manifest["minecraft"]["version"], manifest["minecraft"]["modLoaders"][0]["id"].split("-", 1)[1])
    make_game_folder(pack_files(manifest), [j.resolve() for j in args.replace], args.shaders)
    for jar in args.replace:
        for old in (SERVER / "mods").glob("*.jar"):
            if mod_id(old) == mod_id(jar):
                old.unlink()
        shutil.copy(jar, SERVER / "mods")

    run = Run(args)
    try:
        if run.start(client_command(vanilla, neoforge, args.memory)):
            # Read a line at a time, so steps can be typed while the game runs.
            for line in sys.stdin if str(args.steps) == "-" else args.steps.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and not (run.running() and run.step(line)):
                    break
    finally:
        run.finish()
    if (GAME / "options.txt").exists():
        check_keys(run)
    for report in sorted((GAME / "crash-reports").glob("*.txt")) if (GAME / "crash-reports").is_dir() else []:
        run.fail(f"crash report: build/client-test/crash-reports/{report.name}")
    print("Screenshots: " + (", ".join(sorted(p.name for p in GAME.glob("*.png"))) or "none") + " in build/client-test")
    if run.failures:
        sys.exit(f"{len(run.failures)} problems")
    print("The client test passed.")


if __name__ == "__main__":
    main()

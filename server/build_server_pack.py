#!/usr/bin/env python3
"""Build the Dragon's Edge server pack.

The pack is the mod list from manifest.json without the client-only mods in
server/client-only-mods.json, plus overrides/config and server/overrides.

Mod jars come from one of two places:

  --mods-dir DIR   the mods folder of an installed copy of the pack
                   (CurseForge app: right-click the profile, Open Folder)
  --download       fetch each file from CurseForge

Only the Python standard library is needed.
"""
import argparse
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOWNLOAD_URL = "https://www.curseforge.com/api/v1/mods/{project}/files/{file}/download"
# Client-only folders under overrides/config that a server never reads.
SKIP_CONFIG = {"fancymenu", "justzoom", "konkrete", "euphoria_patcher", "sound_physics_remastered", "sounds",
               "defaultoptions", "crash_assistant"}

README = """Dragon's Edge {version} server pack
Minecraft {minecraft}, NeoForge {neoforge}, Java 21

1. Download the NeoForge {neoforge} installer from https://neoforged.net and run,
   in this folder:
       java -jar neoforge-{neoforge}-installer.jar --installServer
2. Start the server once with run.sh (Linux, macOS) or run.bat (Windows).
   It stops and asks you to accept the Minecraft EULA: set eula=true in eula.txt.
3. Start it again. Players join with the Dragon's Edge {version} client pack.

Open TCP port 25565 for the game and UDP port 24454 for Simple Voice Chat.
Memory is set in user_jvm_args.txt. Full notes: SERVER.md in the pack repository.
"""


def mod_ids(jar):
    """Mod ids declared by a jar: NeoForge metadata first, Fabric as a fallback."""
    try:
        with zipfile.ZipFile(jar) as z:
            names = set(z.namelist())
            if "META-INF/neoforge.mods.toml" in names:
                text = z.read("META-INF/neoforge.mods.toml").decode("utf-8", "replace")
                head = text.split("[[dependencies")[0]
                return re.findall(r'modId\s*=\s*"([^"]+)"', head)
            if "fabric.mod.json" in names:
                return [json.loads(z.read("fabric.mod.json"))["id"]]
    except (zipfile.BadZipFile, KeyError, ValueError):
        pass
    return []


def copy_from_dir(mods_dir, dest, client_only):
    kept, dropped, seen = 0, [], set()
    for jar in sorted(mods_dir.glob("*.jar")):
        ids = mod_ids(jar)
        seen.update(ids)
        if any(i in client_only for i in ids):
            dropped.append(jar.name)
            continue
        shutil.copy2(jar, dest / jar.name)
        kept += 1
    missing = sorted(set(client_only) - seen)
    if missing:
        print("  note: listed as client-only but not in the mods folder: " + ", ".join(missing), file=sys.stderr)
    return kept, dropped


def download(manifest, dest, client_only_projects):
    kept, dropped = 0, []
    opener = urllib.request.build_opener()
    opener.addheaders = [("User-Agent", "modpack-server-builder")]
    for entry in manifest["files"]:
        if entry["projectID"] in client_only_projects:
            dropped.append(str(entry["projectID"]))
            continue
        if not entry.get("required", True):
            continue  # switched off in the client pack
        url = DOWNLOAD_URL.format(project=entry["projectID"], file=entry["fileID"])
        with opener.open(url, timeout=120) as resp:
            name = urllib.parse.unquote(urllib.parse.urlparse(resp.geturl()).path.rsplit("/", 1)[-1])
            if not name.endswith(".jar"):
                continue  # resource packs and shaders
            with open(dest / name, "wb") as out:
                shutil.copyfileobj(resp, out)
        kept += 1
        print(f"  {kept:3d} {name}")
    return kept, dropped


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--mods-dir", type=Path, help="mods folder of an installed copy of the pack")
    src.add_argument("--download", action="store_true", help="download the mods from CurseForge")
    ap.add_argument("--out", type=Path, default=ROOT / "build", help="output folder (default: build/)")
    args = ap.parse_args()

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    listed = json.loads((ROOT / "server" / "client-only-mods.json").read_text(encoding="utf-8"))["mods"]
    version = manifest["version"]
    minecraft = manifest["minecraft"]["version"]
    neoforge = manifest["minecraft"]["modLoaders"][0]["id"].split("-", 1)[1]

    name = f"DragonsEdge-Server-{version}"
    stage = args.out / name
    if stage.exists():
        shutil.rmtree(stage)
    (stage / "mods").mkdir(parents=True)

    if args.mods_dir:
        if not args.mods_dir.is_dir():
            sys.exit(f"not a folder: {args.mods_dir}")
        kept, dropped = copy_from_dir(args.mods_dir, stage / "mods", {m["modId"] for m in listed})
    else:
        kept, dropped = download(manifest, stage / "mods", {m["projectID"] for m in listed})

    shutil.copytree(ROOT / "overrides" / "config", stage / "config",
                    ignore=lambda d, names: SKIP_CONFIG & set(names) if Path(d) == ROOT / "overrides" / "config" else ())
    shutil.copytree(ROOT / "server" / "overrides", stage, dirs_exist_ok=True)
    (stage / "README.txt").write_text(README.format(version=version, minecraft=minecraft, neoforge=neoforge), encoding="utf-8")

    archive = shutil.make_archive(str(args.out / name), "zip", root_dir=args.out, base_dir=name)
    print(f"{kept} mods kept, {len(dropped)} left out")
    print(archive)


if __name__ == "__main__":
    main()

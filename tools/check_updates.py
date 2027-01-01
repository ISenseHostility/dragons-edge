#!/usr/bin/env python3
"""List the mods in manifest.json that have a newer file for Minecraft 1.21.1 on NeoForge.

    python3 tools/check_updates.py          check every mod in the manifest
    python3 tools/check_updates.py --deps   also download each update and print what it requires

It reads each project's files from api.cfwidget.com, a public mirror of CurseForge's file
lists, and sorts what it finds into four groups:

  Release updates    a newer release file. These are normally safe to take.
  Beta updates       a newer beta or alpha of a mod the pack already runs as a beta or alpha.
  Held               a newer beta or alpha where the pack runs a release. Taking it would swap a
                     release for a test build, so these stay out unless one fixes something.
  Other names        a newer file whose name starts differently from the one the pack has. The mod
                     may have been renamed, as SuperMartijn642's Config Lib became Papyrus Config
                     Library, or the project holds a second mod. Look before taking one.

Mods under left_out in tools/modlist.json are listed with their newest file, to see whether a
release has come out since they were left out.

--deps downloads each update in the first two groups and prints the mods it requires and the
versions it accepts. An update can need a newer version of another mod than the pack has: the
MineColonies addons, for example, sometimes need a MineColonies snapshot. Compare the ranges
with the versions in the pack before updating.

To update a mod, put the new file id in manifest.json. If tools/modlist.json records a file for
that mod, put the new id and name there as well; python3 tools/build_modlist.py --check says
what else depends on it.
"""
import argparse
import concurrent.futures
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENT = {"User-Agent": "dragons-edge-tools"}
LOADERS = {"NeoForge", "Forge", "Fabric", "Quilt"}
SKIP = re.compile(r"(-sources|-source|-api|-javadoc)\.jar$", re.I)


def get(url, attempts=4):
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                if r.status == 202:  # cfwidget is still fetching this project; ask again shortly
                    raise urllib.error.URLError("queued")
                return r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == attempts - 1:
                raise
            time.sleep(3 * (attempt + 1))


def files_of(project_id):
    return json.loads(get(f"https://api.cfwidget.com/{project_id}"))


def fits(f):
    """A file for 1.21.1 that runs on NeoForge: either marked NeoForge, or marked with no loader at all
    (resource packs and shaders)."""
    v = set(f.get("versions", []))
    return "1.21.1" in v and ("NeoForge" in v or not v & LOADERS) and not SKIP.search(f["name"])


def stem(name):
    """What a file name starts with, without the version, the game and the loader: supermartijn642configlib."""
    words = re.split(r"[^a-z0-9]+|(?<=[a-z])(?=\d+\.)", re.sub(r"\.(jar|zip)$", "", name.lower()))
    out = []
    for word in words:
        if re.match(r"(v|mc|r|b)?\d+$|(neo)?forge|neo$|fabric|quilt|merged|universal|all$|common$|release$|beta$|alpha$|mc$|mod$", word):
            if out and re.match(r"(v|mc|r|b)?\d+$", word):
                break
            continue
        out.append(word)
    return "".join(out)


def newest(files, like=None):
    """The newest file that fits; with like, only among files whose name starts the same way."""
    candidates = [f for f in files if fits(f) and (like is None or stem(f["name"]) == stem(like))]
    return max(candidates, key=lambda f: f["uploaded_at"]) if candidates else None


def requirements(f):
    """The required dependencies in a file's neoforge.mods.toml, as (modId, versionRange)."""
    url = f"https://mediafilez.forgecdn.net/files/{f['id'] // 1000}/{f['id'] % 1000}/{f['name']}"
    with zipfile.ZipFile(io.BytesIO(get(url))) as z:
        name = next((n for n in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml") if n in z.namelist()), None)
        if not name:
            return []
        toml = z.read(name).decode("utf-8", "replace")
    out = []
    for block in re.split(r"\n\s*\[\[dependencies\.[^\]]*\]\]", toml)[1:]:
        mod = re.search(r'modId\s*=\s*"([^"]+)"', block)
        rng = re.search(r'versionRange\s*=\s*"([^"]*)"', block)
        kind = re.search(r'type\s*=\s*"([^"]+)"', block)
        mandatory = re.search(r"mandatory\s*=\s*(true|false)", block)
        required = (kind.group(1).lower() == "required") if kind else (mandatory and mandatory.group(1) == "true")
        if mod and required and mod.group(1) not in ("minecraft", "neoforge", "forge"):
            out.append((mod.group(1), rng.group(1) if rng else "*"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deps", action="store_true", help="download each update and print the mods it requires")
    args = ap.parse_args()

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / "tools" / "modlist.json").read_text(encoding="utf-8"))
    names = {m["projectID"]: m["name"] for m in data["mods"] + data.get("left_out", [])}
    wanted = [(f["projectID"], f["fileID"]) for f in manifest["files"]]
    wanted += [(m["projectID"], None) for m in data.get("left_out", [])]

    def look(item):
        pid, fid = item
        try:
            return pid, fid, files_of(pid), None
        except Exception as e:  # report and go on with the rest
            return pid, fid, None, e

    groups = {"Release updates": [], "Beta updates": [], "Held": [], "Other names": []}
    left_out, failed = [], []
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for pid, fid, project, err in pool.map(look, wanted):
            name = names.get(pid, str(pid))
            if err or not project or "files" not in project:
                failed.append(f"{name} ({pid}): {err or project.get('error', 'no file list')}")
                continue
            latest = newest(project["files"])
            if fid is None:
                left_out.append((name, latest))
                continue
            current = next((f for f in project["files"] if f["id"] == fid), None)
            if current and latest and latest["uploaded_at"] > current["uploaded_at"] and stem(latest["name"]) != stem(current["name"]):
                groups["Other names"].append((name, current, latest))
                latest = newest(project["files"], current["name"])
            if not latest or latest["id"] == fid or (current and latest["uploaded_at"] <= current["uploaded_at"]):
                continue
            was = current["type"] if current else "unknown"
            if latest["type"] == "release":
                group = "Release updates"
            elif was in ("beta", "alpha"):
                group = "Beta updates"
            else:
                group = "Held"
            groups[group].append((name, current, latest))

    for title, rows in groups.items():
        print(f"\n{title} ({len(rows)})")
        for name, current, latest in sorted(rows, key=lambda r: r[0].lower()):
            was = f"{current['name']} ({current['type']})" if current else "a file cfwidget does not list"
            print(f"  {name}: {was} -> {latest['name']} ({latest['type']}, {latest['uploaded_at'][:10]}, file {latest['id']})")
            if args.deps and title in ("Release updates", "Beta updates"):
                try:
                    for mod, rng in requirements(latest):
                        print(f"      needs {mod} {rng}")
                except Exception as e:
                    print(f"      could not read its requirements: {e}")
    if left_out:
        print(f"\nLeft out ({len(left_out)})")
        for name, latest in left_out:
            print(f"  {name}: newest is {latest['name']} ({latest['type']}, {latest['uploaded_at'][:10]})"
                  if latest else f"  {name}: no file for 1.21.1 on NeoForge")
    if failed:
        print(f"\nCould not check ({len(failed)})")
        for line in failed:
            print("  " + line)
        sys.exit(1)


if __name__ == "__main__":
    main()

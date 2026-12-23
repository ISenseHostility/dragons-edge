#!/usr/bin/env python3
"""Build everything a release needs, in build/:

  DragonsEdge-<version>.zip         the pack, to import into CurseForge or upload there
  DragonsEdge-Server-<version>.zip  the server pack
  CHANGELOG-<version>.md            this version's part of CHANGELOG.md

The version is the one in manifest.json. The pack is built from the last commit, so
commit first. Mod jars for the server pack come from CurseForge (--download) or from
an installed copy of the pack (--mods-dir), as in server/build_server_pack.py.

  python3 tools/build_release.py --download

.github/workflows/release.yml runs this and puts the result in a draft release.
"""
import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
# What CurseForge imports. The rest of the repository is for building and reading.
PACK_FILES = ["manifest.json", "modlist.html", "overrides", "profileImage"]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def changelog(version):
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    found = re.search(rf"(?ms)^## {re.escape(version)}\b.*?(?=^## |\Z)", text)
    if not found:
        sys.exit(f"CHANGELOG.md has no part called \"## {version}\".")
    return found[0].rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--download", action="store_true", help="download the server's mods from CurseForge")
    src.add_argument("--mods-dir", type=Path, help="mods folder of an installed copy of the pack")
    args = ap.parse_args()

    changed = git("status", "--porcelain", "--", *PACK_FILES, "server", "CHANGELOG.md").strip()
    if changed:
        sys.exit("Commit these first, or they would be missing from the pack:\n" + changed)
    version = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))["version"]
    BUILD.mkdir(exist_ok=True)
    notes, pack = BUILD / f"CHANGELOG-{version}.md", BUILD / f"DragonsEdge-{version}.zip"
    server = BUILD / f"DragonsEdge-Server-{version}.zip"
    notes.write_text(changelog(version), encoding="utf-8")
    git("archive", "--format=zip", "-o", str(pack), "HEAD", *PACK_FILES)

    mods = ["--download"] if args.download else ["--mods-dir", str(args.mods_dir)]
    if subprocess.run([sys.executable, str(ROOT / "server" / "build_server_pack.py"), *mods, "--out", str(BUILD)]).returncode:
        sys.exit("The server pack was not built: see above.")

    for path in (pack, server):
        with zipfile.ZipFile(path) as z:
            if z.testzip():
                sys.exit(f"{path.name} is damaged.")
    with zipfile.ZipFile(pack) as z:
        if json.loads(z.read("manifest.json"))["version"] != version:
            sys.exit(f"{pack.name} holds another version.")
    print(f"\nReady for release {version}:")
    for path in (pack, server, notes):
        print(f"  {path.relative_to(ROOT)}  ({path.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()

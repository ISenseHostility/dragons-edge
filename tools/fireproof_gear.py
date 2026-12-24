#!/usr/bin/env python3
"""Let Fireproof Scalemail make gear fireproof at a smithing table, as netherite is.

Book of Dragons' Fireproof Scalemail (eight dragon scales around a slime ball)
has no use of its own. This script writes one smithing recipe for each piece of
gear in the pack: the gear goes in the base slot, Fireproof Scalemail in the
addition slot, and the template slot stays empty. Out comes the same item with
everything on it kept (enchantments, damage, name, trim), made fire resistant
like netherite, so it survives fire and lava when dropped, and with a gold
"Fireproof" line in its tooltip. Gear that is fireproof already is not taken.

Gear is every item in the vanilla tag minecraft:enchantable/durability, which
holds armour, weapons and tools; mods add their own to it. Items that are fire
resistant already (netherite, and the few in ALREADY_FIREPROOF) are left out, and
so is gear that nobody can get, which the pack's datapack hides from the recipe
viewer with the item tag c:hidden_from_recipe_viewers.

It also writes the item tag dragonsedge:fireproofable, listing the same gear.
The advancement dragonsedge:fireproof_gear, for the quest Proof Against Fire in
The Book of Dragons, asks for an item in that tag that is fire resistant.

The script reads the tags from the jars, so run it again after adding, removing
or updating mods. It records the files it was run for in tools/jar_checks.json,
and tools/build_modlist.py --check fails when manifest.json has moved on:

    python3 tools/fireproof_gear.py --mods DIR --minecraft JAR

DIR is a folder of the pack's mod jars, such as the mods folder of the server
pack that server/build_server_pack.py builds. JAR is the Minecraft 1.21.1 jar,
which holds the vanilla tags: versions/1.21.1/1.21.1.jar in a launcher, or
libraries/net/minecraft/server/1.21.1-*/server-1.21.1-*-extra.jar in a server
with NeoForge installed.
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

import jar_checks

ROOT = Path(__file__).resolve().parent.parent
PACKS = ROOT / "overrides" / "config" / "openloader" / "packs"
DATA = PACKS / "dragons_edge" / "data" / "dragonsedge"
RECIPES = DATA / "recipe" / "fireproof"
TAG = DATA / "tags" / "item" / "fireproofable.json"
GEAR = "minecraft:enchantable/durability"
HIDDEN = "c:hidden_from_recipe_viewers"
SCALEMAIL = "bookofdragons:fireproof_scalemail"
FIRE_RESISTANT = "minecraft:fire_resistant"
LORE = json.dumps({"color": "gold", "italic": False, "text": "Fireproof"}, separators=(",", ":"))

# Gear in the tag that is fire resistant already, apart from netherite gear,
# which is found by its name. Checked in game against each item's components.
ALREADY_FIREPROOF = {
    "friendsandfoes:wildfire_crown",
}


class Tags:
    """Item tags and item models from a set of jars and datapacks, merged as the game loads them."""

    def __init__(self):
        self.tags = {}
        self.models = set()

    def add(self, ns, path, data):
        key = f"{ns}:{path}"
        if data.get("replace"):
            self.tags[key] = []
        self.tags.setdefault(key, []).extend(data.get("values", []))

    def read_jar(self, path):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                m = re.fullmatch(r"data/([^/]+)/tags/item/(.+)\.json", name)
                if m:
                    self.add(m[1], m[2], json.loads(z.read(name)))
                m = re.fullmatch(r"assets/([^/]+)/models/item/(.+)\.json", name)
                if m:
                    self.models.add(f"{m[1]}:{m[2]}")

    def read_datapack(self, data_dir):
        for f in sorted(data_dir.glob("*/tags/item/**/*.json")):
            rel = f.relative_to(data_dir).parts
            self.add(rel[0], "/".join(rel[3:])[:-5], json.loads(f.read_text(encoding="utf-8")))

    def exists(self, item):
        # Vanilla items are all there; a mod's item is there if its jar has a model for it.
        return item.startswith("minecraft:") or item in self.models

    def resolve(self, tag, seen=None):
        seen = set() if seen is None else seen
        items = []
        for entry in self.tags.get(tag, []):
            ident = entry["id"] if isinstance(entry, dict) else entry
            if ident.startswith("#"):
                if ident[1:] not in seen:
                    seen.add(ident[1:])
                    items += self.resolve(ident[1:], seen)
            elif self.exists(ident):
                items.append(ident)
        return items


def recipe(item):
    data = {}
    if not item.startswith("minecraft:"):
        data["neoforge:conditions"] = [{"type": "neoforge:item_exists", "item": item}]
    data.update({
        "type": "minecraft:smithing_transform",
        "template": [],
        # The item, unless it is fireproof already.
        "base": {
            "type": "neoforge:difference",
            "base": {"item": item},
            "subtracted": {"type": "neoforge:components", "items": item, "components": {FIRE_RESISTANT: {}}},
        },
        "addition": {"item": SCALEMAIL},
        "result": {"count": 1, "id": item, "components": {FIRE_RESISTANT: {}, "minecraft:lore": [LORE]}},
    })
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mods", required=True, type=Path, help="folder of the pack's mod jars")
    ap.add_argument("--minecraft", required=True, type=Path, help="the Minecraft 1.21.1 jar, for the vanilla tags")
    args = ap.parse_args()

    tags = Tags()
    tags.read_jar(args.minecraft)
    jars = sorted(args.mods.glob("*.jar"))
    if not jars:
        sys.exit(f"{args.mods}: no jars")
    for jar in jars:
        tags.read_jar(jar)
    for pack in sorted(PACKS.iterdir()):
        if (pack / "data").is_dir():
            tags.read_datapack(pack / "data")

    hidden = set(tags.resolve(HIDDEN))
    gear = sorted({i for i in tags.resolve(GEAR)
                   if "netherite" not in i.split(":")[1] and i not in ALREADY_FIREPROOF and i not in hidden})
    if not any(i.startswith("minecraft:") for i in gear):
        sys.exit(f"{args.minecraft}: no vanilla gear found; is this the Minecraft 1.21.1 jar?")

    RECIPES.mkdir(parents=True, exist_ok=True)
    wanted = set()
    for item in gear:
        ns, path = item.split(":")
        out = RECIPES / ns / f"{path}.json"
        wanted.add(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(recipe(item), indent=2) + "\n", encoding="utf-8")
    for old in RECIPES.rglob("*.json"):
        if old not in wanted:
            old.unlink()
            print(f"Removed {old.relative_to(ROOT)}")
    for folder in sorted(RECIPES.iterdir()):
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()

    TAG.parent.mkdir(parents=True, exist_ok=True)
    TAG.write_text(json.dumps({"values": [{"id": i, "required": False} for i in gear]}, indent=2) + "\n",
                   encoding="utf-8")

    by_ns = {}
    for item in gear:
        by_ns[item.split(":")[0]] = by_ns.get(item.split(":")[0], 0) + 1
    print(f"Wrote {len(gear)} fireproofing recipes: " + ", ".join(f"{n} {ns}" for ns, n in sorted(by_ns.items())))
    print(f"Wrote {TAG.relative_to(ROOT)}")
    jar_checks.record("fireproofing")


if __name__ == "__main__":
    main()

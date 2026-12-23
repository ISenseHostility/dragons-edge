#!/usr/bin/env python3
"""Look for items a player has no way to get.

    python3 tools/check_sources.py --mods DIR --game JAR JAR

An item counts as obtainable when a loot table, a trade or a recipe gives it.
A recipe only counts when each of its ingredients can be got too, so gear made
of a metal that no mod in the pack supplies is found, and so is whatever is
made from that gear. A block that drops itself counts when the world is made
with it, as part of a tree, a plant or a structure. The pack's own datapack is
read on top of the mods.

Mods also hand out items from their code, which this cannot see. Those, and
items the pack leaves unobtainable on purpose, are listed with the reason in
tools/no_source.json. The script fails when it finds an item that is not listed
there, and names listed items that have a source by now. Items hidden from the
recipe viewer with the item tag c:hidden_from_recipe_viewers are not looked at.

DIR is a folder with the client's mod jars, such as the mods folder of an
installed copy of the pack. The two JARs are Minecraft's (see
tools/fireproof_gear.py) and NeoForge's, which defines the common tags:
libraries/net/neoforged/neoforge/VERSION/neoforge-VERSION-universal.jar in a
launcher or server with NeoForge installed. The script records the files it was run for in
tools/jar_checks.json, and tools/build_modlist.py --check fails when
manifest.json has moved on from them.
"""
import argparse
import fnmatch
import gzip
import io
import json
import re
import sys
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

import jar_checks

ROOT = Path(__file__).resolve().parent.parent
PACKS = ROOT / "overrides" / "config" / "openloader" / "packs"
LISTED = ROOT / "tools" / "no_source.json"
HIDDEN = "c:hidden_from_recipe_viewers"

ID = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
# What a recipe takes, as opposed to what it gives.
TAKES = {"ingredients", "ingredient", "key", "base", "addition", "input", "inputs", "container"}
# Parts of a recipe or table that name items without giving them.
SKIP = TAKES | {"conditions", "neoforge:conditions", "fabric:load_conditions", "pattern", "template", "predicate", "terms", "tool",
                "advancement", "random_sequence", "category", "group", "function", "condition", "type"}


def load(data):
    try:
        return json.loads(data.decode("utf-8", "replace"), strict=False)
    except ValueError:
        return None


def named(value):
    """Every item id a loot table or recipe result names, and with a # every item tag."""
    if isinstance(value, dict):
        if value.get("type") in ("tag", "minecraft:tag") and isinstance(value.get("name"), str):
            yield "#" + value["name"]
            return
        for k, v in value.items():
            if k not in SKIP:
                yield from named(v)
    elif isinstance(value, list):
        for v in value:
            yield from named(v)
    elif isinstance(value, str) and ID.fullmatch(value):
        yield value


class Pack:
    def __init__(self):
        self.files, self.names, self.models, self.mods, self.placed = {}, {}, set(), set(), set()

    def add(self, name, read):
        """Later files replace earlier ones, except tags, which are merged."""
        parts = name.split("/")
        if name.startswith("data/") and name.endswith(".json") and len(parts) > 3:
            if parts[2] == "tags":
                if parts[3] == "item":
                    self.files.setdefault(name, []).append(read())
            else:
                self.files[name] = [read()]
        elif name.startswith("data/") and name.endswith(".nbt"):
            try:
                blocks = gzip.decompress(read())
            except (OSError, EOFError, zlib.error):
                return
            # The names in a structure's list of blocks: a string tag called Name, its length, and the id.
            self.placed.update(m.decode() for m in re.findall(rb"\x08\x00\x04Name\x00.([a-z0-9_.-]+:[a-z0-9_./-]+)", blocks, re.DOTALL))
        elif re.fullmatch(r"assets/[^/]+/lang/en_us\.json", name):
            for key, text in (load(read()) or {}).items():
                found = re.fullmatch(r"(?:item|block)\.([a-z0-9_-]+)\.([a-z0-9_/-]+)", key)
                if found:
                    self.names[f"{found.group(1)}:{found.group(2)}"] = text
        elif name.startswith("assets/") and "/models/item/" in name and name.endswith(".json"):
            self.models.add(f"{parts[1]}:{name.split('/models/item/', 1)[1][:-5]}")

    def read_jar(self, data):
        with zipfile.ZipFile(data) as z:
            for n in z.namelist():
                if n == "META-INF/neoforge.mods.toml":
                    self.mods.update(re.findall(r'(?m)^\s*modId\s*=\s*"([^"]+)"', z.read(n).decode("utf-8", "replace")))
                elif n.startswith("META-INF/jarjar/") and n.endswith(".jar"):
                    self.read_jar(io.BytesIO(z.read(n)))
                else:
                    self.add(n, lambda n=n: z.read(n))

    def allowed(self, recipe):
        """Whether the load conditions of a file are met, as far as they are about installed mods."""
        def holds(c):
            kind = str(c.get("type", "")).split(":")[-1]
            if kind == "mod_loaded":
                return c.get("modid") in self.mods
            if kind == "not":
                return not holds(c.get("value", {}))
            if kind in ("and", "or"):
                values = [holds(v) for v in c.get("values", c.get("terms", []))]
                return all(values) if kind == "and" else any(values)
            if kind == "false":
                return False
            if kind == "tag_empty":
                return not self.tag(str(c.get("tag")))
            if kind == "item_exists":
                return self.exists(str(c.get("item")))
            return True
        return all(holds(c) for c in recipe.get("neoforge:conditions", []) if isinstance(c, dict))

    def exists(self, item):
        return item.startswith("minecraft:") or item in self.models

    def tag(self, tag, seen=()):
        space, _, path = tag.rpartition(":")
        out = set()
        for data in self.files.get(f"data/{space or 'minecraft'}/tags/item/{path}.json", []):
            for value in (load(data) or {}).get("values", []):
                value = value["id"] if isinstance(value, dict) else value
                if value.startswith("#"):
                    if value[1:] not in seen:
                        out |= self.tag(value[1:], (*seen, tag))
                elif self.exists(value):
                    out.add(value)
        return out

    def choices(self, value):
        """The needs of an ingredient list: for each slot, the set of items that fill it. None if unclear."""
        if isinstance(value, str):
            return [self.tag(value[1:]) if value.startswith("#") else {value} if self.exists(value) else set()]
        if isinstance(value, list):
            return [set().union(*(s for v in value for s in self.choices(v)))] if value else []
        if isinstance(value, dict):
            if isinstance(value.get("item"), str):
                return self.choices(value["item"])
            if isinstance(value.get("tag"), str):
                return [self.tag(value["tag"])]
            if "base" in value:  # neoforge:difference
                return self.choices(value["base"])
            if isinstance(value.get("children"), list):  # neoforge:compound and neoforge:intersection
                return self.choices(value["children"])
            if isinstance(value.get("items"), (str, list)):  # neoforge:components
                return self.choices(value["items"])
        return []

    def needs(self, recipe):
        out = []
        for k in TAKES & recipe.keys():
            value = recipe[k]
            if k == "key" and isinstance(value, dict):
                pattern = "".join(recipe.get("pattern", []))
                out += [s for symbol, v in value.items() if symbol in pattern for s in self.choices(v)]
            elif isinstance(value, list):
                out += [s for v in value for s in self.choices(v)]
            else:
                out += self.choices(value)
        return out


def find(pack, known):
    """Items with no source: those nothing gives, and those that can only be made from them."""
    given, recipes, own_drops, placed = set(), defaultdict(list), set(), set(pack.placed)
    for name, datas in pack.files.items():
        space, kind = name.split("/")[1:3]
        if kind == "worldgen":
            placed.update(m.decode() for m in re.findall(rb'"([a-z0-9_.-]+:[a-z0-9_./-]+)"', datas[-1]))
        # loot_tables and recipes are the names of older versions, which 1.21.1 does not read.
        if kind in ("tags", "advancement", "worldgen", "damage_type", "neoforge", "loot_tables", "recipes"):
            continue
        content = load(datas[-1])
        if not isinstance(content, (dict, list)):
            continue
        if kind == "recipe" and isinstance(content, dict):
            if content.get("type") == "chipped:workbench":
                # Any block in one of these tags can be cut into any other.
                for need in content.get("ingredients", []):
                    given |= pack.tag(str(need.get("tag")))
            elif pack.allowed(content):
                needs = pack.needs(content)
                for item in named({k: v for k, v in content.items() if k in ("result", "results", "output", "outputs", "drops")}):
                    recipes[item].append(needs)
        else:
            own = "/".join(name.split("/")[4:])[:-5] if "/loot_table/blocks/" in name else None
            for item in named(content):
                # A block that drops itself still has to come from somewhere.
                if item.startswith("#"):
                    given |= pack.tag(item[1:])
                else:
                    (own_drops if item == f"{space}:{own}" else given).add(item)
    given |= own_drops & placed
    items = {i for i in pack.names.keys() | recipes.keys() if i in pack.models}
    # Start from what is given and add what can be made from it, so that two items
    # which are only made from each other do not count as each other's source.
    have = {i for i in items if i in given or known(i)}
    while True:
        more = {i for i in recipes.keys() - have
                if any(all(any(o in have or o.startswith("minecraft:") for o in slot) for slot in needs) for needs in recipes[i])}
        if not more:
            return items, items - have, given, recipes
        have |= more


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mods", type=Path, required=True)
    parser.add_argument("--game", type=Path, nargs=2, required=True, metavar="JAR")
    args = parser.parse_args()

    pack = Pack()
    jars = sorted(args.mods.glob("*.jar"))
    for jar in args.game + jars:
        pack.read_jar(jar)
    for folder in sorted(p for p in PACKS.iterdir() if p.is_dir()):
        for f in folder.rglob("*.json"):
            pack.add(f.relative_to(folder).as_posix(), f.read_bytes)

    listed = json.loads(LISTED.read_text(encoding="utf-8")) if LISTED.exists() else {}
    patterns = [p for group in listed.values() for p in group]
    exact, wild = {p for p in patterns if "*" not in p}, [p for p in patterns if "*" in p]
    hidden = pack.tag(HIDDEN)

    def known(item):
        return item in exact or item in hidden or item.startswith("minecraft:") or any(fnmatch.fnmatchcase(item, p) for p in wild)

    items, gone, given, recipes = find(pack, known)
    if gone:
        print(f"{len(gone)} items have no source. Give them one, hide them with the tag {HIDDEN}, or, if a mod's code "
              "gives them, list them in tools/no_source.json:")
        for item in sorted(gone):
            print(f"  {item}  ({pack.names.get(item, 'no name of its own')}): " + ("its recipes need something nobody can get" if item in recipes else "nothing gives it"))
    # A recipe that takes the item itself, to repair or dye it, is no source.
    stale = sorted(i for i in exact if i in given or any({i} not in needs for needs in recipes.get(i, [])))
    if stale:
        print("Listed in tools/no_source.json, but a loot table, trade or recipe gives them now: " + ", ".join(stale))
    if gone:
        sys.exit(1)
    jar_checks.record("sources")
    print(f"Every one of the {len(items)} items in {len(jars)} mods has a source, is hidden, or is listed with a reason.")


if __name__ == "__main__":
    main()

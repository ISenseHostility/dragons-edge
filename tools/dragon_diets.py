#!/usr/bin/env python3
"""Let wild dragons take the pack's close relatives of the foods Book of Dragons names.

Book of Dragons names each species' favourite food and treat by item id, in
data/bookofdragons/fauna/species/<species>.json inside its jar. While a dragon
is wild it takes only those; anything else in its diet it refuses. Where a
species names an item in KIN below (vanilla cod, salmon or gold ore), this
script adds its relatives (Aquaculture's closest fish, deepslate gold ore) to
the same list and writes the whole species file into the pack datapack, where
it replaces the mod's copy.

Every food on those lists is also a fact to discover in the species' Book
entry, so only close relatives are added, not every Aquaculture fish.

Draggle-Tail Utils adds a species of its own, the Spatripper, with a file of the
same kind in its jar. It is handled the same way, with relatives of its own in
SPECIES_KIN: adding those to every species would leave players with new facts to
find in Book entries they had finished.

It also writes the advancement dragonsedge:feed_favourite, which the quest
Its Favourite in The Book of Dragons asks for: hand a dragon a food on its
species' favourite list, relatives included.

The pack's species files replace the mods' whole files, so rebuild them each
time Book of Dragons or Draggle-Tail Utils is updated:

    python3 tools/dragon_diets.py              download the manifest's two jars and rebuild
    python3 tools/dragon_diets.py --mods DIR   rebuild from a folder of mod jars you already have

It records the jars it read in tools/modlist.json; tools/build_modlist.py
--check fails when manifest.json names a different file of either mod.
"""
import argparse
import json
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATAPACK = ROOT / "overrides" / "config" / "openloader" / "packs" / "dragons_edge" / "data"
FAVOURITE = DATAPACK / "dragonsedge" / "advancement" / "feed_favourite.json"
MODLIST = ROOT / "tools" / "modlist.json"
DOWNLOAD_URL = "https://www.curseforge.com/api/v1/mods/{project}/files/{file}/download"
# The mods with species files: their CurseForge project, their id, and how their jar's name starts.
SOURCES = (
    (1413424, "bookofdragons", "bookofdragons-"),
    (1661614, "draggletailutils", "draggletailutils-"),
)
# Both mods list their dragons in this tag.
DRAGONS = "data/bookofdragons/tags/entity_type/dragons.json"
LISTS = ("favorite_food", "special_food")

# An item a dragon names as its favourite food or treat, and the items that
# count the same wherever it does.
KIN = {
    "minecraft:cod": ["aquaculture:atlantic_cod", "aquaculture:pollock"],
    "minecraft:salmon": ["aquaculture:pink_salmon", "aquaculture:rainbow_trout", "aquaculture:brown_trout"],
    "minecraft:gold_ore": ["minecraft:deepslate_gold_ore"],
}
# Relatives that count for one species only: warm-water fish for the Spatripper, and a venomous one,
# as it takes its venom from what it eats.
SPECIES_KIN = {
    "spatripper": {
        "minecraft:pufferfish": ["upgrade_aquatic:lionfish"],
        "minecraft:tropical_fish": ["aquaculture:red_grouper", "aquaculture:tambaqui"],
    },
}


def fetch(project, file_id, folder):
    req = urllib.request.Request(DOWNLOAD_URL.format(project=project, file=file_id),
                                 headers={"User-Agent": "modpack-tools"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        name = urllib.parse.unquote(urllib.parse.urlparse(resp.geturl()).path.rsplit("/", 1)[-1])
        path = folder / name
        path.write_bytes(resp.read())
    return path


def entity_of(namespace, species, dragons):
    """The entity a species file describes: <mod>:<species>, or with the underscores dropped."""
    for candidate in (f"{namespace}:{species}", f"{namespace}:{species.replace('_', '')}"):
        if candidate in dragons:
            return candidate
    sys.exit(f"{species}: no entity in {namespace}'s dragons tag matches this species file")


def write_favourites(favourites):
    """One criterion per species, any of which completes it: the species' entity, handed one of its favourites."""
    criteria = {
        species: {
            "trigger": "minecraft:player_interacted_with_entity",
            "conditions": {
                "item": {"items": foods},
                "entity": {"type": entity},
            },
        }
        for species, (entity, foods) in sorted(favourites.items())
    }
    FAVOURITE.parent.mkdir(parents=True, exist_ok=True)
    data = {"criteria": criteria, "requirements": [list(criteria)]}
    FAVOURITE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def rebuild(jars):
    """Write the species files that gain a food and the favourite-food advancement; return {species: [added ids]}."""
    added = {}
    favourites = {}
    for namespace, jar in jars.items():
        out = DATAPACK / namespace / "fauna" / "species"
        folder = f"data/{namespace}/fauna/species/"
        written = set()
        with zipfile.ZipFile(jar) as z:
            dragons = {v["id"] if isinstance(v, dict) else v for v in json.loads(z.read(DRAGONS).decode("utf-8"))["values"]}
            for entry in sorted(z.namelist()):
                name = entry[len(folder):]
                if not entry.startswith(folder) or "/" in name or not name.endswith(".json") or name.startswith("_"):
                    continue
                species = name[:-5]
                data = json.loads(z.read(entry).decode("utf-8"))
                identity = data.get("identity", {})
                named = {i for key in (*LISTS, "general_food", "disliked_food") for i in identity.get(key, [])}
                new = []
                for key in LISTS:
                    for food, kin in {**KIN, **SPECIES_KIN.get(species, {})}.items():
                        if food in identity.get(key, []):
                            extra = [k for k in kin if k not in named]
                            identity[key].extend(extra)
                            named.update(extra)
                            new += extra
                if new:
                    out.mkdir(parents=True, exist_ok=True)
                    (out / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    written.add(name)
                    added[species] = new
                favourites[species] = (entity_of(namespace, species, dragons), identity.get("favorite_food", []))
        for stale in out.glob("*.json"):
            if stale.name not in written:
                stale.unlink()
    write_favourites(favourites)
    return added


def record(files):
    data = json.loads(MODLIST.read_text(encoding="utf-8"))
    for project, (file_id, jar_name) in files.items():
        entry = next(m for m in data["mods"] if m["projectID"] == project)
        entry["file"] = {"id": file_id, "name": jar_name, "use": "species data"}
    MODLIST.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mods", type=Path, help="a folder with the manifest's mod jars, in place of downloading the two it needs")
    args = ap.parse_args()

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    file_ids = {f["projectID"]: f["fileID"] for f in manifest["files"]}

    with tempfile.TemporaryDirectory() as tmp:
        jars, files = {}, {}
        for project, namespace, prefix in SOURCES:
            if project not in file_ids:
                sys.exit(f"{namespace} (project {project}) is not in manifest.json")
            if args.mods:
                found = sorted(args.mods.glob(f"{prefix}*.jar"))
                if len(found) != 1:
                    sys.exit(f"{args.mods}: {len(found)} files named {prefix}*.jar, where there should be one")
                jars[namespace] = found[0]
            else:
                jars[namespace] = fetch(project, file_ids[project], Path(tmp))
            files[project] = (file_ids[project], jars[namespace].name)
        added = rebuild(jars)
        record(files)

    print("Built from " + " and ".join(f"{name} (file {file_id})" for file_id, name in files.values())
          + f" into {DATAPACK.relative_to(ROOT)}:")
    for species, ids in sorted(added.items()):
        print(f"  {species}: " + ", ".join(ids))
    print(f"Wrote {FAVOURITE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

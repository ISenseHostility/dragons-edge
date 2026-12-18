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

It also writes the advancement dragonsedge:feed_favourite, which the quest
Its Favourite in The Book of Dragons asks for: hand a dragon a food on its
species' favourite list, relatives included.

The pack's species files replace the mod's whole files, so rebuild them each
time Book of Dragons is updated:

    python3 tools/dragon_diets.py              download the manifest's Book of Dragons and rebuild
    python3 tools/dragon_diets.py --jar PATH   rebuild from a jar you already have

It records the jar it read in tools/modlist.json; tools/build_modlist.py
--check fails when manifest.json names a different Book of Dragons file.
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
OUT = DATAPACK / "bookofdragons" / "fauna" / "species"
FAVOURITE = DATAPACK / "dragonsedge" / "advancement" / "feed_favourite.json"
MODLIST = ROOT / "tools" / "modlist.json"
PROJECT = 1413424  # Book of Dragons
DOWNLOAD_URL = "https://www.curseforge.com/api/v1/mods/{project}/files/{file}/download"
SPECIES = "data/bookofdragons/fauna/species/"
DRAGONS = "data/bookofdragons/tags/entity_type/dragons.json"
LISTS = ("favorite_food", "special_food")

# An item a dragon names as its favourite food or treat, and the items that
# count the same wherever it does.
KIN = {
    "minecraft:cod": ["aquaculture:atlantic_cod", "aquaculture:pollock"],
    "minecraft:salmon": ["aquaculture:pink_salmon", "aquaculture:rainbow_trout", "aquaculture:brown_trout"],
    "minecraft:gold_ore": ["minecraft:deepslate_gold_ore"],
}


def fetch(file_id, folder):
    req = urllib.request.Request(DOWNLOAD_URL.format(project=PROJECT, file=file_id),
                                 headers={"User-Agent": "modpack-tools"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        name = urllib.parse.unquote(urllib.parse.urlparse(resp.geturl()).path.rsplit("/", 1)[-1])
        path = folder / name
        path.write_bytes(resp.read())
    return path


def entity_of(species, dragons):
    """The entity a species file describes: bookofdragons:<species>, or with the underscores dropped."""
    for candidate in (f"bookofdragons:{species}", f"bookofdragons:{species.replace('_', '')}"):
        if candidate in dragons:
            return candidate
    sys.exit(f"{species}: no entity in Book of Dragons' dragons tag matches this species file")


def write_favourites(favourites, dragons):
    """One criterion per species, any of which completes it: the species' entity, handed one of its favourites."""
    criteria = {
        species: {
            "trigger": "minecraft:player_interacted_with_entity",
            "conditions": {
                "item": {"items": foods},
                "entity": {"type": entity_of(species, dragons)},
            },
        }
        for species, foods in sorted(favourites.items())
    }
    FAVOURITE.parent.mkdir(parents=True, exist_ok=True)
    data = {"criteria": criteria, "requirements": [list(criteria)]}
    FAVOURITE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def rebuild(jar):
    """Write the species files that gain a fish and the favourite-food advancement; return {species: [added ids]}."""
    OUT.mkdir(parents=True, exist_ok=True)
    added = {}
    favourites = {}
    with zipfile.ZipFile(jar) as z:
        dragons = set(json.loads(z.read(DRAGONS).decode("utf-8"))["values"])
        for entry in sorted(z.namelist()):
            name = entry[len(SPECIES):]
            if not entry.startswith(SPECIES) or "/" in name or not name.endswith(".json") or name.startswith("_"):
                continue
            data = json.loads(z.read(entry).decode("utf-8"))
            identity = data.get("identity", {})
            named = {i for key in (*LISTS, "general_food", "disliked_food") for i in identity.get(key, [])}
            new = []
            for key in LISTS:
                for vanilla, kin in KIN.items():
                    if vanilla in identity.get(key, []):
                        extra = [k for k in kin if k not in named]
                        identity[key].extend(extra)
                        named.update(extra)
                        new += extra
            if new:
                (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                added[name[:-5]] = new
            favourites[name[:-5]] = identity.get("favorite_food", [])
    for stale in OUT.glob("*.json"):
        if stale.stem not in added:
            stale.unlink()
    write_favourites(favourites, dragons)
    return added


def record(file_id, jar_name):
    data = json.loads(MODLIST.read_text(encoding="utf-8"))
    entry = next(m for m in data["mods"] if m["projectID"] == PROJECT)
    entry["file"] = {"id": file_id, "name": jar_name, "use": "species data"}
    MODLIST.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jar", type=Path, help="the manifest's Book of Dragons jar, if you already have it, in place of downloading it")
    args = ap.parse_args()

    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    file_id = next((f["fileID"] for f in manifest["files"] if f["projectID"] == PROJECT), None)
    if file_id is None:
        sys.exit("Book of Dragons is not in manifest.json")

    with tempfile.TemporaryDirectory() as tmp:
        jar = args.jar or fetch(file_id, Path(tmp))
        added = rebuild(jar)
        record(file_id, jar.name)

    print(f"Built from {jar.name} (file {file_id}) into {OUT.relative_to(ROOT)}:")
    for species, ids in sorted(added.items()):
        print(f"  {species}: " + ", ".join(ids))
    print(f"Wrote {FAVOURITE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

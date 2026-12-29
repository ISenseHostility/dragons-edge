#!/usr/bin/env python3
"""Write MODS.md from tools/modlist.json.

tools/modlist.json holds a name, category and one-line description for every
entry in manifest.json. Run this after adding, removing or describing a mod:

    python3 tools/build_modlist.py           write MODS.md
    python3 tools/build_modlist.py --check   fail if MODS.md or the data is out of date

It stops with a list of what to fix if manifest.json and tools/modlist.json
disagree. Mods listed in server/client-only-mods.json are marked client only.
Mods under left_out in tools/modlist.json were tried and left out; they get a
section of their own with the reason, and the script stops if one of them is
in manifest.json.

It also checks the settings that name files or the pack version, which go
stale without any error in the game:
  - the resource packs switched on in overrides/config/defaultoptions/options.txt
  - the default shader in overrides/config/iris.properties, and its settings
    file in overrides/shaderpacks/
  - the version shown on the main menu
  - the dragon species files in the pack datapack, which tools/dragon_diets.py
    builds from one Book of Dragons and one Draggle-Tail Utils jar
  - the version and counts drawn on the badges and banners, which
    tools/build_branding.js records in branding/badges/values.json
  - the quest and mod counts written in README.md, CURSEFORGE.md and tools/modlist.json
  - the width given to each badge on the CurseForge page, which must match the image
  - keys that two controls share by accident (tools/check_keys.py)
  - mods added or updated since tools/fireproof_gear.py, tools/check_keys.py and
    tools/check_sources.py last read the mod jars, which would leave new gear
    that cannot be made fireproof, a new control on a key already taken, or an
    item nobody can get
  - the quest book: item tasks whose count is only on the item (FTB Quests
    then asks for one), quests with no title, dependencies on quests that do
    not exist, tasks for pack advancements or structure tags the datapack does
    not have, and choices from reward tables that do not exist
  - JSON in the pack's datapack and resource packs that does not parse, which
    the game skips with only a line in the log
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

import check_keys
import jar_checks

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "MODS.md"
OPTIONS = ROOT / "overrides" / "config" / "defaultoptions" / "options.txt"
IRIS = ROOT / "overrides" / "config" / "iris.properties"
SHADERPACKS = ROOT / "overrides" / "shaderpacks"
MENU = ROOT / "overrides" / "config" / "fancymenu" / "customization" / "dragons_edge_title_screen.txt"
QUESTS = ROOT / "overrides" / "config" / "ftbquests" / "quests" / "chapters"
PACKS = ROOT / "overrides" / "config" / "openloader" / "packs"
# The compat mod's advancement trigger, and the last file on CurseForge that did not have it yet (1.0.0).
BOND_TRIGGER, COMPAT_PROJECT, COMPAT_WITHOUT_TRIGGER = "dtu_btb_compat:dragon_bond", 1892045, 10503095
DRAWN = ROOT / "branding" / "badges" / "values.json"


def md(text):
    """Escape the characters that would turn into formatting inside a table cell."""
    for ch in "\\*_|`[]<>":
        text = text.replace(ch, "\\" + ch)
    return text


def badge(name, alt, href=None):
    """One of the pixel badges in branding/badges/, drawn by tools/build_branding.js."""
    img = f'<img src="branding/badges/{name}.png" alt="{alt}" height="50">'
    return f'<a href="{href}">{img}</a>' if href else img


def count_quests():
    total = 0
    for f in sorted(QUESTS.glob("*.snbt")):
        block = re.search(r"\n\tquests: \[(.*?)\n\t\]", f.read_text(encoding="utf-8"), re.S)
        total += len(re.findall(r"\n\t\t\{", block.group(1))) if block else 0
    return total


def load():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / "tools" / "modlist.json").read_text(encoding="utf-8"))
    client_only = {m["projectID"] for m in
                   json.loads((ROOT / "server" / "client-only-mods.json").read_text(encoding="utf-8"))["mods"]}

    in_manifest = {f["projectID"] for f in manifest["files"]}
    keys = {c["key"] for c in data["categories"]}
    seen, problems = set(), []
    for m in data["mods"]:
        if m["projectID"] in seen:
            problems.append(f"listed twice in tools/modlist.json: {m['name']} ({m['projectID']})")
        seen.add(m["projectID"])
        if m["projectID"] not in in_manifest:
            problems.append(f"in tools/modlist.json but not in manifest.json: {m['name']} ({m['projectID']})")
        if m["category"] not in keys:
            problems.append(f"unknown category '{m['category']}' for {m['name']}")
        if not m.get("note"):
            problems.append(f"no description for {m['name']}")
    for m in data.get("left_out", []):
        if m["projectID"] in in_manifest:
            problems.append(f"{m['name']} is in manifest.json, but tools/modlist.json lists it as left out in "
                            f"{m['since']}: {m['note']} Move it from left_out to mods once that no longer applies.")
        if not m.get("note"):
            problems.append(f"no reason given for leaving out {m['name']}")
    for pid in sorted(in_manifest - seen):
        problems.append(f"in manifest.json but not in tools/modlist.json: project {pid} "
                        f"(https://www.curseforge.com/projects/{pid})")
    problems += check_files(manifest, data)
    if problems:
        sys.exit("Fix these, then run the script again:\n  " + "\n  ".join(problems))
    return manifest, data, client_only


def check_files(manifest, data):
    """Settings that name a file or the pack version, checked against the manifest."""
    problems = []
    file_ids = {f["projectID"]: f["fileID"] for f in manifest["files"]}
    named = [m for m in data["mods"] if "file" in m]
    for m in named:
        current = file_ids.get(m["projectID"])
        if current is not None and current != m["file"]["id"] and m["file"]["use"] == "species data":
            problems.append(f"{m['name']} is now file {current} in manifest.json, but the species files in the pack "
                            f"datapack were built from file {m['file']['id']} ({m['file']['name']}). Run python3 "
                            f"tools/dragon_diets.py to rebuild them from the new file.")
        elif current is not None and current != m["file"]["id"]:
            problems.append(f"{m['name']} is now file {current} in manifest.json, but tools/modlist.json records "
                            f"file {m['file']['id']} ({m['file']['name']}). Put the new file's id and name in "
                            f"tools/modlist.json; this check then says what else to rename.")

    # An advancement whose trigger does not exist is only left out with a line in the log, and its quests never finish.
    waiting = [f for f in PACKS.glob("*/data/*/advancement/**/*.json") if BOND_TRIGGER in f.read_text(encoding="utf-8")]
    if waiting and file_ids.get(COMPAT_PROJECT, 0) <= COMPAT_WITHOUT_TRIGGER:
        problems.append(f"{len(waiting)} advancements use {BOND_TRIGGER}, which Draggle-Tail Utils x Beyond the Bond Compat "
                        f"has from version 1.1.0. manifest.json names file {file_ids.get(COMPAT_PROJECT)}, which is older. "
                        f"Upload 1.1.0 to CurseForge and put its file ID there.")

    # Resource packs are switched on by exact file name.
    line = next((l for l in OPTIONS.read_text(encoding="utf-8").splitlines() if l.startswith("resourcePacks:")), "[]")
    enabled = {p[5:] for p in json.loads(line.split(":", 1)[1]) if p.startswith("file/")}
    packs = {m["file"]["name"]: m for m in named if m["file"]["use"] == "resource pack"}
    for name in sorted(enabled - packs.keys()):
        problems.append(f'{OPTIONS.relative_to(ROOT)} switches on "file/{name}", which is not the file of any resource pack '
                        f"in tools/modlist.json")
    for name in sorted(packs.keys() - enabled):
        problems.append(f'{packs[name]["name"]} is off: add "file/{name}" to resourcePacks in {OPTIONS.relative_to(ROOT)}')

    # Euphoria Patcher names the patched shader after both files' versions.
    shader = next((m for m in named if m["file"]["use"] == "shader"), None)
    patch = next((m for m in named if m["file"]["use"] == "shader patch"), None)
    if shader:
        expected = shader["file"]["name"].removesuffix(".zip")
        if patch:
            v = re.match(r"EuphoriaPatcher-([0-9.]+)-", patch["file"]["name"])
            expected += f" + EuphoriaPatches_{v.group(1)}" if v else ""
        props = IRIS.read_text(encoding="utf-8")
        current = re.search(r"^shaderPack=(.*?)\r?$", props, re.M)
        current = current.group(1) if current else ""
        if current != expected:
            problems.append(f"overrides/config/iris.properties sets shaderPack={current}, but the shader files make it "
                            f"{expected}. Change it, and rename overrides/shaderpacks/{current}.txt to match.")
        elif not (SHADERPACKS / f"{expected}.txt").exists():
            problems.append(f"no shader settings file overrides/shaderpacks/{expected}.txt")

    # The main menu shows the pack version.
    shown = re.search(r"Dragon's Edge (\d[^%\s]*)", MENU.read_text(encoding="utf-8"))
    if not shown or shown.group(1) != manifest["version"]:
        problems.append(f"the main menu shows {shown.group(1) if shown else 'no version'}, but the pack is "
                        f"{manifest['version']}: change the text in {MENU.relative_to(ROOT)}")

    # The badges, banners and menu preview have the version and counts drawn in.
    drawn = json.loads(DRAWN.read_text(encoding="utf-8")) if DRAWN.exists() else {}
    current = {
        "version": manifest["version"],
        "minecraft": manifest["minecraft"]["version"],
        "neoforge": manifest["minecraft"]["modLoaders"][0]["id"].split("-", 1)[1],
        "mods": len(manifest["files"]),
        "quests": count_quests(),
    }
    stale = [f"{k} {drawn.get(k)} (now {v})" for k, v in current.items() if drawn.get(k) != v]
    if stale:
        problems.append("the art in branding/ shows " + ", ".join(stale) + ": run node tools/build_branding.js")

    # The descriptions give the quest and mod counts in words.
    for doc in ("README.md", "CURSEFORGE.md", "tools/modlist.json"):
        for line_no, line in enumerate((ROOT / doc).read_text(encoding="utf-8").splitlines(), 1):
            for n in re.findall(r"\b(\d+) quests\b", line):
                if int(n) != current["quests"]:
                    problems.append(f"{doc} line {line_no} says {n} quests, but the quest book has {current['quests']}")
            for n in re.findall(r"\b(\d+) mods\b", line):
                if int(n) != current["mods"]:
                    problems.append(f"{doc} line {line_no} says {n} mods, but manifest.json has {current['mods']}")

    # CurseForge drops an image's height and keeps its width, so each badge on the CurseForge page
    # gives its width: half the image's, as the badges are drawn at twice the size they are shown.
    # A badge's width changes with the number drawn on it.
    page = (ROOT / "CURSEFORGE.md").read_text(encoding="utf-8")
    for name, attrs in re.findall(r'branding/badges/([\w-]+)\.png"([^>]*)>', page):
        png = ROOT / "branding" / "badges" / f"{name}.png"
        want = struct.unpack(">I", png.read_bytes()[16:20])[0] // 2
        given = re.search(r'\bwidth="(\d+)"', attrs)
        if not given or int(given.group(1)) != want:
            problems.append(f'CURSEFORGE.md shows the {name} badge with {given.group(0) if given else "no width"}: '
                            f'give it width="{want}", half the width of branding/badges/{name}.png')

    for f in sorted(PACKS.rglob("*.json")):
        try:
            json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            problems.append(f"{f.relative_to(ROOT)} is not valid JSON: {e}")

    problems += check_keys.problems()
    problems += jar_checks.problems({m["projectID"]: m["name"] for m in data["mods"]})
    return problems + check_quests()


def check_quests():
    """Mistakes in the quest files that FTB Quests loads without complaint."""
    problems = []
    lang = (QUESTS.parent / "lang" / "en_us.snbt").read_text(encoding="utf-8")
    titled = set(re.findall(r"\n\tquest\.([0-9A-F]{16})\.title:", lang))
    pack_data = PACKS / "dragons_edge" / "data" / "dragonsedge"
    structure_tags = {p.stem for p in (pack_data / "tags" / "worldgen" / "structure").glob("*.json")}
    tables = {int(re.search(r'^\tid: "([0-9A-F]{16})"', p.read_text(encoding="utf-8"), re.M).group(1), 16)
              for p in (QUESTS.parent / "reward_tables").glob("*.snbt")}
    adv_dir = pack_data / "advancement"
    pack_advs = {p.relative_to(adv_dir).with_suffix("").as_posix() for p in adv_dir.rglob("*.json")}
    quests, deps = {}, []
    for f in sorted(QUESTS.glob("*.snbt")):
        text = f.read_text(encoding="utf-8")
        # FTB Quests cannot read these: it gives them a new number, which loses the title and the progress
        problems += [f"id {i} in {f.name} is too large for FTB Quests: its first digit has to be 0 to 7"
                     for i in re.findall(r'(?m)^\t+id: "([89A-F][0-9A-F]{15})"', text)]
        chapter = re.search(r'^\tid: "([0-9A-F]{16})"', text, re.M)
        if chapter:  # a whole chapter can be a dependency too
            quests[chapter.group(1)] = f.name
        block = re.search(r"\n\tquests: \[(.*?)\n\t\]", text, re.S)
        for q in re.finditer(r"\n\t\t\{\n(.*?)\n\t\t\}", block.group(1) if block else "", re.S):
            body = q.group(1)
            qid = re.search(r'^\t\t\tid: "([0-9A-F]{16})"', body, re.M).group(1)
            quests[qid] = f.name
            d = re.search(r"^\t\t\tdependencies: \[(.*?)\]", body, re.M | re.S)
            deps += [(f.name, qid, x) for x in re.findall(r'"([0-9A-F]{16})"', d.group(1))] if d else []
            if qid not in titled:
                problems.append(f"quest {qid} in {f.name} has no title in lang/en_us.snbt")
            tasks = re.search(r"^\t\t\ttasks: \[\n(.*?)\n\t\t\t\]", body, re.M | re.S)
            for task in re.split(r"\n\t\t\t\t\}\n\t\t\t\t\{", tasks.group(1)) if tasks else []:
                # FTB Quests reads the amount from the task's own count and ignores the item's
                n = re.search(r"item: \{[^}]*\bcount: (\d+)", task)
                if 'type: "item"' in task and n and int(n.group(1)) > 1 and not re.search(r"^\t+count: \d+L", task, re.M):
                    problems.append(f"quest {qid} in {f.name} asks for {n.group(1)} of an item, but the count is only on "
                                    f"the item, so one is enough: add count: {n.group(1)}L to the task")
                adv = re.search(r'advancement: "dragonsedge:([^"]+)"', task)
                if adv and adv.group(1) not in pack_advs:
                    problems.append(f"quest {qid} in {f.name} needs dragonsedge:{adv.group(1)}, which the pack datapack "
                                    f"does not have")
                tag = re.search(r'structure: "#dragonsedge:([^"]+)"', task)
                if tag and tag.group(1) not in structure_tags:
                    problems.append(f"quest {qid} in {f.name} needs the structure tag dragonsedge:{tag.group(1)}, which "
                                    f"the pack datapack does not have")
            problems += [f"quest {qid} in {f.name} offers a choice from reward table {int(t):016X}, which does not exist"
                         for t in re.findall(r"table_id: (\d+)L", body) if int(t) not in tables]
    for name, qid, dep in deps:
        if dep not in quests:
            problems.append(f"quest {qid} in {name} depends on {dep}, which is not a quest")
    return problems


def render(manifest, data, client_only):
    mods = data["mods"]
    total = len(mods)
    version = manifest["version"]
    minecraft = manifest["minecraft"]["version"]
    neoforge = manifest["minecraft"]["modLoaders"][0]["id"].split("-", 1)[1]
    by_cat = {c["key"]: [m for m in mods if m["category"] == c["key"]] for c in data["categories"]}

    out = [
        "<!-- Generated by tools/build_modlist.py from tools/modlist.json. Edit those, then re-run the script. -->",
        "",
        '<p align="center">',
        '  <img src="branding/banner-mods.gif" alt="The Dragon\'s Edge mod list" width="100%">',
        "</p>",
        "",
        '<p align="center">',
        "  " + badge("mods", f"{total} mods"),
        "  " + badge("minecraft", f"Minecraft {minecraft}", "https://www.minecraft.net"),
        "  " + badge("neoforge", f"NeoForge {neoforge}", "https://neoforged.net"),
        "  " + badge("version", f"Pack version {version}",
                     "https://github.com/ISenseHostility/dragons-edge/releases/latest"),
        "</p>",
        "",
        '<p align="center">',
        f"  All {total} mods, resource packs and shaders in Dragon's Edge {version}, grouped by what they do in the pack.<br>",
        "  Names link to CurseForge. Mods marked <sub><b>client only</b></sub> are left out of the server pack.",
        "</p>",
        "",
        '<p align="center">',
        '  <a href="https://github.com/ISenseHostility/dragons-edge/releases/latest"><b>Download</b></a> ·',
        '  <a href="README.md">README</a> ·',
        '  <a href="SERVER.md">Server guide</a> ·',
        '  <a href="CHANGELOG.md">Changelog</a>',
        "</p>",
        "",
        "<br>",
        "",
        '<p align="center">',
    ]
    links = [f'<a href="#{c["key"]}">{c["title"].replace("&", "&amp;")}</a>&nbsp;<sub>{len(by_cat[c["key"]])}</sub>'
             for c in data["categories"]]
    rows = [links[i:i + 4] for i in range(0, len(links), 4)]
    out += ["  " + " · ".join(r) + ("<br>" if i < len(rows) - 1 else "") for i, r in enumerate(rows)]
    out += ["</p>", ""]

    for c in data["categories"]:
        out += [
            "<br>",
            "",
            f'<a name="{c["key"]}"></a>',
            f'<img src="branding/mods/{c["key"]}.gif" alt="{c["title"].replace("&", "&amp;")}" width="100%">',
            "",
            c["intro"],
            "",
            "| Mod | What it does | By |",
            "|:--|:--|:--|",
        ]
        for m in by_cat[c["key"]]:
            name = f'[**{md(m["name"])}**]({m["url"]})'
            if m["projectID"] in client_only:
                name += "<br><sub>client only</sub>"
            out.append(f'| {name} | {md(m["note"])} | {md(m["author"])} |')
        out += ["", '<p align="right"><sub><a href="#top">Back to top ↑</a></sub></p>', ""]

    left_out = data.get("left_out", [])
    if left_out:
        out += [
            "<br>",
            "",
            '<a name="left-out"></a>',
            "",
            "### Left out",
            "",
            "Mods that were tried for the pack and left out, and why.",
            "",
            "| Mod | Why | Since |",
            "|:--|:--|:--|",
        ]
        for m in left_out:
            name = f'[**{md(m["name"])}**]({m["url"]})<br><sub>by {md(m["author"])}</sub>'
            out.append(f'| {name} | {md(m["note"])} | {md(m["since"])} |')
        out += ["", '<p align="right"><sub><a href="#top">Back to top ↑</a></sub></p>', ""]

    out += [
        "<br>",
        "",
        "<sub>Every mod belongs to its author. <em>How to Train Your Dragon</em> is a trademark of DreamWorks Animation. "
        "This is an unofficial fan project and is not affiliated with or endorsed by DreamWorks.</sub>",
        "",
    ]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail if MODS.md is not what this script would write")
    args = ap.parse_args()
    text = render(*load())
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            sys.exit("MODS.md is out of date: run python3 tools/build_modlist.py")
        print("MODS.md is up to date")
        return
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

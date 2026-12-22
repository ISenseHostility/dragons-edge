#!/usr/bin/env python3
"""Look for keys that two controls share by accident.

overrides/config/defaultoptions/keybindings.txt sets the default key of every
control in the pack. A mod's control that is not in that file keeps the key its
author chose, which may be taken already, and the game does not say so. So the
file should name every control, and no key should do two things at once unless
that is meant.

    python3 tools/check_keys.py               look for shared keys in the file
    python3 tools/check_keys.py --mods DIR    also read the mod jars for controls
                                              the file does not name

DIR is a folder with the client's mod jars, such as the mods folder of an
installed copy of the pack. Run it with --mods after adding or updating a mod.
It records the files it was run for in tools/jar_checks.json, and
tools/build_modlist.py --check, which runs the first check too, fails when
manifest.json has moved on from them.

Keys are found by reading the class files: the texts starting with "key." in
any class that makes a KeyMapping. A mod that puts its keys' names together
while the game runs is not caught.
"""
import argparse
import io
import re
import struct
import sys
import zipfile
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import jar_checks

ROOT = Path(__file__).resolve().parent.parent
KEYS = ROOT / "overrides" / "config" / "defaultoptions" / "keybindings.txt"

# Controls that only work inside a screen, where the controls for walking around do nothing.
IN_SCREENS = ("key.jei.", "legendarytooltips.", "key.sophisticatedcore.", "key.trade_cycling.",
              "key.sophisticatedbackpacks.inventory_interaction", "gui.xaero_quick_confirm")

# Controls that share a key on purpose: they never apply at the same moment, or are meant to work together.
SHARED = [
    # on a dragon's back, these take over from the same key on foot
    {"key.attack", "key.bookofdragons.primary_ability"},
    {"key.use", "key.bookofdragons.free_camera"},
    {"key.sprint", "key.bookofdragons.dragon_sprint"},
    # aboard a ship or a dragon, never both
    {"key.bookofdragons.dismount", "key.smallships.ship_sail"},
    # climbing into a ship's cannon
    {"key.swapOffhand", "key.smallships.cannon_barrel_enter"},
    # more detail in Jade's tooltip while sneaking
    {"key.sneak", "key.jade.show_details"},
]

# Texts that look like a control's name and are not, and controls the file cannot set.
NOT_CONTROLS = re.compile(
    r"key\.(keyboard|mouse)\."          # the keys themselves
    r"|key\.categor|.*\.categor(y|ies)" # headings on the controls screen
    r"|key\.modernfix$"                 # another heading
    r"|key\.structurize\.(mirror|move_|place|rotate_)"  # only inside the build tool's window
)


def read_keys():
    """{control: "key" or "key:MODIFIER"} from keybindings.txt."""
    controls = {}
    for line in KEYS.read_text(encoding="utf-8").splitlines():
        if line.startswith("key_") and ":" in line:
            name, key = line[4:].split(":", 1)
            controls[name] = key
    return controls


def problems():
    """Keys in the file that two controls use at the same time without that being meant."""
    by_key = defaultdict(list)
    for name, key in read_keys().items():
        if key != "key.keyboard.unknown" and not name.startswith(IN_SCREENS):
            by_key[key].append(name)
    where = KEYS.relative_to(ROOT)
    return [f"{where} gives {a} and {b} the same key, {key}. Change one, or add the pair to SHARED in "
            f"tools/check_keys.py if they are never used at the same moment."
            for key, names in sorted(by_key.items())
            for a, b in combinations(names, 2) if {a, b} not in SHARED]


def constants(data):
    """The class names and the string constants in a class file."""
    count = struct.unpack_from(">H", data, 8)[0]
    pos, i = 10, 1
    texts, classes, strings = {}, [], []
    while i < count:
        tag = data[pos]
        if tag == 1:
            size = struct.unpack_from(">H", data, pos + 1)[0]
            texts[i] = data[pos + 3:pos + 3 + size].decode("utf-8", "replace")
            pos += 3 + size
        elif tag in (7, 8, 16, 19, 20):
            ref = struct.unpack_from(">H", data, pos + 1)[0]
            {7: classes, 8: strings}.get(tag, []).append(ref)
            pos += 3
        elif tag == 15:
            pos += 4
        elif tag in (5, 6):  # long and double take two places
            pos += 9
            i += 1
        else:
            pos += 5
        i += 1
    return {texts.get(c) for c in classes}, {texts.get(s) for s in strings}


def controls_in(jar):
    """The controls a mod jar adds, those of the jars inside it included."""
    found = set()
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            if name.endswith(".jar"):
                try:
                    found |= controls_in(io.BytesIO(z.read(name)))
                except zipfile.BadZipFile:
                    pass
            elif name.endswith(".class"):
                data = z.read(name)
                if b"net/minecraft/client/KeyMapping" not in data:
                    continue
                classes, strings = constants(data)
                if "net/minecraft/client/KeyMapping" in classes:
                    found |= {s for s in strings if s and re.fullmatch(r"key\.[\w.-]+[\w-]", s)
                              and not NOT_CONTROLS.match(s)}
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mods", type=Path, help="folder with the client's mod jars, to look for controls the file does not name")
    args = ap.parse_args()

    found = problems()
    if args.mods:
        named = read_keys()
        jars = sorted(args.mods.glob("*.jar"))
        if not jars:
            sys.exit(f"{args.mods}: no jars")
        for jar in jars:
            for control in sorted(controls_in(jar) - named.keys()):
                found.append(f"{jar.name} has the control {control}, which {KEYS.relative_to(ROOT)} does not name. "
                             f"Give it a key there, or key.keyboard.unknown for none.")
    if found:
        sys.exit("Fix these, then run the script again:\n  " + "\n  ".join(found))
    print(f"{len(read_keys())} controls, and no two share a key by accident")
    if args.mods:
        jar_checks.record("keys")


if __name__ == "__main__":
    main()

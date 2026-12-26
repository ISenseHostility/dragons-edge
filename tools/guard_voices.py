#!/usr/bin/env python3
"""Give MineColonies' Huscarl and Marksman a voice.

MineColonies has sound events for both guards but no recordings behind them,
so they never say a word. This points their events at the recordings the mod
plays for the Knight and the Archer, in a resource pack of this pack's own,
which Open Loader loads next to the mod's resources:

    python3 tools/guard_voices.py path/to/minecolonies.jar

Run it again after a MineColonies update. It stops, and the resource pack can
go, once the mod has voices for both of them.
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "overrides/config/openloader/packs/dragons_edge_sounds/assets/minecolonies/sounds.json"

# guard without recordings: guard to borrow from ("ranger" is the Archer)
VOICES = {"huscarl": "knight", "marksman": "ranger"}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with zipfile.ZipFile(sys.argv[1]) as jar:
        mod = json.loads(jar.read("assets/minecolonies/sounds.json"))
    out = {}
    for guard, source in VOICES.items():
        if any(key.startswith(f"citizen.{guard}.") for key in mod):
            sys.exit(f"MineColonies has its own sounds for the {guard} now: take it out of VOICES.")
        prefix = f"citizen.{source}."
        lines = {key[len(prefix):]: value for key, value in mod.items() if key.startswith(prefix)}
        if not lines:
            sys.exit(f"MineColonies has no sounds for the {source} any more.")
        out.update({f"citizen.{guard}.{line}": value for line, value in sorted(lines.items())})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in out.items()) + "\n}\n")
    print(f"Wrote {len(out)} sound events to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

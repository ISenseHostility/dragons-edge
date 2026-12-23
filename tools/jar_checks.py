"""Remember which mod files the checks that read jars were last run for.

tools/fireproof_gear.py, tools/check_keys.py and tools/check_sources.py need the
mod jars, which are not in this repository, so tools/build_modlist.py --check
cannot run them. Instead each records the file ids in manifest.json when it
runs, in tools/jar_checks.json, and the check fails when a mod has been added or
updated since.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECORD = ROOT / "tools" / "jar_checks.json"
COMMANDS = {
    "fireproofing": "python3 tools/fireproof_gear.py --mods DIR --minecraft JAR",
    "keys": "python3 tools/check_keys.py --mods DIR",
    "sources": "python3 tools/check_sources.py --mods DIR --game JAR JAR",
}


def manifest_files():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    return {f["projectID"]: f["fileID"] for f in manifest["files"]}


def record(check):
    """Note that a check has just been run for the files in manifest.json."""
    data = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    data[check] = sorted(manifest_files().values())
    lines = [f"  {json.dumps(name)}: {json.dumps(ids)}" for name, ids in sorted(data.items())]
    RECORD.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")


def problems(names):
    """What changed since each check was last run. names is {project id: mod name}."""
    data = json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    found = []
    for check, command in COMMANDS.items():
        seen = set(data.get(check, []))
        new = [names.get(project, str(project)) for project, file in manifest_files().items() if file not in seen]
        if new:
            shown = ", ".join(sorted(new)[:6]) + (f" and {len(new) - 6} more" if len(new) > 6 else "")
            found.append(f"{shown}: new in manifest.json since the {check} check last read the mod jars. Run {command}")
    return found

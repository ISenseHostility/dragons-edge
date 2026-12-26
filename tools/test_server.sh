#!/usr/bin/env bash
# Boot the server pack on a fresh world, or an old one, and check that it starts cleanly.
#
#   tools/test_server.sh --accept-eula                  test build/DragonsEdge-Server-<version>.zip
#   tools/test_server.sh --accept-eula path/to/pack     test another server pack (a zip or a folder)
#
# Options:
#   --accept-eula      required. A Minecraft server only starts with eula=true in eula.txt, and this
#                      sets it, which accepts the Minecraft EULA (https://aka.ms/MinecraftEULA).
#   --world DIR        start from a copy of this world in place of a new one, to see that a world from
#                      an earlier version opens. The world itself is not touched.
#   --memory 6G        heap for the test server, in place of the pack's 8 GB
#   --command "..."    a console command to run once the server is up, such as
#                      "locate structure towns_and_towers:wreckage_ocean". Repeat for more.
#   --timeout 900      seconds to wait for the server to start (default 900)
#   --keep             keep the test folder, world included, after the test
#
# It unzips the pack into build/server-test and installs NeoForge there. The installer and the
# libraries it downloads are kept in build/neoforge-<version>, so only the first run downloads them.
# Then it starts the server and, once it is up:
#   - compares the number of quests FTB Quests loaded with the quest files in this repository,
#   - runs each --command and prints what the server answered,
#   - stops the server, and
#   - lists the errors in the log, grouped, with the known harmless ones marked as such.
# The log is kept as build/server-test.log.
#
# Exit status 0 means the server started, loaded every quest and logged no errors other than the
# known ones. Needs bash, Java 21, python3, curl and unzip.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
eula=no; memory=""; timeout=900; keep=no; pack=""; world=""; commands=()
while [ $# -gt 0 ]; do
  case "$1" in
    --accept-eula) eula=yes ;;
    --world) world=${2%/}; shift ;;
    --memory) memory=$2; shift ;;
    --command) commands+=("$2"); shift ;;
    --timeout) timeout=$2; shift ;;
    --keep) keep=yes ;;
    -h|--help) sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "unknown option $1 (see --help)" >&2; exit 2 ;;
    *) pack=$1 ;;
  esac
  shift
done
if [ $eula != yes ]; then
  echo "The test server needs eula=true, which accepts the Minecraft EULA (https://aka.ms/MinecraftEULA)." >&2
  echo "Run it again with --accept-eula if you accept it." >&2
  exit 2
fi
for tool in java python3 curl unzip; do
  command -v $tool >/dev/null || { echo "$tool is not installed" >&2; exit 2; }
done

read -r version neoforge < <(python3 -c '
import json, sys
m = json.load(open(sys.argv[1]))
print(m["version"], m["minecraft"]["modLoaders"][0]["id"].split("-", 1)[1])' "$ROOT/manifest.json")
pack=${pack:-$ROOT/build/DragonsEdge-Server-$version.zip}
if [ -n "$world" ] && [ ! -f "$world/level.dat" ]; then echo "no world in $world: it has no level.dat" >&2; exit 2; fi
[ -e "$pack" ] || { echo "no server pack at $pack: build it first (see SERVER.md)" >&2; exit 2; }

test_dir=$ROOT/build/server-test
cache=$ROOT/build/neoforge-$neoforge
log_copy=$ROOT/build/server-test.log

# ---------------------------------------------------------------- the pack, on a fresh world
# The world may be the last test's own, so copy it before that test's folder goes.
if [ -n "$world" ]; then old_world=$(mktemp -d "$ROOT/build/world.XXXXXX"); cp -R "$world" "$old_world/world"; fi
rm -rf "$test_dir"
if [ -d "$pack" ]; then
  cp -R "$pack" "$test_dir"
else
  tmp=$(mktemp -d)
  unzip -q "$pack" -d "$tmp"
  inner=$(find "$tmp" -mindepth 1 -maxdepth 1)
  if [ "$(echo "$inner" | wc -l)" -eq 1 ] && [ -d "$inner" ]; then mv "$inner" "$test_dir"; else mv "$tmp" "$test_dir"; fi
  rm -rf "$tmp"
fi
if [ -n "$world" ]; then mv "$old_world/world" "$test_dir/world"; rmdir "$old_world"; fi
echo "Testing $(basename "$pack") in build/server-test${world:+ with the world from $world}"

# ---------------------------------------------------------------- NeoForge, installed once
if [ ! -f "$cache/libraries/net/neoforged/neoforge/$neoforge/unix_args.txt" ]; then
  echo "Installing NeoForge $neoforge into build/neoforge-$neoforge (first run only)"
  mkdir -p "$cache"
  installer=$cache/neoforge-$neoforge-installer.jar
  [ -f "$installer" ] || curl -fsSL -o "$installer" \
    "https://maven.neoforged.net/releases/net/neoforged/neoforge/$neoforge/neoforge-$neoforge-installer.jar"
  (cd "$cache" && java -jar "$installer" --installServer . > install.log 2>&1) \
    || { echo "the NeoForge installer failed: see build/neoforge-$neoforge/install.log" >&2; exit 1; }
fi
ln -s "$cache/libraries" "$test_dir/libraries"
cp "$cache/run.sh" "$test_dir/run.sh"
echo "eula=true" > "$test_dir/eula.txt"
if [ -n "$memory" ]; then
  sed -i.bak -E "s/^-Xms.*/-Xms$memory/; s/^-Xmx.*/-Xmx$memory/" "$test_dir/user_jvm_args.txt"
fi

# ---------------------------------------------------------------- start it
log=$test_dir/logs/latest.log
mkfifo "$test_dir/console"
(exec sleep 100000 > "$test_dir/console") &
holder=$!
(cd "$test_dir" && exec sh run.sh nogui < console > console.out 2>&1) &
server=$!

stop_server() {
  if kill -0 $server 2>/dev/null; then
    echo stop > "$test_dir/console" || true
    for _ in $(seq 1 60); do kill -0 $server 2>/dev/null || break; sleep 2; done
    if kill -0 $server 2>/dev/null; then
      echo "The server did not stop within two minutes: killing it."
      pkill -P $server 2>/dev/null || true; kill $server 2>/dev/null || true
    fi
  fi
  kill $holder 2>/dev/null || true
}
trap stop_server EXIT

started=no
start_time=$(date +%s)
while [ $(( $(date +%s) - start_time )) -lt "$timeout" ]; do
  if grep -q 'Done (' "$log" 2>/dev/null; then started=yes; break; fi
  kill -0 $server 2>/dev/null || break
  sleep 5
done
if [ $started = yes ]; then
  echo "Started: $(grep -m1 -o 'Done ([^)]*)' "$log")"
else
  echo "The server did not finish starting. The end of its output:"
  tail -n 30 "$test_dir/console.out"
fi

# ---------------------------------------------------------------- console commands
run_command() {
  local before
  kill -0 $server 2>/dev/null || return 0
  before=$(wc -l < "$log")
  echo "$1" > "$test_dir/console"
  # Wait for the answer: commands such as locate can take a while.
  for _ in $(seq 1 240); do
    sleep 1
    if tail -n +$((before + 1)) "$log" | grep 'MinecraftServer/\]' > /dev/null; then break; fi
  done
  sleep 1
  echo "> $1"
  tail -n +$((before + 1)) "$log" | grep 'MinecraftServer/\]' | sed -E 's/^.*MinecraftServer\/\]: /  /'
}
if [ $started = yes ]; then
  sleep 5
  for c in ${commands[@]+"${commands[@]}"}; do run_command "$c"; done
fi

stop_server
trap - EXIT
cp "$log" "$log_copy" 2>/dev/null || true

# ---------------------------------------------------------------- what the log says
expected=$(cd "$ROOT/tools" && python3 -c 'import build_modlist; print(build_modlist.count_quests())')
status=0
python3 - "$log_copy" "$expected" "$started" <<'EOF' || status=1
import re, sys
from collections import OrderedDict

path, expected, started = sys.argv[1], int(sys.argv[2]), sys.argv[3] == "yes"
text = open(path, encoding="utf-8", errors="replace").read()

# One entry per log line, with the stack trace lines that follow it.
entries = re.split(r"\n(?=\[\d{2}\w{3}\d{4} )", text)

# Errors seen in every run that do no harm. Each is matched against the whole entry.
KNOWN = [
    ("smallships-server.toml",
     "Small Ships, when the server stops: it reads its config after NeoForge has unloaded it. "
     "The world is already saved. See SERVER.md."),
    ("for invalid dist DEDICATED_SERVER",
     "a mod touches a client-only class on the server; nothing is loaded and nothing breaks"),
    ("Block-attached entity at invalid position",
     "a frame or painting in a generated structure has nothing to hang on, and is dropped"),
    ("KleeSlabs/]: Slab upgrade_aquatic:",
     "KleeSlabs' own list names coloured kelpy slabs that Upgrade Aquatic 7 no longer has; it skips them"),
    ("Tried to load invalid item: 'Item must not be minecraft:air'",
     "a villager in a generated structure (Terralith, Towns and Towers, Better Archeology, Draggle-Tail "
     "Utils) has a trade saved by an older Minecraft with an empty second price; the trade loads without it"),
    ("Couldn't read tag list draggletailutils:is_projectile",
     "Draggle-Tail Utils ships this damage type tag as an empty file. Nothing uses the tag, and a "
     "datapack cannot replace it, because every copy of a tag is read"),
]

failed = False
loaded = re.search(r"Loaded \d+ chapter groups, \d+ chapters, (\d+) quests", text)
if not loaded:
    print("FTB Quests did not report loading its quests.")
    failed = True
elif int(loaded.group(1)) != expected:
    print(f"FTB Quests loaded {loaded.group(1)} quests, but the quest files in this repository have {expected}.")
    failed = True
else:
    print(f"FTB Quests loaded all {expected} quests.")

known, new = OrderedDict(), OrderedDict()
for e in entries:
    m = re.match(r"\[[^]]*\] \[[^]/]*/(ERROR|FATAL)\] \[([^]]*)\]: (.*)", e)
    if not m:
        continue
    reason = next((why for pattern, why in KNOWN if pattern in e), None)
    head = m.group(3).strip()[:220]
    group = known if reason else new
    key = reason or f"[{m.group(2).rstrip('/')}] {head}"
    group[key] = group.get(key, 0) + 1

if new:
    failed = True
    print(f"\n{sum(new.values())} errors in the log:")
    for k, n in new.items():
        print(f"  {k}" + (f"  (x{n})" if n > 1 else ""))
else:
    print("No errors in the log other than the known ones.")
if known:
    print("\nKnown and harmless:")
    for k, n in known.items():
        print(f"  {k}" + (f"  (x{n})" if n > 1 else ""))
if not started:
    failed = True
sys.exit(1 if failed else 0)
EOF

if [ $keep = yes ]; then
  echo "The test server is in build/server-test."
else
  rm -rf "$test_dir"
fi
echo "Log: build/server-test.log"
exit $status

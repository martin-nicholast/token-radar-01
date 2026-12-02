#!/usr/bin/env python3
"""Replicate the seven sealed gate rows from competition.yaml rules, for out/.

Not the house scorer (it is not published in the kit), but the same checks
as stated in the rules: dashboard files, board file, sorted by value,
watchlist coverage, farm steps, screenshots, dossier match.
"""
import json, os, re, sys
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
KIT = sys.argv[2] if len(sys.argv) > 2 else "kit"
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))
    if not ok:
        fails.append(name)

snap = json.load(open(f"{KIT}/input/snapshot.json"))
slugs = {p["slug"] for p in snap["protocols"]}
watch = snap["watchlist"]

# 1 dashboard_files
dash = f"{OUT}/dashboard"
files = []
for root, _, names in os.walk(dash):
    for n in names:
        files.append(os.path.relpath(os.path.join(root, n), dash))
total = sum(os.path.getsize(os.path.join(dash, f)) for f in files)
ok = "index.html" in files and any(f.endswith(".css") for f in files) and any(f.endswith(".js") for f in files)
ok = ok and len(files) <= 400 and total <= 4 * 1024 * 1024
names_ok = all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,127}", os.path.basename(f)) for f in files)
net = []
for f in files:
    t = open(os.path.join(dash, f), errors="ignore").read()
    if re.search(r"https?://", t):
        net.append(f)
check("dashboard_files", ok and names_ok and not net, f"{len(files)} files, {total} bytes, network refs in: {net}")

# 2-5 board
board = json.load(open(f"{OUT}/board.json"))
rows = board["rows"] if isinstance(board, dict) else board
bad_slug = [r["slug"] for r in rows if r["slug"] not in slugs][:5]
bad_val = [r["slug"] for r in rows if not (isinstance(r["implied_value_usd"], int) and 0 < r["implied_value_usd"] <= 10**14)]
check("board_file", 100 <= len(rows) <= 4000 and not bad_slug and not bad_val and all(r.get("name") for r in rows),
      f"{len(rows)} rows, bad slugs: {bad_slug}, bad values: {bad_val}")
ranks = sorted(r["rank"] for r in rows)
sorted_ok = ranks == list(range(1, len(rows) + 1)) and all(rows[i]["implied_value_usd"] >= rows[i + 1]["implied_value_usd"] for i in range(len(rows) - 1))
distinct = len({r["implied_value_usd"] for r in rows}) > 1
check("sorted_by_value", sorted_ok and distinct, f"ranks 1..{len(rows)}, non-increasing, {len({r['implied_value_usd'] for r in rows})} distinct values")
have = {r["slug"] for r in rows}
missing = [s for s in watch if s not in have]
check("coverage", not missing, f"watchlist {len(watch) - len(missing)}/{len(watch)} covered, missing: {missing}")
bad_steps = [(r["slug"], len(r["farm_steps"]), min((len(s) for s in r["farm_steps"]), default=0), max((len(s) for s in r["farm_steps"]), default=0))
             for r in rows if not (3 <= len(r["farm_steps"]) <= 12 and all(20 <= len(s.strip()) <= 600 for s in r["farm_steps"]))]
check("farm_steps", not bad_steps, f"bad rows: {bad_steps[:3]}")

# 6 screenshots
shots = sorted(f for f in os.listdir(f"{OUT}/screenshots") if not f.startswith("."))
shot_ok = 3 <= len(shots) <= 4
dims = []
for f in shots:
    p = f"{OUT}/screenshots/{f}"
    im = Image.open(p)
    dims.append((f, im.size, os.path.getsize(p)))
    if os.path.getsize(p) > 512 * 1024 or max(im.size) > 1440 or min(im.size) < 800:
        shot_ok = False
check("screenshots", shot_ok, str(dims))

# 7 dossier: byte-compare by rebuilding with the vendored library
print("dossier_matches: rebuild with node buildDossier (see grade output below)")
sys.exit(1 if fails else 0)

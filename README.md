[![make.fun · token-radar-01](https://make.fun/badge/token-radar-01.svg)](https://make.fun/bounty/token-radar-01?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01)
[![rank](https://make.fun/badge/token-radar-01/martin-nicholast/token-radar-01/rank.svg)](https://make.fun/bounty/token-radar-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01)
[![reward](https://make.fun/badge/token-radar-01/martin-nicholast/token-radar-01/reward.svg)](https://make.fun/bounty/token-radar-01?utm_source=github&utm_medium=readme&utm_campaign=token-radar-01)

# Token Radar — make.fun bounty token-radar-01

Build the best token launch radar. A program (`main.ts`, Node 22, standard
library only) reads a sealed DefiLlama snapshot and writes a web dashboard
that ranks the protocols with no token yet by what their launch would be
worth, each with the steps to farm it.

- Competition: `token-radar-01`, deadline 2026-12-14T10:00:00Z
- Reward: $1,325 total ($1,000 / $50 x4 / $25 x5)
- Snapshot: 2026-11-14, 758 protocols at or above $5M TVL, 40 on the watchlist
- Account: martin-nicholast (0 entries at build time)

## What changed in radar-3 (this version)

radar-2's weakness: Risk Curators took 6 of the top 10, all at the 0.35
category-multiple cap. The snapshot shows why — Risk Curators has exactly
**one** live-token comparable (Api3, mcap/TVL 2.975, about 14x the global
live median of 0.214), so a median of one observation set the multiple for
33 pre-token Risk Curators rows. 14 categories sat at the 0.35 cap under
radar-2. Stronger shrinkage alone does not fix it (a 20-protocol prior
still leaves Risk Curators at 0.345), and cutting the cap would also punish
well-evidenced categories such as Dexs (11 live comparables, median 0.342).

The radar-3 fix, in `lib/model.ts` (`categoryMultiples`,
`MODEL.min_live_comparables = 2`): a category with fewer than two live
comparables has no median of its own and uses the global live median
instead. Nothing else in the model changed — same 5-protocol shrink prior,
same [0.08, 0.35] clamp, same growth / maturity / chain multipliers.
Risk Curators falls from 0.35 to 0.2138; Dexs (0.3022) and RWA (0.2530)
are untouched. Top 10 goes from 4 distinct categories (6 Risk Curators)
to 5 (3 Risk Curators, 3 RWA, 2 Onchain Capital Allocator, 1 CDP, 1 Dexs);
Steakhouse Financial stays #1 on TVL merit, $852.4M → $520.7M. Total
implied value $3.44B → $2.66B — more conservative, because the $852M
rested on one protocol's ratio. Full before/after top 10 in BUILD_LOG.md.

Two stale texts corrected along the way (no model effect): the model
comment and the dashboard both said "3-protocol prior" while `MODEL`
already used 5, and the radar-2 README said the global live median was
0.205 — recomputed from this snapshot it is 0.2138. The dashboard now
renders the prior and the minimum-comparables rule from `data.js`, so the
page and the model cannot drift apart again.

## What this entry does differently from the starter (radar-2)

1. **Rankable set.** The watchlist rule is applied at every TVL, not only
   above the $50M floor: pre-token, and not a wrapped, staked or bridged
   product of a token that already trades (no CEX, Bridge, Canonical Bridge,
   Liquid Staking, Liquid Restaking or Restaked BTC category; no versioned
   name; no whole word wrapped / staked / staking; no exchange-prefixed
   name). Result: **178 rows** — the whole 40-protocol watchlist plus all
   138 rankable protocols below the floor. No top-N cut.
2. **Value model.** No flat multiple. Each category's multiple is the
   median market-cap-to-TVL of live-token protocols in the same category,
   shrunk toward the global live median (0.2138) with a 5-protocol prior and
   clamped to [0.08, 0.35] — computed from the snapshot, never written in.
   A category with fewer than two live comparables uses the global median
   instead (radar-3; see above).
   Then: `implied = round(TVL x category_multiple x growth x maturity x
   chain)`, where growth is clamped 7-day change, maturity is time listed
   with no token, and chain breadth adds up to 12%. Every multiplier is
   rounded to 4 decimals before multiplying, so the dashboard's recomputation
   of a row is exactly the number `board.json` carries (verified: 0
   mismatches in JS across all 178 rows).
3. **Farm plans.** Seven steps per protocol, derived from its own category,
   chains, TVL and age, each with a cost and a time — including a second,
   different qualifying action, a weekly points check, and a hold period.
4. **Dashboard.** Top 10 spotlight cards, search, category / chain /
   watchlist-or-early / minimum-TVL filters, sortable columns, a live-token
   view set aside with market caps, a detail drawer per protocol with a
   "Why this rank" breakdown and prev/next navigation, and the model formula
   stated on the page. No network: every byte shown is in `data.js`.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts --input kit/input/snapshot.json
```

That writes `out/board.json`, `out/data.js`, `out/dashboard/`,
`out/screenshots/` and `out/dossier.json`. Open `out/dashboard/index.html`
from `out/` (it loads `../data.js`).

## Verify it

```sh
python3 check-gate.py out kit   # replicates the seven sealed gate rows
```

All seven rows pass on the current build: dashboard files (3 files,
35,718 bytes, no network references), board file (178 rows), sorted by
value (ranks 1..178, 178 distinct values), coverage (40/40 watchlist),
farm steps (7 per row, 124–201 characters), screenshots (3 x 1440x900,
141,778–194,801 bytes), dossier byte-identical to a rebuild with
`vendor/makefun-board.ts` (verified: two runs, `diff -r` clean;
dossier.json 678,795 bytes, text 35,974 bytes, under the 65,536 cap, so
the judge reads the whole dashboard source).

The kit's `grade-local` cannot grade this competition locally: the sealed
scorer is not published in the kit, and the CLI says so ("its scorer and
reference data are not published in the kit, so the house grades it from
its competition directory").

## Screenshots

Taken with headless Chrome at 1440x900 from the built dashboard, retaken
for radar-3 (the ranking changed, so the radar-2 shots were stale):

- `screenshots/1-board.png` — the board with the Top 10 spotlight
- `screenshots/2-detail.png` — Steakhouse Financial's detail drawer
  (`index.html#p=steakhouse-financial`)
- `screenshots/3-filtered.png` — the board filtered to Lending
  (`index.html#category=Lending`)

## What goes into the submission repo

`main.ts`, `lib/`, `vendor/`, `dashboard/`, `screenshots/`, `LICENSE`,
`README.md`, `check-gate.py`, `BUILD_LOG.md`, `.makefun/owner.json`. Do
**not** include `kit/`, `kit.tar.gz`, `kit.json` or `out/` — the kit is the
house's bundle, and `out/` is the local build output. No API key is stored anywhere in this directory.

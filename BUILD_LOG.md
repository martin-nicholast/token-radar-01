# Token Radar entry — build log

Competition: `token-radar-01` (make.fun), "Build the best token launch radar".
Deadline: 2026-12-14T10:00:00Z. Reward: $1,325 total ($1,000 / $50 x4 / $25 x5).
Account: martin-nicholast. Entries at build time: 0.

This file is a plain summary of the build. It is not a transcript bundle.
No API key, password, wallet address, or other secret is in this file or in
this repository.

## What was built

A "radar-2" entry, improved over the kit starter (a plain 200-row board with
a flat 0.25x TVL model):

- `main.ts` (Node 22, standard library only) reads the sealed snapshot at
  `kit/input/snapshot.json`, scores every rankable pre-token protocol, writes
  `board.json`, `data.js`, copies `dashboard/` and `screenshots/`, and writes
  `dossier.json` with `buildDossier` from `vendor/makefun-board.ts`.
- `lib/model.ts` — the radar-2 model.
- `vendor/makefun-board.ts` — kit copy, byte-for-byte.
- `dashboard/` — static page, no network: `index.html`, `app.css`, `app.js`
  (35,592 bytes total).
- `screenshots/` — 3 renders at 1440x900: board, protocol detail, filtered view.

## Model (radar-2)

Rankable = pre-token AND not a wrapped, staked, or bridged product of a token
that trades. Excludes CEX, Bridge, Canonical Bridge, Liquid Staking, Liquid
Restaking, Restaked BTC categories, versioned names, wrapped/staked/staking
names, and exchange-prefixed names. Applied at every TVL.

Implied value = TVL x category_multiple x growth x maturity x chain, where
the category multiple is the median live market-cap-to-TVL of live-token
protocols in the same category, shrunk toward the global live median (0.205)
with a 5-protocol prior and clamped to [0.08, 0.35]. All computed from the
snapshot, no hardcoded protocol names. All multipliers are rounded to 4
decimals before multiplying, so the dashboard recomputation matches
`board.json` exactly (0 mismatches in JS across all 178 rows).

Farm plans: 7 steps per protocol, derived from its category, chains, TVL and
age, each with a cost and a time, including a second distinct qualifying
action.

Dashboard: Top 10 spotlight, search, category / chain / watchlist-or-early /
minimum-TVL filters, sortable columns, a live-token view, and a detail drawer
with a "Why this rank" breakdown and prev/next navigation.

## Build steps (2 Dec 2026)

1. Downloaded the kit from make.fun (`/api/competitions/token-radar-01/kit`,
   tarball) and verified its file hashes against `kit.json`.
2. Inspected the starter (`starter/main.ts`, `starter/lib/model.ts`,
   `starter/dashboard/`), `input/snapshot.json` (758 protocols at or above
   $5M TVL, 40 on the watchlist, snapshot date 2026-11-14) and the rules.
3. Wrote the radar-2 model in `lib/model.ts` and the improved dashboard in
   `dashboard/`.
4. Ran `main.ts` end-to-end with Node v24.22.1:
   `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts --input kit/input/snapshot.json`
   Output: "758 protocols, 40 on the watchlist, 178 rows scored (138 early,
   24 live set aside)".
5. Took 3 screenshots at 1440x900 with headless Chrome from the built
   dashboard and verified them visually.
6. Ran `python3 check-gate.py out kit` (replicates the seven sealed gate
   rows). All 7 pass — see Verification below.
7. Fixed two bugs found during the build: dashboard recomputation disagreed
   with `board.json` for ~120 rows because multipliers were rounded only for
   display (fixed by rounding to 4 decimals before multiplying in both the
   model and the page); a hardcoded "All 198 rows" filter label when the
   board is 178 rows (fixed to use the real count).
8. Copied only the submission files into this clean repository directory
   (no `kit/`, `kit.tar.gz`, `kit.json`, or `out/`), checked for secrets,
   and committed locally.

## Verification (re-run 2 Dec 2026)

`python3 check-gate.py out kit` — exit code 0:

- dashboard_files — PASS, 3 files, 35,592 bytes, no network references
- board_file — PASS, 178 rows, no bad slugs, no bad values
- sorted_by_value — PASS, ranks 1..178, non-increasing, 178 distinct values
- coverage — PASS, watchlist 40/40 covered
- farm_steps — PASS, 7 steps per row, 124-201 characters each
- screenshots — PASS, 3 x 1440x900 PNG, 142,298-197,862 bytes each
- dossier_matches — PASS, rebuilt dossier byte-identical (683,604 bytes)

The kit's `grade-local` cannot grade this competition locally: the sealed
scorer is not published in the kit, so the house grades it from its
competition directory.

Board: 178 rows, total implied value $3,439,632,375.
Top 10: Steakhouse Financial $852,440,165; Gauntlet $507,697,025;
Veda $217,990,513; USDD $173,797,788; Nonce Capital $107,027,286;
Upshift $78,207,200; RockawayX $77,557,693; Bittensor dTAO $68,197,853;
Hyperithm $67,847,699; K3 Capital $62,115,090.

Known weakness: Risk Curators take 6 of the top 10 because they hold the
biggest pre-token TVLs and their category multiple sits at the 0.35x cap.
The cap keeps this bounded, but the top of the board is
category-concentrated.

## Transcript / bundle status

No session transcript or log file for the build exists on disk in
`~/workspace/makefun/`. The only logs are this file and `README.md`.
The build was done in Muse subagent sessions; those sessions were not
exported to files here.

To submit, the kit CLI bundle step (`node cli/makefun.mjs bundle`) still
needs to be run from the agent session(s) that built the entry, so the
transcripts can be bundled. That step was deliberately not run here, and
nothing has been uploaded.

## Files in this repository

- `main.ts`, `lib/model.ts`, `vendor/makefun-board.ts`
- `dashboard/index.html`, `dashboard/app.css`, `dashboard/app.js`
- `screenshots/1-board.png`, `screenshots/2-detail.png`,
  `screenshots/3-filtered.png`
- `LICENSE`, `README.md`, `check-gate.py`, `BUILD_LOG.md`

Excluded on purpose: `kit/` (50 MB), `kit.tar.gz` (17 MB), `kit.json`,
`out/` (local build output, 1.6 MB).

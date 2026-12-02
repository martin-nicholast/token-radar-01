# Token Radar — BUILD_LOG.md

## radar-3 (2 Dec 2026): one-model-rule fix for the Risk Curators pile-up

### The weakness (radar-2, submitted commit 520e1bb4328761d6e89653ec26855bec817a624e)

Risk Curators took 6 of the top 10, all at the 0.35 category-multiple cap.
Computed from `kit/input/snapshot.json` (758 protocols, 128 live-token):

- Risk Curators has exactly **1** live-token comparable: Api3,
  mcap/TVL **2.9747** — about 14x the global live median (**0.2138**).
- Radar-2 shrank that single ratio with a 5-protocol prior to 0.674, and
  the 0.35 cap still let it through, so the multiple for all 33 pre-token
  Risk Curators rows was set by one protocol's ratio. 14 categories sat
  at the 0.35 cap under radar-2.
- 11 categories have exactly one live comparable (Chain 3.026, Collateral
  Management 12.16, Prediction Market 400.20, NFT Marketplace 2.00,
  Options 1.51, Decentralized AI 2.06, and others) — every one of them
  had the same single-sample problem.

### Alternatives simulated (same snapshot, same model otherwise)

- 20-protocol prior, cap 0.35: Risk Curators 0.3453 — barely moves; the
  cap still binds. Not enough on its own.
- Cap 0.25, prior 5: top 10 improves (4 Risk Curators, 5 categories) but
  also caps Dexs at 0.25, although Dexs has 11 live comparables and a
  median of 0.342 — it punishes well-evidenced categories.
- Minimum 3 live comparables: also discards Onchain Capital Allocator's
  two agreeing tiny ratios (0.006, 0.019) and lifts Veda $218M → $298M.
  Discards real signal; rejected.

### The fix (chosen)

`lib/model.ts`, `categoryMultiples`, new constant
`MODEL.min_live_comparables = 2`: a category with fewer than two live
comparables has no median of its own and uses the global live median.
A median of one observation is not a median. Nothing else changed:
same 5-protocol shrink prior, same [0.08, 0.35] clamp, same growth /
maturity / chain multipliers. Risk Curators 0.35 → **0.2138**; Dexs
(0.3022, n=11) and RWA (0.2530, n=9) untouched.

### Before / after top 10 (implied value, USD)

| Rank | radar-2 | radar-3 |
| --- | --- | --- |
| 1 | Steakhouse Financial (Risk Curators) 852,440,165 | Steakhouse Financial (Risk Curators) 520,719,164 |
| 2 | Gauntlet (Risk Curators) 507,697,025 | Gauntlet (Risk Curators) 310,130,354 |
| 3 | Veda (Onchain Capital Allocator) 217,990,513 | Veda (Onchain Capital Allocator) 217,990,513 |
| 4 | USDD (CDP) 173,797,788 | USDD (CDP) 173,797,788 |
| 5 | Nonce Capital (Risk Curators) 107,027,286 | Upshift (Onchain Capital Allocator) 78,207,200 |
| 6 | Upshift (Onchain Capital Allocator) 78,207,200 | Bittensor dTAO (Dexs) 68,197,853 |
| 7 | RockawayX (Risk Curators) 77,557,693 | Nonce Capital (Risk Curators) 65,378,382 |
| 8 | Bittensor dTAO (Dexs) 68,197,853 | OnRe (RWA) 60,852,405 |
| 9 | Hyperithm (Risk Curators) 67,847,699 | OpenTrade (RWA) 53,591,093 |
| 10 | K3 Capital (Risk Curators) 62,115,090 | Plume Vaults (RWA) 48,796,333 |

- Top 10 categories: radar-2: 4 distinct (6 Risk Curators, 2 Onchain
  Capital Allocator, 1 CDP, 1 Dexs). radar-3: 5 distinct (3 Risk
  Curators, 3 RWA, 2 Onchain Capital Allocator, 1 CDP, 1 Dexs).
- Top 20 categories: radar-2: 8 distinct. radar-3: 9 distinct
  (7 Risk Curators, 5 RWA, 2 Onchain Capital Allocator, 1 each CDP,
  Dexs, Collateral Markets, Chain, Payments, Stablecoin Wrapper).
- Total implied value: $3,439,632,375 → $2,659,632,766. More
  conservative, because the $852M rested on one protocol's ratio.
- Rows still 178, watchlist 40/40, 7 farm steps per row (124–201 chars),
  178 distinct implied values, ranks 1..178.

### Files changed (radar-2 → radar-3)

- `lib/model.ts` — header comment, `ModelConstants.min_live_comparables`,
  `MODEL.min_live_comparables = 2`, `MODEL_VERSION = 'radar-3'`,
  `categoryMultiples` single-comparable fallback; fixed two stale
  comments ("3-protocol prior" → 5, "198 rows" → 178).
- `main.ts` — version comment radar-2 → radar-3 (and the same stale
  "198 rows" → 178).
- `dashboard/app.js` — version comments; the model panel now renders the
  shrink prior and the minimum-comparables rule from `data.js` instead of
  a hardcoded "3-protocol prior" (which disagreed with the model).
- `dashboard/app.css`, `dashboard/index.html` — version label radar-3.
- `screenshots/1-board.png`, `2-detail.png`, `3-filtered.png` — retaken
  at 1440x900 from the radar-3 build (the radar-2 shots showed the old
  ranking). Board, Steakhouse Financial detail drawer, Lending filter.
- `README.md` — radar-3 section, corrected global live median 0.205 →
  0.2138, updated verification figures.
- `BUILD_LOG.md` — this file (new; the radar-2 repo had none on disk).
- `.makefun/owner.json` — claim file, wallet
  EKhNvTmbEC9AienRtjF6UMtHtMCKcykuzTrSzrfYJoBb (same wallet as the
  radar-2 submission).

### Verification (2 Dec 2026, Node v24.22.1)

- `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts --input
  ../token-radar-01/kit/input/snapshot.json` — 758 protocols, 40
  watchlist, 178 rows (138 early, 24 live set aside).
- Two runs into `out/` and `out2/`: `diff -r` clean — board, data,
  dashboard, screenshots and `dossier.json` byte-identical on rebuild.
- `python3 check-gate.py out ../token-radar-01/kit` — all 7 rows PASS:
  dashboard_files (3 files, 35,718 bytes, no network refs), board_file
  (178 rows), sorted_by_value (ranks 1..178, 178 distinct values),
  coverage (40/40), farm_steps (7 per row), screenshots (3 x 1440x900,
  141,778–194,801 bytes), dossier_matches (byte-identical rebuild;
  dossier.json 678,795 bytes, text 35,974 bytes — under the 65,536 cap,
  so the judge reads the whole dashboard source).
- Screenshots taken with headless Chrome (CDP, 1440x900, no network)
  and viewed: board shows the new top 10 and $2.66B total; detail
  drawer shows Steakhouse Financial, category multiple 0.2138x, and the
  page recomputing $520.7M, "the same number board.json carries";
  filtered view shows Category Lending, 14 rows.
- No network was used by the dashboard (local `file://` render of
  `out/dashboard/index.html` + `out/data.js`); no API key or private key
  was used or copied anywhere in this work.

### radar-2 record (for reference)

- Submitted 2 Dec 2026, submission 01a235ca-bf47-70f4-b5a1-d47d73117566,
  commit 520e1bb4328761d6e89653ec26855bec817a624e, all checks passed,
  grading underway, result due 2026-12-28. 1 of 10 submissions used.
  Deadline 2026-12-14T10:00:00Z; last submission before the deadline is
  final.

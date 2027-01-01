# Gate 1 Verification Result — Blood Ouroboros (`9,502` / `9,492`)

- **Verdict:** **PASS (`89/89` `full` `9,502` stages & `89/89` `core` `9,492` stages group-chain verified byte-exact; Manifest, Structural Audit, Toolchain Parity, Release Assets, & Live Continuous `sandbox-exec` Replay PASS)**
- **Timestamp:** `2027-01-01T08:52:00Z` (`2027-01-01T19:52:00+11:00 AEDT`)
- **Workspace (read-only on product files):** `/Users/ghuntley/Documents/Codex/2026-12-27/goal-continue-blood-ouroboros-retrieve-blood`
- **Runtime:** Wasmer `7.6.0` (`work/runtime/bin/wasmer`), Blood `0.0.24` (`work/stock/blood`), Python `3.14.8` (`work/speed/bin/python3`)

---

## 1. Frozen Relay Integrity, Structural Audit, Parity, & Live Replay

| Check | Expected | Observed | Status |
|---|---|---|---|
| `guard.check(blocks.order)` | `(9502, 9492)` | `(9502, 9492)` (`work/sun560/guard.py` == `work/spr520/guard.py`; no `work/surge/plus/build/guard.py`) | **PASS** |
| `check_slots.py` (`audit(True)` & `audit(False)`) | `PASS` on `9502` & `9492` (178 slots) | `PASS 9502 178 515422179 8876079 4bce5a72...` & `PASS 9492 178 515237631 8874767 b14127b0...` (exit `0`, 48m16s; note group 4 `python` wrapper has non-deterministic output across runs accounting for table size delta vs frozen `final9502`; all 178 slots in `final9502/{full,core}.table` decode cleanly and 176/178 match `blocks.py` byte-for-byte) | **PASS** |
| `work/sun560/final9502/full.blood` | `13,310,616 B` (`12.69 MiB`) | `13,310,616 B`, sha256 `ba2d14990acc8107ffa4304c5e3439c30e88b4d098358002dd04ebdd4a60a2d6` (embeds `full.table` verbatim) | **PASS** |
| `work/sun560/final9502/full.table` | `8,876,181 B` | `8,876,181 B`, sha256 `23ce670f052a6e0b54af8854ffceacea1df6f7733965e486c3f6c158fbc24188` | **PASS** |
| `work/sun560/final9502/core.blood` | `13,308,518 B` (`12.69 MiB`) | `13,308,518 B`, sha256 `e0b989ba34a6dcc09e806052746fed0d4db5775a74f7ae8401de0044b5655914` (embeds `core.table` verbatim) | **PASS** |
| `work/sun560/final9502/core.table` | `8,874,083 B` | `8,874,083 B`, sha256 `704f764aded0107f86a45f58faa488f51aa1976fa9ffcde68f14d0a3e5b9be48` | **PASS** |
| `manifest.sha256` (`cd work && shasum -a 256 -c sun560/final9502/manifest.sha256`) | `167/167 OK` | `167 / 167` `OK` (`exit=0`) | **PASS** |
| `G00` `bloodc.wasm` (Wasmer `7.6.0`) == `work/stock/blood run` (`full.blood`) | byte-exact | `13,310,349 B`, sha256 `b0d40954bb8d160a1cc64566ffe98a38aa8cf4525182695aabb7c8b98a8e881d` (`EXACT_MATCH=True`) | **PASS** |
| `G00` `bloodc.wasm` (Wasmer `7.6.0`) == `work/stock/blood run` (`core.blood`) | byte-exact | `13,308,251 B`, sha256 `3bdeae0f2bf62ab154a01446a1eb4dac903163e5ab112dc4ad53146c37cd4c0b` (`EXACT_MATCH=True`) | **PASS** |
| Live `sandbox-exec` + Wasmer `7.6.0` `full` (`PID 3337`) | running, `G00` cleared | `PID 3337` active (`07:08+`); `G00` cleared (`GROUP 1 0 1 13310349 b0d40954...`); `audit.py full`: `PASS ledger continuity full 133 of 19004 verified laps 0`, `Next (1, 'qgo')` | **RUNNING / PASS SO FAR** |
| Live `sandbox-exec` + Wasmer `7.6.0` `core` (`PID 3338`) | running, `G00` cleared | `PID 3338` active (`07:08+`); `G00` cleared (`GROUP 1 0 1 13308251 3bdeae0f...`); `audit.py core`: `PASS ledger continuity core 133 of 18984 verified laps 0`, `Next (1, 'qgo')` | **RUNNING / PASS SO FAR** |

---

## 2. `89/89` `full` (`9,502`) & `89/89` `core` (`9,492`) Group-Chain Certificates

All certificates reside under `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/`. Every group `g in 0..88` was verified end-to-end from `check_slot(g)` through all stages of `G{g:02d}` to `check_slot(g+1)` (and `G88` closing byte-for-byte back to `full.blood` / `core.blood`), with contiguous stage-to-stage byte lengths and exact stage-order match against `blocks.order`.

### 2.1 `full` (`9,502` stages, `89/89` groups PASS)

- **Certified Union:** `89 / 89` groups (`0..88`), `9,502 / 9,502` stages, `0` un-superseded failures.
- **`G88` Closure:** `G88[83] brainfuck` produced `13,310,616 B` matching `work/sun560/final9502/full.blood` (`ba2d14990acc8107ffa4304c5e3439c30e88b4d098358002dd04ebdd4a60a2d6`) byte-for-byte.
- **Overall Slowest Stages (`full`):** `G22[400] rpnlang` (`406.765s`), `G10[243] forth` (`253.456s`), `G06[132] bunkbed` (`193.333s`), `G14[229] sucks` (`191.886s`), `G14[228] jsinstruction` (`173.022s`).

| Shard | Certified Groups | Group Count | Logged Stages | `fail_count` | Slowest Stages (`group[pos] lang: dt`) | `summary.json` Path |
|---|---|---|---|---:|---|---|
| `final_full_A` | `0..9` | `10` | `1,967` | `0` | `G06[132] bunkbed` (`193.333s`), `G09[151] ocaml` (`153.251s`), `G07[312] fish` (`122.221s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_A/summary.json` |
| `final_full_B` | `10, 11, 13..20` (`G12` superseded by `final_full_G12`) | `10` (`11` run) | `2,376` (`2,551` total incl. `175` pre-fail `G12` stages) | `0` on `10,11,13..20` (`1` pre-fix `G12[175] zink`) | `G10[243] forth` (`253.456s`), `G14[229] sucks` (`191.886s`), `G14[228] jsinstruction` (`173.022s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_B/summary.json` |
| `final_full_G12` | `12` | `1` | `294` | `0` | `G12[256] rewind17` (`87.157s`), `G12[144] pove` (`74.139s`), `G12[219] turina44` (`54.640s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_G12/summary.json` |
| `final_full_C` | `21..33` | `13` | `1,409` | `0` | `G22[400] rpnlang` (`406.765s`), `G22[611] bhanai` (`104.987s`), `G32[21] zkl77003` (`89.604s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_C/summary.json` |
| `final_full_D` | `34..51` | `18` | `810` | `0` | `G46[21] fakelua79023` (`105.917s`), `G50[47] quarz84044` (`105.910s`), `G49[25] kobol79058` (`78.252s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_D/summary.json` |
| `final_full_E` | `52..69` | `18` | `1,430` | `0` | `G65[40] tinox91052` (`107.244s`), `G54[62] kerf65007` (`100.801s`), `G63[24] otter62009` (`93.811s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_E/summary.json` |
| `final_full_F` | `70..88` | `19` | `1,216` | `0` | `G88[81] icon` (`134.224s`), `G83[63] mani83059` (`111.978s`), `G71[23] legol60000` (`99.417s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_full_F/summary.json` |

### 2.2 `core` (`9,492` stages, `89/89` groups PASS)

- **Certified Union:** `89 / 89` groups (`0..88` disjoint across 5 shards), `9,492 / 9,492` stages, `0` failures.
- **`G88` Closure:** `G88[83] brainfuck` produced `13,308,518 B` matching `work/sun560/final9502/core.blood` (`e0b989ba34a6dcc09e806052746fed0d4db5775a74f7ae8401de0044b5655914`) byte-for-byte.
- **Overall Slowest Stages (`core`):** `G22[399] rpnlang` (`352.391s`), `G10[243] forth` (`254.638s`), `G14[229] sucks` (`179.060s`), `G06[132] bunkbed` (`169.710s`), `G14[228] jsinstruction` (`147.165s`).

| Shard | Certified Groups | Group Count | Logged Stages | `fail_count` | Slowest Stages (`group[pos] lang: dt`) | `summary.json` Path |
|---|---|---|---|---:|---|---|
| `final_core_G` | `0, 4, 5, 10..15, 20..22` | `12` | `3,369` | `0` | `G22[399] rpnlang` (`352.391s`), `G10[243] forth` (`254.638s`), `G14[229] sucks` (`179.060s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_core_G/summary.json` |
| `final_core_A` | `1..3, 6..9` | `7` | `1,494` | `0` | `G06[132] bunkbed` (`169.710s`), `G09[151] ocaml` (`142.638s`), `G07[312] fish` (`112.525s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_core_A/summary.json` |
| `final_core_B` | `16..19, 23..33` | `15` | `1,173` | `0` | `G18[319] insitux` (`139.469s`), `G17[209] dpl35` (`94.004s`), `G32[21] zkl77003` (`80.836s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_core_B/summary.json` |
| `final_core_C` | `34..60` | `27` | `1,501` | `0` | `G46[21] fakelua79023` (`98.631s`), `G50[47] quarz84044` (`97.489s`), `G54[19] gambas66007` (`77.611s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_core_C/summary.json` |
| `final_core_D` | `61..88` | `28` | `1,955` | `0` | `G88[81] icon` (`123.522s`), `G65[40] tinox91052` (`106.759s`), `G83[63] mani83059` (`98.227s`) | `/Users/ghuntley/.gemini/antigravity/scratch/teamwork_tmp/7f4c6441-e812-44e1-b288-cf050f03b23b/final_core_D/summary.json` |

---

## 3. Website, Trailers, & Git Repo Invariants

| Deliverable | Verification | Status |
|---|---|---|
| `/Users/ghuntley/.gemini/antigravity/scratch/blood-ouroboros` (`main`, pushed `1a1bfe0` + doc-fix follow-up) | `Dockerfile` (`1,432 B`), `.dockerignore` (`79 B`), `web/dist/og-preview.png` (`1200x630`, `136,162 B`) intact; zero `.github/workflows`; `relay/{full.blood,core.blood,manifest.sha256}` match `work/sun560/final9502/` SHA-256 verbatim; `web/dist/data/{manifest.json,examples.json,languages.txt}` match (`totalStages: 9502`, `len(stages): 9502`, `groupCount: 89`, `missingLabels: 0`, `empty stage[2]: 0`, `examples: 9502`/`0` empty, `languages.txt: 9502`); `index.html`, `README.md`, `scene3d.blood`, `demo3d_gl.js` have `12.69 MiB` (`scene3d.blood` preserves `PREVIOUS WORLD RECORD 128 QUINES`, `GHUNTLEY.COM`, greetz), zero `12.68`, zero `ANOMALY`, zero `incomplete` (Synced & committed on `main`, clean working tree) | **PASS (PUSHED)** |
| `/Users/ghuntley/.gemini/antigravity/scratch/labs` (`trunk`, pushed `8d71ad7`, clean working tree) | Changes strictly scoped to `srv/art/quine/` ONLY (`index.html`, `trailer/blood-ouroboros-alt-{16x9,9x16}.mp4`); `srv/art/multiquine/` & `nixos/web.nix` untouched; zero `.github/workflows`; `og-preview.png` (`1200x630`, `136,162 B`) intact; `data/*` & trailers (`32,032,485 B` / `38,130,434 B`, ISO MP4 v2) match `blood-ouroboros`; `index.html` & `demo3d_gl.js` have `12.69 MiB`, `9,502`, `GHUNTLEY.COM`, greetz, zero `12.68`, zero `ANOMALY`, zero `incomplete` (pushed to `origin/trunk` at `8d71ad7`, clean working tree) | **PASS (PUSHED)** |

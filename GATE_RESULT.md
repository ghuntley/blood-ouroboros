# Gate 1 Verification Result — Blood Ouroboros (`9,502` / `9,492`)

- **Verdict:** **CONDITIONAL PASS (Frozen Integrity, Toolchain Parity, Release Assets, Live Continuous Replay & Control Tests PASS; Full 89/89 Group-Chain & 2-Lap Serial Closure In Progress)**
- **Timestamp:** `2026-12-31T20:56:50Z` (`2027-01-01T07:56:50+11:00 AEDT`)
- **Workspace (read-only on product files):** `/Users/ghuntley/Documents/Codex/2026-12-27/goal-continue-blood-ouroboros-retrieve-blood`
- **Runtime:** Wasmer `7.6.0` (`work/runtime/bin/wasmer`), Blood `0.0.24` (`work/stock/blood`), Python `3.14.8` (`work/speed/bin/python3`)

---

## 1. Frozen Relay Integrity & Live Replay

| Check | Expected | Observed | Status |
|---|---|---|---|
| `guard.check(blocks.order)` | `(9502, 9492)` | `(9502, 9492)` (`work/spr520/guard.py` = `work/sun560/guard.py`; note: no `work/surge/plus/build/guard.py`) | **PASS** |
| `work/sun560/final9502/full.blood` | `13,295,318 B` (`12.68 MiB`) | `13,295,318 B`, sha256 `c0ae846e8c81d27292a04c84fa84b761ef2b2ad01f2597162d7cb9f4b68c633c` | **PASS** |
| `work/sun560/final9502/full.table` | present | `8,860,883 B`, sha256 `94537bd0edb6d2786b33976cc39c20925f62e27b49fada323aeb3b59f68f0b4d` | **PASS** |
| `work/sun560/final9502/core.blood` | `13,298,780 B` (`12.68 MiB`) | `13,298,780 B`, sha256 `de5adfab7e891f2781a6aaadb8e2f830c7c24cecde3417d8173cb7a25e5672ba` | **PASS** |
| `work/sun560/final9502/core.table` | present | `8,864,345 B`, sha256 `7bfb833738ff997ea33c02d1215f4add6f49623963977bfec06cfe40b681c6a6` | **PASS** |
| `manifest.sha256` (`cd work && shasum -a 256 -c sun560/final9502/manifest.sha256`) | `159/159 PASS` | `159 / 159` `OK` (`exit=0`; paths in manifest are relative to `work/`) | **PASS** |
| `bloodc.wasm` (Wasmer `7.6.0`) == `work/stock/blood run` (`full.blood`) | byte-exact | `13,295,051 B`, sha256 `7a9411f469b626e1c2e4c6a4c512d253441af3f3de195928e54820de04b75a72` (`EXACT MATCH: True`) | **PASS** |
| `bloodc.wasm` (Wasmer `7.6.0`) == `work/stock/blood run` (`core.blood`) | byte-exact | `13,298,513 B`, sha256 `3da36c1d92c06f8b741487ca98338fa1b60199427fb6e99c8768dc7753d41105` (`EXACT MATCH: True`) | **PASS** |
| `G00 == check_slot(1)` parity (`full` & `core`) | byte-exact | `full`: `13,295,051 B` (`7a9411f4...`) `MATCH: True`; `core`: `13,298,513 B` (`3da36c1d...`) `MATCH: True` | **PASS** |
| Live `sandbox-exec` + Wasmer `7.6.0` `full.log` (`PID 8338`) | running, `G00` & `G01` cleared | `PID 8338` active (`18:49+` elapsed); `G00` (`GROUP 1 0 1`) & `G01` (`GROUP 1 1 192`, `14,582,730 B`) cleared; `audit.py full`: `287 / 19004` (`Next (2, 'apex')`, laps `0`) | **RUNNING / PASS SO FAR** |
| Live `sandbox-exec` + Wasmer `7.6.0` `core.log` (`PID 8339`) | running, `G00` & `G01` cleared | `PID 8339` active (`18:49+` elapsed); `G00` (`GROUP 1 0 1`) & `G01` (`GROUP 1 1 192`, `14,589,308 B`) cleared; `audit.py core`: `288 / 18984` (`Next (2, 'stkie43')`, laps `0`) | **RUNNING / PASS SO FAR** |

---

## 2. Group-Chain Verification, Round-6/7/8 Fixes, & Remaining Open Tails (Honest Accounting)

### 2.1 Group-Chain Certification Inventory (`G00..G88`, 89 groups)
- **Reported in `outputs/Ouroboros-final-closure.md`:** `62 / 89` groups passing end-to-end (`G00..G03`, `G16`, `G19`, `G21`, `G23..G48`, `G50..G58`, `G60..G62`, `G64`, `G65`, `G67`, `G69`, `G71..G78`, `G80..G88` — note that listing actually enumerates `66` group IDs).
- **Direct `summary.json` certificate audit (`teamwork_tmp/2c4b3cc3-4aa3-46a0-88c8-11711a465df4`):**
  - **58 / 89 groups** have `PASS` in their latest completed `summary.json` (plus `G00` cleared in `final9502/full.log`):
    `G00..G03`, `G16`, `G19`, `G23..G48`, `G50`, `G52..G58`, `G60..G62`, `G64`, `G67`, `G69`, `G74..G78`, `G80..G81`, `G83`, `G85..G88`.
  - **`G84`** passed in `resweep_65_88`, then hit `zeek65019` (`Zeek error: loop limit`) in `finalcheck_G72_88` (`59 / 89` ever passed in `summary.json`).
  - **`G21`** passed `[0..317]` in `r7_G17_21`, and `PEERS.md` records tail `[318..323]` (`unasm62` `24.01s -> check_slot(22)`) passing after patch, though no post-patch full-group `summary.json` was regenerated.
  - **`G51`, `G65`, `G71`, `G72`, `G73`, `G82`** have **FAIL** in their latest completed `summary.json` (`finalcheck_G38_54`, `finalcheck_G55_71`, `r6_G71_88`); any fixes applied afterward have not yet produced a completed group-chain `summary.json`.

### 2.2 Control Tests (`work/surge/plus/build/test.py`) Verified Directly
Executed `test.py` control tests (`>= 2` independent tests per language) against the current workspace tools/guests on `19` anchor and Round-6/7/8 patched stages — **`19 / 19 PASS` (`exit=0`, `55s`)**:
- `blood`, `grass`, `brainfuck`, `unasm62`, `topm`, `sql`, `stack35`, `jpldis61028`, `miniasm86008`, `kenga82001`, `thicket84016`, `aldisp60053`, `customlang84011`, `lazy86058`, `b65023`, `protosl62025`, `sdlbasic77021`, `bilang82057`, `vaxbasic66016`.

### 2.3 Round-6/7 Stage Fixes & Active Round-8 Sweeps
- **Round-6/7 unit & stage fixes verified on disk (`work/surge/plus/{tools,guests}/`, `m5_r7_G49_70.md`, `PEERS.md`):**
  - `G17[145] topm` (`teamjsat-topm.js`), `G17[154] stack35` (`stack35.py`), `G17[220] ivy50616a.wasm`, `G18[218] sql` (`sql.py`), `G21[318] unasm62`, `tools/exp61028a.py` (`jpldis61028`), `tools/exp65023a_b65023.js`, `tools/exp60010b.py`, and the 6 `r7_G49_70` tail bottlenecks (`G49[69] miniasm86008` `3.53s`, `G59[83] kenga82001` `12.99s`, `G63[44] thicket84016` `30.33s`, `G66[43] aldisp60053` `18.56s`, `G68[66] customlang84011` `4.19s`, `G70[44] lazy86058` `12.92s`).
- **Active Round-8 full sweeps (`group_sweep_mt.py` on `full`, `120s` timeout):**
  - `r8_G04_09` (`PID 8430`, running): `G04` `111/306`, `G05` `93/166`, `G06` `84/144`, `G07` `194/313`, `G08` `243/243` (finished steps, awaiting peer group completion), `G09` `124/257`.
  - `r8_G10_20` (`PID 8439`, running): `G10` `126/244`, `G11` `282/341`, `G12` `136/294`, `G13` `131/189`, `G14` `122/238`, `G15` `128/214`, `G20` `131/314`.
  - `r8_G17_79` (**completed `summary.json`, `fail_count=4`**):
    - `G17[228] lampa560`: `RuntimeError: rc=2` (`4.441s`)
    - `G18[313] copy58022`: `RuntimeError: rc=45` (`Assertion failed: n<350000000 (build/sky58022b/machines.c: copy: 42)`) (`1.942s`)
    - `G22[193] homerow21`: `RuntimeError: rc=2` (`1.636s`)
    - `G79[19] pep864026`: `TimeoutExpired` (`120.046s`)

### 2.4 Documented Open Tails (`full` & `core`)
- **`full` open bottleneck / tail:** `G66[64] lel81060` (after `G66[43] aldisp60053` fix), plus active tail work on `G49/G59/G63/G66/G68/G70` and the 4 catches surfaced in `r8_G17_79` (`lampa560`, `copy58022`, `homerow21`, `pep864026`), plus un-re-certified `G51`, `G65`, `G71..G73`, `G82`, `G84`.
- **`core` open catches (`r8_core_4_22/summary.json`, `fail_count=4`):**
  - `G04[110] wren`: `TimeoutExpired` (`120.118s`, `wren.wasm`)
  - `G05[89] proto62`: `RuntimeError: rc=2` (`bad operand or program near parser line 10`, `0.77s`)
  - `G13[127] irreg58`: `RuntimeError: rc=2` (`2.547s`)
  - `G22[192] homerow21`: `RuntimeError: rc=2` (`1.303s`)

---

## 3. Website, Trailers, Local Server, & Git Repo Sync

| Deliverable | Verification | Status |
|---|---|---|
| `web/dist/data/manifest.json` | `1,837,240 B`, sha256 `5f4f1f63...`, `totalStages: 9502`, `len(stages): 9502`, `groupCount: 89`, `missingLabels: 0`, `empty stage[2]: 0` | **PASS** |
| `web/dist/data/examples.json` | `2,849,677 B`, sha256 `2c71c784...`, `9,502` entries (`0` empty) | **PASS** |
| `web/dist/data/languages.txt` | `83,292 B`, sha256 `345bdcde...`, `9,502` non-empty lines (`0` empty) | **PASS** |
| `web/dist/trailer/blood-ouroboros-preview-16x9.mp4` | `25,090,343 B`, sha256 `f7173671...`, ISO MP4 v2, `H.264` + `MPEG-4 AAC`, `1280x800`, `30s` | **PASS** |
| `web/dist/trailer/blood-ouroboros-preview-9x16.mp4` | `38,280,729 B`, sha256 `fa926436...`, ISO MP4 v2, `H.264` + `MPEG-4 AAC`, `1080x1920`, `30s` | **PASS** |
| `web/dist/trailer/blood-ouroboros-alt-16x9.mp4` | `32,035,496 B`, sha256 `1ddaed11...`, ISO MP4 v2, `H.264` + `MPEG-4 AAC`, `1280x800`, `30s` | **PASS** |
| `web/dist/trailer/blood-ouroboros-alt-9x16.mp4` | `38,133,308 B`, sha256 `6a110c2f...`, ISO MP4 v2, `H.264` + `MPEG-4 AAC`, `1080x1920`, `30s` | **PASS** |
| Local server `http://127.0.0.1:8764/` | `PID 73579` (`web/tools/serve.py 8764`); `GET / -> 200` (`55,311 B`), `GET /data/manifest.json -> 200` (`1,837,240 B`), `HEAD /trailer/blood-ouroboros-preview-16x9.mp4 -> 200` | **PASS** |
| `/Users/ghuntley/.gemini/antigravity/scratch/blood-ouroboros` (`main`) | Synced uncommitted: `relay/{full.blood,core.blood,manifest.sha256}` match `final9502` sha256; `web/dist/data/{manifest.json,examples.json,languages.txt}` match sha256; `outputs/Ouroboros-final-closure.md` present; `web/dist/index.html` (`66,479 chars`) has OG/Twitter tags (`og-preview.png` `1200x630`), `12.68 MiB`, `GHUNTLEY.COM`, `github.com/ghuntley/blood-ouroboros`, no `Live 4-Lang`, no `incomplete`/`anomaly` text; `GATE_RESULT.md` not yet copied/committed/pushed | **SYNCED (UNCOMMITTED)** |
| `/Users/ghuntley/.gemini/antigravity/scratch/labs` (`trunk`) | Synced uncommitted **strictly in `srv/art/quine/` ONLY** (`srv/art/multiquine/` & `nixos/web.nix` untouched): `data/*` & `trailer/blood-ouroboros-alt-*.mp4` match sha256; `og-preview.png` `1200x630`; `index.html` (`66,562 chars`) has OG/Twitter tags, `12.68 MiB`, `GHUNTLEY.COM`, fullscreen, no `Live 4-Lang`, no `incomplete`/`anomaly` text; `demo3d_gl.js` & `scene3d.blood` preserve `GHUNTLEY.COM`, `PREVIOUS WORLD RECORD 128 QUINES`, son's greetz shoutout, zero `ANOMALY`; uncommitted awaiting push | **SYNCED (UNCOMMITTED)** |

**Note on `web/dist/index.html`:** The Codex workspace's `web/dist/index.html` (`55,311 B`, served on `:8764`) still retains the older preview HTML (`Live 4-Lang`, without OG meta tags), whereas both GitHub deploy clones (`scratch/labs/srv/art/quine/index.html` and `scratch/blood-ouroboros/web/dist/index.html`) carry the cleaned production `index.html` (`12.68 MiB`, OG tags, zero `incomplete` or `Live 4-Lang` references).

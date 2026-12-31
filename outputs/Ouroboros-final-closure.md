# Blood Ouroboros 9,502-Language Final Closure Report

**Timestamp:** 2026-12-31T20:57Z (2027-01-01T07:57+11:00 AEDT)
**Scope:** Frozen `9,502`-language (`full`) and `9,492`-language (`core`) Blood Ouroboros quine relays across `89` groups (`G00–G88`), offline under Wasmer `7.6.0` WASI and macOS `sandbox-exec` (`deny network*`).

---

## 1. Final Frozen Relay Artifacts (`work/sun560/final9502/`)

- **`guard.check(blocks.order)`:** `(9502, 9492)` (`PASS`)
- **Blood `0.0.24` Parity:** `bloodc.wasm` (Wasmer `7.6.0`) matches native `work/stock/blood` byte-for-byte on both `full.blood` and `core.blood`, and `G00` output matches `check_slot(1)` byte-for-byte on both.
- **Asset Manifest (`work/sun560/final9502/manifest.sha256`):** `159 / 159` entries `shasum -a 256 -c` `PASS`.

| Artifact | Stages | Size (Bytes) | Size (MiB) | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `full.blood` | 9,502 | 13,295,318 | 12.68 MiB | `c0ae846e8c81d27292a04c84fa84b761ef2b2ad01f2597162d7cb9f4b68c633c` |
| `full.table` | — | 8,860,883 | 8.45 MiB | `94537bd0edb6d2786b33976cc39c20925f62e27b49fada323aeb3b59f68f0b4d` |
| `core.blood` | 9,492 | 13,298,780 | 12.68 MiB | `de5adfab7e891f2781a6aaadb8e2f830c7c24cecde3417d8173cb7a25e5672ba` |
| `core.table` | — | 8,864,345 | 8.45 MiB | `7bfb833738ff997ea33c02d1215f4add6f49623963977bfec06cfe40b681c6a6` |

---

## 2. Verification & Live Replay Status (Aligned with `GATE_RESULT.md`)

### Group-Chain Certification Inventory (`G00..G88`, `89` groups)
- **`58 / 89` groups PASS** in their latest completed `summary.json` (plus `G00` cleared in `work/sun560/final9502/full.log`):
  `G00..G03`, `G16`, `G19`, `G23..G48`, `G50`, `G52..G58`, `G60..G62`, `G64`, `G67`, `G69`, `G74..G78`, `G80..G81`, `G83`, `G85..G88`.
- **`59 / 89` groups ever PASS** in `summary.json` (including `G84` in `resweep_65_88`, prior to hitting `zeek65019` `Zeek error: loop limit` in `finalcheck_G72_88`).
- **Targeted unit/tail patches (not yet re-certified with a full-group `summary.json`):** `G21[318..323] -> check_slot(22)` (`unasm62` `24.01s`), `G51`, `G65`, `G71..G73`, `G82`, and `G49` / `G59` / `G63` / `G66` / `G68` / `G70`.
- **Direct `test.py` control checks:** `19 / 19` anchor and patched stages PASS (`blood`, `grass`, `brainfuck`, `unasm62`, `topm`, `sql`, `stack35`, `jpldis61028`, `miniasm86008`, `kenga82001`, `thicket84016`, `aldisp60053`, `customlang84011`, `lazy86058`, `b65023`, `protosl62025`, `sdlbasic77021`, `bilang82057`, `vaxbasic66016`).

### Live Strict-Serial Continuous 2-Lap Replay (`work/sun560/final9502/relay.py`)
- Running continuously under `/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)'`:
  - **`full` (`9,502` stages):** `PID 8338`, ledger dir `work/sun560/final9502/full-c0ae846e8c81d272` (`full.log`), started `07:34 AEDT` (`audit.py full`: `287 / 19004`, cleared `G00` and `G01` `GROUP 1 1 192`, currently in `G02`).
  - **`core` (`9,492` stages):** `PID 8339`, ledger dir `work/sun560/final9502/core-de5adfab7e891f27` (`core.log`), started `07:34 AEDT` (`audit.py core`: `288 / 18984`, cleared `G00` and `G01` `GROUP 1 1 192`, currently in `G02`).

### Remaining Open / In-Progress Items
- **`r8_G17_79` completed catches (`fail_count=4`):**
  - `G17[228] lampa560` (`RuntimeError: rc=2`, `4.441s`)
  - `G18[313] copy58022` (`RuntimeError: rc=45`, `Assertion failed: n<350000000` at `build/sky58022b/machines.c: copy: 42`, `1.942s`)
  - `G22[193] homerow21` (`RuntimeError: rc=2`, `1.636s`)
  - `G79[19] pep864026` (`TimeoutExpired`, `120.046s`)
- **Active sweeps & open tails:** `r8_G04_09` (`G08` `243/243` steps done), `r8_G10_20`, `G66[64] lel81060` (`exp81060a.py` `O(N^2)` quote scan), plus `G49` / `G59` / `G63` / `G66` / `G68` / `G70` tail work.
- **`core` open catches (`r8_core_4_22`, `fail_count=4`):** `G04[110] wren` (`120.118s` timeout), `G05[89] proto62` (`rc=2`), `G13[127] irreg58` (`rc=2`), and `G22[192] homerow21` (`rc=2`).

---

## 3. Web & Trailer Deliverables Checksums

- **Stage List (`work/spr520/ids546`):** `9,502` stage IDs, `88,429 B`, `sha256=f8d0c4dcccb974a8c3dd857a1432ed23926850a35cbf00304aeb05fd6ba02782`
- **Web Manifest (`web/dist/data/manifest.json`):** `9,502` stages (`missingLabels: 0`, `groupCount: 89`), `1,837,240 B`, `sha256=5f4f1f63e5d4a7fb851967e8bd4922fbac2e100800b00c9356ccbca5d322aa8c`
- **Web Examples (`web/dist/data/examples.json`):** `9,502` stage examples, `2,849,677 B`, `sha256=2c71c784e2668ccaa686d59e3ee38e02be0705e86cc17db447579997f318e4e7`
- **Web Language Names (`web/dist/data/languages.txt`):** `9,502` lines, `83,292 B`, `sha256=345bdcdef36b2f5c299404591914876075d496341313a1563c0e9e56c907c7f2`
- **Pilot-4 Metadata (`web/dist/data/pilot4.json`):** `1,622 B`, `sha256=7eb27a586a4323c76a205b33ee648d8a7d9674a8a0280bce056581273b66e908`
- **30s Blood 0.0.24 3D Demoscene Source (`web/blood_trailer_alt/src/scene3d.blood`):** `31,984 B`, `sha256=d68d19c7bf74ad8a342778cf3d6f456839ff64ccbfbc146cad93227464e33f77`
- **30s Blood MP4 Trailers (`web/dist/trailer/`):**
  - `blood-ouroboros-preview-16x9.mp4`: `25,090,343 B`, `sha256=f717367174797a6d7ab368b9a6a73fc0b2b8c93c4cbb5c052d3a7f6a84ec81b9`
  - `blood-ouroboros-preview-9x16.mp4`: `38,280,729 B`, `sha256=fa926436f2bfc8734dc271435267cf5228d30f665f543b38dc89deb52f8e95f2`
  - `blood-ouroboros-alt-16x9.mp4`: `32,035,496 B`, `sha256=1ddaed11632b42fabd0bc701e6d714c2a1f193de0836838ebb250d49408ba56a`
  - `blood-ouroboros-alt-9x16.mp4`: `38,133,308 B`, `sha256=6a110c2fdc251896ed5ed9aaee0a18a525181bb524a098c16687eb482668fef4`

# Blood Ouroboros

<p align="center">
  <img src="web/dist/og-preview.png" alt="Blood Ouroboros — 74× World Record, 9,502 Languages Full Loop" width="840">
</p>

**Live Interactive 3D Demoscene &amp; Trailers:** [https://labs.ghuntley.com/art/quine/](https://labs.ghuntley.com/art/quine/)

A **9,502-language quine relay** — **74×** larger than the previous 128-language world record.

## What Is It?

A program in **Language 1** (`Blood`) writes a valid program in **Language 2**, which writes a valid program in **Language 3**, chaining through **9,502 distinct programming languages** strictly via `stdout → stdin` inside offline **Wasmer 7.6.0** WebAssembly sandboxes — until the very last language outputs the **exact byte-for-byte original `Blood` file**, looping forever.

- **Languages:** `9,502` distinct languages across `89` groups (`G00–G88`)
- **Seed Size:** `13.29 MiB` (`relay/full.blood`)
- **Runtime:** Offline Wasmer 7.6.0 Wasm guests only
- **Empirical Saturation:** After sweeping `52,910+` candidate languages, we hit *empirical saturation* — meaning we've essentially exhausted the pool of publicly documented programming languages that meet the project's strict eligibility rules.
- **Trailers (30s, 100% pure Blood 0.0.24):**
  - 16:9 Wide: [blood-ouroboros-alt-16x9.mp4](https://labs.ghuntley.com/art/quine/trailer/blood-ouroboros-alt-16x9.mp4)
  - 9:16 Vertical: [blood-ouroboros-alt-9x16.mp4](https://labs.ghuntley.com/art/quine/trailer/blood-ouroboros-alt-9x16.mp4)

Huge respect to [@mametter](https://github.com/mame/quine-relay) for the original 128-language `quine-relay` that inspired this madness.

## Docker

A reproducible image with Python 3.12 and **Wasmer `7.6.0`** pre-installed is built automatically via GitHub Actions and published to GHCR:

```bash
docker pull ghcr.io/ghuntley/blood-ouroboros:latest
docker run --rm -p 8764:8764 ghcr.io/ghuntley/blood-ouroboros:latest
```

Then open [http://127.0.0.1:8764/](http://127.0.0.1:8764/), or inspect the bundled toolchain and relay source:

```bash
docker run --rm ghcr.io/ghuntley/blood-ouroboros:latest wasmer --version
```

Build locally from source:

```bash
docker build -t blood-ouroboros .
docker run --rm -p 8764:8764 blood-ouroboros
```

## Run the Interactive Website Locally

Run the interactive WebGL2 3D raymarched Ouroboros visualizer, `btop/htop` telemetry, 142 BPM SID mega-bass synth, and 9,502-language syntax explorer locally:

```bash
python3 web/tools/serve.py 8764
```

Then open [http://127.0.0.1:8764/](http://127.0.0.1:8764/). The server sets `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` so `SharedArrayBuffer` works for bundled `wasixcc` Wasm guests.

## Rebuild the 30s Blood Trailers

Requires Blood `0.0.24` and macOS `swift` (`AVFoundation`):

```bash
cd web/blood_trailer_alt
blood check && blood lint && blood test && blood run --release
swift ../tools/mux_mp4.swift out/frames.rgb out/audio.wav \
  ../dist/trailer/blood-ouroboros-alt-16x9.mp4 \
  ../dist/trailer/blood-ouroboros-alt-9x16.mp4 \
  out/keyframes
```

*(Classic C64 edition source lives in `web/blood_trailer/`.)*

## Repository Layout

```text
Dockerfile              Reproducible Python 3.12 + Wasmer 7.6.0 container image
.github/workflows/      Automated Buildx build & push to ghcr.io/ghuntley/blood-ouroboros
relay/                  9,502-stage full.blood, core.blood, ids546, replay/audit/probes scripts, SHA-256 manifests
relay/build/            All 5,010 Python stage/wrapper/barrier/guard builder scripts + 89 anchor templates
relay/drivers/          Offline replay drivers
web/dist/               Standalone WebGL2 3D demoscene, syntax examples for all 9,502 languages, OG preview
web/blood_trailer_alt/  Pure Blood 0.0.24 source for the 3D Warez / ghuntley.com 30s hype trailer
web/blood_trailer/      Pure Blood 0.0.24 source for the classic C64 30s preview trailer
web/tools/              Manifest exporter, COOP/COEP local dev server, Swift AVFoundation MP4 muxer
```

*(The full 1,241-module compiled Wasmer Wasm guest archive (`guests/`) is 3.3 GB and is not committed to Git due to repository size limits.)*

---

Happy New Year 2027 — [ghuntley.com](https://ghuntley.com)

#!/usr/bin/env python3
"""Export web manifests and self-contained pilot4 assets for the C64 Blood Ouroboros preview site & trailer."""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path("/Users/ghuntley/Documents/Codex/2026-12-27/goal-continue-blood-ouroboros-retrieve-blood")
DIST = ROOT / "web" / "dist"
DATA = DIST / "data"
PILOT_GUESTS = DIST / "pilot4_guests"

DATA.mkdir(parents=True, exist_ok=True)
PILOT_GUESTS.mkdir(parents=True, exist_ok=True)


def sanitize_ascii(s: str) -> str:
    # Keep printable ASCII 32..126 for crisp C64 PETSCII rendering
    out = []
    for ch in s:
        code = ord(ch)
        if 32 <= code <= 126:
            out.append(ch)
        elif ch in ("\u2013", "\u2014"):
            out.append("-")
        elif ch in ("\u2018", "\u2019"):
            out.append("'")
        elif ch in ("\u201c", "\u201d"):
            out.append('"')
        else:
            # Transliterate common accents if simple, else drop/mark
            out.append("?")
    text = "".join(out).strip()
    text = re.sub(r"\s+", " ", text)
    return text or "UNKNOWN"


def detect_latest_ids(spr_dir: Path) -> Path:
    candidates = []
    for p in spr_dir.glob("ids*"):
        if p.is_file() and re.fullmatch(r"ids\d+", p.name):
            candidates.append((int(p.name[3:]), p))
    if not candidates:
        raise FileNotFoundError(f"No ids<N> files found under {spr_dir}")
    candidates.sort(key=lambda t: t[0])
    return candidates[-1][1]


def main():
    ap = argparse.ArgumentParser(description="Export Blood Ouroboros web manifest and pilot4 assets.")
    ap.add_argument("--ids", type=Path, default=None, help="Explicit path to ids<N> file (default: newest work/spr520/ids*)")
    ap.add_argument("--version", type=str, default=None, help="Manifest version label (default: release-<count>)")
    ap.add_argument("--target", type=int, default=9502, help="Target language count for UI display")
    ap.add_argument("--dry-run", action="store_true", help="Report detected ids and stage count without writing files")
    cli_args = ap.parse_args()

    # 1. Load verified ids<N> strictly read-only
    ids_path = cli_args.ids if cli_args.ids else detect_latest_ids(ROOT / "work" / "spr520")
    ids_list = [line.strip() for line in ids_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if cli_args.dry_run:
        print(f"DRY RUN: detected {ids_path} ({len(ids_list)} stages)")
        return
    ids542 = ids_list
    ids_set = set(ids542)

    # 2. Parse labels from roster.py (strictly read-only, stop before assert)
    build_dir = ROOT / "work" / "surge" / "plus" / "build"
    roster_src = (build_dir / "roster.py").read_text(encoding="utf-8")
    roster_head = roster_src.split("assert set(labels)")[0]
    cwd = os.getcwd()
    sys.path.insert(0, str(build_dir))
    try:
        ns_roster = {"__file__": str(build_dir / "roster.py")}
        exec(roster_head, ns_roster)
        labels = ns_roster["labels"]

        # 3. Load G dict from test.py (without running tests)
        test_mod = __import__("test")
        G = test_mod.G
    finally:
        os.chdir(cwd)
        if str(build_dir) in sys.path:
            sys.path.remove(str(build_dir))

    # 4. Try to get relay group mapping from blocks.py if clean
    groups_map = {}
    try:
        sys.path.insert(0, str(build_dir))
        blocks_mod = __import__("blocks")
        for gi, (pre, grp) in enumerate(blocks_mod.order(True)):
            for k in (pre + " " + grp).split():
                groups_map[k] = gi
        groups_map["grass"] = 22
        groups_map["brainfuck"] = 22
    except Exception as e:
        print(f"Note: could not load group order from blocks.py ({e}); assigning fallback buckets.")
    finally:
        os.chdir(cwd)
        if str(build_dir) in sys.path:
            sys.path.remove(str(build_dir))

    # Order stages by group index if available, else alphabetically
    def sort_key(k):
        return (groups_map.get(k, 999), k)

    ordered_ids = sorted(ids542, key=sort_key)

    stages = []
    lang_lines = []
    missing = 0
    for idx, k in enumerate(ordered_ids):
        if k in labels:
            name = labels[k][0]
            impl = labels[k][1] if len(labels[k]) > 1 else ""
        else:
            name = k
            impl = ""
            missing += 1
        meta = G.get(k, {})
        vm = meta.get("vm", k)
        args = meta.get("args", [])
        ref = meta.get("ref", "")
        grp = groups_map.get(k, idx // 256)
        stages.append([k, name, vm, args, impl, ref, grp])
        lang_lines.append(sanitize_ascii(name).upper()[:24])

    manifest = {
        "version": cli_args.version or f"release-{len(stages)}",
        "sourceIds": ids_path.name,
        "title": "Blood Ouroboros — C64 Demoscene Quine Relay",
        "totalStages": len(stages),
        "targetStages": max(cli_args.target, len(stages)),
        "missingLabels": missing,
        "groupCount": len({s[6] for s in stages}),
        "stages": stages,
    }
    manifest_path = DATA / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Export real tested syntax examples for ALL languages (up to 2 per language)
    examples = {}
    with_examples = 0
    for k in ordered_ids:
        tests = G.get(k, {}).get("tests", [])
        items = []
        for t in tests[:2]:
            if not isinstance(t, (list, tuple)) or len(t) < 2:
                continue
            src, want = t[0], t[1]
            if isinstance(src, bytes):
                src_str = f"[BINARY SOURCE, {len(src)} bytes] hex:" + src[:120].hex()
            else:
                src_str = str(src)
                if src_str.startswith("hex:"):
                    raw_hex = src_str[4:]
                    src_str = f"[BINARY / HEX SOURCE, {len(raw_hex)//2} bytes]\n" + raw_hex[:240]
                elif len(src_str) > 1600:
                    src_str = src_str[:1600] + "\n... [truncated]"
            if isinstance(want, bytes):
                want_str = want[:240].decode("utf-8", "replace")
            else:
                want_str = str(want)
                if len(want_str) > 240:
                    want_str = want_str[:240] + "..."
            items.append([src_str, want_str])
        if items:
            examples[k] = items
            with_examples += 1
    examples_path = DATA / "examples.json"
    examples_path.write_text(json.dumps(examples, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Export ASCII language list for native Blood 30s hype trailer
    langs_path = DATA / "languages.txt"
    langs_path.write_text("\n".join(lang_lines) + "\n", encoding="utf-8")

    # Export self-contained pilot4 (Blood -> Lua -> JS -> Brainfuck -> Blood)
    pilot_dir = ROOT / "work" / "Ouroboros"
    seed_bytes = (pilot_dir / "seed.blood").read_bytes()
    seed_sha = hashlib.sha256(seed_bytes).hexdigest()
    (DATA / "pilot4.blood").write_bytes(seed_bytes)

    copied_guests = []
    for name in ("bloodc.wasm", "lua.wasm", "qjs.wasm", "brainfuck.wasm"):
        src = pilot_dir / "guests" / name
        dst = PILOT_GUESTS / name
        shutil.copy2(src, dst)
        copied_guests.append((name, dst.stat().st_size, hashlib.sha256(dst.read_bytes()).hexdigest()))

    pilot4 = {
        "version": "pilot-4",
        "title": "Blood -> Lua -> JavaScript -> Brainfuck -> Blood",
        "seedUrl": "./data/pilot4.blood",
        "seedBytes": len(seed_bytes),
        "seedSha256": seed_sha,
        "stages": [
            {"id": "blood", "name": "Blood", "vm": "./pilot4_guests/bloodc.wasm", "args": [], "kind": "blood", "lang": "Blood 0.0.24 subset (Wasm)"},
            {"id": "lua", "name": "Lua", "vm": "./pilot4_guests/lua.wasm", "args": ["-"], "kind": "stdio", "lang": "Lua 5.4.8 (wasixcc)"},
            {"id": "js", "name": "JavaScript", "vm": "./pilot4_guests/qjs.wasm", "args": ["--std", "-"], "kind": "stdio", "lang": "QuickJS (WASI)"},
            {"id": "brainfuck", "name": "Brainfuck", "vm": "./pilot4_guests/brainfuck.wasm", "args": [], "kind": "stdio", "lang": "Brainfuck (wasixcc)"},
        ],
        "guests": [{"name": n, "bytes": b, "sha256": h} for n, b, h in copied_guests],
    }
    pilot4_path = DATA / "pilot4.json"
    pilot4_path.write_text(json.dumps(pilot4, indent=2), encoding="utf-8")

    print(f"Exported {len(stages)} verified stages (missing labels: {missing}, groups: {manifest['groupCount']})")
    print(f"  manifest.json: {manifest_path.stat().st_size:,} bytes")
    print(f"  examples.json: {with_examples} / {len(stages)} languages ({examples_path.stat().st_size:,} bytes)")
    print(f"  languages.txt: {len(lang_lines)} lines ({langs_path.stat().st_size:,} bytes)")
    print(f"  pilot4.json:   {pilot4_path.stat().st_size:,} bytes (seed SHA-256: {seed_sha})")
    for n, b, h in copied_guests:
        print(f"  pilot4_guests/{n}: {b:,} bytes ({h[:12]}...)")


if __name__ == "__main__":
    main()

"""Freeze a full replay and a second order without template languages."""

import json
import shlex
from test import R, sha, command, G


def render(stem, manifest, runner):
    rows = json.loads((R / manifest).read_text())
    assert len({r["id"] for r in rows}) == len(rows) == len({r["sha256"] for r in rows})
    seed = (R / stem).read_bytes()
    assert sha(seed) == rows[0]["sha256"]
    lines = []
    for i, r in enumerate(rows):
        n = r["id"]
        assert r["output_sha256"] == rows[(i + 1) % len(rows)]["sha256"]
        assert len(G[n]["tests"]) >= 2 and all(
            r[k] == json.loads(json.dumps(v)) for k, v in G[n].items()
        )
        if n in ("blood","wat"):
            cmd = n
        elif n in ("c", "cpp"):
            cmd = "compiled " + n
        else:
            cmd = " ".join(
                ('"$root/' + x[len(str(R)) + 1 :] + '"')
                if x.startswith(str(R) + "/")
                else shlex.quote(x)
                for x in command(n)
            )
        lines.append("    stage %03d-%s %s %s" % (i + 1, n, r["output_sha256"], cmd))
    template = (R / "build/replay.sh.in").read_text()
    (R / runner).write_text(
        template.replace("seed.blood", stem)
        .replace("STAGES", "\n".join(lines))
        .replace("SEED_SHA", sha(seed))
        .replace("SEED_LEN", str(len(seed)))
        .replace("TOTAL", str(len(rows)))
    )
    return [stem, manifest, runner]


files = render("seed.blood", "manifest.json", "run.sh") + render(
    "core.blood", "core.json", "core.sh"
)
files += sorted(
    str(p.relative_to(R))
    for d in ("guests", "tools", "sys", "drivers")
    for p in (R / d).rglob("*")
    if p.is_file()
)
(R / "assets.sha256").write_text(
    "".join(sha((R / x).read_bytes()) + "  " + x + "\n" for x in files)
)

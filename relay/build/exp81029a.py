import json

D = "__INSERT_TABLE__"
K = "vulpin81029"


class Source(str):
    pass


def _make_source(raw: str, code: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert code.count(D) == 1 and code.isascii()
    res = Source(code)
    res.raw = raw
    res.k = K
    return res


def _encode_vulpin_text(s: str) -> str:
    out = []
    lines = s.split("\n")
    for idx, ln in enumerate(lines):
        if ln:
            segs = ln.split('"')
            for j, seg in enumerate(segs):
                if seg:
                    out.append('P"' + seg + '"\n')
                if j + 1 < len(segs):
                    out.append("P'\"'\n")
        if idx + 1 < len(lines):
            out.append('G""\n')
    return "".join(out)


def emit_vulpin(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = _encode_vulpin_text(left) + 'P"' + D + '"\n' + _encode_vulpin_text(right)
    return _make_source(raw, code)


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    if '"' not in d and "\n" not in d:
        return d
    out = []
    lines = d.split("\n")
    for idx, ln in enumerate(lines):
        segs = ln.split('"')
        for j, seg in enumerate(segs):
            out.append(seg)
            if j + 1 < len(segs):
                out.append("\"\nP'\"'\nP\"")
        if idx + 1 < len(lines):
            out.append('"\nG""\nP"')
    return "".join(out)


def _slot(t: str) -> str:
    m = "@@VUL_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "if '\"' in d or '\\n' in d:\n"
        "    parts = []\n"
        "    lines = d.split('\\n')\n"
        "    for idx, ln in enumerate(lines):\n"
        "        segs = ln.split('\"')\n"
        "        for j, seg in enumerate(segs):\n"
        "            parts.append(seg)\n"
        "            if j + 1 < len(segs):\n"
        "                parts.append('\"\\nP\\'\"\\'\\nP\"')\n"
        "        if idx + 1 < len(lines):\n"
        "            parts.append('\"\\nG\"\"\\nP\"')\n"
        "    enc = ''.join(parts)\n"
        "else:\n"
        "    enc = d\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "let enc = d;\n"
        "if (d.includes('\"') || d.includes('\\n')) {\n"
        "  const parts = [];\n"
        "  const lines = d.split('\\n');\n"
        "  for (let i = 0; i < lines.length; i++) {\n"
        "    const segs = lines[i].split('\"');\n"
        "    for (let j = 0; j < segs.length; j++) {\n"
        "      parts.push(segs[j]);\n"
        "      if (j + 1 < segs.length) parts.push('\"\\nP\\'\"\\'\\nP\"');\n"
        "    }\n"
        "    if (i + 1 < lines.length) parts.push('\"\\nG\"\"\\nP\"');\n"
        "  }\n"
        "  enc = parts.join('');\n"
        "}\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


SPECS = {
    K: (
        "Vulpin",
        "Single-character command scripting language (P/G, ?/:/;, @/O/W, F/~, T/C/Y, VASM) / QuickJS WASI",
        "https://github.com/cindervex-org/Vulpin",
        emit_vulpin,
        [
            (
                'P"hi "\n'
                'G 7/2\n'
                'G -7/2\n'
                'G 7.0/2\n'
                'G " hello ".S.U\n',
                "hi 3\n-3\n3.5\nHELLO\n",
            ),
            (
                "F factorial(n)\n"
                "    ? n <= 1\n"
                "        R 1\n"
                "    ;\n"
                "    R n * factorial($n - 1)\n"
                "~\n"
                "G factorial(5)\n"
                "O i 0 4\n"
                "    P i\n"
                "&\n"
                'G ""\n',
                "120\n0123\n",
            ),
            (
                "l=[1, 2, 3]\n"
                "push(l, 4)\n"
                "l[0]=99\n"
                "G l[-1]\n"
                "G len(l)\n"
                "m rax, 10\n"
                "a rax, 5\n"
                "c rax, 15\n"
                "je ok\n"
                'G "bad"\n'
                "L ok\n"
                "G rax\n",
                "4\n4\n15\n",
            ),
            (
                "T\n"
                "    x=10\n"
                "    y=0\n"
                "    G x/y\n"
                'C"err"\n'
                '    G "Caught:" + err\n'
                "Y\n",
                "Caught:division by zero\n",
            ),
        ],
        [
            'G "unterminated',
            "F broken(x)\n    G x\n",
            "G undefined_var\n",
            "1 = 2\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp81029a_{k}.js"], tests, ref)

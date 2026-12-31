import json

D = "__INSERT_TABLE__"
K = "kemlang81029"


class Source(str):
    pass


def _esc(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def emit_kemlang(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("kemlang lakho emits a trailing newline; raw must end with LF")
    left, right = raw[:-1].split(D)
    code = f'sharu {{\n  lakho("{_esc(left)}{D}{_esc(right)}");\n}} samaapt\n'
    res = Source(code)
    res.raw = raw
    res.k = K
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def _slot(t: str) -> str:
    m = "@@KEM_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def _wrap_js_esc() -> str:
    return (
        'd.replace(/\\\\/g, "\\\\\\\\")'
        '.replace(/"/g, "\\\\\\"")'
        '.replace(/\\n/g, "\\\\n")'
        '.replace(/\\r/g, "\\\\r")'
        '.replace(/\\t/g, "\\\\t")'
    )


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "enc = (\n"
        "    d.replace('\\\\', '\\\\\\\\')\n"
        "    .replace('\"', '\\\\\"')\n"
        "    .replace('\\n', '\\\\n')\n"
        "    .replace('\\r', '\\\\r')\n"
        "    .replace('\\t', '\\\\t')\n"
        ")\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        f"const enc = {_wrap_js_esc()};\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


SPECS = {
    K: (
        "kemlang",
        "Gujarati-keyword imperative/functional/actor language (sharu/samaapt, lakho, hisaab, khaali, pedhi, bhadu) / QuickJS WASI",
        "https://github.com/pritpatel2412/kemlang",
        emit_kemlang,
        [
            (
                "kaam fact(n) {\n"
                "  jo (n <= 1) { aap 1; }\n"
                "  aap n * fact(n - 1);\n"
                "}\n"
                "sharu {\n"
                "  do list = [10, 20];\n"
                "  umedo(list, fact(4));\n"
                "  list[0] = 50;\n"
                '  lakho("First: " + list[0] + " len=" + lambai(list));\n'
                "} samaapt\n",
                "First: 50 len=3\n",
            ),
            (
                "sharu {\n"
                "  hisaab khata = 1000;\n"
                "  khata.jama(500);\n"
                "  khata.udhaar(200);\n"
                '  lakho(khata.itihas(0) + "->" + khata);\n'
                "  do status = khaali;\n"
                "  jo (status has value) {\n"
                "    lakho(status);\n"
                "  } nahitar {\n"
                '    lakho("empty");\n'
                "  }\n"
                "} samaapt\n",
                "1000->1300\nempty\n",
            ),
            (
                "pedhi Dukaan {\n"
                "  kaam tolo(n) { aap n * 2; }\n"
                "}\n"
                "kaam addone(x) { aap x + 1; }\n"
                "sharu {\n"
                "  do p = Dukaan.chalu();\n"
                '  do deal = p.sauda("tolo", 150);\n'
                "  do mudal = 10;\n"
                "  do a = addone(bhadu mudal);\n"
                "  do b = addone(mudal);\n"
                '  lakho(deal.melvo() + "," + a + "," + b);\n'
                "} samaapt\n",
                "300,11,11\n",
            ),
            (
                "sharu {\n"
                "  do i = 0;\n"
                "  do sum = 0;\n"
                "  jyaare (i < 5) {\n"
                "    jo (i % 2 == 1 athva i == 4) {\n"
                "      sum = sum + i;\n"
                "    }\n"
                "    i = i + 1;\n"
                "  }\n"
                "  lakho(sum);\n"
                "} samaapt\n",
                "8\n",
            ),
        ],
        [
            "sharu { do x = khaali; lakho(x + 1); } samaapt\n",
            "kaam f(x) { aap x; } sharu { do a = 5; do b = f(a); lakho(a); } samaapt\n",
            "sharu { lakho(1); ",
            "lakho(1);\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp81029b_{k}.js"], tests, ref)

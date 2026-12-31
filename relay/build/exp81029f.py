import json

D = "__INSERT_TABLE__"
K = "kvist81029"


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


def emit_kvist(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("kvist println emits a trailing newline; raw must end with LF")
    left, right = raw[:-1].split(D)
    code = f'(defn main []\n  (println "{_esc(left)}{D}{_esc(right)}"))\n'
    res = Source(code)
    res.raw = raw
    res.k = K
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def _slot(t: str) -> str:
    m = "@@KVIST_SLOT@@"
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
        "const enc = d.replace(/\\\\/g, \"\\\\\\\\\")"
        ".replace(/\"/g, \"\\\\\\\"\")"
        ".replace(/\\n/g, \"\\\\n\")"
        ".replace(/\\r/g, \"\\\\r\")"
        ".replace(/\\t/g, \"\\\\t\");\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


SPECS = {
    K: (
        "kvist",
        "Statically typed Clojure-inspired Lisp compiling to Odin (defn, defstruct, Data, comp/filter/map/into) / QuickJS WASI",
        "https://github.com/kvist-lang/kvist",
        emit_kvist,
        [
            (
                '(defn main []\n  (println "hello from kvist"))\n',
                "hello from kvist\n",
            ),
            (
                "(+ 1 1)\n"
                "(defn square [x: int] -> int (* x x))\n"
                "(square 11)\n",
                "2\n121\n",
            ),
            (
                "(defstruct User [name: string active?: bool])\n"
                "(defn active-names [users: []User] -> [dynamic]string\n"
                "  (into [dynamic]string\n"
                "    (comp (filter .active?) (map .name))\n"
                "    users))\n"
                "(defn main []\n"
                '  (let [us [(User "Ada" true) (User "Bob" false) (User "Cy" true)]]\n'
                "    (println (active-names us))))\n",
                '["Ada" "Cy"]\n',
            ),
            (
                "(defn page [title: string] -> Data\n"
                '  [:main {:class "page"} [:h1 title] [:p "Ready"]])\n'
                "(defn main []\n"
                '  (println (page "Home")))\n',
                '[:main {:class "page"} [:h1 "Home"] [:p "Ready"]]\n',
            ),
        ],
        [
            "(defn broken [x: int] (+ x 1)",
            "(+ 1 unknown_sym)",
            "(/ 10 0)",
            '("not_a_fn" 1)',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp81029f_{k}.js"], tests, ref)

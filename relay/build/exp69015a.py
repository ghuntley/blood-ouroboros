"""Build module for Wave 690 Lane 15 (part15.csv)."""
D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "kakoune69015": [
        "KakouneScript",
        "Kakoune modal editor command scripting language / CPython WASI",
    ],
}

refs = {
    "kakoune69015": "github.com/mawww/kakoune",
}

tests = {
    "kakoune69015": [
        (
            "declare-option int acc 10\n"
            "set-option -add global acc 32\n"
            "echo \"%opt{acc}\"\n",
            "42",
        ),
        (
            "define-command -params 2 greet %{\n"
            "  echo -debug \"%arg{1}, %arg{2}!\"\n"
            "}\n"
            "greet Hello Kakoune\n",
            "Hello, Kakoune!\n",
        ),
        (
            "declare-option str msg ok\n"
            "try %{\n"
            "  fail boom\n"
            "} catch %{\n"
            "  set-option global msg \"%val{error}\"\n"
            "}\n"
            "echo \"%opt{msg}\"\n",
            "boom",
        ),
    ],
}

bad = {
    "kakoune69015": [
        "unknown-command foo\n",
        "echo 'unterminated\n",
    ],
}


def _check_raw(raw):
    if not isinstance(raw, str) or not raw.isascii() or raw.count(D) != 1:
        raise ValueError("raw must be ASCII containing __INSERT_TABLE__ exactly once")
    return raw.split(D)


def _emit_kakoune(raw):
    left, right = _check_raw(raw)
    prog = "echo '" + left.replace("'", "''") + D + right.replace("'", "''") + "'\n"
    assert prog.count(D) == 1 and prog.isascii()
    t = Source(prog)
    t.raw = raw
    return t


wrap = {"kakoune69015": _emit_kakoune}


def dyn(d, k=None):
    return d


def _unique_tag(t):
    for cand in ("@TBL@", "~TBL~", "!TBL!", "^TBL^"):
        if cand not in t:
            return cand
    i = 0
    while True:
        cand = f"@T{i}@"
        if cand not in t:
            return cand
        i += 1


def py_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("py_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"d='{D}'\nprint({body!r}.replace({tag!r},d),end='')\n"


def _js_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def js_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("js_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"const d='{D}';std.out.puts('{_js_sq(body)}'.split('{tag}').join(d));\n"


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp69015a.py", k], tests[k], refs[k])

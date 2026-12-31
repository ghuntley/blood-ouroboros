import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "plpgsql65025": [
        "PL/pgSQL",
        "PostgreSQL procedural SQL: DO/CREATE FUNCTION, DECLARE, LOOP/EXIT, RAISE NOTICE, EXCEPTION / Python WASI",
    ]
}


def _esc_pg(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "'":
            out.append("\\'")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "CREATE FUNCTION wrap() RETURNS TEXT AS $$\nBEGIN\n"
        f"  RETURN E'{_esc_pg(left)}{D}{_esc_pg(right)}';\n"
        "END;\n$$ LANGUAGE plpgsql;\nSELECT wrap();\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="plpgsql65025"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"plpgsql65025": emit}

tests = [
    (
        "DO $$\nDECLARE\n  counter INTEGER := 0;\n  max_limit CONSTANT INTEGER := 3;\nBEGIN\n  <<outer_loop>>\n  LOOP\n    counter := counter + 1;\n    RAISE NOTICE 'v=%', counter;\n    EXIT outer_loop WHEN counter >= max_limit;\n  END LOOP outer_loop;\nEXCEPTION\n  WHEN OTHERS THEN RAISE NOTICE 'err';\nEND $$;\n",
        "NOTICE:  v=1\nNOTICE:  v=2\nNOTICE:  v=3\n",
    ),
    (
        "DO $$\nDECLARE x INTEGER := 10;\nBEGIN\n  x := x / 0;\nEXCEPTION\n  WHEN division_by_zero THEN RAISE NOTICE 'caught %', SQLSTATE;\nEND $$;\n",
        "NOTICE:  caught 22012\n",
    ),
    (
        "CREATE FUNCTION fib(n INTEGER) RETURNS INTEGER AS $$\nDECLARE a INTEGER := 0; b INTEGER := 1; tmp INTEGER; i INTEGER;\nBEGIN\n  IF n <= 0 THEN RETURN 0; END IF;\n  FOR i IN 2..n LOOP tmp := a + b; a := b; b := tmp; END LOOP;\n  RETURN b;\nEND;\n$$ LANGUAGE plpgsql;\nSELECT fib(9);\n",
        "34",
    ),
]

bad = {
    "plpgsql65025": [
        "DO $$ DECLARE c CONSTANT INTEGER := 1; BEGIN c := 2; END $$;\n",
        "DO $$ BEGIN RAISE EXCEPTION 'boom'; END $$;\n",
        "DO $$ BEGIN unknown := 1; END $$;\n",
    ]
}


def register(reg):
    reg(
        "plpgsql65025",
        "python",
        ["-B", "/tools/exp65025d.py", "plpgsql65025"],
        tests,
        "en.wikipedia.org/wiki/PL/pgSQL",
    )

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "actus60029": [
        "Actus",
        "Perrott 1979 parallel-array Pascal: array[1:N] parallel dimensions, slice arithmetic, for/if, write / C17 WASI",
    ]
}


def _esc_actus(s):
    if not s:
        return "''"
    out = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append("''" if ch == "'" else ch)
        else:
            if buf:
                out.append("'" + "".join(buf) + "'")
                buf = []
            out.append(f"#{o}")
    if buf:
        out.append("'" + "".join(buf) + "'")
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f"program Wrap;begin write({_esc_actus(left)},'{D}',{_esc_actus(right)});end.\n"
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="actus60029"):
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


wrap = {"actus60029": emit}

tests = [
    (
        "program ParSum;\nvar a, b, c: array[1:4] of integer;\n    i: integer;\nbegin\n  a[1:4] := 10;\n  for i := 1 to 4 do b[i] := i;\n  c[1:4] := a[1:4] + b[1:4] * 2;\n  for i := 1 to 4 do write(c[i], ' ');\nend.",
        "12 14 16 18 ",
    ),
    (
        "program SeqCheck;\nconst N = 5;\nvar s: array[1..N] of integer;\n    i, acc: integer;\nbegin\n  acc := 0;\n  for i := 1 to N do begin\n    s[i] := i * i;\n    if s[i] > 5 then acc := acc + s[i];\n  end;\n  writeln(acc);\nend.",
        "50\n",
    ),
    (
        "program SliceBroadcast;\nvar v: array[1:3] of integer;\nbegin\n  v := 40;\n  v[2:3] := v[2:3] + 2;\n  write(v[1], ',', v[2], ',', v[3]);\nend.",
        "40,42,42",
    ),
    (
        "program WrapCheck;\nbegin\n  write('PREFIX'#10'a''b'#10'SUFFIX'#10);\nend.",
        "PREFIX\na'b\nSUFFIX\n",
    ),
]

bad = {
    "actus60029": [
        "program BadSeq; var s: array[1..3] of integer; begin s[1:3] := 1; end.",
        "program BadBounds; var a: array[1:3] of integer; begin a[4] := 1; end.",
        "program MissingDot; begin write(1); end",
    ]
}


def register(reg):
    reg(
        "actus60029",
        "exp60029b",
        [],
        tests,
        "pldb.io/concepts/actus.html",
    )

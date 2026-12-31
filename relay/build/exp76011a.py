import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_maze(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "##,##,##\n"
        "##,^^,##\n"
        "##,AA,##\n"
        "##,>>,##\n"
        "##,AB,##\n"
        "##,>>,##\n"
        "##,AC,##\n"
        "##,>>,##\n"
        "##,(),##\n"
        "##,##,##\n"
        f'AA-> ="{_esc_maze(left)}"\n'
        f'AB-> ="{D}"\n'
        f'AC-> ="{_esc_maze(right)}"\n'
    )
    t = Source(code)
    t.raw = raw
    t.k = "maze76011"
    return t


def _pick_marker(s, base):
    m = base
    while m in s:
        m = "_" + m + "_"
    return m


def js_wrap(t):
    s = str(t)
    m = _pick_marker(s, "__JS_EXP76011__")
    return (
        f"let d = '{D}';\n"
        f"std.out.puts({json.dumps(s.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    m = _pick_marker(s, "__PY_EXP76011__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


labels = {
    "maze76011": [
        "Maze",
        "2D comma-delimited Car-movement esolang (^^, ##, .., <>, >>, **, %L/%R/%D/%U, AA-> functions) / CPython WASI",
    ]
}

wrap = {
    "maze76011": emit,
}

bad = {
    "maze76011": [
        "##,##,##\n##,..,##\n##,##,##\n",
        "##,^^,##\n##,^^,##\n",
        "##,^^,##\n##,ZZ,##\n##,(),##\n",
    ]
}


def register(reg):
    tests = [
        (
            "##,##,##\n"
            "##,^^,##\n"
            "##,AA,##\n"
            "##,>>,##\n"
            "##,(),##\n"
            "##,##,##\n"
            'AA-> ="Hello World!"\n',
            "Hello World!",
        ),
        (
            "##,##,##,##,##,##\n"
            "##,^^,##,##,##,##\n"
            "##,AA,..,..,##,##\n"
            "##,##,##,..,##,##\n"
            "##,##,(),AB,MM,##\n"
            "##,##,##,>>,..,##\n"
            "##,##,##,##,##,##\n"
            "AA-> =3\n"
            "AB-> IF == 0 THEN %L ELSE %R\n"
            "MM-> -=1\n",
            "210",
        ),
        (
            "##,##,##,##,##,##\n"
            "##,^^,##,##,##,##\n"
            "##,AA,<>,**,02,##\n"
            "##,##,AB,##,(),##\n"
            "##,##,>>,##,##,##\n"
            "##,##,(),##,##,##\n"
            "##,##,##,##,##,##\n"
            "AA-> =6\n"
            "AB-> IF ** THEN *=7 ELSE +=1\n",
            "42",
        ),
    ]
    reg(
        "maze76011",
        "python",
        ["-B", "/tools/exp76011a.py", "maze76011"],
        tests,
        "https://esolangs.org/wiki/Maze",
    )

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def _sq_body(raw):
    a, b = _check_raw(raw)
    return a.replace("'", "''") + D + b.replace("'", "''")


def emit_duck(raw):
    t = Source(f"print '{_sq_body(raw)}'\n")
    t.raw = raw
    return t


def emit_psharp(raw):
    t = Source(f"machine Main {{ start state S {{ entry {{ print('{_sq_body(raw)}'); }} }} }}\n")
    t.raw = raw
    return t


def emit_clam(raw):
    t = Source(f"p '{_sq_body(raw)}'\n")
    t.raw = raw
    return t


def emit_taco(raw):
    t = Source(f"@p'{_sq_body(raw)}'\n")
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP640_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "duck64003": emit_duck,
    "psharp64003": emit_psharp,
    "clam64003": emit_clam,
    "taco64003": emit_taco,
}

labels = {
    "duck64003": [
        "Duck",
        "teamduck dynamic scripting language with while/for/do/loop and functions / QuickJS",
    ],
    "psharp64003": [
        "P#",
        "Microsoft Research asynchronous actor state-machine language / QuickJS",
    ],
    "clam64003": [
        "Clam",
        "Dylan Renwick prefix-notation token esolang with grouping and Q output / QuickJS",
    ],
    "taco64003": [
        "TacO",
        "TehFlaminTaco 2D Tac-It grid esolang with scalable string runner / QuickJS",
    ],
}

tests = {
    "duck64003": [
        (
            "function mul(a, b)\n  return a * b\nend\nprint mul(6, 7)\n",
            "42",
        ),
        (
            "let s = 0\nfor i = 1 to 5 do\n  s = s + i\nloop\nprintln s\n",
            "15\n",
        ),
        (
            'let score = 85\nif score >= 50 do\n  print "PASS"\nelse\n  print "FAIL"\nend\n',
            "PASS",
        ),
    ],
    "psharp64003": [
        (
            "event Ping, Pong;\n"
            "machine Worker {\n"
            "  var boss = 0;\n"
            "  start state Ready {\n"
            "    on Ping do {\n"
            "      boss = payload;\n"
            "      print('PING:');\n"
            "      send(boss, Pong, 42);\n"
            "    }\n"
            "  }\n"
            "}\n"
            "machine Main {\n"
            "  var w = 0;\n"
            "  start state Init {\n"
            "    entry {\n"
            "      w = create(Worker);\n"
            "      send(w, Ping, create(Sink));\n"
            "    }\n"
            "  }\n"
            "}\n"
            "machine Sink {\n"
            "  start state Wait {\n"
            "    on Pong goto Done;\n"
            "  }\n"
            "  state Done {\n"
            "    entry { assert(payload == 42); print(payload); }\n"
            "  }\n"
            "}\n",
            "PING:42",
        ),
        (
            "event Step;\n"
            "machine Main {\n"
            "  start state A {\n"
            "    entry { raise(Step); }\n"
            "    on Step goto B;\n"
            "  }\n"
            "  state B {\n"
            "    entry { print('B'); }\n"
            "  }\n"
            "}\n",
            "B",
        ),
        (
            "machine Main { start state S { entry { print('P#'); } } }\n",
            "P#",
        ),
    ],
    "clam64003": [
        ("* + 2 4 7", "42"),
        ("= A 1 = S 0 w < A 6 [ = S + S A = A + A 1 ] p S", "15"),
        ("? > 5 2 'YES' 'NO'", "YES"),
    ],
    "taco64003": [
        ("@p*6\n  7\n", "42"),
        ("  9\n@p+?1\n   5\n", "14"),
        ("@p'TacO'\n", "TacO"),
    ],
}

bad = {
    "duck64003": [
        "if true do\n  print 1\n",
        "print 1 / 0\n",
        "print missing\n",
    ],
    "psharp64003": [
        "machine Main { start state S { entry { assert(1 == 2); } } }\n",
        "event E; machine Main { start state S { entry { raise(E); } } }\n",
        "machine Main { state S { entry { print(1); } } }\n",
    ],
    "clam64003": [
        "+ 1",
        "/ 1 0",
        "p [ 1 2",
    ],
    "taco64003": [
        "p*6\n 7\n",
        "@p/6\n  0\n",
        "@\n",
    ],
}

refs = {
    "duck64003": "github.com/teamduck/duck-lang",
    "psharp64003": "github.com/p-org/PSharp",
    "clam64003": "github.com/dylanrenwick/Clam",
    "taco64003": "github.com/TehFlaminTaco/TacO",
}


def register(reg):
    for k in ("duck64003", "psharp64003", "clam64003", "taco64003"):
        reg(k, "qjs", ["--std", "--script", f"/tools/exp64003b_{k}.js"], tests[k], refs[k])

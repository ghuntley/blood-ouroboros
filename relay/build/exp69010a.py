"""Wave 690 Lane 10 — CAL Actor Language on QuickJS WASI."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw: str, prog: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    assert prog.isascii() and prog.count(D) == 1
    t = Source(prog)
    t.raw = raw
    return t


def py_wrap(t: str) -> str:
    m = "@@TBL@@"
    while m in t:
        m = "@" + m + "@"
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"


def js_wrap(t: str) -> str:
    m = "@@TBL@@"
    while m in t:
        m = "@" + m + "@"
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"


_CAL_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
})


def emit_cal(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    calls = []
    if a:
        calls.append(f'    print("{a.translate(_CAL_TRANS)}");')
    calls.append(f'    print("{D}");')
    if b:
        calls.append(f'    print("{b.translate(_CAL_TRANS)}");')
    prog = (
        "actor Wrap() ==> :\n"
        "  initialize ==> do\n"
        + "\n".join(calls)
        + "\n  end\n"
        "end\n"
    )
    return _make_source(raw, prog)


labels = {
    "cal69010": ["CAL Actor Language", "UC Berkeley Ptolemy II Caltrop / MPEG RVC-CAL dataflow actor language / QuickJS WASI"],
}

wrap = {
    "cal69010": emit_cal,
}

bad = {
    "cal69010": [
        "",
        "actor Bad() ==> : initialize ==> do println(\"unclosed); end end",
        "actor Bad() ==> : initialize ==> do println(missingVar); end end",
        "actor Bad() ==> : initialize ==> do println(10 div 0); end end",
    ],
}

_TESTS = {
    "cal69010": (
        [
            # Test 1: multi-actor dataflow network with FIFO token passing + parameters + accumulator
            (
                "actor Counter(int limit) ==> int Out:\n"
                "  int n := 1;\n"
                "  action ==> Out:[v]\n"
                "  guard n <= limit\n"
                "  var int v := n\n"
                "  do\n"
                "    n := n + 1;\n"
                "  end\n"
                "end\n"
                "actor Summer(int target) int In ==> :\n"
                "  int total := 0;\n"
                "  int seen := 0;\n"
                "  step: action In:[x] ==>\n"
                "  do\n"
                "    total := total + x;\n"
                "    seen := seen + 1;\n"
                "    if seen = target then\n"
                "      println(total);\n"
                "    end\n"
                "  end\n"
                "end\n"
                "network Pipeline() ==> :\n"
                "entities\n"
                "  src = Counter(limit=5);\n"
                "  acc = Summer(target=5);\n"
                "structure\n"
                "  src.Out --> acc.In;\n"
                "end\n",
                "15\n",
            ),
            # Test 2: FSM schedule + priority action ordering + function definition
            (
                "actor Sequencer() ==> :\n"
                "  int count := 0;\n"
                "  function sq(int x) --> int : x * x end\n"
                "  emit: action ==> guard count < 3 do\n"
                "    count := count + 1;\n"
                "    println(sq(count));\n"
                "  end\n"
                "  finish: action ==> guard count = 3 do\n"
                "    println(\"done\");\n"
                "  end\n"
                "  schedule fsm S0 :\n"
                "    S0 (emit) --> S0;\n"
                "    S0 (finish) --> S1;\n"
                "  end\n"
                "  priority emit > finish; end\n"
                "end\n",
                "1\n4\n9\ndone\n",
            ),
            # Test 3: actor foreach loop + list indexing + conditional expression
            (
                "actor Fib() ==> :\n"
                "  initialize ==> var a := 0, b := 1, t := 0 do\n"
                "    foreach int i in 1 .. 7 do\n"
                "      t := a + b;\n"
                "      a := b;\n"
                "      b := t;\n"
                "    end\n"
                "    println(if a = 13 then \"ok:13\" else \"bad\" end);\n"
                "  end\n"
                "end\n",
                "ok:13\n",
            ),
            # Test 4: wrap emission
            (
                emit_cal("C0\n__INSERT_TABLE__\nC1\n"),
                "C0\n__INSERT_TABLE__\nC1\n",
            ),
        ],
        "ptolemy.berkeley.edu/projects/embedded/caltrop/language.html",
    ),
}


def register(reg):
    for k, (tests, ref) in _TESTS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp69010a_{k}.js"], tests, ref)

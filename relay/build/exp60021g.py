import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _ml_str(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\{o:03d}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        f"theory Wrap imports Main begin\n"
        f'ML {{* TextIO.print ({_ml_str(left)} ^ "{D}" ^ {_ml_str(right)}); *}}\n'
        f"end\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP600_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP600_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "isabelle60021": [
        "Isabelle",
        "Isabelle/HOL theory definitions, primrec/fun pattern recursion, value terms and ML blocks / CPython WASI",
    ]
}

wrap = {"isabelle60021": emit}

tests = [
    (
        "theory SumList imports Main begin\n"
        'primrec sum_list :: "nat list => nat" where\n'
        '  "sum_list [] = 0" |\n'
        '  "sum_list (x # xs) = x + sum_list xs"\n'
        'value "sum_list [10, 20, 12]"\n'
        "end\n",
        "42\n",
    ),
    (
        "theory Fib imports Main begin\n"
        'fun fib :: "nat => nat" where\n'
        '  "fib 0 = 0" |\n'
        '  "fib (Suc 0) = 1" |\n'
        '  "fib (Suc (Suc n)) = fib (Suc n) + fib n"\n'
        'value "fib 7"\n'
        "end\n",
        "13\n",
    ),
    (
        "theory Strings imports Main begin\n"
        'definition greet :: "string => string" where\n'
        '  "greet s = \'\'Hello, \'\' @ rev s"\n'
        'value "greet \'\'dlrow\'\'"\n'
        "end\n",
        "''Hello, world''\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "isabelle60021": [
        "theory Bad imports Main begin\nvalue \"1 div 0\"\nend\n",
        "theory Bad imports Main begin\nvalue \"unknown_id\"\n",
        "theory Bad imports Main begin\nML {* TextIO.print (\"unclosed); *}\nend\n",
    ]
}

ref = "en.wikipedia.org/wiki/Isabelle_(proof_assistant)"


def register(reg):
    reg("isabelle60021", "python", ["-B", "/tools/exp60021g.py", "isabelle60021"], tests, ref)

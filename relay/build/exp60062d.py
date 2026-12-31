import json

D = "__INSERT_TABLE__"
KEY = "agentk60062"
NAME = "Agent-K"
REF = "pldb.io/concepts/agent-k.html"


class Source(str):
    pass


def _lisp_str(s):
    out = ['"']
    for ch in s:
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
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "(defagent emitter\n"
        "  :timegrain 1\n"
        "  :capabilities '(emit)\n"
        "  :commit-rules (\n"
        "    (() () (\n"
        f"      (DO 0 (EMIT {_lisp_str(left)}))\n"
        f'      (DO 0 (EMIT "{D}"))\n'
        f"      (DO 0 (EMIT {_lisp_str(right)}))))))\n"
        "(run 1)\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@AGENTK_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)}"
        ".split('\\\\').join('\\\\\\\\')"
        ".split('\"').join('\\\\\"')"
        ".split('\\n').join('\\\\n')"
        ".split('\\r').join('\\\\r')"
        ".split('\\t').join('\\\\t');"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@AGENTK_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = ({json.dumps(D)}.replace('\\\\', '\\\\\\\\')"
        ".replace('\"', '\\\\\"')"
        ".replace('\\n', '\\\\n')"
        ".replace('\\r', '\\\\r')"
        ".replace('\\t', '\\\\t'))\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "1994 Aberdeen AGENT-0 + KQML agent-oriented language with BEL/CAP/COMMIT / C17 WASI"]
}
wrap = {KEY: emit}
bad = [
    "(defagent broken",
    '(defagent a :commit-rules ((() () ((DO 0 (EMIT "unterminated',
    "(defagent a :capabilities '(emit) :commit-rules ((() () ((DO 0 (print 1)))))) (run 1)",
    "(kqml missing INFORM (val 1))",
    "(defagent a :capabilities '(emit) :commit-rules ((() () ((DO 0 (EMIT (/ 10 0))))))) (run 1)",
]
tests = [
    (
        "(defagent coordinator\n"
        "  :timegrain 1\n"
        "  :capabilities '(kqml emit)\n"
        "  :commit-rules (\n"
        "    (() () ((KQML worker INFORM (task 7) 1)))))\n"
        "(defagent worker\n"
        "  :timegrain 1\n"
        "  :beliefs '((0 (factor 6)))\n"
        "  :capabilities '(emit assert)\n"
        "  :commit-rules (\n"
        "    ((?who INFORM (task ?x)) (BEL (factor ?f)) (\n"
        '      (DO now (EMIT ?who ":" (* ?x ?f) ";"))))\n'
        "    ((?who INFORM (task ?x)) () (\n"
        '      (DO now (EMIT "multi-match!"))))))\n'
        "(run 3)\n",
        "coordinator:42;multi-match!",
    ),
    (
        "(defagent scheduler\n"
        "  :timegrain 1\n"
        "  :beliefs '((0 (limit 10)) (1 (at 100 200)))\n"
        "  :capabilities '(emit assert retract)\n"
        "  :commit-rules (\n"
        "    (() (and (BEL (limit ?n)) (> ?n 5)) (\n"
        '      (DO 0 (EMIT "t0 "))\n'
        '      (DO 2 (EMIT "t2=" (+ ?n 5)))\n'
        "      (ASSERT (ready ok))))\n"
        "    (() (BEL 1 (at ?x ?y)) (\n"
        '      (DO 1 (EMIT "at(" ?x "," ?y ") "))))))\n'
        "(run 4)\n",
        "t0 at(100,200) t2=15",
    ),
    (
        "(defagent responder\n"
        "  :beliefs '((0 (mode strict)))\n"
        "  :capabilities '(emit kqml)\n"
        "  :commit-rules (\n"
        "    ((user REQUEST (eval ?a ?b)) () (\n"
        "      (IF (BEL (mode strict))\n"
        '        (DO now (EMIT "strict=" (+ ?a ?b)))\n'
        '        (DO now (EMIT "lax")))))))\n'
        "(send user responder REQUEST (eval 19 23) 0)\n"
        "(run 2)\n",
        "strict=42",
    ),
]


def register(reg):
    reg(KEY, "exp60062d", [], tests, REF)

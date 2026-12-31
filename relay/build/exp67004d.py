import json

D = "__INSERT_TABLE__"
KEY = "sharedprolog67004"
NAME = "Shared Prolog"
REF = "pldb.io/concepts/shared-prolog.html"


class Source(str):
    pass


def _esc_dquote(s):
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
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f'blackboard([emit({_esc_dquote(left)}), emit("{D}"), emit({_esc_dquote(right)})]).\n'
        "theory relay:\n"
        "  { in(emit(S)) } | write(S).\n"
        "end_theory.\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@SP_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@SP_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Brogi & Ciancarini blackboard coordination Prolog / CPython WASI"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "double(X, Y) :- Y is X * 2.\n"
            "blackboard([item(5), item(12)]).\n"
            "theory scaler:\n"
            "  { in(item(X)) } X > 6, double(X, Y) | { out(scaled(Y)) }.\n"
            "  { in(scaled(Z)) } | write(\"scaled=\"), write(Z), nl.\n"
            "end_theory.\n",
            "scaled=24\n",
        ),
        (
            "blackboard([acc(0), num(3), num(4), num(5)]).\n"
            "theory summer:\n"
            "  { in(acc(A)), in(num(N)) } S is A + N | { out(acc(S)) }.\n"
            "  { in(acc(T)) } T > 10 | write(\"total=\"), write(T), nl.\n"
            "end_theory.\n",
            "total=12\n",
        ),
        (
            "edge(a, b).\n"
            "edge(b, c).\n"
            "blackboard([reach(a)]).\n"
            "theory graph:\n"
            "  { in(reach(X)) } edge(X, Y) | { out(reach(Y)) }.\n"
            "  { in(reach(c)) } | write(\"done:c\"), nl.\n"
            "end_theory.\n",
            "done:c\n",
        ),
    ]
}

bad = {
    KEY: [
        "% empty theory file\n",
        "blackboard([x(1)]). theory t: { bogus(x(1)) } | write(1). end_theory.\n",
        "theory unclosed: { in(x) } | write(1).\n",
    ]
}


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp67004d.py", KEY], tests[KEY], REF)

import json

D = "__INSERT_TABLE__"
KEY = "flora61018"
NAME = "Flora"
REF = "en.wikipedia.org/wiki/Flora-2"


class Source(str):
    pass


def _flora_str(s):
    return "'" + s.replace("'", "''") + "'"


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f"?- write({_flora_str(left)})@\\io,\n"
        f"   write('{D}')@\\io,\n"
        f"   write({_flora_str(right)})@\\io.\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@FLORA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@FLORA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "Flora-2 F-logic frames, inheritance, rules and @\\io output / Python WASI"]
}
wrap = {KEY: emit}
bad = [
    "fact_without_query.",
    "?- write('unclosed)@\\io.",
    "?- ?X \\is 1 // 0, write(?X)@\\io.",
]
tests = [
    (
        "student::person.\n"
        "person::entity.\n"
        "mary:student.\n"
        "mary[age -> 21].\n"
        "eligible(?X) :- ?X:entity, ?X[age -> ?A], ?A >= 18.\n"
        "?- eligible(?Who), write(['ok:', ?Who])@\\io, nl@\\io.\n",
        "ok:mary\n",
    ),
    (
        "fact(0, 1).\n"
        "fact(?N, ?F) :- ?N > 0, ?N1 \\is ?N - 1, fact(?N1, ?F1), ?F \\is ?N * ?F1.\n"
        "?- fact(5, ?Res), write(?Res)@\\io.\n",
        "120",
    ),
    (
        "item(apple, 3). item(banana, 5).\n"
        "expensive(?X) :- item(?X, ?P), ?P > 4.\n"
        "?- expensive(?Name), write(?Name)@\\io.\n",
        "banana",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61018a.py", KEY], tests, REF)

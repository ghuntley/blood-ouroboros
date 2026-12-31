import json

D = "__INSERT_TABLE__"
KEY = "strips63029"
NAME = "Strips"
REF = "en.wikipedia.org/wiki/STRIPS"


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
        "init: ready.\n"
        "action emit_table():\n"
        "  precond: ready;\n"
        "  add: emitted;\n"
        "  delete: ready;\n"
        f'  output: ({_esc_dquote(left)}, "{D}", {_esc_dquote(right)}).\n'
        "goal: emitted.\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@STRIPS_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@STRIPS_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Fikes & Nilsson STRIPS automated planning language / CPython WASI"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "objects: box, table, floor.\n"
            "init: on(box, floor), handempty().\n"
            "action pickup(x, y):\n"
            "  precond: on(x, y), handempty();\n"
            "  add: holding(x);\n"
            "  delete: on(x, y), handempty().\n"
            "action putdown(x, z):\n"
            "  precond: holding(x);\n"
            "  add: on(x, z), handempty();\n"
            "  delete: holding(x).\n"
            "goal: on(box, table).\n",
            "step 1: pickup(box,floor)\nstep 2: putdown(box,table)\n",
        ),
        (
            "init: at(room_a), has(key_1), locked(door).\n"
            "action unlock():\n"
            "  precond: at(room_a), has(key_1), locked(door);\n"
            "  effect: open(door), not locked(door).\n"
            "action cross():\n"
            "  precond: at(room_a), open(door);\n"
            "  add: at(room_b);\n"
            "  delete: at(room_a).\n"
            "goal: at(room_b).\n",
            "step 1: unlock()\nstep 2: cross()\n",
        ),
        (
            "% Sussman / stack swap using clear predicates\n"
            "init: on(b, table), on(a, b), clear(a), clear(table).\n"
            "action unstack(x, y):\n"
            "  precond: on(x, y), clear(x);\n"
            "  add: on(x, table), clear(y);\n"
            "  delete: on(x, y).\n"
            "action stack(x, y):\n"
            "  precond: on(x, table), clear(x), clear(y);\n"
            "  add: on(x, y);\n"
            "  delete: on(x, table), clear(y).\n"
            "goal: on(b, a).\n",
            "step 1: unstack(a,b)\nstep 2: stack(b,a)\n",
        ),
    ]
}

bad = {
    KEY: [
        "init: locked(door). action walk(): precond: open(door); add: done. goal: done.\n",
        "init: ready. goal: ready.\n",
        "action orphan(): precond: a; add: b.\n",
    ]
}


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp63029a.py", KEY], tests[KEY], REF)

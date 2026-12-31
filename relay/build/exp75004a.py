"""Builder module for Wave 750 Lane 04 (exp75004): 3 distinct executable languages."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
    out = []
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
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _jinja_emit_half(s, parts):
    if not s:
        return
    segs = s.split("endraw")
    for idx, seg in enumerate(segs):
        if idx > 0:
            parts.append("{{ 'endraw' }}")
        if seg:
            parts.append("{% raw %}" + seg + "{% endraw %}")


def emit_jinja(raw):
    left, right = raw.split(D)
    parts = []
    _jinja_emit_half(left, parts)
    parts.append(f"{{{{ '{D}' }}}}")
    _jinja_emit_half(right, parts)
    return _make_source(raw, "".join(parts), "jinja75004")


def emit_push(raw):
    left, right = raw.split(D)
    parts = ["( "]
    for c in _chunk(left):
        parts.append(f'"{_esc_cstr(c)}" STRING.PRINT ')
    parts.append(f'"{D}" STRING.PRINT ')
    for c in _chunk(right):
        parts.append(f'"{_esc_cstr(c)}" STRING.PRINT ')
    parts.append(")\n")
    return _make_source(raw, "".join(parts), "push75004")


def emit_i(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append(f'p "{_esc_cstr(c)}"\n')
    parts.append(f'p "{D}"\n')
    for c in _chunk(right):
        parts.append(f'p "{_esc_cstr(c)}"\n')
    return _make_source(raw, "".join(parts), "i75004")


wrap = {
    "jinja75004": emit_jinja,
    "push75004": emit_push,
    "i75004": emit_i,
}


def _marker(s):
    m = "@@TBL75004@@"
    while m in s:
        m = "@" + m + "@"
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"const d={json.dumps(D)};std.out.puts({body}.split({json.dumps(mk)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"d={json.dumps(D)}\nprint({body}.replace({json.dumps(mk)},d),end='')\n"


SPECS = {
    "jinja75004": (
        "Jinja",
        "Armin Ronacher Python-expression template language ({{ expr | filter }}, {% set/if/for/macro/raw %}, {# comments #}) / CPython WASI",
        "https://pldb.io/concepts/jinja.html",
        [
            # 1. Macro + call/caller + whitespace control + filter chain
            (
                "{#- Jinja macro & call test -#}\n"
                "{% macro card(title) -%}\n"
                "[{{ title | upper }}:{{ caller() | trim }}]\n"
                "{%- endmacro -%}\n"
                "{% call card('box') %}  hello world  {% endcall %}",
                "[BOX:hello world]",
            ),
            # 2. for-loop with loop metadata, elif, tests (even/odd), filters
            (
                "{% set items = [1, 2, 3, 4] %}\n"
                "{%- for n in items -%}"
                "{{ loop.index }}:"
                "{% if n is even %}E{% else %}O{% endif %}"
                "{% if not loop.last %},{% endif %}"
                "{%- endfor -%}|sum={{ items | select('odd') | sum }}",
                "1:O,2:E,3:O,4:E|sum=4",
            ),
            # 3. Dicts, set block, ~ concatenation, filter block, else-for
            (
                "{% set user = {'name': 'ada', 'role': 'admin'} -%}\n"
                "{% filter upper %}{{ user.name ~ '-' ~ user['role'] }}{% endfilter %}\n"
                "{% for x in [] %}{{ x }}{% else %}EMPTY{% endfor %}",
                "ADA-ADMIN\nEMPTY",
            ),
            (
                emit_jinja("a{{x}}{% endraw %}b\n__INSERT_TABLE__").replace(D, "Z"),
                "a{{x}}{% endraw %}b\nZ",
            ),
        ],
        "{% if true %}unclosed\n",
    ),
    "push75004": (
        "Push",
        "Lee Spector & Alan Robinson Push3 typed multi-stack GP language (INTEGER/FLOAT/BOOLEAN/STRING/CODE/EXEC stacks) / CPython WASI",
        "https://pldb.io/concepts/push.html",
        [
            # 1. CODE.QUOTE + CODE.DEFINE + typed INTEGER & STRING stacks
            (
                "( TIMES2 CODE.QUOTE ( 2 INTEGER.* ) CODE.DEFINE\n"
                "  21 TIMES2 INTEGER.PRINT\n"
                '  "!" STRING.PRINT )\n',
                "42!",
            ),
            # 2. EXEC.DO*COUNT loop + INTEGER arithmetic + BOOLEAN/EXEC.IF
            (
                "( 0 4 EXEC.DO*COUNT ( INTEGER.+ ) INTEGER.PRINT\n"
                "  3 5 INTEGER.< EXEC.IF ( \"YES\" STRING.PRINT ) ( \"NO\" STRING.PRINT ) )\n",
                "6YES",
            ),
            # 3. STRING stack operations (CONCAT, REVERSE, LENGTH) + CODE.CAR/CDR/PRINT
            (
                '( "cba" STRING.REVERSE "!" STRING.CONCAT STRING.DUP STRING.PRINT\n'
                "  STRING.LENGTH INTEGER.PRINT\n"
                "  CODE.QUOTE ( 1 2 3 ) CODE.CAR CODE.PRINT )\n",
                "abc!41",
            ),
            (
                emit_push('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        "( 1 2 INTEGER.NOSUCHOP )\n",
    ),
    "i75004": (
        "I",
        "Marshall Lochbaum I array programming language (space-separated vectors, right-to-left ops, fold /, iota i, reverse r, sort s) / CPython WASI",
        "https://pldb.io/concepts/i.html",
        [
            # 1. Exact TIO helloWorld representation test
            (
                '"Hello, World!"',
                '"Hello, World!"',
            ),
            # 2. Vector arithmetic, iota, fold (/), right-to-left evaluation
            (
                "+/1+i5",
                "15",
            ),
            # 3. Variables, sort, reverse, vector broadcasting, raw print `p`
            (
                "v: s 3 1 4 1 5\n"
                "p r v\n"
                'p ":"\n'
                "p (1 2 3 * 10 + 1)\n",
                "5 4 3 1 1:11 22 33",
            ),
            (
                emit_i('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        "1 + ( 2",
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
wrap = {k: wrap[k] for k in SPECS}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp75004a.py", k], tests, ref)

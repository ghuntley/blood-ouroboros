import json

D = '__INSERT_TABLE__'
KEY = 'onepak60039'
NAME = '1.pak'
REF = 'pldb.io/concepts/1-pak.html'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('END\n')
    t = Source(''.join(parts))
    t.raw = raw
    t.k = KEY
    return t


def dyn(d, k=KEY):
    assert d.isascii()
    return _esc_dq(d)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    tag = '@@ONEPAK_SLOT@@'
    while tag in t:
        tag = '@' + tag + '@'
    return (
        f"const d={json.dumps(D)};"
        f"const e=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(e));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    tag = '@@ONEPAK_SLOT@@'
    while tag in t:
        tag = '@' + tag + '@'
    return (
        f"d={D!r}\n"
        f"e=d.replace('\\\\','\\\\\\\\').replace('\"','\\\\\"').replace('\\n','\\\\n').replace('\\r','\\\\r').replace('\\t','\\\\t')\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},e),end='')\n"
    )


labels = {
    KEY: [
        NAME,
        '1973 Univ. of Toronto SNOBOL-based AI language (directed labeled graphs, NODES/SEARCH/ADD/DEL, GEN. generators, contexts, :S/:F) / CPython WASI',
    ]
}
wrap = {KEY: emit}

bad = {
    KEY: [
        'POP.CONTEXT',                                  # empty context stack
        'ADD(<N1, (LEFT), ?UNBOUND>)',                  # unbound pattern variable in ADD
        'GEN.BAD; $X = 1;',                             # unclosed GEN block
        '$X = 1 :(MISSING_LABEL)',                      # undefined goto label
    ]
}

tests = [
    (
        # 1. Directed labeled graph DB + NODES generator backtracking + DEL with negated edge filter & :S/:F
        'ADD(<A, (LEFT), N1>);\n'
        'ADD(<A, (LEFT ABOVE), N2>);\n'
        'ADD(<A, (LEFT RIGHT), N3>);\n'
        'PUSH.CONTEXT;\n'
        'LOOP: $Z <= NODES(<A, (LEFT), ?W>):S(SHOW)F(AFTER);\n'
        'SHOW: WRITE($Z " "); :(LOOP)\n'
        'AFTER: DEL(<A, (LEFT) -(RIGHT ABOVE), *>):S(AFTER)F(DONE);\n'
        'DONE: SEARCH(<A, (LEFT), ?R>);\n'
        'OUTPUT = ?R;\n'
        'POP.CONTEXT;\n'
        'SEARCH(<A, (LEFT), ?R2>);\n'
        'OUTPUT = ?R2;\n'
        'END\n',
        'N1 N2 N3 N2\nN1\n',
    ),
    (
        # 2. User-defined GEN. generator + CONS/CAR/CDR list construction (per IJCAI-73 p.110 GEN.INT example)
        'GEN.INT, INTEGER;\n'
        '  $INT = $INT + 1;\n'
        '  $DOMAIN = CONS($INT, $DOMAIN) :(EXIT);\n'
        'END. INT;\n'
        '$A <= INT();\n'
        '$B <= INT();\n'
        '$C <= INT();\n'
        'OUTPUT = $A ":" $B ":" $C ":" CAR($DOMAIN) ":" CAR(CDR($DOMAIN));\n'
        'END\n',
        '1:2:3:3:2\n',
    ),
    (
        # 3. Multi-hop graph pattern SEARCH + arithmetic loop + LT/GT predicates
        'ADD(<BLOCK1, (ON), BLOCK2>);\n'
        'ADD(<BLOCK2, (ON CLEAR), TABLE>);\n'
        'SEARCH(<BLOCK1, (ON), ?MID, (ON CLEAR), ?BASE>);\n'
        '$S = 0; $I = 1;\n'
        'SUM: $S = $S + $I; $I = $I + 1; LE($I, 5):S(SUM)F(OUT);\n'
        'OUT: OUTPUT = ?MID "->" ?BASE "=" $S;\n'
        'END\n',
        'BLOCK2->TABLE=15\n',
    ),
    (
        # 4. Byte-exact WRITE wrapper with quotes, backslashes, tabs, newlines
        emit('a"b\\c\td\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\td\nZ',
    ),
]


def register(reg):
    reg(KEY, 'python', ['-B', '/tools/exp60039a.py', KEY], tests, REF)

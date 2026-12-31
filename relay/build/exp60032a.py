import json

D = '__INSERT_TABLE__'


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


def emit_3apl(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('  Java("System", print("' + _esc_dq(ch) + '"), _)')
    stmts.append('  Java("System", print("' + D + '"), _)')
    for ch in _chunk(right):
        stmts.append('  Java("System", print("' + _esc_dq(ch) + '"), _)')
    code = 'PROGRAM "Emit"\nPLANBASE {\n' + ';\n'.join(stmts) + '\n}\n'
    assert code.isascii() and code.count(D) == 1
    res = Source(code)
    res.raw = raw
    res.k = '3apl60032'
    return res


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP60032_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + '.replace(' + json.dumps(m) + ',d),end="")\n'


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP60032_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + '.split(' + json.dumps(m) + ').join(d));\n'


wrap = {'3apl60032': emit_3apl}
labels = {
    '3apl60032': [
        '3APL',
        'Utrecht 3APL BDI cognitive agent language (BELIEFBASE, CAPABILITIES, GOALBASE, PG-RULES, PR-RULES) / CPython WASI',
    ]
}

tests = [
    (
        """PROGRAM "CleanerAgent"
CAPABILITIES {
  { at(A) AND dirty(B) } Move(A, B) { NOT at(A), at(B) },
  { at(R) AND dirty(R) } Clean(R) { NOT dirty(R), clean(R) }
}
BELIEFBASE {
  at(hall).
  dirty(room1).
  dirty(room2).
}
GOALBASE {
  clean(room1).
  clean(room2).
}
PG-RULES {
  clean(R) <- at(A) AND dirty(R) | {
    Move(A, R);
    Clean(R);
    Java("System", println("CLEANED:", R), _)
  }
}
""",
        'CLEANED:room1\nCLEANED:room2\n',
    ),
    (
        """PROGRAM "Blocksworld"
CAPABILITIES {
  { on(B, X) AND clear(B) AND clear(Y) } Move(B, X, Y) {
    NOT on(B, X), NOT clear(Y), on(B, Y), clear(X)
  },
  { on(B, X) AND clear(B) } MoveToFloor(B, X) {
    NOT on(B, X), on(B, floor), clear(X)
  }
}
BELIEFBASE {
  on(a, b).
  on(b, floor).
  on(c, floor).
  clear(a).
  clear(c).
  above(X, Y) :- on(X, Y).
  above(X, Z) :- on(X, Y) AND above(Y, Z).
}
GOALBASE {
  on(b, c).
}
PG-RULES {
  on(B, D) <- on(B, X) AND clear(D) | { Stack(B, X, D) }
}
PR-RULES {
  Stack(B, X, D) <- NOT clear(B) AND on(U, B) | {
    MoveToFloor(U, B);
    Stack(B, X, D)
  },
  Stack(B, X, D) <- clear(B) AND clear(D) | {
    Move(B, X, D);
    above(B, floor)?;
    Java("System", println("STACKED:", B, "->", D), _)
  }
}
""",
        'STACKED:b->c\n',
    ),
    (
        """PROGRAM "Countdown"
CAPABILITIES {
  { count(N) AND M is N - 1 } Dec(N) { NOT count(N), count(M) }
}
BELIEFBASE {
  count(4).
}
PLANBASE {
  WHILE count(N) AND N > 0 DO BEGIN
    IF N mod 2 =:= 0 THEN
      Java("System", print("E", N, ";"), _)
    ELSE
      Java("System", print("O", N, ";"), _);
    Dec(N)
  END;
  Java("System", println("DONE"), _)
}
""",
        'E4;O3;E2;O1;DONE\n',
    ),
    (
        emit_3apl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\nd\nZ',
    ),
]

bad = {
    '3apl60032': [
        """PROGRAM "BadTest"
BELIEFBASE { ready. }
PLANBASE { missingFact(X)? }
""",
        """PROGRAM "SyntaxErr"
PLANBASE { WHILE ready DO
""",
    ]
}


def register(reg):
    reg('3apl60032', 'python', ['-B', '/tools/exp60032a.py', '3apl60032'], tests, 'pldb.io/concepts/3apl.html')

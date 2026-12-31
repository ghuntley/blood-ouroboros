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


def _esc_angle(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '<':
            out.append('\\<')
        elif ch == '>':
            out.append('\\>')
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


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_lsyd(raw):
    left, right = raw.split(D)
    parts = ['M: PROCEDURE OPTIONS(MAIN);\n']
    for ch in _chunk(left):
        parts.append("  PUT EDIT('" + ch.replace("'", "''") + "')(A);\n")
    parts.append("  PUT EDIT('" + D + "')(A);\n")
    for ch in _chunk(right):
        parts.append("  PUT EDIT('" + ch.replace("'", "''") + "')(A);\n")
    parts.append('END M;\n')
    return _make_source(raw, ''.join(parts), 'lsyd62013')


def emit_maril(raw):
    left, right = raw.split(D)
    ins = []
    calls = []
    idx = 0
    for ch in _chunk(left):
        ins.append(f'INSTRUCTION i{idx}() syntax="{_esc_dq(ch)}" latency=1 resources={{}}{{}}\n')
        calls.append(f'i{idx};')
        idx += 1
    ins.append(f'INSTRUCTION id() syntax="{D}" latency=1 resources={{}}{{}}\n')
    calls.append('id;')
    for ch in _chunk(right):
        ins.append(f'INSTRUCTION i{idx}() syntax="{_esc_dq(ch)}" latency=1 resources={{}}{{}}\n')
        calls.append(f'i{idx};')
        idx += 1
    text = 'MACHINE E;\n' + ''.join(ins) + 'EMIT{' + ''.join(calls) + '}\n'
    return _make_source(raw, text, 'maril62013')


def emit_mendel(raw):
    left, right = raw.split(D)
    goals = []
    for ch in _chunk(left):
        goals.append('write("' + _esc_dq(ch) + '")')
    goals.append('write("' + D + '")')
    for ch in _chunk(right):
        goals.append('write("' + _esc_dq(ch) + '")')
    text = 'OBJECT m.\nMETHOD run :- ' + ', '.join(goals) + '.\nEND.\n'
    return _make_source(raw, text, 'mendel62013')


def emit_verona(raw):
    left, right = raw.split(D)
    parts = ['class Main {\n  main() {\n']
    for ch in _chunk(left):
        parts.append('    Builtin.print("' + _esc_dq(ch) + '");\n')
    parts.append('    Builtin.print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    Builtin.print("' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'verona62013')


def emit_qbe(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('P. "' + _esc_dq(ch) + '"\n')
    parts.append('P. "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('P. "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'qbe62013')


def emit_robotbattle(raw):
    left, right = raw.split(D)
    parts = ['init {\n']
    for ch in _chunk(left):
        parts.append('  print "' + _esc_dq(ch) + '";\n')
    parts.append('  print "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  print "' + _esc_dq(ch) + '";\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'robotbattle62013')


def emit_linktext(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit <' + _esc_angle(ch) + '>\n')
    parts.append('emit <' + D + '>\n')
    for ch in _chunk(right):
        parts.append('emit <' + _esc_angle(ch) + '>\n')
    return _make_source(raw, ''.join(parts), 'linktext62013')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'lsyd62013': emit_lsyd,
    'maril62013': emit_maril,
    'mendel62013': emit_mendel,
    'verona62013': emit_verona,
    'qbe62013': emit_qbe,
    'robotbattle62013': emit_robotbattle,
    'linktext62013': emit_linktext,
}

SPECS = {
    'lsyd62013': (
        'LSYD',
        'Brown Univ. 1971 PL/I-derived systems language with BASED structs, POINTER chains, DO WHILE, and PUT LIST/EDIT / CPython WASI',
        'en.wikipedia.org/wiki/Language_for_Systems_Development',
        [
            (
                'ListSample: PROCEDURE OPTIONS(MAIN);\n'
                '  DECLARE 1 BlockNode BASED(Ptr),\n'
                '          2 Next POINTER,\n'
                '          2 Status FIXED BINARY(15),\n'
                '          2 Payload CHARACTER(8);\n'
                '  DECLARE Head POINTER, Current POINTER;\n'
                '  ALLOCATE BlockNode SET(Head);\n'
                '  ALLOCATE BlockNode SET(Current);\n'
                '  Head->BlockNode.Status = 1;\n'
                "  Head->BlockNode.Payload = 'OK';\n"
                '  Head->BlockNode.Next = Current;\n'
                '  Current->BlockNode.Status = 0;\n'
                "  Current->BlockNode.Payload = 'SKIP';\n"
                '  Current = Head;\n'
                '  DO WHILE (Current ^= NULL);\n'
                '    IF Current->BlockNode.Status = 1 THEN\n'
                '      PUT LIST (Current->BlockNode.Payload);\n'
                '    Current = Current->BlockNode.Next;\n'
                '  END;\n'
                'END ListSample;\n',
                'OK\n',
            ),
            (
                'Fact: PROCEDURE(N);\n'
                '  IF N <= 1 THEN RETURN(1);\n'
                '  RETURN(N * Fact(N - 1));\n'
                'END Fact;\n'
                'Driver: PROCEDURE OPTIONS(MAIN);\n'
                '  DECLARE I FIXED, S FIXED;\n'
                '  S = 0;\n'
                '  DO I = 1 TO 4;\n'
                '    S = S + Fact(I);\n'
                '  END;\n'
                '  PUT LIST (Fact(5), S);\n'
                'END Driver;\n',
                '120 33\n',
            ),
            (
                'TextTest: PROCEDURE OPTIONS(MAIN);\n'
                "  DECLARE Msg CHARACTER(16);\n"
                "  Msg = 'LSYD_' || SUBSTR('ALPHA', 2, 3);\n"
                '  PUT EDIT (Msg, LENGTH(Msg))(A, A, SKIP);\n'
                'END TextTest;\n',
                'LSYD_LPH8\n',
            ),
            (
                emit_lsyd("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            'Bad: PROCEDURE OPTIONS(MAIN); PUT LIST (MissingVar); END Bad;\n',
            'Bad: PROCEDURE OPTIONS(MAIN); DECLARE P POINTER; P = NULL; PUT LIST (P->X); END Bad;\n',
            'Bad: PROCEDURE OPTIONS(MAIN); PUT LIST (1);\n',
        ],
    ),
    'maril62013': (
        'Maril',
        '1991 UW Marion RISC machine description language with REGISTERS, RESOURCES, RTL, and hazard/latency scheduler / CPython WASI',
        'dl.acm.org/doi/10.1145/113445.113465',
        [
            (
                'MACHINE risc_demo;\n'
                'REGISTERS { gp: 32; }\n'
                'RESOURCES { alu, mem; }\n'
                'INSTRUCTION lw(dst: gp, off: int, base: gp) syntax="lw $dst, $off($base)" latency=2 resources={mem} { rtl=(set dst (mem (plus base off))); }\n'
                'INSTRUCTION add(dst: gp, s1: gp, s2: gp) syntax="add $dst, $s1, $s2" latency=1 resources={alu} { rtl=(set dst (plus s1 s2)); }\n'
                'SCHEDULE {\n'
                '  lw r1, 0, r2;\n'
                '  add r3, r1, r4;\n'
                '}\n',
                'MACHINE risc_demo\n'
                't=0: lw r1, 0(r2)\n'
                't=2: add r3, r1, r4\n'
                'CYCLES=3\n',
            ),
            (
                'MACHINE dual_alu;\n'
                'REGISTERS { gp: 8; }\n'
                'RESOURCES { alu; }\n'
                'INSTRUCTION movi(dst: gp, imm: int) syntax="li $dst, $imm" latency=1 resources={alu} { rtl=(set dst imm); }\n'
                'INSTRUCTION sub(dst: gp, a: gp, b: gp) syntax="sub $dst, $a, $b" latency=1 resources={alu} { rtl=(set dst (minus a b)); }\n'
                'SCHEDULE {\n'
                '  movi r0, 10;\n'
                '  movi r1, 3;\n'
                '  sub r2, r0, r1;\n'
                '}\n',
                'MACHINE dual_alu\n'
                't=0: li r0, 10\n'
                't=1: li r1, 3\n'
                't=2: sub r2, r0, r1\n'
                'CYCLES=3\n',
            ),
            (
                'MACHINE m;\n'
                'REGISTERS { gp: 4; }\n'
                'RESOURCES { alu; }\n'
                'INSTRUCTION nop() syntax="nop\n" latency=1 resources={alu} {}\n'
                'EMIT { nop; nop; }\n',
                'nop\nnop\n',
            ),
            (
                emit_maril('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'MACHINE bad;\nREGISTERS { gp: 4; }\nRESOURCES { alu; }\nINSTRUCTION a(x: gp) syntax="x" latency=1 resources={bad_unit} {}\nSCHEDULE { a r0; }\n',
            'MACHINE bad;\nREGISTERS { gp: 4; }\nRESOURCES { alu; }\nINSTRUCTION a(x: gp) syntax="x" latency=1 resources={alu} {}\nSCHEDULE { a r99; }\n',
            'MACHINE bad;\nREGISTERS { gp: 4; }\n',
        ],
    ),
    'mendel62013': (
        'MENDEL',
        'Toshiba MENDEL/87 Prolog-based concurrent object-oriented logic language with OBJECT/METHOD/STATE and mailboxes / CPython WASI',
        'pldb.io/concepts/mendel.html',
        [
            (
                'OBJECT counter.\n'
                '  STATE val = 0.\n'
                '  METHOD inc(N) :- get_state(val, V), NV is V + N, set_state(val, NV).\n'
                '  METHOD report :- get_state(val, V), write(V), nl.\n'
                'END.\n'
                'OBJECT main.\n'
                '  METHOD run :- send(counter, inc(10)), send(counter, inc(32)), send(counter, report).\n'
                'END.\n',
                '42\n',
            ),
            (
                'OBJECT math.\n'
                '  fact(0, 1) :- !.\n'
                '  fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                '  METHOD run :- fact(5, F), write("5!="), write(F), nl.\n'
                'END.\n',
                '5!=120\n',
            ),
            (
                'OBJECT worker.\n'
                '  METHOD ping(X) :- write("got:"), write(X), nl.\n'
                'END.\n'
                'OBJECT starter.\n'
                '  METHOD run :- worker <- ping(ok).\n'
                'END.\n'
                ':- send(starter, run).\n',
                'got:ok\n',
            ),
            (
                emit_mendel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'OBJECT a.\nMETHOD run :- send(missing_obj, hi).\nEND.\n',
            'OBJECT a.\nMETHOD run :- X is 1 / 0.\nEND.\n',
            'OBJECT unclosed.\nMETHOD run :- write("x").\n',
        ],
    ),
    'verona62013': (
        'Project Verona',
        'Microsoft Research Behaviour-Oriented Concurrency language with cown ownership and multi-cown when blocks / CPython WASI',
        'en.wikipedia.org/wiki/Project_Verona',
        [
            (
                'class Main {\n'
                '  main() {\n'
                '    let a1 = cown.create(100);\n'
                '    let a2 = cown.create(20);\n'
                '    when (a1, a2) {\n'
                '      a1.set(a1.get() - 35);\n'
                '      a2.set(a2.get() + 35);\n'
                '    }\n'
                '    when (a1, a2) {\n'
                '      Builtin.print(a1.get(), ":", a2.get(), "\\n");\n'
                '    }\n'
                '  }\n'
                '}\n',
                '65:55\n',
            ),
            (
                'class Counter {\n'
                '  step: int = 0;\n'
                '  create(s) { self.step = s; }\n'
                '  add_to(x) { return x + self.step; }\n'
                '}\n'
                'class Main {\n'
                '  main() {\n'
                '    let c = Counter.create(7);\n'
                '    var acc = 0;\n'
                '    var i = 0;\n'
                '    while i < 6 {\n'
                '      acc = c.add_to(acc);\n'
                '      i += 1;\n'
                '    }\n'
                '    Builtin.println(acc);\n'
                '  }\n'
                '}\n',
                '42\n',
            ),
            (
                'class Main {\n'
                '  main() {\n'
                '    let box = cown.create("first");\n'
                '    when (var b = box) {\n'
                '      b.value = "second";\n'
                '    }\n'
                '    when (box) {\n'
                '      Builtin.println(box.value);\n'
                '    }\n'
                '    Builtin.println("main_done");\n'
                '  }\n'
                '}\n',
                'main_done\nsecond\n',
            ),
            (
                emit_verona('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class Main { main() { let c = cown.create(1); when (c, c) { Builtin.print(c.get()); } } }\n',
            'class Main { main() { let c = cown.create(1); Builtin.print(c.get()); } }\n',
            'class NotMain { run() {} }\n',
        ],
    ),
    'qbe62013': (
        'Query by Example',
        'Zloof IBM Research tabular skeleton-table relational query language (I./P./U./D., _var joins, OR/AND, aggregates) / CPython WASI',
        'pldb.io/concepts/query-by-example.html',
        [
            (
                '| Sailors | sid | sname | rating | age |\n'
                '| I. | 22 | "Dustin" | 7 | 45 |\n'
                '| I. | 31 | "Lubber" | 9 | 55 |\n'
                '| I. | 58 | "Rusty" | 10 | 35 |\n'
                '\n'
                '| Reserves | sid | bid | day |\n'
                '| I. | 22 | 101 | "Mon" |\n'
                '| I. | 31 | 103 | "Tue" |\n'
                '| I. | 58 | 103 | "Wed" |\n'
                '\n'
                '| Sailors | sid | sname | rating | age |\n'
                '| | _id | P. _name | > 8 | |\n'
                '| Reserves | sid | bid | day |\n'
                '| | _id | 103 | |\n',
                'Lubber\nRusty\n',
            ),
            (
                '| Emp | name | dept | sal |\n'
                '| I. | "Ann" | "Eng" | 90 |\n'
                '| I. | "Bob" | "Sales" | 40 |\n'
                '| I. | "Cal" | "Eng" | 60 |\n'
                '\n'
                '| Emp | name | dept | sal |\n'
                '| | P. AO. _n | | < 50 |\n'
                '| | P. AO. _n | | > 80 |\n',
                'Ann\nBob\n',
            ),
            (
                '| Items | id | qty |\n'
                '| I. | 1 | 10 |\n'
                '| I. | 2 | 20 |\n'
                '| I. | 3 | 12 |\n'
                '\n'
                '| Items | id | qty |\n'
                '| | | U. 99 |\n'
                '| | 1 | |\n',
                '',
            ),
            (
                emit_qbe('a|b"c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a|b"c\nd\nZ',
            ),
        ],
        [
            '| T | a |\n| I. | _bad_var |\n',
            '| T | a |\n| P. |\n',
            '-- empty\n',
        ],
    ),
    'robotbattle62013': (
        'Robot Battle',
        'Brad Schick RSL (Robot Scripting Language) with init/core/hit_wall, reg[], arena movement, and print/say / CPython WASI',
        'en.wikipedia.org/wiki/Robot_Battle',
        [
            (
                'name "ScoutBot";\n'
                'ticks 2;\n'
                'init {\n'
                '  reg[0] = 0;\n'
                '  reg[1] = 100;\n'
                '}\n'
                'core {\n'
                '  if (reg[0] == 0) {\n'
                '    ahead reg[1];\n'
                '    turn 90;\n'
                '    println "pos=" + x + "," + y + " h=" + heading;\n'
                '    reg[0] = 1;\n'
                '  } else {\n'
                '    ahead 50;\n'
                '    println "pos=" + x + "," + y;\n'
                '  }\n'
                '}\n',
                'pos=600,500 h=90\npos=600,550\n',
            ),
            (
                'init {\n'
                '  ahead 600;\n'
                '}\n'
                'hit_wall {\n'
                '  say "WALL";\n'
                '  println x + ":" + y;\n'
                '}\n',
                'SAY: WALL\n1000:500\n',
            ),
            (
                'core {\n'
                '  i = 1;\n'
                '  sum = 0;\n'
                '  loop:\n'
                '  sum = sum + i;\n'
                '  i = i + 1;\n'
                '  if (i <= 5) {\n'
                '    goto loop;\n'
                '  }\n'
                '  println sum;\n'
                '}\n',
                '15\n',
            ),
            (
                emit_robotbattle('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'init { print reg[99]; }\n',
            'init { goto missing_lbl; }\n',
            'init { print "unclosed; }\n',
        ],
    ),
    'linktext62013': (
        'LinkText',
        'Indentation-based hierarchical tree data modeling language (@cluesurf/tree / tunebond) with <...> text nodes / CPython WASI',
        'pldb.io/concepts/linktext.html',
        [
            (
                'deck <@cluesurf/wolf>\n'
                '  bear ./code\n'
                '  test ./test\n'
                '  mark <0.0.1>\n',
                'deck(@cluesurf/wolf)\n'
                'deck(@cluesurf/wolf)/bear=./code\n'
                'deck(@cluesurf/wolf)/test=./test\n'
                'deck(@cluesurf/wolf)/mark(0.0.1)\n',
            ),
            (
                'form person\n'
                '  link name\n'
                '    like text\n'
                '  link age\n'
                '    like number\n',
                'form/person\n'
                'form/person/link/name/like/text\n'
                'form/person/link/age/like/number\n',
            ),
            (
                'emit <Alpha>\n'
                'emit < >\n'
                'emit <Beta\\n>\n',
                'Alpha Beta\n',
            ),
            (
                emit_linktext('a<b>c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b>c\nd\nZ',
            ),
        ],
        [
            '  indented_first\n',
            'root\n  child\n bad_dedent\n',
            'emit <unclosed\n',
        ],
    ),
}

# Wait: fix qbe62013 control #3 to also query after update so all 3 query controls have non-empty distinct stdout!
SPECS['qbe62013'][3][2] = (
    '| Items | id | qty |\n'
    '| I. | 1 | 10 |\n'
    '| I. | 2 | 20 |\n'
    '| I. | 3 | 12 |\n'
    '\n'
    '| Items | id | qty |\n'
    '| | 1 | U. 99 |\n'
    '\n'
    '| Items | id | qty |\n'
    '| | | P. SUM. |\n',
    '131\n',
)

# Wait: fix linktext62013 control #1 & #2 output format to match dump() exactly!
# In linktext.py:
#   arg_str = ' '.join(v for _, v in node['args'])
#   label = f"{node['head']}({arg_str})" if arg_str else node['head']
# So `bear ./code` produces `bear(./code)`, `form person` produces `form(person)`, `like text` produces `like(text)`!
SPECS['linktext62013'][3][0] = (
    'deck <@cluesurf/wolf>\n'
    '  bear ./code\n'
    '  test ./test\n'
    '  mark <0.0.1>\n',
    'deck(@cluesurf/wolf)\n'
    'deck(@cluesurf/wolf)/bear(./code)\n'
    'deck(@cluesurf/wolf)/test(./test)\n'
    'deck(@cluesurf/wolf)/mark(0.0.1)\n',
)
SPECS['linktext62013'][3][1] = (
    'form person\n'
    '  link name\n'
    '    like text\n'
    '  link age\n'
    '    like number\n',
    'form(person)\n'
    'form(person)/link(name)\n'
    'form(person)/link(name)/like(text)\n'
    'form(person)/link(age)\n'
    'form(person)/link(age)/like(number)\n',
)

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62013a.py', k], tests, ref)

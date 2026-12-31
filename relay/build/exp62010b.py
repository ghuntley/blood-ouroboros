import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_poolt(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'write("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'poolt62010'
    return s


def emit_parlogpp(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write("{_c_esc(a)}{D}{_c_esc(b)}").\n')
    s.raw = raw; s.k = 'parlogpp62010'
    return s


def emit_rpl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'(WRITE "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw; s.k = 'rpl62010'
    return s


def emit_overpy(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print("{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw; s.k = 'overpy62010'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'poolt62010': ['POOL-T', 'Philips Research synchronous parallel OOP language with answer rendezvous / QuickJS'],
    'parlogpp62010': ['Parlog++', 'Davison parallel object-oriented logic language with stream objects / QuickJS'],
    'rpl62010': ['Reactive Plan Language', 'McDermott Yale AI robot reactive planning language (SEQ/PAR/LOOP) / QuickJS'],
    'overpy62010': ['OverPy', 'Zezombye high-level Python-like Overwatch Workshop language / QuickJS'],
}

wrap = {
    'poolt62010': emit_poolt,
    'parlogpp62010': emit_parlogpp,
    'rpl62010': emit_rpl,
    'overpy62010': emit_overpy,
}

tests = {
    'poolt62010': [
        (
            'class Calculator\n'
            '  var acc: int;\n'
            '  methods\n'
            '    routine Add(v: int) : int is\n'
            '      acc := acc + v;\n'
            '      return acc;\n'
            '    end;\n'
            '  body is\n'
            '    acc := 10;\n'
            '    answer Add;\n'
            '    answer Add;\n'
            '  end;\n'
            'end;\n'
            'class Main\n'
            '  var c: Calculator; r: int;\n'
            '  body is\n'
            '    c := new Calculator();\n'
            '    r := c.Add(5);\n'
            '    r := c.Add(27);\n'
            '    writeln(r);\n'
            '  end;\n'
            'end;\n',
            '42\n',
        ),
        (
            'class Accum\n'
            '  var s: int;\n'
            '  methods\n'
            '    routine Push(x: int) : int is s := s + x; return s; end;\n'
            'end;\n'
            'a := new Accum();\n'
            'i := 1;\n'
            'while i <= 4 do\n'
            '  res := a.Push(i * i);\n'
            '  i := i + 1;\n'
            'od;\n'
            'write("sum=", res);\n',
            'sum=30',
        ),
        (
            'x := 7;\n'
            'if x > 5 then write("hi"); else write("lo"); fi;\n',
            'hi',
        ),
        (
            emit_poolt('PT1\n"__INSERT_TABLE__"\tPT2\n').replace(D, 'q4X'),
            'PT1\n"q4X"\tPT2\n',
        ),
    ],
    'parlogpp62010': [
        (
            'mode counter(?, ?).\n'
            'counter(State, [inc(Val) | Rest]) <-\n'
            '  NewState is State + Val &\n'
            '  counter(NewState, Rest).\n'
            'counter(State, [get(Out) | Rest]) <-\n'
            '  Out = State &\n'
            '  counter(State, Rest).\n'
            'counter(_, []).\n'
            '?- counter(0, [inc(5), inc(37), get(V)]) & writeln("v=", V).\n',
            'v=42\n',
        ),
        (
            'mode filter(?, ?, ^).\n'
            'filter([X | Xs], T, [X | Ys]) <- X > T : filter(Xs, T, Ys).\n'
            'filter([X | Xs], T, Ys) <- X <= T : filter(Xs, T, Ys).\n'
            'filter([], _, []).\n'
            'mode print_list(?).\n'
            'print_list([H | T]) <- write("[", H, "]"), print_list(T).\n'
            'print_list([]).\n'
            '?- filter([2, 9, 4, 12], 5, R) & print_list(R).\n',
            '[9][12]',
        ),
        (
            'double(X, Y) <- Y is X * 2.\n'
            '?- double(21, Z) & write(Z).\n',
            '42',
        ),
        (
            emit_parlogpp('PP1\n"__INSERT_TABLE__"\\PP2\n').replace(D, 's3X'),
            'PP1\n"s3X"\\PP2\n',
        ),
    ],
    'rpl62010': [
        (
            '(DEF-RPL-PLAN STEP-UP (N)\n'
            '  (SETF CNT 0)\n'
            '  (LOOP\n'
            '    (SEQ (SETF CNT (+ CNT 1)) (WRITE CNT " "))\n'
            '    UNLESS (= CNT N)))\n'
            '(SEQ\n'
            '  (:TAG INIT (SETF DONE NIL))\n'
            '  (PAR\n'
            '    (STEP-UP 3)\n'
            '    (SEQ (SETF DONE T) (WRITE "OK"))))\n',
            'OK1 2 3 ',
        ),
        (
            '(SEQ\n'
            '  (TRY (SEQ (WRITE "A") (FAIL) (WRITE "X"))\n'
            '       (WRITE "B"))\n'
            '  (WRITELN "C"))\n',
            'ABC\n',
        ),
        (
            '(LET ((A 6) (B 7))\n'
            '  (IF (> (* A B) 40) (WRITE "42!") (WRITE "NO")))\n',
            '42!',
        ),
        (
            emit_rpl('RP1\n"__INSERT_TABLE__"\tRP2\n').replace(D, 't2X'),
            'RP1\n"t2X"\tRP2\n',
        ),
    ],
    'overpy62010': [
        (
            'globalvar score = 0\n'
            'rule "Add Score":\n'
            '    @Event eachPlayer\n'
            '    @Condition score == 0\n'
            '    for i in range(1, 5):\n'
            '        score += i * 2\n'
            '    hudText(visibleTo=eventPlayer, header=customString("Score"), subHeader=score)\n'
            '    smallMessage(eventPlayer, customString("Done {0}", score))\n',
            '[HUD] Score: 20\n[MSG] Done 20\n',
        ),
        (
            'def fib(n):\n'
            '    if n <= 1:\n'
            '        return n\n'
            '    else:\n'
            '        return fib(n - 1) + fib(n - 2)\n'
            'print(customString("f7={0}", fib(7)))\n',
            'f7=13',
        ),
        (
            'x = 3\n'
            'if x == 1:\n'
            '    print("one")\n'
            'elif x == 3:\n'
            '    print("three")\n'
            'else:\n'
            '    print("other")\n',
            'three',
        ),
        (
            emit_overpy('OP1\n"__INSERT_TABLE__"\\OP2\n').replace(D, 'u1X'),
            'OP1\n"u1X"\\OP2\n',
        ),
    ],
}

bad = {
    'poolt62010': (
        'class Dead\n  methods routine Ping() : int is return 1; end;\n  body is answer Ping; end;\nend;\n'
        'd := new Dead();\nx := d.Ping();\ny := d.Ping();\n'
    ),  # rendezvous deadlock on second Ping
    'parlogpp62010': 'p(1). ?- p(2).',  # goal failure
    'rpl62010': '(FAIL)',  # top-level plan failure
    'overpy62010': 'print(undefined_var)',  # undefined variable
}

refs = {
    'poolt62010': 'pldb.io/concepts/pool-t.html',
    'parlogpp62010': 'pldb.io/concepts/parlogpp.html',
    'rpl62010': 'pldb.io/concepts/rpl-lang.html',
    'overpy62010': 'github.com/Zezombye/overpy',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp62010b_{k}.js'], tests[k], refs[k])

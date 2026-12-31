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


def emit_sepia(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write("{_c_esc(a)}{D}{_c_esc(b)}").\n')
    s.raw = raw; s.k = 'sepia63019'
    return s


def emit_smalleuclid(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'write("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'smalleuclid63019'
    return s


def emit_specrtl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print "{_c_esc(a)}{D}{_c_esc(b)}";\n')
    s.raw = raw; s.k = 'specrtl63019'
    return s


def emit_typol(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write("{_c_esc(a)}{D}{_c_esc(b)}").\n')
    s.raw = raw; s.k = 'typol63019'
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
    'sepia63019': ['SEPIA', 'ECRC constraint logic and delay-coroutining Prolog system / CPython WASI'],
    'smalleuclid63019': ['Small Euclid', 'University of Toronto verified systems subset with anti-aliasing / CPython WASI'],
    'specrtl63019': ['specrtl', 'IIT Bombay GCC Register Transfer Language specification DSL / CPython WASI'],
    'typol63019': ['TYPOL', 'INRIA Centaur Natural Semantics inference rule language / CPython WASI'],
}

wrap = {
    'sepia63019': emit_sepia,
    'smalleuclid63019': emit_smalleuclid,
    'specrtl63019': emit_specrtl,
    'typol63019': emit_typol,
}

tests = {
    'sepia63019': [
        (
            ':- lib(ic).\n'
            'solve(X, Y) :-\n'
            '  [X, Y] :: 1..9,\n'
            '  X + Y #= 10,\n'
            '  X #> Y,\n'
            '  indomain(X),\n'
            '  indomain(Y).\n'
            '?- solve(X, Y), writeln(X, ":", Y).\n',
            '6:4\n',
        ),
        (
            'delay check_even(N) if var(N).\n'
            'check_even(N) :- R is N - (N / 2) * 2, R = 0.\n'
            '?- check_even(X), X = 14, write("ok=", X).\n',
            'ok=14',
        ),
        (
            'fact(0, 1).\n'
            'fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
            '?- fact(5, F), write(F).\n',
            '120',
        ),
        (
            emit_sepia('SP1\n"__INSERT_TABLE__"\tSP2\n').replace(D, 'a9X'),
            'SP1\n"a9X"\tSP2\n',
        ),
    ],
    'smalleuclid63019': [
        (
            'module GreatestCommonDivisor =\n'
            '  export compute;\n'
            '  function compute(a, b : int) : int\n'
            '    var x : int;\n'
            '    var y : int;\n'
            '    x := a; y := b;\n'
            '    loop\n'
            '      exit when y = 0;\n'
            '      var temp : int;\n'
            '      temp := x mod y;\n'
            '      x := y; y := temp;\n'
            '    end loop;\n'
            '    return x;\n'
            '  end compute;\n'
            'end GreatestCommonDivisor;\n'
            'writeln(compute(48, 18));\n',
            '6\n',
        ),
        (
            'module Swapper =\n'
            '  export swap;\n'
            '  procedure swap(var x, y : int)\n'
            '    var t : int;\n'
            '    t := x; x := y; y := t;\n'
            '  end swap;\n'
            'end Swapper;\n'
            'var p : int := 10;\n'
            'var q : int := 32;\n'
            'swap(p, q);\n'
            'write(p, ":", q);\n',
            '32:10',
        ),
        (
            'var s : int := 0;\n'
            'var i : int := 1;\n'
            'loop\n'
            '  exit when i > 5;\n'
            '  s := s + i;\n'
            '  i := i + 1;\n'
            'end loop;\n'
            'write("s=", s);\n',
            's=15',
        ),
        (
            emit_smalleuclid('SE1\n"__INSERT_TABLE__"\\SE2\n').replace(D, 'b8X'),
            'SE1\n"b8X"\\SE2\n',
        ),
    ],
    'specrtl63019': [
        (
            'abstract set_plus extends set { root.2 = plus; }\n'
            'concrete add3.expand instantiates set_plus {\n'
            '  set_plus(register_operand:GPR:"", register_operand:GPR:"", arith_operand:GPR:"");\n'
            '  root.2.mode = GPR;\n'
            '}\n'
            'concrete *add3.insn overrides add3.expand {\n'
            '  allconstraints = ("=d,d", "d,d", "d,Q");\n'
            '}\n'
            'emit add3.expand;\n'
            'emit *add3.insn;\n',
            '(define_expand "add3" [(set (match_operand:GPR 0 "register_operand" "") (plus:GPR (match_operand:GPR 1 "register_operand" "") (match_operand:GPR 2 "arith_operand" "")))])\n'
            '(define_insn "*add3" [(set (match_operand:GPR 0 "register_operand" "=d,d") (plus:GPR (match_operand:GPR 1 "register_operand" "d,d") (match_operand:GPR 2 "arith_operand" "d,Q")))])\n',
        ),
        (
            'abstract set_mul extends set { root.2 = mult; }\n'
            'concrete mul3.insn instantiates set_mul {\n'
            '  set_mul(register_operand:SI:"=r", register_operand:SI:"r", register_operand:SI:"r");\n'
            '  root.2.mode = SI;\n'
            '}\n'
            'emit mul3.insn;\n',
            '(define_insn "mul3" [(set (match_operand:SI 0 "register_operand" "=r") (mult:SI (match_operand:SI 1 "register_operand" "r") (match_operand:SI 2 "register_operand" "r")))])\n',
        ),
        (
            'print "RTL-OK";\n',
            'RTL-OK',
        ),
        (
            emit_specrtl('SR1\n"__INSERT_TABLE__"\tSR2\n').replace(D, 'c7X'),
            'SR1\n"c7X"\tSR2\n',
        ),
    ],
    'typol63019': [
        (
            '[fn]\n'
            '  add_env(G, X, T1, G1)\n'
            '  G1 |- E : T2\n'
            '--------------------\n'
            '  G |- [[ fn X => E ]] : arrow(T1, T2) ;\n'
            '[app]\n'
            '  G |- E1 : arrow(T1, T2)\n'
            '  G |- E2 : T1\n'
            '--------------------\n'
            '  G |- [[ apply(E1, E2) ]] : T2 ;\n'
            '[var]\n'
            '  get_env(G, X, T)\n'
            '--------------------\n'
            '  G |- [[ var(X) ]] : T ;\n'
            '[int]\n'
            '--------------------\n'
            '  G |- [[ int(N) ]] : int_t ;\n'
            '?- [] |- [[ apply(fn x => var(x), int(7)) ]] : T, writeln(T).\n',
            'int_t\n',
        ),
        (
            '[num]\n'
            '--------------------\n'
            '  G |- [[ num(N) ]] : N ;\n'
            '[add]\n'
            '  G |- E1 : V1\n'
            '  G |- E2 : V2\n'
            '  V is V1 + V2\n'
            '--------------------\n'
            '  G |- [[ plus(E1, E2) ]] : V ;\n'
            '?- [] |- [[ plus(num(19), num(23)) ]] : R, write("res=", R).\n',
            'res=42',
        ),
        (
            '[id]\n'
            '--------------------\n'
            '  G |- [[ ok ]] : valid ;\n'
            '?- [] |- [[ ok ]] : R, write(R).\n',
            'valid',
        ),
        (
            emit_typol('TY1\n"__INSERT_TABLE__"\\TY2\n').replace(D, 'd6X'),
            'TY1\n"d6X"\\TY2\n',
        ),
    ],
}

bad = {
    'sepia63019': ':- lib(ic).\n?- [X] :: 1..3, X #> 5, indomain(X).',  # unsatisfiable FD constraint
    'smalleuclid63019': (
        'module M = export ok;\n'
        '  procedure secret(var a, b : int) a := 1; end secret;\n'
        '  procedure ok(var a, b : int) a := b; end ok;\n'
        'end M;\n'
        'var x : int := 5;\n'
        'ok(x, x);\n'  # Euclid anti-aliasing violation
    ),
    'specrtl63019': 'concrete bad.insn instantiates missing_abstract { }',  # unknown abstract pattern
    'typol63019': '[n] --- G |- [[ a ]] : ok ; ?- [] |- [[ b ]] : R.',  # failed sequent
}

refs = {
    'sepia63019': 'arxiv.org/abs/1012.4193',
    'smalleuclid63019': 'pldb.io/concepts/small-euclid.html',
    'specrtl63019': 'pldb.io/concepts/specrtl.html',
    'typol63019': 'hal.inria.fr/inria-00075494',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp63019a.py', k], tests[k], refs[k])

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


def _sq_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == "'": out.append("\\'")
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_fscript(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f"stdout print: '{_sq_esc(a)}{D}{_sq_esc(b)}'.\n")
    s.raw = raw; s.k = 'fscript65003'
    return s


def emit_dml(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'val _ = print "{_c_esc(a)}{D}{_c_esc(b)}";\n')
    s.raw = raw; s.k = 'dml65003'
    return s


def emit_fortranm(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'PROGRAM emit_tbl\n  WRITE(*, \'(A)\') "{_c_esc(a)}{D}{_c_esc(b)}"\nEND PROGRAM emit_tbl\n')
    s.raw = raw; s.k = 'fortranm65003'
    return s


def emit_prologdlinda(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write("{_c_esc(a)}{D}{_c_esc(b)}").\n')
    s.raw = raw; s.k = 'prologdlinda65003'
    return s


def emit_mli(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'MCOUT "{_c_esc(a)}{D}{_c_esc(b)}";\n')
    s.raw = raw; s.k = 'mli65003'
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
    'fscript65003': ['F-Script', 'Philippe Mougin array/object Smalltalk scripting language / Python'],
    'dml65003': ['DML', 'Xi & Pfenning Dependent ML with indexed integer sorts / Python'],
    'fortranm65003': ['Fortran M', 'Foster & Chandy concurrent message-passing Fortran / Python'],
    'prologdlinda65003': ['Prolog-D-Linda', 'Sutcliffe & Pinakis distributed Prolog with Linda tuple spaces / Python'],
    'mli65003': ['ML/I', 'P.J. Brown (1967) delimiter-driven macro processor / Python'],
}

wrap = {
    'fscript65003': emit_fscript,
    'dml65003': emit_dml,
    'fortranm65003': emit_fortranm,
    'prologdlinda65003': emit_prologdlinda,
    'mli65003': emit_mli,
}

tests = {
    'fscript65003': [
        (
            '"Array programming with @ map, \\ fold, and blocks"\n'
            'a := {1, 2, 3, 4}.\n'
            'sq := a @ [ :x | x * x ].\n'
            'tot := sq \\ [ :acc :v | acc + v ].\n'
            'sys out log: tot.\n',
            '30\n',
        ),
        (
            'xs := {10, 25, 40, 15}.\n'
            'sel := xs where: (xs > 18).\n'
            'stdout print: sel.\n',
            '{25, 40}',
        ),
        (
            'f := [ :x | (x > 5) ifTrue: [ \'big\' ] ifFalse: [ \'small\' ] ].\n'
            'stdout print: (f value: 9).\n',
            'big',
        ),
        (
            emit_fscript('FS1\n"__INSERT_TABLE__"\\FS2\n').replace(D, 'a9X'),
            'FS1\n"a9X"\\FS2\n',
        ),
    ],
    'dml65003': [
        (
            'sortdef nat = {a:int | a >= 0};\n'
            'fun hd {n:nat | n > 0} (VCons (x, _)) : int = x;\n'
            'val xs = VCons (42, VCons (9, VNil));\n'
            'val _ = println (hd xs);\n',
            '42\n',
        ),
        (
            'sortdef nat = {a:int | a >= 0};\n'
            'fun sumvec v = case v of VNil => 0 | VCons (x, xs) => x + (sumvec xs);\n'
            'val v = VCons (10, VCons (20, VCons (12, VNil)));\n'
            'val _ = print (sumvec v);\n',
            '42',
        ),
        (
            'val ans = let fun fact n = if n <= 1 then 1 else n * (fact (n - 1)) in fact 5 end;\n'
            'val _ = print ans;\n',
            '120',
        ),
        (
            emit_dml('DM1\n"__INSERT_TABLE__"\tDM2\n').replace(D, 'b8X'),
            'DM1\n"b8X"\tDM2\n',
        ),
    ],
    'fortranm65003': [
        (
            'PROGRAM pingpong\n'
            '  CHANNEL(OUT=sender.outp, IN=worker.inp)\n'
            '  PROCESSES\n'
            '    CALL sender(21)\n'
            '    CALL worker\n'
            '  ENDP\n'
            'END PROGRAM pingpong\n'
            'PROCESS sender(v)\n'
            '  INTEGER v\n'
            '  OUTPORT(INTEGER) outp\n'
            '  SEND(outp) v * 2\n'
            'END PROCESS sender\n'
            'PROCESS worker\n'
            '  INPORT(INTEGER) inp\n'
            '  INTEGER x\n'
            '  RECEIVE(inp) x\n'
            '  PRINT *, "GOT", x\n'
            'END PROCESS worker\n',
            'GOT 42\n',
        ),
        (
            'PROGRAM sum_chan\n'
            '  CHANNEL(OUT=prod.q, IN=cons.p)\n'
            '  PROCESSES\n'
            '    CALL cons\n'
            '    CALL prod\n'
            '  ENDP\n'
            'END PROGRAM sum_chan\n'
            'PROCESS prod\n'
            '  OUTPORT(INTEGER) q\n'
            '  INTEGER i\n'
            '  DO i = 1, 4\n'
            '    SEND(q) i\n'
            '  END DO\n'
            'END PROCESS prod\n'
            'PROCESS cons\n'
            '  INPORT(INTEGER) p\n'
            '  INTEGER i, s, x\n'
            '  s = 0\n'
            '  DO i = 1, 4\n'
            '    RECEIVE(p) x\n'
            '    s = s + x\n'
            '  END DO\n'
            '  WRITE(*, \'(A)\') "SUM=", s\n'
            'END PROCESS cons\n',
            'SUM=10',
        ),
        (
            'PROGRAM ok\n'
            '  WRITE(*, \'(A)\') "FM-OK"\n'
            'END PROGRAM ok\n',
            'FM-OK',
        ),
        (
            emit_fortranm('FM1\n"__INSERT_TABLE__"\\FM2\n').replace(D, 'c7X'),
            'FM1\n"c7X"\\FM2\n',
        ),
    ],
    'prologdlinda65003': [
        (
            'worker(K, R) :- in(job(K, V)), R is V * V, out(done(K, R)).\n'
            '?- out(job(a, 7)), worker(a, Res), rd(done(a, Out)), writeln(Out).\n',
            '49\n',
        ),
        (
            'pair(X, Y) :- in(item(X)), in(item(Y)), X < Y.\n'
            '?- out(item(9)), out(item(3)), pair(A, B), out(item(A)), write(A), write("-"), write(B).\n',
            '3-9',
        ),
        (
            'square(N, S) :- S is N * N.\n'
            '?- eval(square(6, R)), rd(square(6, V)), write(V).\n',
            '36',
        ),
        (
            emit_prologdlinda('PL1\n"__INSERT_TABLE__"\tPL2\n').replace(D, 'd6X'),
            'PL1\n"d6X"\tPL2\n',
        ),
    ],
    'mli65003': [
        (
            'MCNOTE Standard ML/I macro definition and invocation\n'
            'MCDEF GREET () AS <Hello, %A1.!>\n'
            'GREET(World)\n',
            'Hello, World!\n',
        ),
        (
            'MCDEF CHECK () AS |IF %A1. > 10 THEN BIG ELSE SMALL|\n'
            'MCSET T1 = 3 * 4.\n'
            'CHECK(%T1.):%T1.',
            'BIG:12',
        ),
        (
            'MCDEF PAIR ; . AS <%A2.=%A1.>\n'
            'PAIR 99;score.',
            'score=99',
        ),
        (
            emit_mli('ML1\n"__INSERT_TABLE__"\\ML2\n').replace(D, 'e5X'),
            'ML1\n"e5X"\\ML2\n',
        ),
    ],
}

bad = {
    'fscript65003': '{1, 2, 3} @ 42.',  # @ requires Block right operand
    'dml65003': 'sortdef nat = {a:int | a >= 0}; fun hd {n:nat | n > 0} (VCons (x, _)) = x; val _ = print (hd VNil);',  # dependent constraint n > 0 violated on VNil
    'fortranm65003': (
        'PROGRAM dead\n'
        '  CHANNEL(OUT=a.o, IN=b.i)\n'
        '  PROCESSES\n'
        '    CALL b\n'
        '  ENDP\n'
        'END PROGRAM dead\n'
        'PROCESS b\n'
        '  INPORT(INTEGER) i\n'
        '  INTEGER x\n'
        '  RECEIVE(i) x\n'
        'END PROCESS b\n'
    ),  # channel deadlock: missing sender
    'prologdlinda65003': '?- in(missing_tuple(X)).',  # tuple not present in Linda tuple space
    'mli65003': 'MCDEF BROKEN_NO_AS <abc>',  # missing AS in MCDEF
}

refs = {
    'fscript65003': 'pldb.io/concepts/f-script.html',
    'dml65003': 'pldb.io/concepts/dependent-ml.html',
    'fortranm65003': 'pldb.io/concepts/fortran-m.html',
    'prologdlinda65003': 'pldb.io/concepts/prolog-d-linda.html',
    'mli65003': 'rosettacode.org/wiki/Category:ML/I',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp65003a.py', k], tests[k], refs[k])

import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape(s):
    assert s.isascii(), "Source must be ASCII"
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif 32 <= o < 127: out.append(c)
        else: out.append(f'\\x{o:02x}')
    return ''.join(out)

def _chunks(s, size=16384):
    return [s[i:i+size] for i in range(0, len(s), size)]

def _wrap_mary(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for c in _chunks(left):
        parts.append('OUT("' + _escape(c) + '");\n')
    parts.append('OUT("' + D + '");\n')
    for c in _chunks(right):
        parts.append('OUT("' + _escape(c) + '");\n')
    parts.append('END\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_zeno(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['program\n']
    for c in _chunks(left):
        parts.append('put "' + _escape(c) + '"\n')
    parts.append('put "' + D + '"\n')
    for c in _chunks(right):
        parts.append('put "' + _escape(c) + '"\n')
    parts.append('end program\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_ldl1(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    idx = 0
    for c in _chunks(left):
        parts.append(f'chunk({idx}, "' + _escape(c) + '").\n')
        idx += 1
    parts.append(f'chunk({idx}, "{D}").\n')
    idx += 1
    for c in _chunks(right):
        parts.append(f'chunk({idx}, "' + _escape(c) + '").\n')
        idx += 1
    parts.append('?- chunk(I, S), write(S).\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_pacti(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for c in _chunks(left):
        parts.append('LIST "' + _escape(c) + '"\n')
    parts.append('LIST "' + D + '"\n')
    for c in _chunks(right):
        parts.append('LIST "' + _escape(c) + '"\n')
    parts.append('HALT\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def dyn(d, k):
    return d

def _marker(s):
    i = 0
    while True:
        m = f'@T{i}@'
        if m not in s:
            return m
        i += 1

def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    m = _marker(a + b)
    body = json.dumps(a + m + b)
    return f"std.out.puts(({body}).split({json.dumps(m)}).join('{D}'));\n"

def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    m = _marker(a + b)
    return f"print({repr(a + m + b)}.replace({repr(m)}, '{D}'), end='')\n"

wrap = {
    'mary60030': _wrap_mary,
    'zeno60030': _wrap_zeno,
    'ldl160030': _wrap_ldl1,
    'pacti60030': _wrap_pacti,
}

labels = {
    'mary60030': ['Mary', 'ALGOL 68-derived systems language with uniform left-to-right precedence and =: assignment / CPython WASI'],
    'zeno60030': ['ZENO', 'Pascal-like imperative procedural language with put formatting and structured loops / CPython WASI'],
    'ldl160030': ['LDL1', 'MCC deductive database logic language with <- rules, bottom-up fixpoint, negation and <X> sets / CPython WASI'],
    'pacti60030': ['PACT I', 'IBM 701 automatic coding system with named factors, TAKE/ADD/MULTIPLY/EQUALS and SET/TEST loops / CPython WASI'],
}

tests = {
    'mary60030': [
        ('BEGIN OUT(3 + 4 * 5); END', '35'),
        ('BEGIN\n  INT i := 10;\n  REF INT ri := i;\n  INT j := 11;\n  j :- REF INT =: ri;\n  i =: (ri :- VAL REF INT);\n  IF j > 10 THEN 1 ELSE 2 FI + j =: j;\n  OUT(j);\nEND', '12'),
        ('BEGIN\n  INT n := 5;\n  INT acc := 1;\n  WHILE n > 1 DO\n    acc * n =: acc;\n    n - 1 =: n;\n  OD;\n  OUT(acc);\nEND', '120'),
        ('BEGIN OUT("Mary\\n"); END', 'Mary\n'),
    ],
    'zeno60030': [
        ('const N : int := 12\nvar a : array[N] of boolean\nprocedure init_a\n   var i : int\n   for i := 1...N do\n      a[i] := true\n   end for\nend procedure\nprogram\n   var i, j : int\n   init_a\n   for i := 2...floor(N/2) do\n      for j := 2...floor(N/i) do\n         a[i*j] := false\n      end for\n   end for\n   j := 0\n   for i := 2...N do\n      if a[i] then\n         put i : 4\n         incr j\n         if (j mod 5) = 0 then\n            put ""\n         end if\n      end if\n   end for\nend program', '   2   3   5   7  11\n'),
        ('function fib(n : int) : int\n   if n <= 1 then\n      result n\n   else\n      result fib(n - 1) + fib(n - 2)\n   end if\nend function\nprogram\n   put fib(7)\nend program', '13'),
        ('program\n   var s, i : int\n   s := 0\n   i := 1\n   loop\n      exit when i > 5\n      s := s + i * i\n      incr i\n   end loop\n   put s\nend program', '55'),
    ],
    'ldl160030': [
        ('parent(john, mary).\nparent(mary, smith).\nancestor(X, Y) <- parent(X, Y).\nancestor(X, Y) <- parent(X, Z), ancestor(Z, Y).\n?- ancestor(john, Y).\n', 'ancestor(john,mary)\nancestor(john,smith)\n'),
        ('num(1).\nnum(2).\nnum(3).\nnum(4).\neven(X) <- num(X), M = X mod 2, M = 0.\nodd(X) <- num(X), ~even(X).\n?- odd(X).\n', 'odd(1)\nodd(3)\n'),
        ('suppl(s1, bolt).\nsuppl(s1, nut).\nsuppl(s2, nut).\nparts(S, <P>) <- suppl(S, P).\n?- parts(S, Ps).\n', 'parts(s1,{bolt,nut})\nparts(s2,{nut})\n'),
    ],
    'pacti60030': [
        ('FACTOR A = 2\nFACTOR B = 3\nFACTOR C = 2\nFACTOR D = 5\nFACTOR E = 2\nFACTOR Z = 3\nTAKE Z\nMULTIPLY C\nSUBTRACT E\nEQUALS DENOM\nTAKE Z\nMULTIPLY A\nADD B\nMULTIPLY Z\nADD D\nDIVIDE DENOM\nEQUALS Y\nLIST Y\nHALT\n', '8\n'),
        ('FACTOR SUM = 0\nSET I = 1\nTAKE SUM\nADD I\nEQUALS SUM\nTEST I, 5\nLIST SUM\nHALT\n', '15\n'),
        ('FACTOR X = 6\nTAKE X\nMULTIPLY 7\nEQUALS ANS\nLIST "ANS="\nLIST ANS\nHALT\n', 'ANS=42\n'),
    ],
}

bad = {
    'mary60030': ['BEGIN OUT(1 + ); END', 'BEGIN OUT(missing_var); END'],
    'zeno60030': ['program\n put missing_var\nend program', 'program\n if 1 then put 1\nend program'],
    'ldl160030': ['p(X) <- ~p(X).', '?- .'],
    'pacti60030': ['TAKE 1\nDIVIDE 0\nHALT', 'TEST I, 5\nHALT'],
}

refs = {
    'mary60030': 'en.wikipedia.org/wiki/Mary_(programming_language)',
    'zeno60030': 'pldb.io/concepts/zeno.html',
    'ldl160030': 'pldb.io/concepts/ldl1.html',
    'pacti60030': 'pldb.io/concepts/pact-i.html',
}

def register(reg):
    for k in ('mary60030', 'zeno60030', 'ldl160030', 'pacti60030'):
        reg(k, 'python', ['-B', '/tools/exp60030a.py', k], tests[k], refs[k])

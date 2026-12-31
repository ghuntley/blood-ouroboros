import json, re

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


def _pas_args(s):
    if not s:
        return []
    args = []
    for part in re.split(r'([\x00-\x1f\x7f])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or ord(part) == 127):
            args.append(f'chr({ord(part)})')
        else:
            args.append("'" + part.replace("'", "''") + "'")
    return args


def emit_hermes(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'process Main()\nbegin\n  put("{_c_esc(a)}{D}{_c_esc(b)}");\nend Main;\n'
    s = Source(code)
    s.raw = raw
    s.k = 'hermes60019'
    return s


def emit_joyce(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = _pas_args(a) + [f"'{D}'"] + _pas_args(b)
    code = 'begin\n  write(' + ', '.join(args) + ');\nend.\n'
    s = Source(code)
    s.raw = raw
    s.k = 'joyce60019'
    return s


def emit_strudl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'ICES STRUDL\nPRINT "{_c_esc(a)}{D}{_c_esc(b)}"\nFINISH\n'
    s = Source(code)
    s.raw = raw
    s.k = 'strudl60019'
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
    'hermes60019': ['Hermes', 'IBM distributed process language with ports, tables and typestate / CPython WASI'],
    'joyce60019': ['Joyce', 'Per Brinch Hansen concurrent Pascal+CSP agent language / CPython WASI'],
    'strudl60019': ['STRUDL', 'MIT ICES Structural Design Language with 2D truss stiffness solver / CPython WASI'],
}

wrap = {
    'hermes60019': emit_hermes,
    'joyce60019': emit_joyce,
    'strudl60019': emit_strudl,
}

tests = {
    'hermes60019': [
        (
            'process Squarer(p: port)\n'
            'var x: integer;\n'
            'begin\n'
            '  receive x from p;\n'
            '  return x * x;\n'
            'end Squarer;\n'
            'process Main()\n'
            'var ch: port;\n'
            'var res: integer;\n'
            'begin\n'
            '  ch := new port;\n'
            '  spawn Squarer(ch);\n'
            '  res := call ch(7);\n'
            '  putline(res);\n'
            'end Main;\n',
            '49\n',
        ),
        (
            'process Main()\n'
            'var t: table[integer];\n'
            'var x, s: integer;\n'
            'begin\n'
            '  s := 0;\n'
            '  for x in 1..5 repeat\n'
            '    insert x * 2 into t;\n'
            '  end for;\n'
            '  for x in t repeat\n'
            '    s := s + x;\n'
            '  end for;\n'
            '  put(s);\n'
            'end Main;\n',
            '30',
        ),
        (
            'process Main()\n'
            'var a, b, c, n: integer;\n'
            'begin\n'
            '  a := 0; b := 1; n := 0;\n'
            '  while n < 7 repeat\n'
            '    c := a + b; a := b; b := c; n := n + 1;\n'
            '  end while;\n'
            '  put("fib=" || str(a));\n'
            'end Main;\n',
            'fib=13',
        ),
        (
            emit_hermes('A\n"__INSERT_TABLE__"\tB\n').replace(D, 'X9'),
            'A\n"X9"\tB\n',
        ),
    ],
    'joyce60019': [
        (
            'type stream = [int(integer), eos];\n'
            'agent sieve(inp, out: stream);\n'
            'var more: boolean; x, y: integer; succ: stream;\n'
            'begin\n'
            '  poll\n'
            '    inp?int(x) -> +succ; sieve(succ, out); more := true\n'
            '  | inp?eos -> out!eos; more := false\n'
            '  end;\n'
            '  while more do\n'
            '    poll\n'
            '      inp?int(y) -> if y mod x <> 0 then succ!int(y)\n'
            '    | inp?eos -> out!int(x); succ!eos; more := false\n'
            '    end;\n'
            'end;\n'
            'agent feed(out: stream);\n'
            'var i: integer;\n'
            'begin\n'
            '  i := 2;\n'
            '  while i <= 15 do begin out!int(i); i := i + 1; end;\n'
            '  out!eos;\n'
            'end;\n'
            'agent collector(inp: stream);\n'
            'var more: boolean; p: integer;\n'
            'begin\n'
            '  more := true;\n'
            '  while more do\n'
            '    poll\n'
            '      inp?int(p) -> write(p, \' \')\n'
            '    | inp?eos -> more := false\n'
            '    end;\n'
            'end;\n'
            'var c1, c2: stream;\n'
            'begin\n'
            '  +c1; +c2;\n'
            '  feed(c1); sieve(c1, c2); collector(c2);\n'
            'end.\n',
            '2 3 5 7 11 13 ',
        ),
        (
            'type printsym = [open, ch(char), close];\n'
            'agent printer(user: printsym);\n'
            'var more: boolean; x: char;\n'
            'begin\n'
            '  user?open;\n'
            '  more := true;\n'
            '  while more do\n'
            '    poll\n'
            '      user?ch(x) -> print(x)\n'
            '    | user?close -> more := false\n'
            '    end;\n'
            'end;\n'
            'agent sender(out: printsym);\n'
            'begin\n'
            '  out!open;\n'
            '  out!ch(\'O\'); out!ch(\'K\');\n'
            '  out!close;\n'
            'end;\n'
            'var p: printsym;\n'
            'begin\n'
            '  +p; printer(p); sender(p);\n'
            'end.\n',
            'OK',
        ),
        (
            'var i, acc: integer;\n'
            'begin\n'
            '  acc := 0; i := 1;\n'
            '  while i <= 6 do begin acc := acc + i * i; i := i + 1; end;\n'
            '  writeln(\'sum=\', acc);\n'
            'end.\n',
            'sum=91\n',
        ),
        (
            emit_joyce("hi'\n__INSERT_TABLE__\tok\n").replace(D, '4fX'),
            "hi'\n4fX\tok\n",
        ),
    ],
    'strudl60019': [
        (
            'ICES STRUDL\n'
            'PROBLEM TITLE "Symmetric 2-Bar Truss"\n'
            'UNITS INCHES KIPS\n'
            'TYPE PLANE TRUSS\n'
            'JOINT COORDINATES\n'
            '  1 X 0.0 Y 0.0 SUPPORT\n'
            '  2 X 200.0 Y 0.0 SUPPORT\n'
            '  3 X 100.0 Y 100.0\n'
            'MEMBER INCIDENCES\n'
            '  1 1 3\n'
            '  2 2 3\n'
            'MEMBER PROPERTIES\n'
            '  1 TO 2 PR AX 10.0\n'
            'CONSTANTS\n'
            '  E 10000.0 ALL\n'
            'LOADING 1 "Point Load"\n'
            '  JOINT LOADS\n'
            '    3 FORCE X 0.0 Y -20.0\n'
            'STIFFNESS ANALYSIS\n'
            'LIST MEMBER FORCES\n'
            'LIST REACTIONS\n'
            'FINISH\n',
            'M1 AXIAL=-14.1421\n'
            'M2 AXIAL=-14.1421\n'
            'R1 FX=10.0000 FY=10.0000\n'
            'R2 FX=-10.0000 FY=10.0000\n',
        ),
        (
            'STRUDL "T2" "Pinned-Roller Truss"\n'
            'UNITS METERS KN\n'
            'TYPE PLANE TRUSS\n'
            'JOINT COORDINATES\n'
            '  1 X 0.0 Y 0.0\n'
            '  2 X 4.0 Y 0.0\n'
            '  3 X 4.0 Y 3.0\n'
            'JOINT RESTRAINTS\n'
            '  1 X Y\n'
            '  2 Y\n'
            'MEMBER INCIDENCES\n'
            '  1 1 2\n'
            '  2 2 3\n'
            '  3 1 3\n'
            'MEMBER PROPERTIES\n'
            '  1 TO 3 PR AX 0.01\n'
            'CONSTANTS\n'
            '  E 200000.0 ALL\n'
            'LOADING 1 "Lateral"\n'
            '  JOINT LOADS\n'
            '    3 FORCE X 40.0 Y 0.0\n'
            'STIFFNESS ANALYSIS\n'
            'LIST MEMBER FORCES\n'
            'LIST DISPLACEMENTS\n'
            'FINISH\n',
            'M1 AXIAL=0.0000\n'
            'M2 AXIAL=-30.0000\n'
            'M3 AXIAL=50.0000\n'
            'J1 DX=0.000000 DY=0.000000\n'
            'J2 DX=0.000000 DY=0.000000\n'
            'J3 DX=0.190000 DY=-0.045000\n',
        ),
        (
            'ICES STRUDL\n'
            'PRINT "TRUSS-OK\\n"\n'
            'FINISH\n',
            'TRUSS-OK\n',
        ),
        (
            emit_strudl('HEAD\n"__INSERT_TABLE__"\nTAIL\n').replace(D, 'abX'),
            'HEAD\n"abX"\nTAIL\n',
        ),
    ],
}

bad = {
    'hermes60019': 'process Main()\nvar x: integer;\nbegin\n  put(x);\nend Main;\n',  # typestate uninit
    'joyce60019': 'type s = [a]; var c: s; begin +c; c!a; end.',  # CSP deadlock
    'strudl60019': (
        'ICES STRUDL\nTYPE PLANE TRUSS\nJOINT COORDINATES\n1 X 0 Y 0\n2 X 1 Y 0\n'
        'MEMBER INCIDENCES\n1 1 2\nSTIFFNESS ANALYSIS\nFINISH\n'  # singular/unrestrained
    ),
}

refs = {
    'hermes60019': 'en.wikipedia.org/wiki/Hermes_(programming_language)',
    'joyce60019': 'pascal.hansotten.com/per-brinch-hansen/joyce/',
    'strudl60019': 'pldb.io/concepts/strudl.html',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp60019a.py', k], tests[k], refs[k])

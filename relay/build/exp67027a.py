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


def emit_bpn2(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'begin\n  <write("{_c_esc(a)}{D}{_c_esc(b)}")>\nend\n')
    s.raw = raw; s.k = 'bpn267027'
    return s


def emit_lambdaprolog(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write "{_c_esc(a)}{D}{_c_esc(b)}".\n')
    s.raw = raw; s.k = 'lambdaprolog67027'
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
    'bpn267027': ['Basic Petri Net Programming Notation', 'Best & Hopkins B(PN)^2 concurrent Petri-net programming language / Python'],
    'lambdaprolog67027': ['Lambda Prolog', 'Miller & Nadathur higher-order hereditary Harrop logic programming language / Python'],
}

wrap = {
    'bpn267027': emit_bpn2,
    'lambdaprolog67027': emit_lambdaprolog,
}

tests = {
    'bpn267027': [
        (
            '// B(PN)^2 parallel composition with buffered channel\n'
            'begin\n'
            '  var ch: chan 1 of {0..100};\n'
            '  begin\n'
            '    var s: {0..100} init 21;\n'
            '    <ch! = s * 2>\n'
            '  end\n'
            '  ||\n'
            '  begin\n'
            '    var r: {0..100} init 0;\n'
            '    <r\' = ch?>;\n'
            '    <writeln("RECV=", r)>\n'
            '  end\n'
            'end\n',
            'RECV=42\n',
        ),
        (
            'begin\n'
            '  var i: {0..10} init 1;\n'
            '  var sum: {0..100} init 0;\n'
            '  do\n'
            '    (<i <= 4>; <sum\' = sum + i>; <i\' = i + 1>) repeat\n'
            '  []\n'
            '    <i > 4> exit\n'
            '  od;\n'
            '  <write("SUM=", sum)>\n'
            'end\n',
            'SUM=10',
        ),
        (
            'begin\n'
            '  var x: {0..50} init 7;\n'
            '  <x\' = x * 3>;\n'
            '  <write(x)>\n'
            'end\n',
            '21',
        ),
        (
            emit_bpn2('BP1\n"__INSERT_TABLE__"\\BP2\n').replace(D, 'a9X'),
            'BP1\n"a9X"\\BP2\n',
        ),
    ],
    'lambdaprolog67027': [
        (
            '% Higher-order mapfun with lambda abstraction & beta-reduction\n'
            'mapfun F [] [].\n'
            'mapfun F [H|T] [FH|FT] :- FH is (F H), mapfun F T FT.\n'
            '?- mapfun (x\\ x * x) [2, 3, 4] Out, writeln Out.\n',
            '[4, 9, 16]\n',
        ),
        (
            '% Universal quantification pi + intuitionistic implication =>\n'
            'path X Y :- edge X Y.\n'
            'path X Z :- edge X Y, path Y Z.\n'
            '?- (pi x\\ (edge a x => (edge x b => path a b))), write "IMP-OK".\n',
            'IMP-OK',
        ),
        (
            '% Higher-order unification modulo beta-equivalence\n'
            'apply_twice F X R :- Y = (F X), R = (F Y).\n'
            '?- apply_twice (z\\ s z) zero Out, write Out.\n',
            's s zero',
        ),
        (
            emit_lambdaprolog('LP1\n"__INSERT_TABLE__"\tLP2\n').replace(D, 'b8X'),
            'LP1\n"b8X"\tLP2\n',
        ),
    ],
}

bad = {
    'bpn267027': 'begin\n  var x: {0..5} init 3;\n  <x\' = x + 10>\nend\n',  # value 13 violates 0..5 range
    'lambdaprolog67027': '?- (pi x\\ x = a).',  # eigenvariable x cannot unify with constant a
}

refs = {
    'bpn267027': 'pldb.io/concepts/bpn2.html',
    'lambdaprolog67027': 'rosettacode.org/wiki/Category:Lambda_Prolog',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp67027a.py', k], tests[k], refs[k])

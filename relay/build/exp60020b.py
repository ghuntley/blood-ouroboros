import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord("'")] = r"\'"
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and "'" not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source("program relay;\nbegin\n  write('" + body + "');\nend.\n")
    t.raw = raw
    return t

def py_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"

def js_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"

labels = {
    'blaze60020': ['BLAZE', 'Mehrotra and Van Rosendale 1985 parallel scientific array language / CPython WASI']
}

wrap = {'blaze60020': emit}

bad = {
    'blaze60020': 'program bad;\nvar a : array[1..2] of integer;\nbegin\n  writeln(a[5]);\nend.\n'
}

_tests = [
    (
        'program stencil;\nvar w : array[1..4] of integer; i : integer;\nbegin\n  for i in 1..4 loop w[i] := i * 10; end;\n  forall i in [2..4] do w[i] := w[i-1] + w[i]; end;\n  writeln(w[1], \',\', w[2], \',\', w[3], \',\', w[4]);\nend.\n',
        '10,30,50,70\n',
    ),
    (
        'program grid;\nvar m : array[1..2, 1..3] of integer; i, j : integer;\nbegin\n  forall (i, j) in [1..2] * [1..3] do m[i, j] := i * 10 + j; end;\n  writeln(m[1, 3], \' \', m[2, 2]);\nend.\n',
        '13 22\n',
    ),
    (
        'program smooth_call;\nconst N := 3;\nvar a, res : array[1..3] of integer;\nprocedure scale(x) returns : y;\n  param x : array[1..3] of integer;\n  var y : like x; k : integer;\nbegin\n  forall k in [1..N] do y[k] := x[k] * 2; end;\nend;\nbegin\n  a[1] := 3; a[2] := 5; a[3] := 7;\n  res := scale(a);\n  writeln(res[1] + res[2] + res[3]);\nend.\n',
        '30\n',
    ),
    (
        'program cond;\nvar x : integer;\nbegin\n  x := 6 * 7;\n  if x > 40 then write(\'big=\', x); else write(\'small\'); end;\nend.\n',
        'big=42',
    ),
]

def register(reg):
    reg('blaze60020', 'python', ['-B', '/tools/exp60020b.py', 'blaze60020'], _tests, 'pldb.io/concepts/blaze.html')

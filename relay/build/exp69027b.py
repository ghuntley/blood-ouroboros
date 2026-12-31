import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _chunk_writes(s):
    return [f'write({json.dumps(s[i:i + 65536], ensure_ascii=True)})' for i in range(0, len(s), 65536)]


def emit_skew(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _chunk_writes(a) + [f'write(<<<{D}>>>)'] + _chunk_writes(b)
    s = Source('\n'.join(lines) + '\n')
    s.raw = raw
    s.k = 'skew69027'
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
    'skew69027': ['Skew', 'Evan Wallace (2015) cross-platform OOP/functional language (class/enum/for-in/lambdas/interpolation) / QuickJS'],
}

wrap = {
    'skew69027': emit_skew,
}

tests = {
    'skew69027': [
        (
            'class Counter {\n'
            '  var value int = 0\n'
            '  def new(start int) {\n'
            '    self.value = start\n'
            '  }\n'
            '  def add(delta int) int {\n'
            '    self.value += delta\n'
            '    return self.value\n'
            '  }\n'
            '}\n'
            '@entry\n'
            'def main {\n'
            '  var c = Counter.new(10)\n'
            '  for i in 1..5 {\n'
            '    c.add(i)\n'
            '  }\n'
            '  dynamic.console.log("total=\\(c.value)")\n'
            '}\n',
            'total=20\n',
        ),
        (
            'enum Mode { FAST; SAFE }\n'
            'var xs = [1, 2, 3, 4]\n'
            'var sq = xs.map((x int) => x * x).filter(x => x > 4)\n'
            'dynamic.console.log("\\(Mode.SAFE):\\(sq.join(","))")\n',
            '1:9,16\n',
        ),
        (
            'def fib(n int) int {\n'
            '  if n <= 1 { return n }\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'dynamic.process.stdout.write("fib8=\\(fib(8))")\n',
            'fib8=21',
        ),
        (
            emit_skew('SK1\n"__INSERT_TABLE__"\\SK2\n').replace(D, 'k7X'),
            'SK1\n"k7X"\\SK2\n',
        ),
    ],
}

bad = {
    'skew69027': 'var x = 10 / 0\n',
}

refs = {
    'skew69027': 'rosettacode.org/wiki/Category:Skew',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp69027b_{k}.js'], tests[k], refs[k])

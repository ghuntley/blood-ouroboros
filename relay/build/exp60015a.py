import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_bawk(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
        .replace('\b', '\\b')
        .replace('\f', '\\f')
    )


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source('BEGIN {}\nLOOP {}\nEND {\n  nprint("' + _esc_bawk(a) + D + _esc_bawk(b) + '");\n}\n')
    t.raw = raw
    return t


def dyn(d, k='bawk60015'):
    return _esc_bawk(d)


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


labels = {
    'bawk60015': ['bawk', 'Typed AWK-like stream processor (BEGIN/LOOP/END, rgx, arrays) / C WASI']
}

tests = {
    'bawk60015': [
        (
            'BEGIN {\n  function int fact(int n) {\n    if (n <= 1) { return 1; }\n    return n * fact(n - 1);\n  }\n}\nLOOP {}\nEND {\n  print(int_to_string(fact(5)));\n}\n',
            '120\n',
        ),
        (
            'BEGIN {}\nLOOP {}\nEND {\n  rgx r = \'^b[a-z]+k$\';\n  if ("bawk" ~ r && !("awk" ~ r)) {\n    nprint("match:" & rgx_to_string(r));\n  }\n}\n',
            'match:^b[a-z]+k$',
        ),
        (
            'BEGIN {\n  int[] xs;\n}\nLOOP {}\nEND {\n  int s;\n  s = 0;\n  xs = [10, 12, 20];\n  for (v in xs) { s += v; }\n  print(int_to_string(s), bool_to_string(contains(xs, 12)));\n}\n',
            '42 true\n',
        ),
        (
            'BEGIN {}\nLOOP {}\nEND {\n  nprint("A\\"B\\\\C\\n");\n}\n',
            'A"B\\C\n',
        ),
    ]
}

bad = {
    'bawk60015': 'BEGIN {}\nLOOP {}\nEND {\n  print("hello" + 1);\n}\n'
}

wrap = {'bawk60015': emit}

refs = {
    'bawk60015': 'www.cs.columbia.edu/~sedwards/classes/2018/4115-fall/lrms/bawk.pdf'
}


def register(reg):
    reg('bawk60015', 'exp60015a', [], tests['bawk60015'], refs['bawk60015'])

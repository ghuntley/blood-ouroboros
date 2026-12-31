import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_trellis_puts(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  put(chr({ord(part)}))')
        else:
            out.append(f'  put("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_trellis_puts(a) + [f'  put("{D}")'] + _encode_trellis_puts(b)
    t = Source('operation main() is\n' + '\n'.join(body) + '\nend operation\n')
    t.raw = raw
    return t


def _split_for_wrap(t):
    assert t.count(D) == 1
    a, b = t.split(D)
    i = 0
    while f'@@T{i}@@' in a or f'@@T{i}@@' in b:
        i += 1
    tag = f'@@T{i}@@'
    return tag, json.dumps(a + tag + b, ensure_ascii=True)


def js_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'std.out.puts({lit}.split({json.dumps(tag)}).join("{D}"));\n'


def py_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'print({lit}.replace({json.dumps(tag)}, "{D}"), end="")\n'


labels = {
    'trellis60012': ['Trellis', 'Trellis/Owl OOP with prefix dispatch and yields iterators (DEC 1985) / Python'],
}

wrap = {'trellis60012': emit}

bad = [
    b'operation main() is put(1 / 0) end operation\n',
    b'operation main() is if true then put("x") end operation\n',
    b'operation main() is put(missing_var) end operation\n',
]

_TESTS = [
    (
        'type_module Counter is\n'
        '  component limit : Integer := 0\n'
        '  operation upto(self : Counter) yields Integer is\n'
        '    var i : Integer := 1\n'
        '    while i <= self.limit do\n'
        '      yield i\n'
        '      i := i + 1\n'
        '    end while\n'
        '  end operation\n'
        'end type_module\n'
        'operation main() is\n'
        '  var c := Counter(4)\n'
        '  var sum : Integer := 0\n'
        '  for x in upto(c) do\n'
        '    sum := sum + x * x\n'
        '  end for\n'
        '  put_line(sum)\n'
        'end operation\n',
        '30\n',
    ),
    (
        'type_module Box is\n'
        '  component val : Integer := 0\n'
        '  operation bump(self : Box, d : Integer) returns Integer is\n'
        '    self.val := self.val + d\n'
        '    return self.val\n'
        '  end operation\n'
        'end type_module\n'
        'operation main() is\n'
        '  var b := Box(10)\n'
        '  put_line(bump(b, 32))\n'
        'end operation\n',
        '42\n',
    ),
    (
        'operation fib(n : Integer) returns Integer is\n'
        '  if n < 2 then return n else return fib(n - 1) + fib(n - 2) end if\n'
        'end operation\n'
        'operation main() is\n'
        '  put_line(fib(7))\n'
        'end operation\n',
        '13\n',
    ),
    (
        emit('T\n__INSERT_TABLE__\nO\n').replace(D, 'OWL'),
        'T\nOWL\nO\n',
    ),
]


def register(reg):
    reg(
        'trellis60012',
        'python',
        ['-B', '/tools/exp60012f.py', 'trellis60012'],
        _TESTS,
        'pldb.io/concepts/trellis.html',
    )

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'ial60002': [
        'IAL',
        'IAL / ALGOL 58 (Zurich Report 1958) guarded if, parenthesized-step for, switch designators and in/out procedures / C17 WASI',
    ]
}

REF = 'en.wikipedia.org/wiki/ALGOL_58'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('newline;')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('write("' + s[i:j] + '");')
            i = j
        else:
            out.append('writechar(' + str(ord(c)) + ');')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['begin']
    if left:
        parts.append(_encode_chunk(left))
    parts.append('write("' + D + '");')
    if right:
        parts.append(_encode_chunk(right))
    parts.append('end')
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'ial60002': emit}


def py_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({marker!r}, d), end='')\n"


def js_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(marker)}).join(d));\n"
    )


TESTS = [
    (
        'begin\n'
        '  integer i, s;\n'
        '  f(x) := x ^ 2 + 1;\n'
        '  s := 0;\n'
        '  for i := 1 (1) 4; s := s + f(i);\n'
        '  write(s)\n'
        'end',
        '34',
    ),
    (
        'begin\n'
        '  procedure branch(a) : (L1, L2, L3);\n'
        '  begin\n'
        '    if (a < 0); go to L1;\n'
        '    if (a = 0); go to L2;\n'
        '    go to L3\n'
        '  end;\n'
        '  branch(-5) : (neg, zero, pos);\n'
        '  neg: write("N"); go to done;\n'
        '  zero: write("Z"); go to done;\n'
        '  pos: write("P");\n'
        '  done:\n'
        'end',
        'N',
    ),
    (
        'begin\n'
        '  integer k;\n'
        '  switch ex := (D1, D2, D3);\n'
        '  k := 2;\n'
        '  go to ex[k];\n'
        '  D1: write("one"); go to fin;\n'
        '  D2: write("two"); go to fin;\n'
        '  D3: write("three");\n'
        '  fin:\n'
        'end',
        'two',
    ),
    (
        'begin\n'
        '  integer i, acc;\n'
        '  array a[1:4];\n'
        '  acc := 0;\n'
        '  for i := 1 (1) 4; a[i] := i * 10;\n'
        '  for i := 1, 3, 4; acc := acc + a[i];\n'
        '  write(acc)\n'
        'end',
        '80',
    ),
]

bad = {
    'ial60002': [
        'begin if 1 > 0 then write(1) end',
        'begin integer x; 5 -> x end',
        'begin switch s := (A, B); go to s[5]; A: end',
        'begin array a[1:3]; write(a[9]) end',
    ]
}


def register(reg):
    reg('ial60002', 'exp60002c', [], TESTS, REF)

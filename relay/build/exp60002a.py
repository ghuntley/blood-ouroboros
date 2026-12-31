import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'cpl60002': [
        'CPL',
        'CPL (Combined Programming Language, 1963) L-value/R-value bindings, value-of blocks and routines / C17 WASI',
    ]
}

REF = 'en.wikipedia.org/wiki/CPL_(programming_language)'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('Newline')
            i += 1
        elif 32 <= ord(c) <= 126 and c != "'":
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != "'":
                j += 1
            out.append("WriteS['" + s[i:j] + "']")
            i = j
        else:
            out.append('Writesymbol[' + str(ord(c)) + ']')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append("WriteS['" + D + "']")
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'cpl60002': emit}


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
        'let a = 3\n'
        'let f[x] = x + a\n'
        'let g[x] == x + a\n'
        'a := 10\n'
        'Write[f[5]]; Writesymbol[32]; Write[g[5]]',
        '8 15',
    ),
    (
        'let fact[n] = value of $(\n'
        '  let acc = 1\n'
        '  for i = 2 step 1 until n do acc := acc * i\n'
        '  result is acc\n'
        '$)\n'
        'Write[fact[5]]',
        '120',
    ),
    (
        'let Max[Items, ValFn] = value of $(\n'
        '  let Best = Head[Items]\n'
        '  let BestVal = ValFn[Best]\n'
        '  Items := Rest[Items]\n'
        '  while Items do $(\n'
        '    let Item = Head[Items]\n'
        '    let Val = ValFn[Item]\n'
        '    if Val > BestVal do $( Best := Item; BestVal := Val $)\n'
        '    Items := Rest[Items]\n'
        '  $)\n'
        '  result is Best\n'
        '$)\n'
        'let score[x] = (x > 5) -> 100 - x, x * 2\n'
        'Write[Max[(2, 7, 4, 9), score]]',
        '7',
    ),
    (
        'let r = (x * x + y) where y = 3 where x = 4\n'
        'unless r < 10 do Write[r]',
        '19',
    ),
]

bad = {
    'cpl60002': [
        "WriteS['unterminated]",
        'Write[undefinedVar]',
        'let x = value of $( Write[1] $)',
        'Write[1 / 0]',
    ]
}


def register(reg):
    reg('cpl60002', 'exp60002a', [], TESTS, REF)

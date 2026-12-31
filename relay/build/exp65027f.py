import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif o == 10:
            out.append('\\n')
        elif o == 13:
            out.append('\\r')
        elif o == 9:
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    out.append('"')
    return ''.join(out)


def _chunks(s, tmpl):
    if not s:
        return ''
    step = 65536
    return ''.join(tmpl.format(_esc_dq(s[i:i + step])) for i in range(0, len(s), step))


def emit_spry(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        _chunks(left, 'prin {}\n')
        + 'prin "' + D + '"\n'
        + _chunks(right, 'prin {}\n')
    )
    src = Source(code)
    src.raw = raw
    return src


def py_wrap(t):
    m = '__EXP65027_D__'
    while m in t:
        m = '_' + m + '_'
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(t.replace(D, m)) + ".replace(" + json.dumps(m) + ",d),end='')\n"


def js_wrap(t):
    m = '__EXP65027_D__'
    while m in t:
        m = '_' + m + '_'
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(t.replace(D, m)) + ".split(" + json.dumps(m) + ").join(d));\n"


wrap = {'spry65027': emit_spry}
labels = {'spry65027': ['spry', 'Rebol/Smalltalk homoiconic block language with set/lit words and infix ops / CPython WASI']}

tests = [
    (
        """sq: func [:x] [x * x]
prin ((sq 6) + 6)
""",
        '42',
    ),
    (
        """n: 1
sum: 0
while [n <= 4] [
  sum: sum + n
  n: n + 1
]
ifelse (sum = 10) [prin "ten"] [prin "other"]
""",
        'ten',
    ),
    (
        """repeat 3 [prin "ha"]
echo "!"
""",
        'hahaha!\n',
    ),
]

bad = {
    'spry65027': """echo undefined_word
"""
}


def register(reg):
    reg('spry65027', 'python', ['-B', '/tools/exp65027f.py', 'spry65027'], tests, 'github.com/gokr/spry')

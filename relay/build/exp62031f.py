import json

D = '__INSERT_TABLE__'
K = 'sceptre62031'
REF = 'en.wikipedia.org/wiki/SCEPTRE'

class Source(str):
    pass

def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f'PRINTSTR "{_esc(s[i:i + 65536])}"' for i in range(0, len(s), 65536)]

def emit_sceptre(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    lines = ['CIRCUIT DESCRIPTION'] + _emit_chunks(pre) + [f'PRINTRAW <<<{D}>>>'] + _emit_chunks(post) + ['END']
    src = Source('\n'.join(lines) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['SCEPTRE', 'IBM/USAF circuit analysis language with MNA DC and transient RC solver / CPython WASI'],
}

wrap = {K: emit_sceptre}

tests = [
    (
        'CIRCUIT DESCRIPTION\n'
        'ELEMENTS\n'
        'E1, 0-1 = 12\n'
        'R1, 1-2 = 4\n'
        'R2, 2-0 = 2\n'
        'OUTPUTS\n'
        'V(1), V(2), I(R1)\n'
        'END\n',
        'V(1)=12.000 V(2)=4.000 I(R1)=2.000\n',
    ),
    (
        'CIRCUIT DESCRIPTION\n'
        'ELEMENTS\n'
        'E1, 0-1 = 10\n'
        'R1, 1-2 = 5\n'
        'R2, 2-0 = 10\n'
        'R3, 2-0 = 10\n'
        'OUTPUTS\n'
        'V(2), I(R2), I(R3)\n'
        'END\n',
        'V(2)=5.000 I(R2)=0.500 I(R3)=0.500\n',
    ),
    (
        'CIRCUIT DESCRIPTION\n'
        'ELEMENTS\n'
        'E1, 0-1 = 10\n'
        'R1, 1-2 = 1\n'
        'C1, 2-0 = 1\n'
        'OUTPUTS\n'
        'V(2)\n'
        'RUN CONTROLS\n'
        'STEP SIZE = 1.0\n'
        'STOP TIME = 2.0\n'
        'END\n',
        'T=1.00 V(2)=5.000\nT=2.00 V(2)=7.500\n',
    ),
]

bad = {
    K: [
        'ELEMENTS\nR1, 1-0 = 1\nEND\n',
        'CIRCUIT DESCRIPTION\nELEMENTS\nR1, 1-0 = 0\nOUTPUTS\nV(1)\nEND\n',
        'CIRCUIT DESCRIPTION\nELEMENTS\nR1, 1-2 = 5\n',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp620_a31_exp62031b.py', K], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"

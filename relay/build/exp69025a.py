"""Build module for exp690/a25: verified eligible languages from part25.csv."""

from __future__ import annotations

D = '__INSERT_TABLE__'


class Source(str):
    raw: str


_BB_TBL = [f'^({i})>' for i in range(128)]


def _enc_brainball(s: str) -> str:
    return ''.join(map(_BB_TBL.__getitem__, s.encode('ascii')))


def _enc_2th(s: str) -> str:
    out: list[str] = []
    cur = 0
    for c in s.encode('ascii'):
        d = (c - cur) & 0xFF
        if d == 0:
            out.append('.')
        elif d == 1:
            out.append('+.')
        elif d <= 128:
            out.append(f'{d}+.')
        elif d == 255:
            out.append('-.')
        else:
            out.append(f'{256 - d}-.')
        cur = c
    return ''.join(out)


def _split_raw(raw: str) -> tuple[str, str]:
    if not isinstance(raw, str) or not raw.isascii():
        raise ValueError('raw must be an ASCII str')
    if raw.count(D) != 1:
        raise ValueError(f'raw must contain {D} exactly once')
    return raw.split(D, 1)


def _make_source(code: str, raw: str, k: str) -> Source:
    if not code.isascii():
        raise ValueError('Generated source is not ASCII')
    if code.count(D) != 1:
        raise ValueError(f'Expected 1 {D} marker, got {code.count(D)}')
    src = Source(code)
    src.raw = raw
    src.k = k
    return src


def emit_brainball(raw: str) -> Source:
    left, right = _split_raw(raw)
    code = _enc_brainball(left) + D + _enc_brainball(right)
    return _make_source(code, raw, 'brainball69025')


def emit_2th(raw: str) -> Source:
    left, right = _split_raw(raw)
    l_code = (_enc_2th(left) + '[-]') if left else ''
    r_code = ('[-]' + _enc_2th(right)) if right else ''
    code = l_code + D + r_code
    return _make_source(code, raw, 'tooth69025')


def dyn(d: str, k: str | None = None) -> str:
    if k == 'brainball69025':
        return _enc_brainball(d)
    if k == 'tooth69025':
        return _enc_2th(d)
    raise ValueError(f'Unknown key for dyn: {k}')


def _wrap_common(t: Source):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    return encode_half(left), encode_half(right), marker, ctrl


def js_wrap(t: Source) -> str:
    el, er, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))

    def decode_expr(s: str) -> str:
        ex = f"'{s}'"
        for tok, repl in rules:
            if tok in s:
                ex += f".split('{tok}').join({repl})"
        return ex

    k = getattr(t, 'k', None)
    if k == 'brainball69025':
        dyn_fn = (
            "(s=>{const tbl=[];for(let i=0;i<128;i++)tbl.push('^('+i+')>');"
            "const ch=[];let b='';for(let i=0;i<s.length;i++){b+=tbl[s.charCodeAt(i)];"
            "if(b.length>=65536){ch.push(b);b='';}}if(b)ch.push(b);return ch.join('');})"
        )
    elif k == 'tooth69025':
        dyn_fn = (
            "(s=>{const ch=[];let b='';let cur=0;for(let i=0;i<s.length;i++){"
            "const c=s.charCodeAt(i);const d=(c-cur)&255;"
            "if(d===0)b+='.';else if(d===1)b+='+.';else if(d<=128)b+=d+'+.';"
            "else if(d===255)b+='-.';else b+=(256-d)+'-.';cur=c;"
            "if(b.length>=65536){ch.push(b);b='';}}if(b)ch.push(b);return ch.join('');})"
        )
    else:
        dyn_fn = '(s=>s)'

    res = f"std.out.puts({decode_expr(el)}+{dyn_fn}('{D}')+{decode_expr(er)});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t: Source) -> str:
    el, er, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))

    def decode_expr(s: str) -> str:
        ex = f"'{s}'"
        for tok, repl in rules:
            if tok in s:
                ex += f".replace('{tok}', {repl})"
        return ex

    k = getattr(t, 'k', None)
    if k == 'brainball69025':
        dyn_fn = "(lambda s,t=[f'^({i})>'for i in range(128)]:''.join(map(t.__getitem__,s.encode('ascii'))))"
        res = f"print({decode_expr(el)}+{dyn_fn}('{D}')+{decode_expr(er)}, end='')\n"
    elif k == 'tooth69025':
        res = (
            "def _d(s):\n"
            " o=[];cur=0\n"
            " for c in s.encode('ascii'):\n"
            "  d=(c-cur)&255\n"
            "  o.append('.'if d==0 else '+.'if d==1 else f'{d}+.'if d<=128 else '-.'if d==255 else f'{256-d}-.')\n"
            "  cur=c\n"
            " return ''.join(o)\n"
            f"print({decode_expr(el)}+_d('{D}')+{decode_expr(er)}, end='')\n"
        )
    else:
        dyn_fn = '(lambda s:s)'
        res = f"print({decode_expr(el)}+{dyn_fn}('{D}')+{decode_expr(er)}, end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'brainball69025': {
        'label': ('Brainball', '16-bit Cell / Multi-Pointer / Chicken Esolang / QuickJS'),
        'ref': 'https://esolangs.org/wiki/Brainball',
        'vm': 'qjs',
        'args': ['--std', '--script', '/tools/exp69025a_brainball.js'],
        'emit': emit_brainball,
        'tests': [
            # Test 1: direct write ^, add +, subtract -, and echo >
            ('^(60)+(5)>^(70)-(4)>^(10)>', 'AB\n'),
            # Test 2: multi-pointer |, switch *, destroy #, teleport !, clone =, swap %
            (
                '!(1)^(65)!(10)^(77)|*(0)!(0)=(10)>*(1)!(2)^(65)!(10)%(2)!(10)>#(1)^(66)>',
                'MAB',
            ),
            # Test 3: do-while loop [...] (cell(0) > 48) printing '321'
            (
                '^(51)[>-(1)](cell(0) > 48)^(10)>',
                '321\n',
            ),
            # Test 4: Toss <(n) clearing source cell + chicken @ + step ?(R)
            (
                '!(5)^(79)!(0)<(5)>?(R)@(0)+(chicken)-(14)>',
                'OA',
            ),
        ],
        'bad': [
            '^(65',          # unclosed parameter
            '[+(1)]',        # missing loop condition
            '>?',            # command '?' missing parameter
        ],
    },
    'tooth69025': {
        'label': ('2th', 'RLE + Register-Mode Brainfuck Variant / QuickJS'),
        'ref': 'https://esolangs.org/wiki/2th',
        'vm': 'qjs',
        'args': ['--std', '--script', '/tools/exp69025a_2th.js'],
        'emit': emit_2th,
        'tests': [
            # Test 1: RLE increments + zero-prefix RLE rule (00+ is 1+, 4 + is 1+) + .
            ('65+.00+.3 +.', 'ABC'),
            # Test 2: Register mode ^, % cell mode, and < / > loading R from tape
            ('72+.>69+^.<.%1+.', 'HEHI'),
            # Test 3: RLE deltas printing "OK\n"
            ('79+.4-.65-.', 'OK\n'),
            # Test 4: RLE loop counting down 5 -> '54321'
            ('5+>53+<[>.-<-]', '54321'),
        ],
        'bad': [
            '65+[.',         # unmatched '['
            '65+.]',         # unmatched ']'
            'no commands here',
        ],
    },
}

labels = {k: v['label'] for k, v in SPECS.items()}
wrap = {k: v['emit'] for k, v in SPECS.items()}
bad = {k: v['bad'] for k, v in SPECS.items()}


def register(reg):
    for k, spec in SPECS.items():
        reg(k, spec['vm'], spec['args'], spec['tests'], spec['ref'])

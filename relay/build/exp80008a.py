"""Module contract for exp800 lane 08: Circuit, Selfmodi, Finite State Brainfuck, Labels, HeacunQ9+×."""
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    assert text.count(D) == 1, 'wrapped source must contain __INSERT_TABLE__ exactly once'
    assert text.isascii(), 'wrapped source must be pure ASCII'
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_dq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


# 1. Circuit (circuit80008) — direct 1.00x contiguous wrapper
def emit_circuit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['>-']
    if left:
        parts.append('"' + _esc_dq(left) + '"-O-')
    parts.append('"' + D + '"-O')
    if right:
        parts.append('-"' + _esc_dq(right) + '"-O')
    parts.append(':\n')
    return _make_source(raw, ''.join(parts), 'circuit80008')


# 2. Selfmodi (selfmodi80008) — 2.00x nibble-script wrapper
def _sm_nibble(val, is_low):
    cur = 0
    out = []
    for shift in (3, 2, 1, 0):
        b = (val >> shift) & 1
        if b != cur:
            out.append('3')
            cur = b
        out.append('4')
    if is_low:
        out.append('3333')
        if cur == 1:
            out.append('3')
    else:
        if cur == 1:
            out.append('3')
    return ''.join(out)


_SM_HEADER = (
    ''.join(f"{chr(65 + h)}({_sm_nibble(h, False)})" for h in range(8))
    + ''.join(f"{chr(73 + l)}({_sm_nibble(l, True)})" for l in range(16))
    + '\n'
)
_SM_LUT = [chr(97 + (b >> 4)) + chr(105 + (b & 15)) for b in range(128)]


def emit_selfmodi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_enc = ''.join(_SM_LUT[ord(c)] for c in left)
    r_enc = ''.join(_SM_LUT[ord(c)] for c in right)
    return _make_source(raw, _SM_HEADER + l_enc + D + r_enc + '\n', 'selfmodi80008')


# 3. Finite State Brainfuck (fsbf80008) — ~3.2x-3.7x initial tape wrapper
_FSBF_LUT = [f'{b} ' for b in range(128)]


def emit_fsbf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '\x00' not in raw:
        tape_left = '0 ' + ''.join(_FSBF_LUT[ord(c)] for c in left)
        tape_right = ''.join(_FSBF_LUT[ord(c)] for c in right) + '0'
        prog = '>[.>]'
    else:
        # Handle rare NUL bytes in left/right explicitly with >. while streaming D via [.>]
        tape_parts = []
        prog_parts = []
        first = True
        for c in left:
            tape_parts.append(str(ord(c)) + ' ')
            prog_parts.append('.' if first else '>.')
            first = False
        tape_parts.append('0 ')
        prog_parts.append('' if first else '>')
        tape_parts.append(D)
        prog_parts.append('>[.>]')
        tape_parts.append(' 0')
        if right:
            tape_parts.append(' ' + ' '.join(str(ord(c)) for c in right))
            prog_parts.append('>.>'[0:2] * len(right))
        tape_left = ''.join(tape_parts).split(D)[0]
        tape_right = ''.join(tape_parts).split(D)[1]
        prog = ''.join(prog_parts)
    return _make_source(raw, f'{tape_left}{D}{tape_right}\n{prog}\n', 'fsbf80008')


# 4. Labels (labels80008) — ~4.0x-4.3x Russian-doll nested label wrapper
def _build_labels_table():
    delims = set('. : ; > < $ @ ? # & ^ ! \t \n \r'.split())
    singles = [chr(o) for o in range(33, 127) if chr(o) not in delims]
    # Prioritize printable table bytes first (digits, hex letters, symbols)
    priority = (
        list(range(48, 58))
        + list(range(97, 123))
        + list(range(65, 91))
        + list(range(32, 127))
        + [10, 9, 13]
        + list(range(128))
    )
    seen = set()
    ordered = []
    for b in priority:
        if b not in seen:
            seen.add(b)
            ordered.append(b)
    names = [None] * 128
    idx = 0
    fb = 0
    for b in ordered:
        if idx < len(singles):
            names[b] = singles[idx]
            idx += 1
        else:
            names[b] = f'L{fb}'
            fb += 1
    # Russian-doll nesting: names[127] contains names[126] ... contains names[0] (empty)
    hdr = ''.join(f'.{names[b]}:' for b in range(127, -1, -1)) + ';' * 128 + '\n'
    lut = [f'>{names[b]}&<' for b in range(128)]
    return hdr, lut


_LABELS_HEADER, _LABELS_LUT = _build_labels_table()


def emit_labels(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_enc = ''.join(_LABELS_LUT[ord(c)] for c in left)
    r_enc = ''.join(_LABELS_LUT[ord(c)] for c in right)
    return _make_source(raw, f'{_LABELS_HEADER}{l_enc}{D}{r_enc}!\n', 'labels80008')


# 5. HeacunQ9+× (heacun80008) — ~5.2x C<ord>CN wrapper
_HEACUN_LUT = [f'C{b}CN' for b in range(128)]


def emit_heacun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_enc = ''.join(_HEACUN_LUT[ord(c)] for c in left)
    r_enc = ''.join(_HEACUN_LUT[ord(c)] for c in right)
    return _make_source(raw, f'{l_enc}{D}{r_enc}\n', 'heacun80008')


wrap = {
    'circuit80008': emit_circuit,
    'selfmodi80008': emit_selfmodi,
    'fsbf80008': emit_fsbf,
    'labels80008': emit_labels,
    'heacun80008': emit_heacun,
}

_LUTS = {
    'circuit80008': None,
    'selfmodi80008': _SM_LUT,
    'fsbf80008': _FSBF_LUT,
    'labels80008': _LABELS_LUT,
    'heacun80008': _HEACUN_LUT,
}


def dyn(d, k='circuit80008'):
    assert isinstance(d, str) and d.isascii()
    lut = _LUTS[k]
    if lut is None:
        return d
    return ''.join(lut[ord(c)] for c in d)


def _infer_k(t):
    k = getattr(t, 'k', None)
    if k in _LUTS:
        return k
    if t.startswith('>-'):
        return 'circuit80008'
    if t.startswith('A(4444)'):
        return 'selfmodi80008'
    if t.endswith('>[.>]') or t.endswith('>[.>]\n'):
        return 'fsbf80008'
    if t.startswith('.'):
        return 'labels80008'
    return 'heacun80008'


def _slot(t):
    m = '@@EXP80008_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    k = _infer_k(t)
    lut = _LUTS[k]
    slot = _slot(t)
    body = t.replace(D, slot)
    if lut is None:
        res = (
            "const d = '__INSERT_TABLE__';\n"
            f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
        )
    else:
        res = (
            "const d = '__INSERT_TABLE__';\n"
            f'const lut = {json.dumps(lut)};\n'
            'const parts = [];\n'
            'for (let i = 0; i < d.length; i++) parts.push(lut[d.charCodeAt(i)]);\n'
            f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
        )
    assert res.count(D) == 1 and res.isascii()
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    k = _infer_k(t)
    lut = _LUTS[k]
    slot = _slot(t)
    body = t.replace(D, slot)
    if lut is None:
        res = (
            "d = '__INSERT_TABLE__'\n"
            f"print({body!r}.replace({slot!r}, d), end='')\n"
        )
    else:
        res = (
            "d = '__INSERT_TABLE__'\n"
            f'lut = {lut!r}\n'
            "enc = ''.join(lut[ord(c)] for c in d)\n"
            f"print({body!r}.replace({slot!r}, enc), end='')\n"
        )
    assert res.count(D) == 1 and res.isascii()
    return res


SPECS = {
    'circuit80008': (
        'Circuit',
        '2D ASCII circuit routing, & string join, N inverter, # number, "..." strings and O output / QuickJS',
        '/tools/exp80008a_circuit.js',
        'https://esolangs.org/wiki/Circuit',
        [
            (
                '>-"hello"---\\\n'
                '             &-O:\n'
                '>-" world"--/\n',
                'hello world',
            ),
            (
                '>-#42-O-N-O-X:\n',
                '42-42',
            ),
            (
                ' (2D vertical, diagonal, cross and directional routing)\n'
                '>-\\ /-O:\n'
                '  v |\n'
                '  >-+-"2D"-\\\n'
                '    |      |\n'
                '    ^------/\n',
                '2D',
            ),
            (
                '>N-O:\n',
                '0',
            ),
        ],
        [
            '',
            '>-"unterminated\n',
            '>-   -O:\n',
        ],
    ),
    'selfmodi80008': (
        'Selfmodi',
        'Self-modifying Brainfuck derivative with 1/2 code mutation, A-Z() scripts and 3333 asciification / QuickJS',
        '/tools/exp80008a_selfmodi.js',
        'https://esolangs.org/wiki/Selfmodi',
        [
            (
                'A(34)\n4a4aa\n',
                '01101',
            ),
            (
                '4244424444424424242424\n',
                'a',
            ),
            (
                '8126494837\n',
                '10',
            ),
            (
                '3;34:0\n',
                '0',
            ),
        ],
        [
            '',
            'A(34\n',
            'z\n',
        ],
    ),
    'fsbf80008': (
        'Finite State Brainfuck',
        'Read-only FSM Brainfuck with initial integer tape and no +/- instructions / QuickJS',
        '/tools/exp80008a_fsbf.js',
        'https://esolangs.org/wiki/Finite_State_Brainfuck',
        [
            (
                '0 72 105 33 10   <-- initial tape\n'
                '>[.>]\n',
                'Hi!\n',
            ),
            (
                '65 66 67 0 88 89\n'
                '>[.>]>[.>]\n',
                'BCXY',
            ),
            (
                '1 2 0 79 75\n'
                '>[>]>[.>]\n',
                'OK',
            ),
        ],
        [
            '0 65 0\n>+[.>]\n',
            '0 65 0\n>-[.>]\n',
            '0 65\n>[.\n',
        ],
    ),
    'labels80008': (
        'Labels',
        'Stack-based nested-label esolang with label-count literals, $ arithmetic, @ jump and ? branch / QuickJS',
        '/tools/exp80008a_labels.js',
        'https://esolangs.org/wiki/Labels',
        [
            (
                '.a:.0:;.1:;.2:;.3:;;\n'
                '.b:.0:;.1:;.2:;;\n'
                '>a>b$a#\n'
                '!\n',
                '7',
            ),
            (
                '.four:.0:;.1:;.2:;.3:;;\n'
                '.five:.0:;.1:;.2:;.3:;.4:;;\n'
                '.seven:.0:;.1:;.2:;.3:;.4:;.5:;.6:;;\n'
                '>seven>five$seven#\n',
                '35',
            ),
            (
                '.two:.0:;.1:;;\n'
                '.three:.0:;.1:;.2:;;\n'
                '.ok:.0:;.1:;.2:;.3:;;\n'
                '>two?three\n'
                '>three#!\n'
                '>ok#!\n',
                '4',
            ),
        ],
        [
            '',
            '>missing\n',
            '<\n',
        ],
    ),
    'heacun80008': (
        'HeacunQ9+×',
        'HQ9+ derivative with C...C math expressions, A...A functions, U/N I/O and × conditional execute / QuickJS',
        '/tools/exp80008a_heacun.js',
        'https://esolangs.org/wiki/HeacunQ9%2B%C3%97',
        [
            (
                'H',
                'Hello, World!',
            ),
            (
                'C2+3*4CU',
                '14',
            ),
            (
                'AC65CN+N+NAEE',
                'ABCABC',
            ),
            (
                'C1+2CQ',
                'C1+2CQ',
            ),
        ],
        [
            '',
            'C1+2',
            'AC65CN',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, script, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', script], tests, ref)

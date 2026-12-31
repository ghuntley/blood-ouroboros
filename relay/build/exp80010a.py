D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _esc_effects(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '[':
            out.append('\\[')
        elif ch == ']':
            out.append('\\]')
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
    res = ''.join(out)
    if res.lower() in ('hp', 'h'):
        res = f'\\x{ord(res[0]):02x}' + res[1:]
    return res


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_neurosis(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('#out "' + _esc_dq(ch) + '", cout;\n')
    parts.append('#out "' + D + '", cout;\n')
    for ch in _chunk(right):
        parts.append('#out "' + _esc_dq(ch) + '", cout;\n')
    return _make_source(raw, ''.join(parts), 'neurosis80010')


def _thube_terms(s):
    if not s:
        return []
    terms = []
    for piece in _chunk(s):
        segs = piece.split('"')
        for idx, seg in enumerate(segs):
            if seg:
                terms.append('~"' + seg + '"')
            if idx + 1 < len(segs):
                terms.append("~'\"'")
    return terms


def emit_thube(raw):
    left, right = raw.split(D)
    terms = _thube_terms(left) + ['~"' + D + '"'] + _thube_terms(right)
    text = 'use { stdio; }\nrules {\n  "a" ::= ' + ' + '.join(terms) + ';\n}\nstrings { "a"; }\n'
    return _make_source(raw, text, 'thube80010')


def emit_effects(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('[Chat ' + _esc_effects(ch) + ']')
    parts.append('[Chat ' + D + ']')
    for ch in _chunk(right):
        parts.append('[Chat ' + _esc_effects(ch) + ']')
    return _make_source(raw, ''.join(parts) + '\n', 'effects80010')


def emit_lineget(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('out("' + _esc_dq(ch) + '")\n')
    parts.append('out("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('out("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'lineget80010')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '@'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'neurosis80010': emit_neurosis,
    'thube80010': emit_thube,
    'effects80010': emit_effects,
    'lineget80010': emit_lineget,
}

SPECS = {
    'neurosis80010': (
        'Neurosis',
        'Symbolic pattern-matching, #link rules, #alias scoping, ?at/?echo and #out / CPython WASI',
        'https://esolangs.org/wiki/Neurosis',
        [
            (
                '#link foo "_, a" -> {?echo a is $a language};\n'
                '#out (foo neurosis) #n, cout;\n',
                'neurosis is a language\n',
            ),
            (
                '#alias $x, 6;\n'
                '#alias $x, (#add x, 1);\n'
                '#alias $y, (#add x, 35);\n'
                '#out y #n, cout;\n',
                '42\n',
            ),
            (
                '?echo "ignored";\n'
                '?echo (?at "alpha beta", 0, true);\n',
                'alpha beta\n',
            ),
            (
                emit_neurosis('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '#EXPLODE;\n',
            '#out "unterminated, cout;\n',
            '#out (missing_close ;\n',
        ],
    ),
    'thube80010': (
        'Thube',
        'Structured Thue string-rewriting subprograms (use/rules/strings), ~ stdio print and + concatenation / CPython WASI',
        'https://esolangs.org/wiki/Thube',
        [
            (
                'use {\n  stdio;\n}\n'
                'rules {\n  "a" ::= ~"Hello, world!";\n}\n'
                'strings {\n  "a";\n}\n',
                'Hello, world!',
            ),
            (
                'use { stdio; }\n'
                'rules {\n'
                '  "1+" ::= "+0";\n'
                '  "0+" ::= "1";\n'
                '  "_+" ::= "_1";\n'
                '  "done_110" ::= ~"110";\n'
                '}\n'
                'strings { "done_101+"; }\n',
                '110',
            ),
            (
                'use { stdio; }\n'
                'rules {\n'
                '  "x" ::= ~\'A\' + \'B\';\n'
                '  "B" ::= ~"!";\n'
                '}\n'
                'strings { "x"; }\n',
                'A!',
            ),
            (
                emit_thube('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'rules { "a" ::= ~"no_stdio"; }\nstrings { "a"; }\n',
            'use { stdio; }\nrules { "a" ::= "b"; }\n',
        ],
    ),
    'effects80010': (
        'Effects',
        'Game-effect state machine ([Respawn], [Name][+hp][+h], [Activate]/[Deactivate], [Alter ... if ...], [Chat]) / CPython WASI',
        'https://esolangs.org/wiki/Effects',
        [
            (
                '[Respawn]\n'
                '[Step][+3 hp][+-1 h]\n'
                '[Scale][+0 hp][+4 h]\n'
                '[Activate Scale]\n'
                '[Deactivate Scale]\n'
                '[Activate Step]\n'
                '[Alter [Chat .] if h]\n'
                '[Deactivate Step]\n'
                '[Chat hp]\n',
                '....16',
            ),
            (
                '[Respawn]\n'
                '[E1][+1 hp][+0 h][E2][+1 hp][+0 h][E3][+1 hp][+0 h]'
                '[E4][+1 hp][+0 h][E5][+1 hp][+0 h][E6][+1 hp][+0 h]'
                '[E7][+1 hp][+0 h][E8][+1 hp][+0 h][E9][+1 hp][+0 h]'
                '[E10][+1 hp][+0 h][E11][+1 hp][+0 h]\n'
                '[Activate E1][Activate E2][Activate E3][Activate E4]'
                '[Activate E5][Activate E6][Activate E7][Activate E8]'
                '[Activate E9][Activate E10][Activate E11]\n',
                'Player was overloaded with effects.\n',
            ),
            (
                '[Respawn]\n'
                '[Boost][+9 hp][+2 h]\n'
                '[Activate Boost]\n'
                '[Deactivate Boost]\n'
                '[Drain][+-2 hp][+-1 h]\n'
                '[Activate Drain]\n'
                '[Alter [Chat hp] if h]\n'
                '[Deactivate Drain]\n'
                '[Chat :]\n'
                '[Chat hp]\n',
                '86:4',
            ),
            (
                emit_effects('a[b]c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a[b]c\\d\nZ',
            ),
        ],
        [
            '[Activate MissingEffect]\n',
            '[Respawn\n',
            '[BogusCommand]\n',
        ],
    ),
    'lineget80010': (
        'Lineget',
        'Line-numbered and label-indexed functional DAG with [ref] lookups, nand() and out() / CPython WASI',
        'https://esolangs.org/wiki/Lineget',
        [
            (
                '1. 1\n'
                '2. 1\n'
                '3. nand([1],[2])\n'
                '4. out([3])\n',
                '0',
            ),
            (
                'a: 1\n'
                'b: 0\n'
                't1: nand([a],[b])\n'
                't2: nand([a],[t1])\n'
                't3: nand([b],[t1])\n'
                'ans: nand([t2],[t3])\n'
                'out([ans])\n',
                '1',
            ),
            (
                '"Lineget"\n'
                'out([1])\n',
                'Lineget',
            ),
            (
                emit_lineget('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '1. 1\nout([99])\n',
            '1. 1\nnand([1])\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80010.py', k], tests, ref)

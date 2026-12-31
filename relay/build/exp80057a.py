D = '__INSERT_TABLE__'

_BOOK_START = '001234567891011121314151617181'
_BOOK_END = '920212223242526272'
_BOOK_Q = '011010100110011010'
_BOOK_BS = '101011000001110101010110101001100'
_BOOK_NL = 'Greeting program'
_BOOK_CR = '<<<print"h'
_BOOK_SPECIAL_TOKS = (_BOOK_BS, _BOOK_Q, _BOOK_NL, _BOOK_CR, '<<<')


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _book_encode_str(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        o = ord(ch)
        if ch == '\\':
            out.append(_BOOK_BS + _BOOK_BS)
            i += 1
        elif ch == '"':
            out.append(_BOOK_BS + _BOOK_Q)
            i += 1
        elif ch == '\n':
            out.append(_BOOK_NL)
            i += 1
        elif ch == '\r':
            out.append(_BOOK_CR)
            i += 1
        elif ch == '\t':
            out.append(_BOOK_BS + 't')
            i += 1
        elif o < 32 or o >= 127:
            out.append(f'{_BOOK_BS}x{o:02x}')
            i += 1
        elif any(s.startswith(tok, i) for tok in _BOOK_SPECIAL_TOKS):
            out.append(f'{_BOOK_BS}x{o:02x}')
            i += 1
        else:
            out.append(ch)
            i += 1
    return ''.join(out)


def emit_book(raw):
    left, right = raw.split(D)
    if right.endswith('\n'):
        body = _book_encode_str(left) + D + _book_encode_str(right[:-1])
        tail = 'Can you find numbers less than 0?'
    else:
        body = _book_encode_str(left) + D + _book_encode_str(right)
        tail = (
            'You might feel very unfamiliar end'
            + '1100010'
            + _BOOK_Q
            + _BOOK_Q
            + 'Can you find numbers less than 0?'
        )
    text = (
        f'{_BOOK_START}\n'
        f'ello" <<sequence{_BOOK_Q}{body}{_BOOK_Q}{tail}\n'
        f'{_BOOK_END}\n'
    )
    return _make_source(raw, text, 'book80057')


def _pac_parts(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            buf.append('\\n')
        elif ch in ('"', '\\', '\r', '\t') or o < 32 or o >= 127:
            if buf:
                parts.append(('STR', ''.join(buf)))
                buf.clear()
            parts.append(('CHR', o))
        else:
            buf.append(ch)
    if buf:
        parts.append(('STR', ''.join(buf)))
    return parts


def emit_pac(raw):
    left, right = raw.split(D)
    l_parts = _pac_parts(left)
    r_parts = _pac_parts(right)

    needed_chars = sorted(
        {val for kind, val in l_parts + r_parts if kind == 'CHR'}
    )
    lines = []
    for o in needed_chars:
        lines.append(f'OPEN c{o}')
        lines.append(f'USE {o} WITH c{o}')

    mid_left = ''
    if l_parts and l_parts[-1][0] == 'STR':
        mid_left = l_parts.pop()[1]
    mid_right = ''
    if r_parts and r_parts[0][0] == 'STR':
        mid_right = r_parts.pop(0)[1]

    for kind, val in l_parts:
        if kind == 'STR':
            lines.append(f'TALK "{val}"')
        else:
            lines.append(f'TALK c{val}')

    lines.append(f'TALK "{mid_left}{D}{mid_right}"')

    for kind, val in r_parts:
        if kind == 'STR':
            lines.append(f'TALK "{val}"')
        else:
            lines.append(f'TALK c{val}')

    return _make_source(raw, '\n'.join(lines) + '\n', 'pac80057')


def _htmhell_esc(s):
    return s.replace('%', '%#x25;').replace('<', '%#x3C;')


def emit_htmhell(raw):
    left, right = raw.split(D)
    text = (
        '<!doctype htmh><htmhell><head></head><body>'
        f'<q>{_htmhell_esc(left)}{D}{_htmhell_esc(right)}</q>'
        '</body></htmhell>\n'
    )
    return _make_source(raw, text, 'htmhell80057')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted(
        {ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127}
        - {10, 13, 9}
    )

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
    'book80057': emit_book,
    'pac80057': emit_pac,
    'htmhell80057': emit_htmhell,
}


SPECS = {
    'book80057': (
        'Book',
        'Book-phrase token-mapped Python esolang (001234567891011121314151617181..920212223242526272) / CPython WASI',
        'https://esolangs.org/wiki/Book',
        [
            (
                '001234567891011121314151617181\n'
                'ello" <<sequence011010100110011010Hello world!011010100110011010Can you find numbers less than 0?\n'
                '920212223242526272\n',
                'Hello world!\n',
            ),
            (
                '001234567891011121314151617181\n'
                's 1100010 0\n'
                'k 1100010 1\n'
                'Turn to pages 120-123 k A computer is a mechanical or electric machine that we can program to execute specific programs. 5\n'
                '  s 1100010 s HCPEMZVAYEN k MAZXRDBC k\n'
                '  k 1100010 k HCPEMZVAYEN 1\n'
                'ello" <<sequence s Can you find numbers less than 0?\n'
                '920212223242526272\n',
                '55\n',
            ),
            (
                '001234567891011121314151617181\n'
                'H fact sequence n Can you find numbers less than 0?\n'
                '  Computer code gives instructions to the computer; this type of coding is called programming. n A computer is a mechanical or electric machine that we can program to execute specific programs. 1\n'
                '    Machine code is inconvenient to read and write, so computer scientists designed various programming languages specifically for writing instructions. 1\n'
                '  Machine code is inconvenient to read and write, so computer scientists designed various programming languages specifically for writing instructions. n MAZXRDBC fact sequence n FOVRNDHLUSGYEHFGCKVSWOPLN 1 Can you find numbers less than 0?\n'
                'ello" <<sequence fact sequence 5 Can you find numbers less than 0? Can you find numbers less than 0?\n'
                '920212223242526272\n',
                '120\n',
            ),
            (
                '001234567891011121314151617181\n'
                'xs 1100010 Numbers are the basic units used for counting. Over thousands of years, mathematicians have discovered increasingly complex numbers. Can you prove that 1 + 1 = 2?\n'
                'How does a computer know what to do? x Software Engineering Why? sequence 1 You might feel very unfamiliar 5 Can you find numbers less than 0?\n'
                '  xs.Some nouns or proper nouns appearing in this book sequence x MAZXRDBC 2 Can you find numbers less than 0?\n'
                'ello" <<sequence A single memory chip can hold millions of tiny switches called transistors, used to store all the information in a computer--also known as data. sequence xs Can you find numbers less than 0? Can you find numbers less than 0?\n'
                '920212223242526272\n',
                '20\n',
            ),
        ],
        [
            'print("raw python rejected")\n',
            '001234567891011121314151617181\nprint("missing book tokens")\n920212223242526272\n',
        ],
    ),
    'pac80057': (
        'PAC',
        'Point-and-click adventure imperative language (OPEN, USE..WITH, TALK, PUSH/PULL, WALK TO, TURN OFF) / CPython WASI',
        'https://esolangs.org/wiki/PAC',
        [
            (
                '; Greeting test\n'
                'TALK "Hello, World!\\n"\n',
                'Hello, World!\n',
            ),
            (
                'OPEN max\n'
                'OPEN c\n'
                'USE 4 WITH max\n'
                '*start\n'
                'TALK #c\n'
                'PUSH c\n'
                'TURN OFF c max\n'
                'WALK TO start\n'
                'TALK "\\n"\n',
                '01234\n',
            ),
            (
                'OPEN a\n'
                'OPEN b\n'
                'USE 65 WITH a\n'
                'USE 67 WITH b\n'
                'PUSH a\n'
                'PULL b\n'
                'TALK a\n'
                'TALK b\n'
                'TALK #a\n',
                'BB66',
            ),
            (
                'OPEN x\n'
                'OPEN lim\n'
                'USE 10 WITH x\n'
                'USE 7 WITH lim\n'
                '*down\n'
                'TALK #x\n'
                'TALK "-"\n'
                'PULL x\n'
                'TURN OFF lim x\n'
                'WALK TO down\n'
                'TALK "DONE"\n',
                '10-9-8-7-DONE',
            ),
        ],
        [
            'USE 5 WITH undeclared\n',
            'WALK TO missing_label\n',
        ],
    ),
    'htmhell80057': (
        'HTMHell',
        'HTML-tag esoteric language (<!doctype htmh>, <htmhell>, <head>, <body>, <b>/<i>/<ins>, <q>/<blockquote>, <sub>, %#x..;) / CPython WASI',
        'https://esolangs.org/wiki/HTMHell',
        [
            (
                '<!doctype htmh>\n'
                '<htmhell>\n'
                ' <head>\n'
                '  <p>Header comment</p>\n'
                ' </head>\n'
                ' <body>\n'
                '  <q>Hello, HTMHell!</q>\n'
                ' </body>\n'
                '</htmhell>\n',
                'Hello, HTMHell!',
            ),
            (
                '<!DOCTYPE HTMHELL>\n'
                '<htmhell>\n'
                ' <head><p>ignored</p></head>\n'
                ' <body>\n'
                '  <h1>Section</h1>\n'
                '  <b>msg</b>\n'
                '  <i>msg\n\nHTMH</i>\n'
                '  <blockquote><ins>msg</ins>%#x2D;<sub>321</sub>%#x0A;</blockquote>\n'
                ' </body>\n'
                '</htmhell>\n',
                'HTMH-123\n',
            ),
            (
                '<!doctype htmh>\n'
                '<htmhell>\n'
                ' <head></head>\n'
                ' <body>\n'
                '  <cancel><q>MUST_NOT_RUN</q></cancel>\n'
                '  <p>comment</p>\n'
                '  <sub>kcolB</sub>\n'
                ' </body>\n'
                '</htmhell>\n',
                'Block',
            ),
            (
                '<!doctype htmh>\n'
                '<htmhell>\n'
                ' <head></head>\n'
                ' <body>\n'
                '  <b>x</b>\n'
                '  <i>x\n\n%#x41;%#x42;</i>\n'
                '  <ins>x</ins>\n'
                ' </body>\n'
                '</htmhell>\n',
                'AB',
            ),
        ],
        [
            '<!doctype htmh><htmhell><body><q>missing head</q></body></htmhell>',
            '<!doctype htmh><htmhell><head></head><body><ins>undef</ins></body></htmhell>',
        ],
    ),
}

labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
bad = {k: v[4] for k, v in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80057a.py', k], tests, ref)

D = '__INSERT_TABLE__'
K = 'stackcell88018'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def _emit_literal(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        o = ord(s[i])
        if 32 <= o <= 126 and o != 34:
            j = i + 1
            while j < n:
                oj = ord(s[j])
                if not (32 <= oj <= 126 and oj != 34):
                    break
                j += 1
            chunk = s[i:j]
            if len(chunk) >= 6:
                out.append('#00"' + chunk[::-1] + '":[;:]`')
            else:
                for ch in chunk:
                    out.append("'" + ch + ';')
            i = j
        else:
            out.append(f'#{o:02X};')
            i += 1
    return ''.join(out)


def emit_stackcell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        _emit_literal(left)
        + f'X#00X#00"{D}":[{{X}}X:]`X:[;:]`'
        + _emit_literal(right)
        + '.'
    )
    return _make_source(raw, prog, K)


wrap = {
    K: emit_stackcell,
}


_CTRL_1 = "#0C#42/'0+;#07#25%'0+;'A#03+;#02#03*'0+;#0A;"
_CTRL_2 = "#05#03<'0+;#03#05>'0+;#07#07='0+;#05!'0+;#00!'0+;'B'Ax{X'CX};;X;#0A;"
_CTRL_3 = "#04:[#01x-:'0+;:]`#01#00:(`'P;:)`#01?2'A;'B;#00?2'C;#0A;.'D;"
_CTRL_4 = "#0F~#0F&'0+;#AA#55^#0F&'A+;#06#03|'0+;#00\"!lleCkcatS\":[;:]`#0A;"


SPECS = {
    K: (
        'StackCell',
        'Two-stack single-cell wrapping uint8 esolang (\' " #HH 1-9 [] () . : { } ` x X ! < > = + - * / % ^ & | ~ ? ; @) / QuickJS',
        'https://esolangs.org/wiki/StackCell',
        [
            (_CTRL_1, '52D6\n'),
            (_CTRL_2, '11101BAC\n'),
            (_CTRL_3, '3210PBC\n'),
            (_CTRL_4, '0P7StackCell!\n'),
        ],
        [
            '',
            '[',
            '"unterminated',
            '#ZZ;',
            '#00#05/',
            'Z',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp88018a_{k}.js'], tests, ref)

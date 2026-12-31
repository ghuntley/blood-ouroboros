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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_stella(raw):
    left, right = raw.split(D)
    parts = ['(defun (main VOID) ()\n']
    for ch in _chunk(left):
        parts.append('  (princ "' + _esc_dq(ch) + '")\n')
    parts.append('  (princ "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (princ "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'stella67025')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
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
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'stella67025': emit_stella,
}

SPECS = {
    'stella67025': (
        'stella',
        'USC/ISI LOOM strongly-typed OO Lisp-like language with typed defun, defclass/defmethod, case and foreach / CPython WASI',
        'www.isi.edu/isd/LOOM/Stella/index.html',
        [
            (
                '(defun (classify-rank STRING) ((rank INTEGER))\n'
                '  (case rank\n'
                '    (1 (return "FIRST"))\n'
                '    (2 (return "SECOND"))\n'
                '    (otherwise (return "OTHER"))))\n'
                '(print (classify-rank 2) EOL)\n',
                'SECOND\n',
            ),
            (
                '(defclass Point ()\n'
                '  :slots ((x :type INTEGER)\n'
                '          (y :type INTEGER)))\n'
                '(defmethod (norm-sq INTEGER) ((self Point))\n'
                '  (return (+ (* (x self) (x self)) (* (y self) (y self)))))\n'
                '(let ((p Point (new Point :x 3 :y 4)))\n'
                '  (print (norm-sq p) EOL))\n',
                '25\n',
            ),
            (
                '(let ((acc INTEGER 0))\n'
                '  (foreach i in (interval 1 5) do\n'
                '    (setq acc (+ acc i)))\n'
                '  (print-stream STANDARD-OUTPUT "sum=" acc EOL))\n',
                'sum=15\n',
            ),
            (
                emit_stella('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(defun (bad-type INTEGER) ((x INTEGER)) (return x))\n(print (bad-type "oops") EOL)\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _ref, _tests, _bad) in SPECS.items()}
bad = {k: _bad for k, (_name, _desc, _ref, _tests, _bad) in SPECS.items()}


def register(reg):
    for k, (_name, _desc, ref, tests, _bad) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67025a.py', k], tests, ref)

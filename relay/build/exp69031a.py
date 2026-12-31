"""Build module for Wave 690 Lane 31 (part31.csv): PROTEL."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '~Q'
    idx = 0
    while marker in t:
        idx += 1
        marker = f'~Q{idx}~'
    ctrl = sorted({ord(c) for c in t if ord(c) < 32 or ord(c) == 127} - {9, 10, 13})

    def enc_half(s):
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

    return enc_half(left) + D + enc_half(right), marker, ctrl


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
    res = f'std.out.puts({expr});\n'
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


def _emit_items(s):
    items = []
    n = len(s)
    i = 0
    while i < n:
        o = ord(s[i])
        if o == 0:
            items.append(('zero', 0))
            i += 1
        elif o < 32 or o == 127:
            items.append(('chr', o))
            i += 1
        else:
            j = i
            while j < n and 32 <= ord(s[j]) < 127 and (j - i) < 65536:
                j += 1
            items.append(('str', s[i:j].replace("'", "''")))
            i = j
    return items


def emit_protel(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    seq = _emit_items(left) + [('str', D)] + _emit_items(right)
    parts = ['SECTION E;\n']
    buf = []

    def flush_buf():
        if buf:
            parts.append('write({' + ','.join(buf) + '});\n')
            buf.clear()

    for kind, val in seq:
        if kind == 'zero':
            flush_buf()
            parts.append('write_chr(0);\n')
        elif kind == 'chr':
            buf.append(str(val))
        else:
            buf.append("'" + val + "'")
    flush_buf()
    res = Source(''.join(parts))
    res.raw = raw
    return res


labels = {
    'protel69031': [
        'PROTEL',
        'Nortel/BNR Procedure Oriented Type Enforcing Language with gazinta (->), left-to-right ops, PTR/@, DESC/TABLE/UPB/TDSIZE, STRUCT, labeled BLOCK/EXIT, PROC, CASE/SELECT / CPython WASI',
    ],
}

wrap = {
    'protel69031': emit_protel,
}


def dyn(d, k='protel69031'):
    return d


tests = {
    'protel69031': [
        (
            'SECTION fact_demo;\n'
            'TYPE integer {-32768 TO 32767};\n'
            'DCL write PROC(x integer) EXTERNAL;\n'
            'DCL factorial PROC(n integer) RETURNS integer IS\n'
            'BLOCK\n'
            '  DCL result, i integer;\n'
            '  n -> i -> result;\n'
            '  WHILE (i - 1 -> i) > 1\n'
            '  DO\n'
            '    i * result -> result;\n'
            '  ENDDO;\n'
            '  RETURN result;\n'
            'ENDBLOCK;\n'
            'DCL Start PROC() IS ENTRY;\n'
            'DCL Start PROC() IS\n'
            'BLOCK\n'
            '  write(factorial(6));\n'
            'ENDBLOCK;\n',
            '720',
        ),
        (
            'SECTION ptr_hex_demo;\n'
            'DECL write PROC(x INT) EXTERNAL;\n'
            'DECL myconst INT IS #10;\n'
            'PROTECTED myprot INT;\n'
            'DECL p PTR TO INT INIT NIL;\n'
            'DECL v INT INIT 0;\n'
            'DECL Start PROC() IS ENTRY;\n'
            'DECL Start PROC() IS\n'
            'BLOCK\n'
            '  write_protected_store(myprot, 1 + 2 * 3);\n'
            '  addr(v) -> p;\n'
            '  myprot + myconst -> p@;\n'
            '  write(v);\n'
            'ENDBLOCK;\n',
            '25',
        ),
        (
            'SECTION table_select_demo;\n'
            'DCL write PROC(x integer) EXTERNAL;\n'
            'DCL writeln PROC(s DESC OF CHAR) EXTERNAL;\n'
            'DCL t TABLE[0 TO 4] OF integer IS {3, 5, 7, 11, 13};\n'
            'DCL sum integer INIT 0;\n'
            'DCL pick PROC(n integer) RETURNS integer IS\n'
            'BLOCK\n'
            '  SELECT n IN\n'
            '    {39}: RETURN 100;\n'
            '    OUT RETURN 0;\n'
            '  ENDSELECT;\n'
            'ENDBLOCK;\n'
            'DCL Start PROC() IS ENTRY;\n'
            'DCL Start PROC() IS\n'
            'BLOCK\n'
            '  FOR i FROM 0 UP TO UPB t\n'
            '  DO\n'
            '    t[i] + sum -> sum;\n'
            '  ENDDO;\n'
            '  write(pick(sum) + (TDSIZE t));\n'
            'ENDBLOCK;\n',
            '105',
        ),
        (
            'SECTION struct_exit_demo;\n'
            'DCL writeln PROC(msg PTR TO CHAR) EXTERNAL;\n'
            'DCL write PROC(x integer) EXTERNAL;\n'
            'TYPE pair STRUCT left integer, right integer ENDSTRUCT;\n'
            'DCL p pair;\n'
            'DCL Start PROC() IS ENTRY;\n'
            'DCL Start PROC() IS\n'
            'BLOCK\n'
            '  BIND px TO p AS pair;\n'
            '  4 -> px.left;\n'
            '  outer: BLOCK\n'
            '    FOR k FROM 1 UP TO 5\n'
            '    DO\n'
            '      IF k = 3 THEN\n'
            '        k + px.left -> px.right;\n'
            '        EXIT outer;\n'
            '      ENDIF;\n'
            '    ENDDO;\n'
            '    99 -> px.right;\n'
            '  ENDBLOCK outer;\n'
            '  writeln({\'OK:\', 0});\n'
            '  write(px.right);\n'
            'ENDBLOCK;\n',
            'OK:\n7',
        ),
    ],
}

bad = {
    'protel69031': [
        'SECTION bad_null; DCL p PTR TO INT INIT NIL; DCL x INT; DCL Start PROC() IS ENTRY; DCL Start PROC() IS BLOCK p@ -> x; ENDBLOCK;',
        'SECTION bad_bounds; DCL t TABLE[0 TO 2] OF INT; DCL x INT; DCL Start PROC() IS ENTRY; DCL Start PROC() IS BLOCK t[5] -> x; ENDBLOCK;',
        'SECTION bad_prot; PROTECTED pv INT; DCL Start PROC() IS ENTRY; DCL Start PROC() IS BLOCK 7 -> pv; ENDBLOCK;',
        'SECTION bad_syn; DCL Start PROC() IS ENTRY; DCL Start PROC() IS BLOCK write(1);',
    ],
}


def register(reg):
    reg(
        'protel69031',
        'python',
        ['-B', '/tools/exp69031a.py', 'protel69031'],
        tests['protel69031'],
        'en.wikipedia.org/wiki/Protel',
    )

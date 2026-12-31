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


def emit_hook(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'hook65030')


def emit_comal(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'comal65030')


def emit_plus(raw):
    left, right = raw.split(D)
    parts = ['definition Main;\n']
    for ch in _chunk(left):
        parts.append('Write_String("' + _esc_dq(ch) + '");\n')
    parts.append('Write_String("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('Write_String("' + _esc_dq(ch) + '");\n')
    parts.append('end Main;\n')
    return _make_source(raw, ''.join(parts), 'plus65030')


def _mf_expr(s):
    terms = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            if buf:
                terms.append('"' + ''.join(buf) + '"')
                buf.clear()
            terms.append(f'char {o}')
        else:
            buf.append(ch)
    if buf:
        terms.append('"' + ''.join(buf) + '"')
    return '&'.join(terms)


def emit_metafont(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write ' + _mf_expr(ch) + ' to "-";\n')
    parts.append('write "' + D + '" to "-";\n')
    for ch in _chunk(right):
        parts.append('write ' + _mf_expr(ch) + ' to "-";\n')
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'metafont65030')


def _esc_om(s):
    out = []
    for ch in s:
        if ch == '%':
            out.append('%%')
        elif ch == '"':
            out.append('%"')
        elif ch == '\n':
            out.append('%n')
        elif ch == '\r':
            out.append('%r')
        elif ch == '\t':
            out.append('%t')
        else:
            out.append(ch)
    return ''.join(out)


def emit_omnimark(raw):
    left, right = raw.split(D)
    parts = ['process\n']
    for ch in _chunk(left):
        parts.append('  output "' + _esc_om(ch) + '"\n')
    parts.append('  output "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  output "' + _esc_om(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'omnimark65030')


def emit_sqrl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'sqrl65030')


def _emit_6800_data(s, first_label=None):
    lines = []
    buf = []
    labeled = False

    def prefix():
        nonlocal labeled
        if first_label and not labeled:
            labeled = True
            return f'{first_label} '
        return '  '

    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            if buf:
                lines.append(f'{prefix()}FCC "{"".join(buf)}"\n')
                buf.clear()
            lines.append(f'{prefix()}FCB {o}\n')
        else:
            buf.append(ch)
    if buf:
        lines.append(f'{prefix()}FCC "{"".join(buf)}"\n')
    return ''.join(lines)


def emit_6800(raw):
    left, right = raw.split(D)
    parts = [
        '  ORG $0100\n',
        '  LDX #TBL\n',
        '  JSR $E07E\n',
        '  SWI\n',
    ]
    if left:
        parts.append(_emit_6800_data(left, 'TBL'))
        parts.append(f'  FCC "{D}"\n')
    else:
        parts.append(f'TBL FCC "{D}"\n')
    if right:
        parts.append(_emit_6800_data(right))
    parts.append('  FCB 4\n  END\n')
    return _make_source(raw, ''.join(parts), 'm680065030')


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
    'hook65030': emit_hook,
    'comal65030': emit_comal,
    'plus65030': emit_plus,
    'metafont65030': emit_metafont,
    'omnimark65030': emit_omnimark,
    'sqrl65030': emit_sqrl,
    'm680065030': emit_6800,
}


SPECS = {
    'hook65030': (
        'Hook',
        'Hook dynamic scripting language (let, fn, arrow fn =>, arrays, structs, foreach .. ranges, println/print) / CPython WASI',
        'github.com/fabiosvm/hook-lang',
        [
            (
                'fn sq(x) => x * x;\n'
                'let acc = 0;\n'
                'foreach (v in 1..4) { acc += sq(v); }\n'
                'println("sum=", acc);\n',
                'sum=30\n',
            ),
            (
                'fn make_adder(base) {\n'
                '  fn inner(x) { return base + x; }\n'
                '  return inner;\n'
                '}\n'
                'let add10 = make_adder(10);\n'
                'let pt = {x: add10(5), y: 20};\n'
                'println(pt.x + pt.y);\n',
                '35\n',
            ),
            (
                'let xs = [2, 5, 8, 11];\n'
                'let i = 0;\n'
                'let odd_sum = 0;\n'
                'while (i < len(xs)) {\n'
                '  if (xs[i] % 2 == 1) { odd_sum += xs[i]; }\n'
                '  i += 1;\n'
                '}\n'
                'println(odd_sum);\n',
                '16\n',
            ),
            (
                emit_hook('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'println(missing_var);\n',
            'let x = 1 / 0;\n',
        ],
    ),
    'comal65030': (
        'COMAL',
        'COMAL-80 structured BASIC/Pascal language (PROC/FUNC, CASE/OF/WHEN, FOR/STEP, DIM arrays, PRINT;) / CPython WASI',
        'en.wikipedia.org/wiki/COMAL',
        [
            (
                'FUNC fib(n)\n'
                '  IF n <= 1 THEN\n'
                '    RETURN n\n'
                '  ENDIF\n'
                '  RETURN fib(n - 1) + fib(n - 2)\n'
                'ENDFUNC fib\n'
                'PRINT "fib7="; fib(7)\n',
                'fib7=13\n',
            ),
            (
                'DIM a(5)\n'
                'FOR i := 1 TO 4 DO\n'
                '  a(i) := i * 3\n'
                'ENDFOR i\n'
                'CASE a(3) OF\n'
                '  WHEN 6: PRINT "six"\n'
                '  WHEN 9: PRINT "nine"\n'
                '  OTHERWISE: PRINT "other"\n'
                'ENDCASE\n',
                'nine\n',
            ),
            (
                'PROC add_pair(x, y)\n'
                '  PRINT x + y\n'
                'ENDPROC add_pair\n'
                'EXEC add_pair(14, 28)\n',
                '42\n',
            ),
            (
                emit_comal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'PRINT unknown_var\n',
            'PRINT 10 DIV 0\n',
        ],
    ),
    'plus65030': (
        'Plus',
        'UBC MTS PLUS systems implementation language (case-insensitive, /* */, %Title, definition, procedure/function, do/to, Write_String) / CPython WASI',
        'en.wikipedia.org/wiki/Plus_(programming_language)',
        [
            (
                '%Title := "Sum Test";\n'
                'function SumTo(n is integer) returns integer;\n'
                '  variable i is integer;\n'
                '  variable acc is integer := 0;\n'
                '  do i := 1 to n;\n'
                '    acc := acc + i;\n'
                '  end do;\n'
                '  return acc;\n'
                'end SumTo;\n'
                'definition Main;\n'
                '  Sprint_String("sum=" + To_String(SumTo(6)));\n'
                'end Main;\n',
                'sum=21\n',
            ),
            (
                'definition Main;\n'
                '  variable A is array(4) of integer;\n'
                '  variable k is integer;\n'
                '  do k := 1 to 4;\n'
                '    A(k) := k * k;\n'
                '  end do;\n'
                '  Write_Integer(A(2) + A(4));\n'
                'end Main;\n',
                '20\n',
            ),
            (
                'procedure ShowFlag(ok is boolean);\n'
                '  if ok then Sprint_String("YES");\n'
                '  else Sprint_String("NO");\n'
                '  end if;\n'
                'end ShowFlag;\n'
                'definition Main;\n'
                '  ShowFlag(5 > 3 and not false);\n'
                'end Main;\n',
                'YES\n',
            ),
            (
                emit_plus('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'definition Other; Sprint_String("x"); end Other;\n',
            'definition Main; undecl := 1; end Main;\n',
        ],
    ),
    'metafont65030': (
        'METAFONT',
        'Knuth METAFONT linear-equation-solving language (numeric/pair equations, Gaussian solver, def/enddef, for/step/until, write to "-") / CPython WASI',
        'en.wikipedia.org/wiki/Metafont',
        [
            (
                'numeric x1, x2;\n'
                'x1 + 2x2 = 10;\n'
                'x1 - x2 = 1;\n'
                'message "x1=" & decimal x1 & " x2=" & decimal x2;\n'
                'end.\n',
                'x1=4 x2=3\n',
            ),
            (
                'pair p, q;\n'
                'p + q = (10, 8);\n'
                'p - q = (2, 4);\n'
                'show p;\n'
                'message "yq=" & decimal(ypart q);\n'
                'end.\n',
                '>> (6,6)\nyq=2\n',
            ),
            (
                'def sq(expr n) = n * n enddef;\n'
                'numeric acc;\n'
                'acc := 0;\n'
                'for i = 1 step 1 until 4:\n'
                '  acc := acc + sq(i);\n'
                'endfor;\n'
                'message "acc=" & decimal acc;\n'
                'end.\n',
                'acc=30\n',
            ),
            (
                emit_metafont('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'numeric x; x = 1; x = 2; end.\n',
            'numeric y; message decimal y; end.\n',
        ],
    ),
    'omnimark65030': (
        'OmniMark',
        'Stilo OmniMark rule-based stream language (process/find/submit rules, local shelves, set/increment, repeat, do when, output) / CPython WASI',
        'developers.omnimark.com/documentation/v4r0/narrativ/11.htm',
        [
            (
                'process\n'
                '  local integer n initial {0}\n'
                '  repeat for integer i from 1 to 5\n'
                '    do when i != 3\n'
                '      increment n by i\n'
                '    done\n'
                '  again\n'
                '  output "n=" || "d" % n || "%n"\n',
                'n=12\n',
            ),
            (
                'process\n'
                '  submit "ab12ab"\n'
                'find "ab"\n'
                '  output "X"\n'
                'find any\n'
                '  output "."\n',
                'X..X',
            ),
            (
                'process\n'
                '  local stream msg initial {"ok"}\n'
                '  local switch flag initial {false}\n'
                '  activate flag\n'
                '  do when flag\n'
                '    set msg to msg || ":on"\n'
                '  done\n'
                '  output msg || "%n"\n',
                'ok:on\n',
            ),
            (
                emit_omnimark('a%b"c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a%b"c\\d\nZ',
            ),
        ],
        [
            'local integer x\n',
            'process\n  output unknown_shelf\n',
        ],
    ),
    'sqrl65030': (
        'SQRL',
        'Smyte/Twitter SQRL event-stream rule language (LET :=, stateful count(), CREATE RULE WHERE, WHEN THEN host adapter) / CPython WASI',
        'github.com/sqrl-lang/sqrl',
        [
            (
                'LET User := input("user");\n'
                'LET Hits := count("ip", input("ip"));\n'
                'CREATE RULE RateLimit WHERE Hits >= 2 WITH REASON "too_fast";\n'
                'WHEN RateLimit THEN println("BLOCK:", User, ":", RuleReason);\n'
                'EVENT {"user": "alice", "ip": "1.2.3.4"};\n'
                'EVENT {"user": "alice", "ip": "1.2.3.4"};\n',
                'BLOCK:alice:too_fast\n',
            ),
            (
                'LET Msg := concat("hi-", lower(input("who")), "!");\n'
                'CREATE RULE IsAdmin WHERE input("role") == "admin";\n'
                'WHEN IsAdmin THEN println(Msg);\n'
                'EVENT {"who": "Bob", "role": "guest"};\n'
                'EVENT {"who": "Root", "role": "admin"};\n',
                'hi-root!\n',
            ),
            (
                'LET Total := (10 + 5) * 2 - 4;\n'
                'println(Total);\n',
                '26\n',
            ),
            (
                emit_sqrl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'println(missing_feature);\n',
            'LET X := 1 / 0;\n',
        ],
    ),
    'm680065030': (
        '6800 Assembly',
        'Motorola 6800 8-bit assembly & MIKBUG ROM ($E07E PDATA1, $E1D1 OUTEEE, A/B/X/CCR, ORG/EQU/FCB/FDB/FCC) / CPython WASI',
        'rosettacode.org/wiki/Category:6800_Assembly',
        [
            (
                '  ORG $0100\n'
                '  LDX #MSG\n'
                '  JSR $E07E\n'
                '  SWI\n'
                'MSG FCC "HI 6800"\n'
                '  FCB 10,4\n'
                '  END\n',
                'HI 6800\n',
            ),
            (
                '  ORG $0100\n'
                '  LDAA #$30\n'
                '  ADDA #5\n'
                '  JSR $E1D1\n'
                '  LDAA #10\n'
                '  JSR $E1D1\n'
                '  SWI\n'
                '  END\n',
                '5\n',
            ),
            (
                '  ORG $0100\n'
                '  LDAB #4\n'
                '  LDAA #\'A\'\n'
                'LOOP JSR $E1D1\n'
                '  INCA\n'
                '  DECB\n'
                '  BNE LOOP\n'
                '  LDAA #10\n'
                '  JSR $E1D1\n'
                '  SWI\n'
                '  END\n',
                'ABCD\n',
            ),
            (
                emit_6800('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  ORG $0100\n  BADOP #1\n  SWI\n',
            '  ORG $0100\n  LDX #MISSING_LBL\n  SWI\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65030a.py', k], tests, ref)

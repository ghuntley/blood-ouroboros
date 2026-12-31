D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def _esc_c(s, esc_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif esc_dollar and c == '$': out.append('\\$')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\a': out.append('\\a')
        elif o == 0: out.append('\\0')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _gfa_parts(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf.clear()
            parts.append('CHR$(%d)' % o)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_ject(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = 'print "' + _esc_c(left, esc_dollar=True) + D + _esc_c(right[:-1], esc_dollar=True) + '"\n'
    elif right == '' and left.endswith('\n'):
        prog = 'print "' + _esc_c(left, esc_dollar=True) + D + '"\n' if False else 'write("' + _esc_c(left, esc_dollar=True) + D + _esc_c(right, esc_dollar=True) + '")\n'
    else:
        prog = 'write("' + _esc_c(left, esc_dollar=True) + D + _esc_c(right, esc_dollar=True) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_kuc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write[`:/dev/stdout]"' + _esc_c(left) + D + _esc_c(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_unique(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '1 PRINT& "' + _esc_c(left) + D + _esc_c(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_gfabasic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _gfa_parts(left) + ['"' + D + '"'] + _gfa_parts(right)
    prog = 'PRINT ' + ';'.join(parts) + ';\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'ject77011': [
        'Ject',
        'Dynamically typed scripting language (let/const, fn, match, comprehensions, try/catch) / Python WASI',
    ],
    'kuc77011': [
        'kuc',
        'Vector programming language with closures, objects, adverbs and self-recursion / Python WASI',
    ],
    'unique77011': [
        'Unique',
        'Line-numbered esolang where each integer can only be used once (2147483648 when spent) / Python WASI',
    ],
    'gfabasic77011': [
        'GFA BASIC',
        'Structured 1986 BASIC dialect (PROCEDURE, FUNCTION, SELECT, FOR/WHILE/REPEAT, PRINT) / Python WASI',
    ],
}

wrap = {
    'ject77011': emit_ject,
    'kuc77011': emit_kuc,
    'unique77011': emit_unique,
    'gfabasic77011': emit_gfabasic,
}

tests = {
    'ject77011': [
        (
            'const greeting = "Hello"\n'
            'fn label(name, prefix="User")\n'
            '    return "$prefix: $greeting, $name!"\n'
            'end\n'
            'print label("Ada")\n'
            'print label(prefix="Admin", name="Lin")\n',
            'User: Hello, Ada!\nAdmin: Hello, Lin!\n',
        ),
        (
            'let scores = {Ada: 95, Lin: 88}\n'
            'let doubled = [v * 2 for v in [1, 2, 3]]\n'
            'let names = ["Ada", "Lin"]\n'
            'let loud = names.map(fn(n) -> n.upper())\n'
            'print scores.Ada\n'
            'print doubled\n'
            'print loud\n',
            '95\n[2, 4, 6]\n[ADA, LIN]\n',
        ),
        (
            'fn grade(score)\n'
            '    return match score\n'
            '        >= 90 -> "excellent"\n'
            '        60..90 -> "passing"\n'
            '        n when n >= 0 -> "keep practicing"\n'
            '        _ -> "invalid"\n'
            '    end\n'
            'end\n'
            'fn divide(a, b)\n'
            '    if b == 0\n'
            '        throw "division by zero"\n'
            '    end\n'
            '    return a / b\n'
            'end\n'
            'print grade(82)\n'
            'print grade(45)\n'
            'try\n'
            '    print divide(10, 0)\n'
            'catch err\n'
            '    print "failed: $err"\n'
            'end\n',
            'passing\nkeep practicing\nfailed: division by zero\n',
        ),
    ],
    'kuc77011': [
        (
            'o:.{a:0;`add`show!{a+:x},{show a}}\n'
            '(o`add) 5; (o`add) 7; .o`show\n',
            '12\n',
        ),
        (
            'ackermann:{$[x;self[x-1;$[y;self[x;y-1];1]];y+1]}\n'
            'show ackermann[3;3]\n',
            '61\n',
        ),
        (
            's:+/1+!10\n'
            'show s\n'
            'write[`:/dev/stdout]"Hello, world!\\n";\n',
            '55\nHello, world!\n',
        ),
    ],
    'unique77011': [
        (
            '2 PRINT "TWO";\n'
            '1 PRINT "ONE";\n',
            'TWO\nONE\n',
        ),
        (
            '1 2;\n'
            '2 PRINT "HELLO";\n'
            '3 PRINT 2;\n'
            '4 PRINT "WORLD";\n',
            '2147483648\nWORLD\n',
        ),
        (
            '10 IF 3 + 4 == 7 THEN 30 ELSE 20;\n'
            '20 PRINT "NO"; END;\n'
            '30 PRINT& 10 LOW 15; PRINT& "-"; PRINT 20 HIGH 25; END;\n',
            '11-24\n',
        ),
    ],
    'gfabasic77011': [
        (
            'PRINT "Hello World"\n'
            'a% = 6\n'
            'MUL a%, 7\n'
            'PRINT "ans="; a%\n',
            'Hello World\nans=42\n',
        ),
        (
            's$ = "GFA"\n'
            'FOR i% = 1 TO LEN(s$)\n'
            '  IF i% > 1 THEN\n'
            '    PRINT "-";\n'
            '  ENDIF\n'
            '  PRINT MID$(s$, i%, 1);\n'
            'NEXT i%\n'
            'PRINT\n',
            'G-F-A\n',
        ),
        (
            'FUNCTION sq%(n%)\n'
            '  RETURN n% * n%\n'
            'ENDFUNC\n'
            'PROCEDURE say(v%)\n'
            '  SELECT v%\n'
            '  CASE 25\n'
            '    PRINT "five-sq"\n'
            '  DEFAULT\n'
            '    PRINT v%\n'
            '  ENDSELECT\n'
            'RETURN\n'
            '@say(@sq%(5))\n',
            'five-sq\n',
        ),
    ],
}

bad = {
    'ject77011': 'const x = 1\nx = 2\n',
    'kuc77011': 'show undefined_sym\n',
    'unique77011': 'PRINT 8;\n',
    'gfabasic77011': 'x% = "not_a_number"\n',
}


def register(reg):
    reg(
        'ject77011',
        'python',
        ['-B', '/tools/exp77011_ject.py'],
        tests['ject77011'],
        'github.com/riffifi/ject',
    )
    reg(
        'kuc77011',
        'python',
        ['-B', '/tools/exp77011_kuc.py'],
        tests['kuc77011'],
        'github.com/zholos/kuc',
    )
    reg(
        'unique77011',
        'python',
        ['-B', '/tools/exp77011_unique.py'],
        tests['unique77011'],
        'esolangs.org/wiki/Unique',
    )
    reg(
        'gfabasic77011',
        'python',
        ['-B', '/tools/exp77011_gfabasic.py'],
        tests['gfabasic77011'],
        'en.wikipedia.org/wiki/GFA_BASIC',
    )

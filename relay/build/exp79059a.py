"""Builder module for Wave 790 Lane 59: GreyMatter, turf-lang, STOD, pyswahili."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _escape_dbl_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o == 7:
            out.append('\\a')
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


def emit_greymatter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GreyMatter PRINT requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'PRINT("'
        + _escape_dbl_str(left)
        + '" + "'
        + D
        + '" + "'
        + _escape_dbl_str(right)
        + '")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_turflang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('turf-lang printline requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import io;\n\n'
        'fn main(): int {\n'
        '    io::printline("'
        + _escape_dbl_str(left)
        + '" + "'
        + D
        + '" + "'
        + _escape_dbl_str(right)
        + '");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_stod(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    q_code = '!++++++++++++++++++++++++++++++++++.!'
    parts = []
    if '"' not in a:
        parts.append('"' + a + D)
    else:
        ap = a.split('"')
        for p in ap[:-1]:
            if p:
                parts.append('"' + p + '"#')
            parts.append(q_code)
        parts.append('"' + ap[-1] + D)
    if '"' not in b:
        parts.append(b + '"#')
    else:
        bp = b.split('"')
        parts.append(bp[0] + '"#')
        for p in bp[1:]:
            parts.append(q_code)
            if p:
                parts.append('"' + p + '"#')
    parts.append('h')
    res = Source(''.join(parts))
    res.raw = raw
    return res


def emit_pyswahili(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        "andika('"
        + _escape_py_str(a)
        + "' + '"
        + D
        + "' + '"
        + _escape_py_str(b)
        + "', end='')\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'greymatter79059': [
        'GreyMatter',
        'Ben-10-inspired toy imperative language (FUNCTION/FEEDBACK, IF/ELSE, WHILE/FOR, BRAINSTORM, FASTTRACK/WAYBIG) / QuickJS WASI',
    ],
    'turflang79059': [
        'turf-lang',
        'Statically typed language with mut/immut, structs/enums, compare pattern matching, !T errors/try/recover, defer, and state machines / QuickJS WASI',
    ],
    'stod79059': [
        'STOD',
        'STringmODifier Brainfuck derivative with string cells ("..."), cell print (#), LF (@), clear (!), halt (h), and (...) comments / QuickJS WASI',
    ],
    'pyswahili79059': [
        'pyswahili',
        'Swahili-keyword Python transpiler via tokenize (njia, rudisha, andika, kama, zaidi, wakati, vunja, ikiwa, imo, katiya) / CPython WASI',
    ],
}

wrap = {
    'greymatter79059': emit_greymatter,
    'turflang79059': emit_turflang,
    'stod79059': emit_stod,
    'pyswahili79059': emit_pyswahili,
}

tests = {
    'greymatter79059': [
        (
            '# arithmetic & comments #\n'
            'x = 10\n'
            'y = 3\n'
            'x += 5\n'
            'x--\n'
            '// print results //\n'
            'PRINT(x + y)\n'
            'PRINT(x % y)\n'
            'ECHO\n'
            'PRINT("ok")\n',
            '17\n2\n\nok\n',
        ),
        (
            'FUNCTION square(n){\n'
            '    FEEDBACK(n * n)\n'
            '}\n'
            'FOR(i = 1 ; i <= 3 ; i++){\n'
            '    IF(i > 1 AND i < 4){\n'
            '        PRINT(square(i))\n'
            '    } ELSE {\n'
            '        PRINT(0)\n'
            '    }\n'
            '}\n'
            'FOR(2){\n'
            '    PRINT("GM")\n'
            '}\n',
            '0\n4\n9\nGM\nGM\n',
        ),
        (
            'word = "hello"\n'
            'PRINT(LEN(word), word.FASTTRACK(1), word.WAYBIG(), word.ISNANOMECH())\n'
            'BRAINSTORM.READ(42)\n'
            'x = 1\n'
            'WHILE(x <= 5){\n'
            '    IF(x == 3){\n'
            '        BREAK\n'
            '    }\n'
            '    x++\n'
            '}\n'
            'PRINT(x, BRAINSTORM.GET())\n',
            '5 e HELLO True\n3 42\n',
        ),
    ],
    'turflang79059': [
        (
            'fn main(): int {\n'
            '    mut count = 0;\n'
            '    immut ratio: double = 7 to double / 2.0;\n'
            '    immut label = "turf";\n'
            '    for i in 1..6 step i += 1 {\n'
            '        if i % 2 == 0 { continue; }\n'
            '        count = count + i;\n'
            '    }\n'
            '    mut size: string = count > 5 give "big" otherwise "small";\n'
            '    printline(label + ": " + size + " " + (count to string));\n'
            '    printline(ratio to string);\n'
            '    return 0;\n'
            '}\n',
            'turf: big 9\n3.5\n',
        ),
        (
            'struct Point { x: int, y: int }\n'
            'enum Color { Red, Green, Blue }\n'
            'fn describe(p: Point): string {\n'
            '    compare p {\n'
            '        matches Point { x: 0, y: 0 }: return "origin"; done\n'
            '        matches Point { x, y } if x == y: return "diag " + (x to string); done\n'
            '        otherwise: return "other";\n'
            '    }\n'
            '}\n'
            'fn name(c: Color): string {\n'
            '    compare c {\n'
            '        matches Color::Red: return "red"; done\n'
            '        matches Color::Green: return "green"; done\n'
            '        matches Color::Blue: return "blue"; done\n'
            '    }\n'
            '}\n'
            'fn main(): int {\n'
            '    mut p: Point = Point::default();\n'
            '    printline(describe(p));\n'
            '    p.x = 3; p.y = 3;\n'
            '    printline(describe(p));\n'
            '    printline(name(Color::Green));\n'
            '    return 0;\n'
            '}\n',
            'origin\ndiag 3\ngreen\n',
        ),
        (
            'error ParseError { Empty, BadDigit(text: string) }\n'
            'machine Door { Closed -> Open, Open -> Closed, Closed -> Locked, Locked -> Closed }\n'
            'struct Log { text: string }\n'
            'fn parse(text: string): !int {\n'
            '    if text == "" { return ParseError::Empty; }\n'
            '    for i in 0..text.length() step i += 1 {\n'
            '        if !text[i].is_digit() { return ParseError::BadDigit(text); }\n'
            '    }\n'
            '    return text to int;\n'
            '}\n'
            'fn total(a: string, b: string): !int {\n'
            '    immut x: int = try parse(a);\n'
            '    immut y: int = try parse(b);\n'
            '    return x + y;\n'
            '}\n'
            'fn totalOrZero(a: string, b: string): int {\n'
            '    return total(a, b) recover as err run {\n'
            '        compare err {\n'
            '            matches ParseError::BadDigit(t): printline("bad:" + t); done\n'
            '            otherwise: printline("empty");\n'
            '        }\n'
            '        return 0;\n'
            '    };\n'
            '}\n'
            'fn work(log: &Log): void {\n'
            '    defer log.text = log.text + " cleanup";\n'
            '    log.text = log.text + "working";\n'
            '}\n'
            'fn main(): int {\n'
            '    printline(totalOrZero("20", "22") to string);\n'
            '    printline(totalOrZero("20", "4x") to string);\n'
            '    mut log: Log = Log::default();\n'
            '    work(&log);\n'
            '    printline(log.text);\n'
            '    mut d: Door = Door::Closed;\n'
            '    d.transition(Door::Locked);\n'
            '    printline(d == Door::Locked give "locked" otherwise "open");\n'
            '    return 0;\n'
            '}\n',
            '42\nbad:4x\n0\nworking cleanup\nlocked\n',
        ),
    ],
    'stod79059': [
        ('"Hello, world!"#', 'Hello, world!'),
        ('"5"[#@-]', '5\n4\n3\n2\n1\n'),
        (
            '">++++++++++++++++++++++++++++++++++.<#>.<#">++++++++++++++++++++++++++++++++++.<#>.<#',
            '">++++++++++++++++++++++++++++++++++.<#>.<#">++++++++++++++++++++++++++++++++++.<#>.<#',
        ),
        ('(BF+STOD)++++++++[>++++++++<-]>+.@!+++#h!', 'A\n3'),
    ],
    'pyswahili79059': [
        (
            "a = 25\n"
            "kama a % 2 == 0:\n"
            "    andika(a, 'ni namba shufwa')\n"
            "zaidi:\n"
            "    andika(a, 'ni namba witiri')\n",
            '25 ni namba witiri\n',
        ),
        (
            "njia jumla(a, b):\n"
            "    rudisha a + b\n"
            "andika(jumla(20, 21))\n"
            "andika(jumla('hello ', '2021'))\n",
            '41\nhello 2021\n',
        ),
        (
            "x = 4\n"
            "wakati x > 0:\n"
            "    kama x == 1:\n"
            "        vunja\n"
            "    andika(x * 10)\n"
            "    x = x - 1\n"
            "ikiwa no imo katiya(1, 4):\n"
            "    andika(no)\n",
            '40\n30\n20\n1\n2\n3\n',
        ),
    ],
}

bad = {
    'greymatter79059': 'x = 10\nPRINT(undefined_var)\n',
    'turflang79059': (
        'machine Door { Closed -> Locked, Locked -> Closed }\n'
        'fn main(): int {\n'
        '    mut d: Door = Door::Closed;\n'
        '    d.transition(Door::Locked);\n'
        '    d.transition(Door::Open);\n'
        '    return 0;\n'
        '}\n'
    ),
    'stod79059': '"5"[#@-unclosed',
    'pyswahili79059': 'kama 1:\n',
}


def register(reg):
    reg(
        'greymatter79059',
        'qjs',
        ['--std', '--script', '/tools/exp79059a_greymatter79059.js'],
        tests['greymatter79059'],
        'https://github.com/Abineshabee/GreyMatter',
    )
    reg(
        'turflang79059',
        'qjs',
        ['--std', '--script', '/tools/exp79059a_turflang79059.js'],
        tests['turflang79059'],
        'https://github.com/turf-lang/turf-lang',
    )
    reg(
        'stod79059',
        'qjs',
        ['--std', '--script', '/tools/exp79059a_stod79059.js'],
        tests['stod79059'],
        'https://esolangs.org/wiki/STOD',
    )
    reg(
        'pyswahili79059',
        'python',
        ['-B', '/tools/exp79059a_pyswahili79059.py'],
        tests['pyswahili79059'],
        'https://github.com/Kalebu/pyswahili',
    )

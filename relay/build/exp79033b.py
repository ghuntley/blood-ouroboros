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


def _escape_dny_str(s):
    out = []
    for c in s:
        if c == '"': out.append('%QUOT_DOUBLE')
        elif c == '\n': out.append('%LF')
        elif c == '\r': out.append('%CR')
        elif c == '\t': out.append('%TAB')
        else:
            o = ord(c)
            assert o >= 32 and o != 127, f'unsupported control byte {o}'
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_dny_str(left) + D + _escape_dny_str(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'dnyaquashell79033': ['dnyAquaShell', 'Daniel Brendel dnyAquaShell / dnyScript language (const, global, function, call, if, bitop, print, %var) / QuickJS WASI'],
}

wrap = {'dnyaquashell79033': emit}

tests = {
    'dnyaquashell79033': [
        (
            '# Recursive function from dnyAquaShell README\n'
            'const MAX_COUNT int <= 4;\n'
            '\n'
            'function recursive void(count int)\n'
            '{\n'
            '  if (%count, -ls, %MAX_COUNT) {\n'
            '    ++ count;\n'
            '    print "Current value: %count";\n'
            '    call recursive(%count) => void;\n'
            '  };\n'
            '};\n'
            '\n'
            'call recursive(0) => void;\n',
            'Current value: 1\nCurrent value: 2\nCurrent value: 3\nCurrent value: 4\n',
        ),
        (
            'global r1 int;\n'
            'global r2 int;\n'
            'bitop xor (12, 10) r1;\n'
            'bitop and (15, 6) r2;\n'
            'if (%r1, -eq, %r2) {\n'
            '  print "match:%r1";\n'
            '} else {\n'
            '  print "diff:%r1:%r2";\n'
            '};\n',
            'match:6\n',
        ),
        (
            'const SEP string <= "%TAB";\n'
            'function bit_or_one int(x int)\n'
            '{\n'
            '  local tmp int;\n'
            '  bitop or (%x, 1) tmp;\n'
            '  result %tmp;\n'
            '};\n'
            'global out int;\n'
            'call bit_or_one(40) => out;\n'
            'print "%QUOT_SINGLE%out%QUOT_SINGLE%SEP%QUOT_DOUBLEok%QUOT_DOUBLE";\n',
            "'41'\t\"ok\"\n",
        ),
    ],
}

bad = {
    'dnyaquashell79033': 'if (%missing, -ls, 5) { print "nope"; };\n',
}


def register(reg):
    reg(
        'dnyaquashell79033',
        'qjs',
        ['--std', '--script', '/tools/exp79033b_dnyaquashell79033.js'],
        tests['dnyaquashell79033'],
        'github.com/danielbrendel/dnyAquaShell',
    )

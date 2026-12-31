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


def _escape_c_double(s):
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_cplusminus(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'print("' + _escape_c_double(left) + '");\n'
        'print("' + D + '");\n'
        'print("' + _escape_c_double(right) + '");\n'
        'exit;\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_checklang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'print("' + _escape_c_double(left) + '");\n'
        'print("' + D + '");\n'
        'print("' + _escape_c_double(right) + '");\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _bf_set(n):
    if n == 0:
        return ''
    if n < 20:
        return '+' * n
    digits = []
    x = n
    while x:
        digits.append(x & 15)
        x >>= 4
    digits.reverse()
    parts = ['+' * digits[0]]
    for d in digits[1:]:
        parts.append('[>++++++++++++++++<-]>[<+>-]<')
        if d:
            parts.append('+' * d)
    return ''.join(parts)


def emit_sgmjqfuck(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    combined = left + right
    sentinel_ord = 1
    while sentinel_ord < 32 and chr(sentinel_ord) in combined:
        sentinel_ord += 1
    assert sentinel_ord < 32, 'No available ASCII control sentinel'
    sentinel = chr(sentinel_ord)

    loop_code = '>s>g' + ('-' * sentinel_ord) + '[' + ('+' * sentinel_ord) + '.<+<j]q'
    loop_addr = 80
    setup = ''
    found = False
    for _ in range(20):
        data_addr = loop_addr + len(loop_code)
        setup = _bf_set(loop_addr) + '>' + _bf_set(data_addr) + '<'
        if len(setup) == loop_addr:
            found = True
            break
        loop_addr = len(setup)
    if not found:
        target = max(len(setup), loop_addr) + 16
        data_addr = target + len(loop_code)
        setup = _bf_set(target) + '>' + _bf_set(data_addr) + '<'
        assert len(setup) <= target
        setup = setup + (' ' * (target - len(setup)))

    prog = setup + loop_code + left + D + right + sentinel
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'cplusminus79018': [
        'C-Plus-Minus',
        'C-Plus-Minus C-like language (enums, functions, switch/elif/repeat-until, bitwise/logical ops) / QuickJS WASI',
    ],
    'checklang79018': [
        'CheckLanguage',
        'CheckLanguage tree-walk imperative language (typed function params, arrays, for/while/if-else) / QuickJS WASI',
    ],
    'sgmjqfuck79018': [
        'SGMJQFuck',
        'SGMJQFuck self-modifying Brainfuck derivative with 3 pointers (s/j/m/g/q) / QuickJS WASI',
    ],
}

wrap = {
    'cplusminus79018': emit_cplusminus,
    'checklang79018': emit_checklang,
    'sgmjqfuck79018': emit_sgmjqfuck,
}

_sm_target = 240
_sm_body = (
    _bf_set(46) + '>' + _bf_set(_sm_target + 1) + 's<m'
    + '[-]>[-]' + '<' + _bf_set(90) + '>'
    + _bf_set(_sm_target) + 'j'
)
assert len(_sm_body) < _sm_target
_sm_prog = _sm_body + ('-' * (_sm_target - len(_sm_body))) + '< q'

tests = {
    'cplusminus79018': [
        (
            'int fact(int n) {\n'
            '    if (n <= 1) { return 1; }\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'const int x = 5;\n'
            'if (x == 4) {\n'
            '    print("four");\n'
            '} elif (x == 5) {\n'
            '    print("5!="); print(fact(x));\n'
            '} else {\n'
            '    print("other");\n'
            '}\n'
            'exit;\n',
            '5!=120',
        ),
        (
            'enum Mode { OFF = 0, READ = 1, WRITE = 2 };\n'
            'Mode m = WRITE;\n'
            'int acc = 1;\n'
            'repeat {\n'
            '    acc = acc << 1;\n'
            '} until (acc >= 8);\n'
            'switch (m) {\n'
            '    case READ: print("R:"); break;\n'
            '    case WRITE: print("W:"); break;\n'
            '    default: print("?:"); break;\n'
            '}\n'
            'print(acc | 1);\n',
            'W:9',
        ),
        (
            'int s = 0;\n'
            'for (int i = 1; i <= 10; i = i + 1) {\n'
            '    if (i % 2 == 0) { continue; }\n'
            '    s = s + i;\n'
            '    if (i == 7) { break; }\n'
            '}\n'
            'print(s);\n',
            '16',
        ),
    ],
    'checklang79018': [
        (
            'function sumRange(number start, number end) {\n'
            '    var acc = 0;\n'
            '    for (var i = start; i <= end; i = i + 1) {\n'
            '        acc = acc + i;\n'
            '    }\n'
            '    return acc;\n'
            '}\n'
            'var total = sumRange(1, 6);\n'
            'if (total == 21) {\n'
            '    print("sum=", total);\n'
            '} else {\n'
            '    print("bad");\n'
            '}\n',
            'sum=21',
        ),
        (
            'var arr = [10, 20, 30];\n'
            'arr[1] = arr[0] + arr[2];\n'
            'var i = 0;\n'
            'while (i < 3) {\n'
            '    print(arr[i], ";");\n'
            '    i = i + 1;\n'
            '}\n',
            '10;40;30;',
        ),
        (
            'var grid = [[1, 2], [3, 4]];\n'
            'var ok = (grid[0][1] == 2 && grid[1][0] == 3);\n'
            'if (ok || false) {\n'
            '    print("cell=" + grid[1][1]);\n'
            '}\n',
            'cell=4',
        ),
    ],
    'sgmjqfuck79018': [
        (
            '++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++.q',
            'Hello World!\n',
        ),
        (
            '>++++++++[<+++++>-]<+++s>g+.<+s>g+.<+s>g+.q@AB',
            'ABC',
        ),
        (
            _sm_prog,
            'Z',
        ),
    ],
}

bad = {
    'cplusminus79018': 'const int a = 1;\na = 2;\n',
    'checklang79018': 'function f(number x) { return x; }\nf("not_a_number");\n',
    'sgmjqfuck79018': '[+',
}


def register(reg):
    reg(
        'cplusminus79018',
        'qjs',
        ['--std', '--script', '/tools/exp79018a_cplusminus79018.js'],
        tests['cplusminus79018'],
        'github.com/Mostafa-wael/C-Plus-Minus',
    )
    reg(
        'checklang79018',
        'qjs',
        ['--std', '--script', '/tools/exp79018a_checklang79018.js'],
        tests['checklang79018'],
        'github.com/thiagobapt/CheckLanguage',
    )
    reg(
        'sgmjqfuck79018',
        'qjs',
        ['--std', '--script', '/tools/exp79018a_sgmjqfuck79018.js'],
        tests['sgmjqfuck79018'],
        'esolangs.org/wiki/SGMJQFuck',
    )

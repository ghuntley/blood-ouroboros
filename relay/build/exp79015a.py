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


def _escape_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_fate(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '{': out.append('\\{')
        elif c == '}': out.append('\\}')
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_brainrot(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        "skibidi main {\n"
        '    yapping("' + _escape_dq(left) + '");\n'
        '    yapping("%s", "' + D + '");\n'
        '    yapping("' + _escape_dq(right) + '");\n'
        "    bussin 0;\n"
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_fate(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        verb = 'log'
    else:
        left, right = raw.split(D)
        verb = 'write'
    prog = (
        "load @fate/base/console\n"
        f"  find {verb}\n\n"
        "task boot\n"
        f"  firm a, '{_escape_fate(left)}'\n"
        "  firm b\n"
        "    role text\n"
        f"      {D}\n"
        f"  firm c, '{_escape_fate(right)}'\n"
        f"  {verb} '{{a}}{{b}}{{c}}'\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_softpy(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        call = 'print(a + b + c)'
    else:
        left, right = raw.split(D)
        call = 'write(a + b + c)'
    prog = (
        f'a = "{_escape_dq(left)}"\n'
        f'b = "{D}"\n'
        f'c = "{_escape_dq(right)}"\n'
        f'{call}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_amanatsu(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        f'"{_escape_dq(left)}" print\n'
        f'"{D}" print\n'
        f'"{_escape_dq(right)}" print\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'brainrot79015': ['brainrot', 'Brainrot slang-keyword C-like language (skibidi, rizz, flex, edgy/amogus, ohio, gang, gyatt, yapping) / QuickJS WASI'],
    'fate79015': ['fate', 'Fate indentation-tree language (form, task, sift, fork/miss, walk, lead contracts, role raw blocks) / QuickJS WASI'],
    'softpy79015': ['softpy', 'Softpy Python-inspired indentation language (func, if/elif/else, while, for range, print) / QuickJS WASI'],
    'amanatsu79015': ['amanatsu', 'Amanatsu concatenative stack-based language (:name define, [ ... ] blocks, stack ops, print) / QuickJS WASI'],
}

wrap = {
    'brainrot79015': emit_brainrot,
    'fate79015': emit_fate,
    'softpy79015': emit_softpy,
    'amanatsu79015': emit_amanatsu,
}

tests = {
    'brainrot79015': [
        (
            'skibidi main {\n'
            '    yapping("Hello, World!\\n");\n'
            '    bussin 0;\n'
            '}\n',
            'Hello, World!\n',
        ),
        (
            'rizz fib(rizz n) {\n'
            '    edgy (n <= 1) {\n'
            '        bussin n;\n'
            '    } amogus {\n'
            '        bussin fib(n - 1) + fib(n - 2);\n'
            '    }\n'
            '}\n'
            'skibidi main {\n'
            '    cap ok = W;\n'
            '    rizz total = 0;\n'
            '    flex (rizz i = 1; i <= 5; i++) {\n'
            '        total += i;\n'
            '    }\n'
            '    edgy (ok && !L) {\n'
            '        yapping("fib=%d sum=%d\\n", fib(7), total);\n'
            '    }\n'
            '    bussin 0;\n'
            '}\n',
            'fib=13 sum=15\n',
        ),
        (
            'gyatt Mode { MODE_A = 1, MODE_B = 2 };\n'
            'gang Pair { rizz x; rizz y; };\n'
            'skibidi main {\n'
            '    gang Pair p;\n'
            '    p.x = 12;\n'
            '    p.y = 18;\n'
            '    rizz m = MODE_B;\n'
            '    ohio (m) {\n'
            '        sigma rule 1:\n'
            '            yapping("one\\n");\n'
            '            bruh;\n'
            '        sigma rule 2:\n'
            '            yapping("%d-ok\\n", p.x + p.y);\n'
            '            bruh;\n'
            '        based:\n'
            '            yapping("other\\n");\n'
            '    }\n'
            '    bussin 0;\n'
            '}\n',
            '30-ok\n',
        ),
    ],
    'fate79015': [
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'task greet\n'
            '  take name, like text\n'
            '  like text\n'
            "  back 'hello, {name}'\n\n"
            'task boot\n'
            '  mark async\n'
            "  log 'hello from fate'\n"
            "  log greet('ada')\n",
            'hello from fate\nhello, ada\n',
        ),
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'form shape\n'
            '  case square\n'
            '    link side, like number\n'
            '  case rectangle\n'
            '    link width, like number\n'
            '    link height, like number\n\n'
            'task area\n'
            '  take s, like shape\n'
            '  like number\n'
            '  sift s\n'
            '    case square\n'
            '      take side\n'
            '      back multiply(side, side)\n'
            '    case rectangle\n'
            '      take width\n'
            '      take height\n'
            '      back multiply(width, height)\n\n'
            'task boot\n'
            '  firm a, make square, 5\n'
            '  firm b, make rectangle, 4, 6\n'
            '  log area(a)\n'
            '  log area(b)\n',
            '25\n24\n',
        ),
        (
            'load @fate/base/console\n'
            '  find log\n\n'
            'task safe-divide\n'
            '  take numerator, denominator, like number\n'
            '  lead is-above(denominator, 0)\n'
            '  like number\n'
            '  back divide(numerator, denominator)\n\n'
            'task boot\n'
            '  firm scores, make list, 10, 20, 30\n'
            '  flex total, 0\n'
            '  walk scores\n'
            '    take x\n'
            '    save total, add(total, x)\n'
            '  fork\n'
            '    case is-above(total, 50)\n'
            '      firm q, safe-divide(total, 3)\n'
            "      log 'avg={q} head={scores.0}'\n"
            '    miss\n'
            "      log 'small'\n",
            'avg=20 head=10\n',
        ),
    ],
    'softpy79015': [
        (
            'x = 10\n'
            'y = 5\n'
            'z = x + y * 2\n'
            'isValid = True and not False\n'
            'print "Result:", z, isValid\n',
            'Result: 20 True\n',
        ),
        (
            'total = 0\n'
            'for i in range(0, 10, 3):\n'
            '  total = total + i\n'
            '  print(i)\n'
            'if total > 20:\n'
            '  print("Large")\n'
            'elif total > 10:\n'
            '  print("Medium")\n'
            'else:\n'
            '  print("Small")\n',
            '0\n3\n6\n9\nMedium\n',
        ),
        (
            'func factorial(n):\n'
            '  if n <= 1:\n'
            '    return 1\n'
            '  else:\n'
            '    return n * factorial(n - 1)\n'
            'print(factorial(5))\n',
            '120\n',
        ),
    ],
    'amanatsu79015': [
        (
            '3 4 + 8 * print\n'
            '"\\n" print\n',
            '56\n',
        ),
        (
            ':my_fav_num 42 define\n'
            ':my_hello_func [\n'
            '    "Hello, " print\n'
            '    my_fav_num print\n'
            '    "\\n" print\n'
            '] define\n'
            'my_hello_func\n',
            'Hello, 42\n',
        ),
        (
            '5\n'
            '[ dup 0 > ]\n'
            '[ dup print "-" print 1 - ] while\n'
            'drop\n'
            '"go\\n" print\n',
            '5-4-3-2-1-go\n',
        ),
    ],
}

bad = {
    'brainrot79015': 'int main() {\n    return 0;\n}\n',
    'fate79015': (
        'load @fate/base/console\n'
        '  find log\n\n'
        'task greet\n'
        '  take name, like text\n'
        '  like text\n'
        "  back 'hello, {name}'\n\n"
        'task boot\n'
        '  log greet(36)\n'
    ),
    'softpy79015': 'func f(x):\nreturn x\n',
    'amanatsu79015': '"hello" 1 + print\n',
}


def register(reg):
    reg(
        'brainrot79015',
        'qjs',
        ['--std', '--script', '/tools/exp79015a_brainrot.js'],
        tests['brainrot79015'],
        'github.com/Brainrotlang/brainrot',
    )
    reg(
        'fate79015',
        'qjs',
        ['--std', '--script', '/tools/exp79015b_fate.js'],
        tests['fate79015'],
        'github.com/cluesurf/fate',
    )
    reg(
        'softpy79015',
        'qjs',
        ['--std', '--script', '/tools/exp79015c_softpy.js'],
        tests['softpy79015'],
        'github.com/Pankaj3112/softpy',
    )
    reg(
        'amanatsu79015',
        'qjs',
        ['--std', '--script', '/tools/exp79015d_amanatsu.js'],
        tests['amanatsu79015'],
        'github.com/irishgreencitrus/amanatsu',
    )

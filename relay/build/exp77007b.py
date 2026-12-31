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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_coffee_single(s):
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


def emit_blackcoffee(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = "process.stdout.write '" + _escape_coffee_single(left) + D + _escape_coffee_single(right) + "'\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'blackcoffee77007': [
        'BlackCoffee',
        'BlackCoffee CoffeeScript dialect with hygienic compile-time macros (macro ->, csToNode, valToNode, codeToNode, walk, subst) and !-> / !=> procedures / QuickJS WASI',
    ],
}

wrap = {'blackcoffee77007': emit_blackcoffee}

tests = {
    'blackcoffee77007': [
        # 1. Compile-time macro state (@ / cfg), valToNode, csToNode, codeToNode + subst (swap)
        (
            "macro ->\n"
            "  @tag = 'BC'\n"
            "  []\n"
            "macro swap (a, b) -> macro.codeToNode(-> [x, y] = [y, x]).subst {x: a, y: b}\n"
            "info = macro -> macro.valToNode {tag: @tag, val: 21 * 2}\n"
            "p = 10\n"
            "q = 99\n"
            "swap p, q\n"
            "process.stdout.write \"#{info.tag}:#{info.val}:#{p},#{q}\\n\"\n",
            'BC:42:99,10\n',
        ),
        # 2. Macro AST walk + subst (delegateArithmetic from spec) + prototype ::
        (
            "macro delegateArithmetic (func) ->\n"
            "  operators =\n"
            "    '+': 'add'\n"
            "    '-': 'sub'\n"
            "    '*': 'mult'\n"
            "  macro.walk func.body, (node) ->\n"
            "    if node instanceof macro.Op and (op = operators[node.operator])\n"
            "      macro.csToNode(\"(a).#{op}(b)\").subst {a: node.first, b: node.second}\n"
            "Array::add = (other) -> (x + other for x in this)\n"
            "Number::sub = (other) -> this * 10 - other\n"
            "delegateArithmetic ->\n"
            "  a = [1, 2, 3] + 5\n"
            "  b = 4 - 3\n"
            "  process.stdout.write \"#{a.join(',')}|#{b}\\n\"\n",
            '6,7,8|37\n',
        ),
        # 3. Coco-like !-> non-returning procedure vs -> implicit return + jsToNode
        (
            "retFn = (x) -> x * 3\n"
            "procFn = (x) !->\n"
            "  y = x * 3\n"
            "  y + 1\n"
            "raw = macro -> macro.jsToNode('100 + 23')\n"
            "process.stdout.write \"#{retFn(5)}|#{procFn(5)}|#{raw}\\n\"\n",
            '15|undefined|123\n',
        ),
    ],
}

bad = {
    'blackcoffee77007': "x = 'unterminated string\n",
}


def register(reg):
    reg(
        'blackcoffee77007',
        'qjs',
        ['--std', '--script', '/tools/exp77007b_blackcoffee77007.js'],
        tests['blackcoffee77007'],
        'https://github.com/paiq/blackcoffee',
    )

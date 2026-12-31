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


def _escape_nilscript_sq(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = [
        '@implementation TableRelay',
        '+ (void) emit:(String)s {',
        '    std.out.puts(s);',
        '}',
        '@end',
    ]
    if left:
        lines.append("[TableRelay emit:'" + _escape_nilscript_sq(left) + "'];")
    lines.append("[TableRelay emit:'" + D + "'];")
    if right:
        lines.append("[TableRelay emit:'" + _escape_nilscript_sq(right) + "'];")
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'nilscript77052': [
        'NilScript',
        'Objective-C-inspired JS superset (@implementation/@end, @property, @observe, @enum, @const, @global, [msg], falsy messaging) / QuickJS WASI',
    ],
}

wrap = {'nilscript77052': emit}

tests = {
    'nilscript77052': [
        (
            '@implementation Greeter {\n'
            '    String _prefix;\n'
            '}\n'
            '@property Number count;\n'
            '- (id) initWithPrefix:(String)prefix {\n'
            '    self = [super init];\n'
            '    if (self) {\n'
            '        _prefix = prefix;\n'
            '        _count = 6;\n'
            '    }\n'
            '    return self;\n'
            '}\n'
            '- (String) formatWithFactor:(Number)k {\n'
            '    return _prefix + ":" + (_count * k);\n'
            '}\n'
            '@end\n'
            '@implementation LoudGreeter : Greeter\n'
            '- (String) formatWithFactor:(Number)k {\n'
            '    return [super formatWithFactor:k] + "!";\n'
            '}\n'
            '@end\n'
            'let g = [[LoudGreeter alloc] initWithPrefix:"Ans"];\n'
            'let nothing = nil;\n'
            'let ignored = [nothing formatWithFactor:9];\n'
            'console.log([g formatWithFactor:7], ignored === NULL ? "nil" : "other");\n',
            'Ans:42! nil\n',
        ),
        (
            '@enum Status {\n'
            '    Zero = 0,\n'
            '    One,\n'
            '    Two,\n'
            '    Five = 5,\n'
            '    Six\n'
            '}\n'
            '@const Tag = "OK";\n'
            '@implementation Box\n'
            '@property Number val;\n'
            '@property (readonly) Array history;\n'
            '@observe (change, after=_didChange:) val;\n'
            '- (id) init {\n'
            '    self = [super init];\n'
            '    _history = [];\n'
            '    return self;\n'
            '}\n'
            '- (void) _didChange:(Number)oldVal {\n'
            '    _history.push(oldVal + "->" + _val);\n'
            '}\n'
            '@end\n'
            'let b = [[Box alloc] init];\n'
            '[b setVal:One];\n'
            '[b setVal:One];\n'
            '[b setVal:Six];\n'
            'console.log(Tag, Zero, Five, [b history].join(","));\n',
            'OK 0 5 0->1,1->6\n',
        ),
        (
            '@global function addPair(a: Number, b: Number): Number {\n'
            '    return a + b;\n'
            '}\n'
            '@implementation CallbackHost {\n'
            '    Number _sum;\n'
            '}\n'
            '- (void) runList:(Array)items {\n'
            '    items.forEach(function(x) {\n'
            '        _sum = addPair(_sum, x);\n'
            '    });\n'
            '}\n'
            '- (Number) sum { return _sum; }\n'
            '@end\n'
            'let h = [[CallbackHost alloc] init];\n'
            'let sel = @selector(runList:);\n'
            'if ([h respondsToSelector:sel]) {\n'
            '    [h performSelector:sel withObject:[10, 20, 12]];\n'
            '}\n'
            'console.log([h className], [h sum], oj.sel_getName(sel));\n',
            'CallbackHost 42 runList:\n',
        ),
    ],
}

bad = {
    'nilscript77052': '@implementation Broken\n- (void) oops {\n',
}


def register(reg):
    reg(
        'nilscript77052',
        'qjs',
        ['--std', '--script', '/tools/exp77052c_nilscript77052.js'],
        tests['nilscript77052'],
        'https://github.com/musictheory/NilScript',
    )

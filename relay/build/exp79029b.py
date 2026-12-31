"""Builder module for Wave 790 Lane 29 (exp79029b): dees."""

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


def _escape_dees_str(s):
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
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_dees_str(left) + D + _escape_dees_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'dees79029': [
        'dees',
        'Dynamically typed language (-> functions/lambdas, for(init)(cond)(step), while, if/else, print) / QuickJS WASI',
    ],
}

wrap = {'dees79029': emit}

tests = {
    'dees79029': [
        (
            'fizzbuzz(n)->{\n'
            '    for( i=1 )( i<n )( i=i+1 ){\n'
            '        if( i%3==0 and i%5 == 0 ){\n'
            '            print("fizzbuzz")\n'
            '        }else if( i%3 ==0 ){\n'
            '            print("fizz")\n'
            '        }else if( i%5 == 0){\n'
            '            print("buzz")\n'
            '        }else{\n'
            '            print(i)\n'
            '        }\n'
            '    }\n'
            '}\n'
            'fizzbuzz(16)\n',
            '1\n2\nfizz\n4\nbuzz\nfizz\n7\n8\nfizz\nbuzz\n11\nfizz\n13\n14\nfizzbuzz\n',
        ),
        (
            'fact(x)->{\n'
            '    if( x==0 ){\n'
            '        return 1\n'
            '    }\n'
            '    return x * fact(x-1)\n'
            '}\n'
            'i = 0\n'
            'total = 0\n'
            'while(i < 5){\n'
            '    total = total + i\n'
            '    i = i + 1\n'
            '}\n'
            'print(fact(5), ":", total)\n',
            '120:10\n',
        ),
        (
            'apply = (f, v)->{\n'
            '    return f(v)\n'
            '}\n'
            'triple = (x)->{ return x * 3 }\n'
            'print("res=", apply(triple, 7))\n',
            'res=21\n',
        ),
        (
            '// Strings, bools, and null\n'
            'foo = "Hello"\n'
            "bar = 'World'\n"
            'b = false\n'
            'baz = null\n'
            'if( not b or baz == null ){\n'
            '    print(foo + " " + bar, " ", baz)\n'
            '}\n',
            'Hello World null\n',
        ),
    ],
}

bad = {
    'dees79029': 'broken(x)->{\n    print(x)\n',
}


def register(reg):
    reg(
        'dees79029',
        'qjs',
        ['--std', '--script', '/tools/exp79029b_dees79029.js'],
        tests['dees79029'],
        'github.com/zyugyzarc/dees',
    )

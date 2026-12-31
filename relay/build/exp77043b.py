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


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lp = left.split('"')
    rp = right.split('"')
    out = []
    for seg in lp[:-1]:
        if seg:
            out.append('(print "' + seg + '")')
        out.append('(print (str-qt))')
    out.append('(print "' + lp[-1] + D + rp[0] + '")')
    for seg in rp[1:]:
        out.append('(print (str-qt))')
        if seg:
            out.append('(print "' + seg + '")')
    prog = ''.join(out) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'stlisp77043': ['Stlisp', 'Stack-based Lisp esolang with prefix/postfix/infix syntax, lists, and closures / Python WASI'],
}

wrap = {'stlisp77043': emit}

tests = {
    'stlisp77043': [
        (
            '; Prefix, postfix, infix and paren-call forms\n'
            '(print "A:")\n'
            '("B:" print)\n'
            '"C:" print ()\n'
            'print ("D:")\n'
            '"E:" (print)\n'
            'print(add(2 3))\n',
            'A:B:C:D:E:5',
        ),
        (
            '(let 1 "n")\n'
            '(let 1 "acc")\n'
            '(def "fact-step" \'(`\n'
            '  (lt (n) 6 \'(`\n'
            '    (let (mul (acc) (n)) "acc")\n'
            '    (let (add (n) 1) "n")\n'
            '    (fact-step)\n'
            '  ) \'(`))\n'
            '))\n'
            '(fact-step)\n'
            '(print (acc))\n',
            '120',
        ),
        (
            '(let (str-split "one;two;three" ";") "items")\n'
            '(def "emit-item" \'(`\n'
            '  (let "cur")\n'
            '  (print (str-cnat "[" (str-cnat (cur) "]")))\n'
            '))\n'
            '(reduce "emit-item" (reverse (items)))\n'
            '(print (first (items)))\n'
            '(print (count (items)))\n',
            '[three][two][one]one3',
        ),
        (
            emit('X"Y\\Z\n__INSERT_TABLE__\t!').replace(D, 'Q'),
            'X"Y\\Z\nQ\t!',
        ),
    ],
}

bad = {
    'stlisp77043': '(print "unclosed string\n',
}


def register(reg):
    reg(
        'stlisp77043',
        'python',
        ['-B', '/tools/exp77043b.py', 'stlisp77043'],
        tests['stlisp77043'],
        'https://esolangs.org/wiki/Stlisp',
    )

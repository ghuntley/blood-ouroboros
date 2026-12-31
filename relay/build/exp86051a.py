D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert res.count(D) == 1
    return res


def emit_mayalanguage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MayaLanguage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'mayalanguage86051')


def emit_bisayalang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bisaya-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'isulat("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'bisayalang86051')


wrap = {
    'mayalanguage86051': emit_mayalanguage,
    'bisayalang86051': emit_bisayalang,
}


# --- Positive controls & negative checks ---

_MAYA_CTRL_1 = """\
print "Hello World!";
number = 1004;
print number;
print 2+2;
print 10*3-8/2;
"""

_MAYA_CTRL_2 = """\
hello = function()
    "Hello";
end

add = function(number1, number2)
    number1+number2;
end

print hello();
print add(10, 2);
"""

_MAYA_CTRL_3 = """\
repeatHello = function(times)
    if (times-1)
        repeatHello(times-1);
    end
    print "Hello";
end

repeatHello(4);
"""

_MAYA_CTRL_4 = """\
offset = 5;
apply2 = function(x, y, fn)
    fn(x, y) + fn(y, x);
end

calc = function(a, b)
    a * 2 + b + offset;
end

print apply2(3, 4, calc);
"""

_BISAYA_CTRL_1 = """\
himo ngalan = "Juan"
himo edad = numero("20")
edad = edad + 1
isulat(ngalan + " " + edad, haba(ngalan), teksto(tinuod), wala) # comment
"""

_BISAYA_CTRL_2 = """\
himo grado = 85
kung grado >= 90 ug tinuod:
    isulat("A")
kung dili kung grado >= 80 ug dili bakak:
    isulat("B", 10 / 2, 7 / 2)
kung dili:
    isulat("C")
"""

_BISAYA_CTRL_3 = """\
himo i = 0
himo total = 0
samtang i < 3:
    total = total + i
    i = i + 1

para j gikan 1 hangtod 4:
    total = total + j

isulat(total)
"""

_BISAYA_CTRL_4 = """\
buhat fact(n):
    kung n <= 1:
        ibalik 1
    ibalik n * fact(n - 1)

buhat make_adder(base):
    buhat add(x):
        ibalik base + x
    ibalik add

himo add10 = make_adder(10)
isulat(fact(5), add10(7))
"""


SPECS = {
    'mayalanguage86051': (
        'MayaLanguage',
        'MayaLanguage functional/imperative language (print, = assignment, + - * /, function(...) ... end closures, if (...) ... end, recursion) / CPython WASI',
        'https://github.com/kamatanay/MayaLanguage',
        [
            (_MAYA_CTRL_1, 'Hello World!\n1004\n4\n26\n'),
            (_MAYA_CTRL_2, 'Hello\n12\n'),
            (_MAYA_CTRL_3, 'Hello\nHello\nHello\nHello\n'),
            (_MAYA_CTRL_4, '31\n'),
        ],
        [
            'print 12\n',
            'print missing_var;\n',
            'print 10 / 0;\n',
        ],
    ),
    'bisayalang86051': (
        'bisaya-lang',
        'bisaya-lang Bisaya (Cebuano)-keyword indentation language (himo/=, kung/kung dili kung/kung dili, samtang, para..gikan..hangtod, buhat/ibalik, isulat/haba/numero/teksto) / CPython WASI',
        'https://github.com/Rald011/bisaya-lang',
        [
            (_BISAYA_CTRL_1, 'Juan 21 4 tinuod wala\n'),
            (_BISAYA_CTRL_2, 'B 5 3.5\n'),
            (_BISAYA_CTRL_3, '13\n'),
            (_BISAYA_CTRL_4, '120 17\n'),
        ],
        [
            'wala_pa = 5\n',
            '\tisulat("tab")\n',
            'himo x = 1\nisulat(wala_ni)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86051a.py', k], tests, ref)

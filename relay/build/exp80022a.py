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


def emit_mbc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'New Bowl,\npour: ' + left + D + right + ' Milk\nthen\nEnjoy\nafter\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_tni(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'open sitelen tni;\npali tni:\n  toki "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n  pini 0;\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_pointers(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '# Pointers wrapper\n"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_c40(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'char*s="' + _escape_c_double(left) + D + _escape_c_double(right) + '";\nint main(){fputs(s,stdout);return 0;}\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'milkbeforecereal80022': [
        'Milk before Cereal',
        'Chef-inspired multi-stack esolang (New Bowl/pour: ... Milk/then/More/Less/Spin/Enjoy/after) / QuickJS WASI',
    ],
    'tokinanpailo80022': [
        'Toki nanpa ilo',
        'Toki Pona imperative esolang (open sitelen/pali/nanpa/li/toki/ante/tenpo/sin/pini) / QuickJS WASI',
    ],
    'pointers80022': [
        'Pointers',
        'Pointer-based imperative esolang (V = VAL/V* = V/^V*/^V* = VAL/VAL print/&VAL goto/#COM) / QuickJS WASI',
    ],
    'c4080022': [
        'C40',
        'C dialect restricting every function definition to at most 40 bytes with global data support / QuickJS WASI',
    ],
}

wrap = {
    'milkbeforecereal80022': emit_mbc,
    'tokinanpailo80022': emit_tni,
    'pointers80022': emit_pointers,
    'c4080022': emit_c40,
}

bad = {
    'milkbeforecereal80022': [
        'pour: 10 Milk\nthen\nEnjoy\nafter\n',  # missing New Bowl,
        'New Bowl,\npour: 1 Milk\nthen\nNext Bowl\nthen\nafter\n',  # bowl out of bounds
        'New Bowl,\nSpin 3 Times\nMore\nEnjoy\nafter\n',  # unclosed Spin
    ],
    'tokinanpailo80022': [
        'pali toki:\n  toki "missing header";\n  pini 0;\n',  # missing open sitelen
        'open sitelen x;\npali x:\n  toki nope;\n  pini 0;\n',  # undefined var
        'open sitelen x;\npali x:\n  toki "no semicolon"\n  pini 0;\n',  # missing semicolon
    ],
    'pointers80022': [
        '^p*\n',  # uninitialized pointer dereference
        '&99\n',  # out-of-range goto line
        'x = "unterminated\n',  # syntax error
    ],
    'c4080022': [
        'int main(){return!puts("This function is over 40 bytes long!");}\n',  # > 40 bytes
        'int f(int x){return x+1;}int main(){return 0;}\n',  # 25 bytes ok? Wait: let's make f > 40 bytes!
        'int main(){return missing_var;}\n',  # undefined var
    ],
}
# Ensure every bad test for c4080022 genuinely fails
bad['c4080022'][1] = 'int add_two_numbers_too_long(int a){return a+2;}\nint main(){return 0;}\n'


def register(reg):
    reg(
        'milkbeforecereal80022',
        'qjs',
        ['--std', '--script', '/tools/exp80022a_mbc.js'],
        [
            ('New Bowl,\npour: Hello, World! Milk\nthen\nEnjoy\nafter\n', 'Hello, World!'),
            (
                'New Bowl,\n'
                'pour: 3 Milk\n'
                'then\n'
                'Spin 4 Times\n'
                'More\n'
                'when spinned,\n'
                'Memorize Order\n'
                'then\n'
                'New Bowl,\n'
                'pour: bottles Milk\n'
                'then\n'
                'Give me ur Memorization\n'
                'then\n'
                'Enjoy\n'
                'Less\n'
                'then\n'
                'Enjoy\n'
                'after\n',
                '7 bottles6',
            ),
            (
                'New Bowl,\n'
                'pour: 10 Milk\n'
                'then\n'
                'before\n'
                'then\n'
                'Less\n'
                'then\n'
                'New Bowl,\n'
                'pour: A Milk\n'
                'then\n'
                'New Bowl,\n'
                'pour: second Milk\n'
                'then\n'
                'Previous Bowl\n'
                'then\n'
                'Enjoy\n'
                'Next Bowl\n'
                'then\n'
                'Cereal\n'
                'then\n'
                'pour: done Milk\n'
                'then\n'
                'Enjoy\n'
                'Enjoy\n'
                'after\n',
                'Adone9 10',
            ),
        ],
        'https://esolangs.org/wiki/Milk_before_Cereal',
    )

    reg(
        'tokinanpailo80022',
        'qjs',
        ['--std', '--script', '/tools/exp80022a_tni.js'],
        [
            (
                'open sitelen toki;\n\n'
                'pali toki:\n'
                '  toki "toki, ma!";\n'
                '  pini 0;\n',
                'toki, ma!',
            ),
            (
                'open sitelen nanpa;\n\n'
                'pali nanpa:\n'
                '  nanpa x;\n'
                '  nanpa s;\n'
                '  x li 1;\n'
                '  s li 0;\n'
                '  tenpo x <= 5:\n'
                '    s sin x;\n'
                '    x sin 1;\n'
                '  toki s;\n'
                '  pini 0;\n',
                '15',
            ),
            (
                'open sitelen tu lukin;\n\n'
                'pali lukin:\n'
                '  nanpa i;\n'
                '  i li 1;\n'
                '  tenpo i <= 6:\n'
                '    ante i moku 3:\n'
                '      toki "F";\n'
                '    ante i ala moku 3:\n'
                '      toki i;\n'
                '    i sin 1;\n'
                '  pini 0;\n',
                '12F45F',
            ),
        ],
        'https://esolangs.org/wiki/Toki_nanpa_ilo',
    )

    reg(
        'pointers80022',
        'qjs',
        ['--std', '--script', '/tools/exp80022a_pointers.js'],
        [
            (
                'a = 72\n'
                'p* = a\n'
                '^p*\n'
                '^p* = 105\n'
                'a\n'
                '33\n'
                '10\n',
                'Hi!10',
            ),
            (
                'x = 65\n'
                'p* = x\n'
                'q* = p*\n'
                '^q*\n'
                '^q* = 66\n'
                '^p*\n'
                '"OK"\n',
                'ABOK',
            ),
            (
                '0 = 48\n'
                '1 = 49\n'
                '0* = 1\n'
                '1* = 0\n'
                '^1* #0\n'
                '^0* #1\n'
                '&9\n'
                '"SKIP"\n'
                '"END"\n',
                '01END',
            ),
        ],
        'https://esolangs.org/wiki/Pointers',
    )

    reg(
        'c4080022',
        'qjs',
        ['--std', '--script', '/tools/exp80022a_c40.js'],
        [
            (
                'int main(){return!puts("Hello World!");}\n',
                'Hello World!\n',
            ),
            (
                'int f(int n){return n<2?1:n*f(n-1);}\n'
                'int main(){printf("%d",f(5));return 0;}\n',
                '120',
            ),
            (
                'int s(int a,int b){return a+b;}\n'
                'void p(int x){printf("sum=%d",x);}\n'
                'int main(){p(s(19,23));return 0;}\n',
                'sum=42',
            ),
        ],
        'https://esolangs.org/wiki/C40',
    )

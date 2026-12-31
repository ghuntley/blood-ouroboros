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


def _escape_keshava_str(s):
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


def _escape_parles_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '%':
            out.append('%%')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif c == '\0':
            out.append('\\0')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported Parles control byte 0x{o:02x}')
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


def emit_keshava(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Keshava Likha wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'Aarambha\n'
        'Likha("' + _escape_keshava_str(left) + D + _escape_keshava_str(right) + '")\n'
        'Samaapti\n'
    )
    return _make_source(raw, prog, 'keshava87032')


def emit_parles(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Parles print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '\\main [argv argc -> print "' + _escape_parles_str(left) + D + _escape_parles_str(right) + '"; 0]\n'
    return _make_source(raw, prog, 'parles87032')


wrap = {
    'keshava87032': emit_keshava,
    'parles87032': emit_parles,
}


# --- Positive controls & negative checks ---

_KESHAVA_CTRL_1 = """\
Aarambha
Sankhya age = 20
Paatha name = "Vivek"
Likha(name)
Yadi(age >= 18){
    Likha("Adult")
}
Anyathaa{
    Likha("Minor")
}
Samaapti
"""

_KESHAVA_CTRL_2 = """\
Aarambha
Kriyaa fact(n) {
    Yadi (n <= 1) {
        Pratyaagaccha 1
    }
    Pratyaagaccha n * fact(n - 1)
}
Sankhya f = fact(6)
Satyam ok = f == 720
Yadi (ok) {
    Likha(f + (17 % 5))
} Anyathaa {
    Likha("bad")
}
Samaapti
"""

_KESHAVA_CTRL_3 = """\
Aarambha
# Sum numbers 1..10
Sankhya i = 1
Sankhya total = 0
Yaavat (i <= 10) {
    total = total + i
    i = i + 1
}
Likha(total)
Likha(total / 5)
Samaapti
"""

_KESHAVA_CTRL_4 = """\
Aarambha
Kriyaa quad(a, b, c) {
    Pratyaagaccha a * b - c
}
Satyam flag = Asatya
Yadi (flag) {
    Likha("no")
} Anyathaa {
    Likha(quad(-3, 4, -20))
}
Likha("line1\\t\\"ok\\"\\nline2")
Samaapti
"""

_PARLES_CTRL_1 = """\
\\fact [n -> if = n 0 [1] [* n fact - n 1]];
\\fib [n -> if < n 2 [n] [+ fib - n 1 fib - n 2]];
\\main [argv argc ->
    print "fact(6)=%d fib(10)=%d arg0=%s" fact 6 fib 10 argv.at 0;
    0]
"""

_PARLES_CTRL_2 = """\
#type even : (A i64 -> A bool);
\\odd [n -> if = n 0 [#f] [even - n 1]];
\\even [n -> if = n 0 [#t] [odd - n 1]];
\\main [argv argc ->
    \\r \\q /% 17 5;
    \\p ((1 |+ 2) |* (3 |+ 4));
    if even 10 [print "even q=%d r=%d p=%d" q r p] [print "odd"];
    0]
"""

_PARLES_CTRL_3 = """\
\\twice [f : (A -> A) -> f f];
\\inc [+ 1];
\\nums #[10 20 30];
\\main [argv argc ->
    \\x 200 : u8;
    \\y + x 55;
    \\fv \\ok str-f64 "6.25";
    if ok [print "u8=%d len=%d at1=%d f=%.2f t=%d" y nums.length nums.at 1 fv twice [inc] 40] [print "err"];
    0]
"""

_PARLES_CTRL_4 = """\
\\greeting "%s, %s!" "hello" "world";
\\main [argv argc ->
    print "%s | hex=%#x | pct=%%" greeting 255;
    print "a\\tb\\n\\"c\\"\\\\d";
    0]
"""


SPECS = {
    'keshava87032': (
        'Keshava',
        'Hindi/Sanskrit-keyword procedural language (Aarambha/Samaapti, Sankhya/Paatha/Satyam, Likha, Yadi/Anyathaa, Yaavat, Kriyaa/Pratyaagaccha) / CPython WASI',
        'https://github.com/mvp0354-ctrl/Keshava',
        [
            (_KESHAVA_CTRL_1, 'Vivek\nAdult\n'),
            (_KESHAVA_CTRL_2, '722\n'),
            (_KESHAVA_CTRL_3, '55\n11\n'),
            (_KESHAVA_CTRL_4, '8\nline1\t"ok"\nline2\n'),
        ],
        [
            'Likha("missing envelope")\n',
            'Aarambha\nPunah(i = 0) {}\nSamaapti\n',
            'Aarambha\nSankhya x = "abc"\nSamaapti\n',
        ],
    ),
    'parles87032': (
        'Parles',
        'Concatenative row-polymorphic paren-less Lisp (;/|/., \\ bindings, [...]/#type recursion, i8..u64/f32/f64, printf strings, main) / CPython WASI',
        'https://github.com/gliese1337/Parles',
        [
            (_PARLES_CTRL_1, 'fact(6)=720 fib(10)=55 arg0=parles\n'),
            (_PARLES_CTRL_2, 'even q=3 r=2 p=21\n'),
            (_PARLES_CTRL_3, 'u8=255 len=3 at1=20 f=6.25 t=42\n'),
            (_PARLES_CTRL_4, 'hello, world! | hex=0xff | pct=%\na\tb\n"c"\\d\n'),
        ],
        [
            'print "early";\n\\main [argv argc -> 0]\n',
            '\\main [argv argc -> \\y 300 : u8; 0]\n',
            '\\main [argv argc -> {\\s "hi"; print s}; print s; 0]\n',
            '\\main [argv argc -> print "\\q"; 0]\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87032a.py', k], tests, ref)

"""Builder module for Wave 830 Lane 14 (exp83014): cobracoral."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_single(s):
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


def _escape_double(s):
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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_cobracoral(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cobracoral escrever wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'escrever("' + _escape_double(left) + D + _escape_double(right) + '")\n'
    return _make_source(raw, prog, 'cobracoral83014')


labels = {
    'cobracoral83014': [
        'cobracoral',
        'Portugol-style educational language (var/=/pi/verdadeiro/falso/arithmetic/8 logic ops/lists/escrever) / QuickJS',
    ],
}

wrap = {
    'cobracoral83014': emit_cobracoral,
}

bad = {
    'cobracoral83014': [
        '',
        'escrever("unterminated)',
        'var x = 10\nescrever(x dividido 0)',
        'escrever(variavel_inexistente)',
        'var lst = [1, 2]\nlst.remover(5)',
    ],
}


_COBRA_CTRL1 = """\
# Teste de variaveis, aritmetica e logica
var a = 2 mais 3 vezes 4
var b = (a menos 5) elevado 2
var c = 16 rad 4
var p = (1 xou 0) e (0 ne 1)
var q = (0 => 1) ou (1 <=> 1)
var r = (1 nou 0) xnou (10 ~= 10)
escrever(a, ":", b, ":", c, ":", p, ":", q, ":", r)
"""

_COBRA_CTRL2 = """\
var lst = [0, 1]
lst.adicionar(2)
lst.adicionar(9)
lst.remover(1)
var tam = tamanho(lst)
var s = "abc"
escrever(lst, " tam=", tam, " s=", tamanho(s), " num=", E_um_numero(tam), "/", E_um_numero(s))
"""

_COBRA_CTRL3 = """\
var msg = escrever_ret("oi")
var q = 21 dividido 3
var r = 17 resto 5
var ok = 2.5 < pi e 10 >= 10
escrever(msg + "!" + q + ":" + r + ":" + ok)
"""


def register(reg):
    reg(
        'cobracoral83014',
        'qjs',
        ['--std', '--script', '/tools/exp83014a_cobracoral83014.js'],
        [
            (_COBRA_CTRL1, '14:81:2:verdadeiro:verdadeiro:verdadeiro\n'),
            (_COBRA_CTRL2, '[0, 2, 9] tam=3 s=3 num=verdadeiro/falso\n'),
            (_COBRA_CTRL3, 'oi\noi!7:2:verdadeiro\n'),
            (emit_cobracoral('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        'https://github.com/KaiXtr/cobracoral',
    )

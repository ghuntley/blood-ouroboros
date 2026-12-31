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


def _escape_kwenda(s):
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
        + "'));\n"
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


def emit_kwenda(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kwenda wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'kazi kuu() {\n    andika("' + _escape_kwenda(left) + D + _escape_kwenda(right) + '")\n}\n'
    return _make_source(raw, prog, 'kwenda90013')


wrap = {'kwenda90013': emit_kwenda}


_KWENDA_CTRL_1 = """\
# Recursion, conditionals, constants, and string/bitwise builtins
thabiti namba BASE = 2

kazi fib(namba n) namba {
    kama n < 2 {
        rudisha n
    }
    rudisha fib(n - 1) + fib(n - 2)
}

kazi kuu() {
    maneno jina = "  Habari Dunia  "
    maneno safi = badilisha(ondoa_nafasi(jina), "Dunia", "Kwenda")
    andika(herufi_kubwa(safi), fib(10), tweza_modulo(BASE, 10, 1000))
    andika(na_kidogo(12, 10), au_kidogo(12, 10), ama_kidogo(12, 10))
}
"""

_KWENDA_CTRL_2 = """\
// Loops (wakati, kwa, vunja, endelea) and switch/case
kazi kuu() {
    namba jumla = 0
    kwa namba i = 1; i <= 10; i = i + 1 {
        kama modulo(i, 2) == 0 {
            endelea
        }
        kama i > 7 {
            vunja
        }
        jumla = jumla + i
    }

    maneno hali = "UNKNOWN"
    swichi jumla {
        ikiwa 16 {
            hali = "SAWA"
        }
        kawaida {
            hali = "TOFAUTI"
        }
    }
    andika("jumla=", jumla, hali)
}
"""

_KWENDA_CTRL_3 = """\
# Arrays, spread, slicing, list comprehension, and dictionaries
kazi kuu() {
    orodha namba a = [1, 2]
    orodha namba b = [3, 4, 5]
    orodha namba c = [0, ...a, ...b]
    ongeza(c, 6)
    orodha namba evens = [x * x kwa x katika c[1:6] kama modulo(x, 2) == 0]
    kamusi msingi = {"jina": "Amina", "umri": 20}
    kamusi ziada = {"mji": "Arusha", "umri": 25}
    kamusi wasifu = {...msingi, ...ziada}
    andika(urefu_orodha(c), evens, wasifu["jina"], wasifu["umri"], wasifu["mji"])
}
"""

_KWENDA_CTRL_4 = """\
# Classes, inheritance, hii, and jaribu/shika/tupa error handling
darasa Kiumbe {
    maneno jina
    kazi unda(maneno j) {
        hii.jina = j
    }
    kazi salamu() maneno {
        rudisha unganisha("Mambo, ", hii.jina)
    }
}

darasa Mtu : Kiumbe {
    namba umri
    kazi unda(maneno j, namba u) {
        hii.jina = j
        hii.umri = u
    }
}

kazi kuu() {
    Mtu m = unda Mtu("Juma", 30)
    maneno ujumbe = ""
    jaribu {
        kama m["umri"] > 20 {
            tupa "TAYARI"
        }
    } shika (kosa) {
        ujumbe = kosa
    }
    andika(m.salamu(), m.umri, ujumbe)
}
"""

SPECS = {
    'kwenda90013': (
        'kwenda',
        'Kwenda Swahili-keyword imperative/OOP language (kazi/kuu, namba/maneno/boolean/orodha/kamusi/thabiti, kama/sivyo, wakati/kwa/vunja/endelea, swichi/ikiwa/kawaida, darasa/unda/hii, jaribu/shika, andika, math/bitwise/string builtins) / CPython WASI',
        'https://github.com/limo39/kwenda',
        [
            (_KWENDA_CTRL_1, 'HABARI KWENDA 55 24\n8 14 6\n'),
            (_KWENDA_CTRL_2, 'jumla= 16 SAWA\n'),
            (_KWENDA_CTRL_3, '7 [4, 16] Amina 25 Arusha\n'),
            (_KWENDA_CTRL_4, 'Mambo, Juma 30 TAYARI\n'),
        ],
        [
            'kazi kuu() {\n    thabiti namba X = 5\n    X = 6\n}\n',
            'kazi kuu() {\n    namba x = 1 / 0\n}\n',
            'kazi kuu() {\n    andika(haijulikani)\n}\n',
            'kazi kuu() {\n    tupa "kosa"\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90013a.py', k], tests, ref)

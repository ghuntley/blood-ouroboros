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


def _pct_encode_safe(s):
    out = []
    for c in s:
        o = ord(c)
        if c in '%\\"\n\r\t' or o < 32 or o == 127:
            out.append('%%%02X' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_banglacode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BanglaCode wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = []
    if left:
        parts.append('uri_ongsho_decode("' + _pct_encode_safe(left) + '")')
    parts.append('"' + D + '"')
    if right:
        parts.append('uri_ongsho_decode("' + _pct_encode_safe(right) + '")')
    prog = 'dekho(' + ' + '.join(parts) + ');\n'
    return _make_source(raw, prog, 'bangla92055')


wrap = {
    'bangla92055': emit_banglacode,
}


_BANGLA_CTRL_1 = """\
// Variables, constants, globals, recursion, and loops
bishwo ver = "v1";
sthir LIMIT = 6;

kaj factorial(n) {
    jodi (n <= 1) {
        ferao 1;
    }
    ferao n * factorial(n - 1);
}

kaj setVer() {
    ver = "v2";
}

setVer();
dekho("fact:", factorial(5));

dhoro nums = [];
ghuriye (dhoro i = 0; i < 8; i = i + 1) {
    jodi (i == 3) { chharo; }
    jodi (i == LIMIT) { thamo; }
    dhokao(nums, lipi(i));
}
dekho("loop:", joro(nums, " "));
dekho("global:", ver);
"""

_BANGLA_CTRL_2 = """\
/* OOP classes, closures, and arrow functions */
sreni Person {
    shuru(naam, boyosh) {
        ei.naam = naam;
        ei.boyosh = boyosh;
    }

    kaj info() {
        ferao ei.naam + ": " + ei.boyosh;
    }
}

kaj makeCounter() {
    dhoro count = 0;
    ferao kaj() {
        count = count + 1;
        ferao count;
    };
}

dhoro p = notun Person("Rahim", 15);
dekho(p.info());

dhoro c = makeCounter();
dekho("cnt:", c(), c(), c());

dhoro dbl = x => x * 2;
dhoro add = (a, b) => a + b;
dekho("math:", dbl(7), add(11, 8));
dekho("inst:", p instanceof Person);
"""

_BANGLA_CTRL_3 = """\
// Error handling, destructuring, logic keywords, do-while
chesta {
    felo "boom";
} dhoro_bhul (err) {
    dekho("caught:", err);
} shesh {
    dekho("finally: done");
}

dhoro [a, b] = [10, 20];
dhoro {name, age} = {name: "Ankan", age: 25};
dekho("destruct:", a, b, name, age);

dhoro ok = sotti ebong (na mittha);
dhoro nope = mittha ba khali;
dhoro n = 0;
do {
    n++;
} jotokkhon (n < 3);
dekho("logic:", ok, nope == sotti, n);
"""

_BANGLA_CTRL_4 = """\
// Builtins: array, string, math, JSON, URI, map delete/in
dhoro arr = [3, 1, 2];
dhoro sorted = saja(arr);
dhokao(sorted, 4);
dhoro joined = joro(sorted, "-");
dhoro popped = berKoro(sorted);
dhoro rev = ulto(sorted);

dhoro msg = bodlo(boroHater("hello world"), "WORLD", "BANGLA");
dhoro mp = {"k": 7, "drop": 9};
delete mp.drop;
dhoro dec = uri_ongsho_decode("A%20B%22C");

dekho("arr:", joined + "|pop=" + popped + "|rev=" + lipi(rev) + "|sorted=" + lipi(sorted));
dekho("str:", msg + "|len=" + dorghyo(msg));
dekho("num:", borgomul(81), ghat(2, 6) + "|json=" + json_banao(mp) + "|has=" + lipi("drop" in mp));
dekho("dec:", dec);
"""


SPECS = {
    'bangla92055': (
        'BanglaCode',
        'BanglaCode Bengali/Banglish-keyword imperative/OOP/functional language (dhoro/sthir/bishwo, kaj/ferao, jodi/nahole, jotokkhon/do/ghuriye/of/thamo/chharo, sreni/shuru/notun/ei, chesta/dhoro_bhul/shesh/felo, arrow fns =>, destructuring, dekho, uri_ongsho_decode) / CPython WASI',
        'https://github.com/nexoral/BanglaCode',
        [
            (
                _BANGLA_CTRL_1,
                'fact: 120\n'
                'loop: 0 1 2 4 5\n'
                'global: v2\n',
            ),
            (
                _BANGLA_CTRL_2,
                'Rahim: 15\n'
                'cnt: 1 2 3\n'
                'math: 14 19\n'
                'inst: sotti\n',
            ),
            (
                _BANGLA_CTRL_3,
                'caught: boom\n'
                'finally: done\n'
                'destruct: 10 20 Ankan 25\n'
                'logic: sotti mittha 3\n',
            ),
            (
                _BANGLA_CTRL_4,
                'arr: 1-2-3-4|pop=4|rev=[3, 2, 1]|sorted=[1, 2, 3]\n'
                'str: HELLO BANGLA|len=12\n'
                'num: 9 64|json={"k":7}|has=mittha\n'
                'dec: A B"C\n',
            ),
        ],
        [
            'sthir PI = 3;\nPI = 4;\ndekho(PI);\n',
            'dekho(ojan_var);\n',
            'dhoro x = 10 / 0;\ndekho(x);\n',
            'felo "fatal";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = labels
tools = {'exp92055a.py': ['lang_banglacode.py']}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92055a.py', k], tests, ref)

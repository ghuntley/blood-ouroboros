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


def _encode_vibrato_melody(s):
    if not s:
        return ''
    parts = []
    buf = []
    codes = []

    def flush_buf():
        if buf:
            parts.append('"' + ''.join(buf) + '"')
            buf.clear()

    def flush_codes():
        if codes:
            parts.append('[' + ','.join(f'from_ascii({c})' for c in codes) + ']')
            codes.clear()

    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch not in ('"', '\\'):
            flush_codes()
            buf.append(ch)
        else:
            flush_buf()
            codes.append(o)
    flush_buf()
    flush_codes()
    return '<|>'.join(parts)


def emit_vibrato(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vibrato wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    chunks = []
    le = _encode_vibrato_melody(left)
    if le:
        chunks.append(le)
    chunks.append('"' + D + '"')
    re_ = _encode_vibrato_melody(right)
    if re_:
        chunks.append(re_)
    expr = '<|>'.join(chunks)
    prog = 'moderato(){\n|>(' + expr + ')|\n}\n'
    return _make_source(raw, prog, 'vibrato92051')


def emit_rottent(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_esc = left.replace('"', '"#34}"')
    right_esc = right.replace('"', '"#34}"')
    prog = '"' + left_esc + D + right_esc + '"'
    return _make_source(raw, prog, 'rottent92051')


wrap = {
    'vibrato92051': emit_vibrato,
    'rottent92051': emit_rottent,
}


_VIBRATO_CTRL_1 = """\
-- Single-line rest comment
~ Beat-level single-line rest
**/ Multi-line rest
spanning two lines /**
moderato() {
    acc: quarter <-> 0|
    loop i: quarter {
        if (i mod 2 = 0) {
            >>
        }
        if (i > 7) {
            |]
        }
        acc <-> acc + i|
    } in (1, 12, 1)
    |>(acc)|

    n: quarter <-> 3|
    loop (n > 0) {
        |>(n, n ^ 2)|
        n&|
    }
    n#|
    |>(n, (2 + 3) * 4 - 6 / 2)|
}
"""

_VIBRATO_CTRL_2 = """\
track bump(x: quarter, y_ref: >quarter): quarter {
    y_ref <-> y_ref + x * 2|
    y_ref + 1 ||
}

track bump(x: quarter): quarter {
    x * 10 ||
}

track announce(tag: Melody<half>) {
    |>(tag)|
    ||
}

moderato() {
    a: quarter <-> 5|
    b: quarter <-> 10|
    r1: quarter <-> play bump with (a, b)|
    r2: quarter <-> play bump with (4)|
    play announce with ("track-done")|
    ptr: sample<quarter> <-> new quarter(7)|
    if (ptr /= TT) {
        |>(ptr!, a, b, r1, r2)|
    }
    ptr! <-> 99|
    |>(ptr!)|
    free ptr|
}
"""

_VIBRATO_CTRL_3 = """\
chord Sol {
    x: 64th,
    y: half,
    z: half
}

legato NoteVal {
    num: quarter,
    sym: half
}

moderato() {
    s: Sol <-> Sol(3.5, 'c', 'Z')|
    |>(s.x, s.y, s.z)|
    |>(to_ascii('A'), from_ascii(66))|

    arr: Melody<quarter> <-> [10, 20, 30]|
    brr: Melody<quarter> <-> Melody<quarter>(2)|
    crr: Melody<quarter> <-> arr <|> brr|
    crr[3] <-> 77|
    |>(length crr, crr[0], crr[3])|

    lv: NoteVal <-> 123|
    |>(from_legato(lv))|
    lv <-> 'Q'|
    |>(from_legato(lv))|

    arp: Arpeggio<quarter> <-> {
        "alpha" -> 11|
        "beta" -> 22|
    }|
    arp <~> ("gamma", 33)|
    |>(arp["alpha"], arp["beta"], arp["gamma"])|
}
"""

_VIBRATO_CTRL_4 = """\
moderato() {
    ra: quarter <-> 1|
    loop ra: quarter {
        |>(ra)|
    } in (3)
    |>(ra)|

    {
        ra: quarter <-> 42|
        |>(ra)|
    }
    |>(ra)|

    e: eighth <-> 100000000000|
    f: 32th <-> 1.5|
    g: 64th <-> 2.25|
    ok: whole <-> (not min) and ((10 >= 10) and (5 /= 6)) or min|
    |>(e, -5, f + g, ok)|
}
"""


_ROTTENT_CTRL_1 = """\
' Counter loop, decrement, and scratch cell cleanup
#10 ( %! #1- %^ ", " )#0: "."
#10}
"""

_ROTTENT_CTRL_2 = """\
' Variables, linked array storage, and arithmetic
#444 #UwU=:
#123 #UwU=. +! " "
#0 #arr_ #11, #22, #33,
#arr= #1+%.!" " #1+%.!" " #1+.!
#10}
"""

_ROTTENT_CTRL_3 = """\
' Macros, local variable forgetting, and negation
#HI@ "hell"#!" world" ;
#minus@ #x_ ##x=.- ;
#HI$ " | "
#123 #minus$ !
#10}
"""

_ROTTENT_CTRL_4 = """\
' Conditional branches and comparisons
#1 #TRUE=:
#7 #A=:
#12 #B=:
#TRUE=. [ "yes" | "no" ] ":"
#A=.#B=.- <[ "A<B" | "A>=B" ] ":"
#B=.#A=.- >[ "B>A" | "B<=A" ]
#10}
"""


SPECS = {
    'vibrato92051': (
        'vibrato-programming-language',
        'Vibrato music-theory imperative language (moderato, whole/half/quarter/eighth/32th/64th/Melody/sample/chord/legato/Arpeggio, <->, |, if/else, loop...in, loop(), |]/>>, track/play, to_ascii/from_ascii, |> stdout) / CPython WASI',
        'https://github.com/vibrato-team/vibrato-programming-language',
        [
            (
                _VIBRATO_CTRL_1,
                '16\n3 9\n2 4\n1 1\n1 17\n',
            ),
            (
                _VIBRATO_CTRL_2,
                'track-done\n7 5 20 21 40\n99\n',
            ),
            (
                _VIBRATO_CTRL_3,
                '3.5 c Z\n65 B\n5 10 77\nquarter\nhalf\n11 22 33\n',
            ),
            (
                _VIBRATO_CTRL_4,
                '0\n1\n2\n1\n42\n1\n100000000000 -5 3.75 maj\n',
            ),
        ],
        [
            'moderato() { x: quarter <-> 1 / 0| |>(x)| }\n',
            'moderato() { p: sample<quarter> <-> new quarter(1)| free p| |>(p!)| }\n',
            'track f() { || }\n',
        ],
    ),
    'rottent92051': (
        'rottent',
        'Rottent Mouse-inspired stack and linked-storage esolang (\' comments, #/0-9/a-z literals & names, _/=/,/./: storage, @/;/$ macros, %/+/-/*///>/<, [/|/], (/^/), "..." strings, {/}/?/! I/O) / CPython WASI',
        'https://github.com/origedit/rottent',
        [
            (_ROTTENT_CTRL_1, '10, 9, 8, 7, 6, 5, 4, 3, 2, 1.\n'),
            (_ROTTENT_CTRL_2, '567 11 22 33\n'),
            (_ROTTENT_CTRL_3, 'hell0 world | -123\n'),
            (_ROTTENT_CTRL_4, 'yes:A<B:B>A\n'),
        ],
        [
            '#10 #0 / !',
            '#missing$',
            '#1 [ "unclosed"',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92051a.py', k], tests, ref)

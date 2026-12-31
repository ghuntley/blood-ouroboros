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


def emit_loli(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'Awake\nSay "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nSleep\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_whimsyx(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'The sun rises over quiet hills.\n'
        'The stars whisper "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'The echo fades, end.\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_glucosepp(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'o("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_dinosaur(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '>"' + _escape_c_double(left) + D + _escape_c_double(right) + '":0\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'loli80001': [
        'Loli',
        'Loli school-bag esolang (Awake/Sleep, Put/Take out school bag weights, Say/Clearly show/Call, Keep loops, Go to home) / QuickJS WASI',
    ],
    'whimsyx80001': [
        'Whimsyx',
        'Whimsyx poetic planet-variable esolang (The sun rises/The echo fades, remembers/forgets, Time dances while, The clouds weep if, poetic math) / QuickJS WASI',
    ],
    'glucosepp80001': [
        'Glucose++',
        'Glucose++ parenthesized scripting esolang (d/s/g/dl, rli/mli/pus/pop with => scope chains, w/r/i/>! loops and branches, gc/asws/o) / QuickJS WASI',
    ],
    'dinosaur80001': [
        'DinoSAUR',
        'DinoSAUR prefix LISP-like golfing esolang (?/+/-/*///%/^/@ stack & variable ops, >/</=/!/; conditionals and while-ified loops, > print, : halt) / QuickJS WASI',
    ],
}

wrap = {
    'loli80001': emit_loli,
    'whimsyx80001': emit_whimsyx,
    'glucosepp80001': emit_glucosepp,
    'dinosaur80001': emit_dinosaur,
}

tests = {
    'loli80001': [
        (
            'Awake\n'
            'Put chocolate into school bag\n'
            'Take out chocolate from school bag\n'
            'Put ca into school bag\n'
            'Take out ca from school bag\n'
            'Say "w="\n'
            'Clearly show chocolate\n'
            'Call ca\n'
            'Sleep\n',
            'w=57\n',
        ),
        (
            'Awake\n'
            'Put b into school bag\n'
            'Take out b from school bag\n'
            'Put c into school bag\n'
            'Take out c from school bag\n'
            'Add b and c together into n\n'
            'Put zero into school bag\n'
            'Take out zero from school bag\n'
            'Drop zero from zero\n'
            'Keep n\n'
            '\tAdd n to zero\n'
            '\tDrop 1 from n\n'
            'Clearly show zero\n'
            'Eat n\n'
            'Go to school\n'
            'Go to home\n'
            'Sleep\n',
            '6',
        ),
        (
            'Awake\n'
            'Put b into school bag\n'
            'Take out b from school bag\n'
            'Add 2 to b\n'
            'Put c into school bag\n'
            'Take out c from school bag\n'
            'Add 2 to c\n'
            'Put acc into school bag\n'
            'Take out acc from school bag\n'
            'Drop acc from acc\n'
            'Put tmp into school bag\n'
            'Take out tmp from school bag\n'
            'Keep b\n'
            '\tReplace tmp with c\n'
            '\tKeep tmp\n'
            '\t\tAdd 1 to acc\n'
            '\t\tDrop 1 from tmp\n'
            '\tDrop 1 from b\n'
            'Say "prod="\n'
            'Clearly speak acc\n'
            'Sleep\n',
            'prod=12',
        ),
    ],
    'whimsyx80001': [
        (
            'The sun rises over quiet hills.\n'
            'Mars remembers 7\n'
            'Venus remembers Mountains rise near What Mars recalls and 5\n'
            'Jupiter remembers Rivers carve valleys near 3 and What Venus recalls\n'
            'Saturn remembers Lightning strikes What Jupiter recalls times near 4\n'
            'The stars whisper Saturn\n'
            'The echo fades, end.\n',
            '36',
        ),
        (
            'The sun rises in pale dawn.\n'
            'Mercury remembers 10\n'
            'Earth forgets Mercury\n'
            'The clouds weep if Shadows stretch long, further than Earth but closer than 15\n'
            ' The stars whisper "low"\n'
            'But the sun smiles and the clouds weep if Mirrors reflect Earth and 10\n'
            ' The stars whisper "ten"\n'
            'But the sun smiles\n'
            ' The stars whisper "other"\n'
            'The echo fades into mist.\n',
            'ten',
        ),
        (
            'The sun rises at sea.\n'
            'Neptune remembers 1\n'
            'Uranus remembers 0\n'
            'Time dances while 6:\n'
            ' The clouds weep if Shadows stretch long, further than Neptune but closer than 4:\n'
            '  The tide returns\n'
            ' Uranus remembers Mountains rise near Uranus and Neptune\n'
            ' Neptune remembers Mountains rise near Neptune and 1\n'
            'The stars whisper Uranus\n'
            'The echo fades at last.\n',
            '10',
        ),
    ],
    'glucosepp80001': [
        (
            'd(acc)(0)\n'
            'd(k)(1)\n'
            'w((g(k))<=(5))>{\n'
            '  s(acc)((g(acc))+(g(k)))\n'
            '  s(k)((g(k))+(1))\n'
            '}\n'
            'o("sum=")\n'
            'o(g(acc))\n',
            'sum=15',
        ),
        (
            'dl(arr)((10, (20, 30), 40))\n'
            'g(arr) => rli(1) => mli(1)(99)\n'
            'g(arr) => pus(50)\n'
            'd(last)(g(arr) => pop)\n'
            'o(g(arr) => rli(1) => rli(1))\n'
            'o(":")\n'
            'o(g(last))\n',
            '99:50',
        ),
        (
            'd(x)(3)\n'
            'd(msg)("ab")\n'
            'r(2)>{\n'
            '  r{d(x)(999)}(0)\n'
            '  r{s(msg)(asws(g(msg))("c"))}(1)\n'
            '}\n'
            'i((g(x))=(3))>{\n'
            '  o(gc(g(msg))(2))\n'
            '  o(g(msg))\n'
            '}>!{\n'
            '  o("fail")\n'
            '}\n',
            'cabcc',
        ),
    ],
    'dinosaur80001': [
        (
            '?i1?s0!<i6[?s+si+i]>s:0\n',
            '15',
        ),
        (
            ',5,7.a.b?c*+ab2!%c3[>"div3"];[>"other"]:0\n',
            'div3',
        ),
        (
            '?n4^n@n+n*n-n=n9[>"ok=">n];[>"bad"]:0\n',
            'ok=9',
        ),
    ],
}

bad = {
    'loli80001': 'Awake\nPut apple into school bag\nClearly show apple\nSleep\n',
    'whimsyx80001': 'The sun rises.\nPlutonium remembers 5\nThe echo fades.\n',
    'glucosepp80001': 'o(g(missing_var))\n',
    'dinosaur80001': '>missing_var:0\n',
}


def register(reg):
    reg(
        'loli80001',
        'qjs',
        ['--std', '--script', '/tools/exp80001a_loli80001.js'],
        tests['loli80001'],
        'https://esolangs.org/wiki/Loli',
    )
    reg(
        'whimsyx80001',
        'qjs',
        ['--std', '--script', '/tools/exp80001a_whimsyx80001.js'],
        tests['whimsyx80001'],
        'https://esolangs.org/wiki/Whimsyx',
    )
    reg(
        'glucosepp80001',
        'qjs',
        ['--std', '--script', '/tools/exp80001a_glucosepp80001.js'],
        tests['glucosepp80001'],
        'https://esolangs.org/wiki/Glucose%2B%2B',
    )
    reg(
        'dinosaur80001',
        'qjs',
        ['--std', '--script', '/tools/exp80001a_dinosaur80001.js'],
        tests['dinosaur80001'],
        'https://esolangs.org/wiki/DinoSAUR',
    )

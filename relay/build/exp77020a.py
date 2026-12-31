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
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def emit_convex(raw):
    assert raw.count(D) == 1 and raw.isascii()
    prog = '"' + raw.replace('\\', '\\\\').replace('"', '\\"') + '"'
    res = Source(prog)
    res.raw = raw
    return res


def emit_grammar(raw):
    assert raw.count(D) == 1 and raw.isascii()
    esc = raw.replace('\\', '\\\\').replace('"', '\\"')
    prog = 'stdout = char+\n."' + esc + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def _escape_renc_str(s):
    return (
        s.replace('^', '^^')
        .replace('"', '^"')
        .replace('\n', '^/')
        .replace('\r', '^M')
        .replace('\t', '^-')
    )


def emit_renc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('prin "' + _escape_renc_str(left) + '"')
    parts.append('prin --{' + D + '}--')
    if right:
        parts.append('prin "' + _escape_renc_str(right) + '"')
    prog = '\n'.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def _emit_oorexx_text(text):
    cmds = []
    lines = text.split('\n')
    for idx, seg in enumerate(lines):
        has_nl = idx < len(lines) - 1
        if not seg:
            if has_nl:
                cmds.append("say ''")
            continue
        for j in range(0, len(seg), 8192):
            chunk = seg[j:j + 8192].replace("'", "''")
            is_end = (j + 8192 >= len(seg))
            if is_end and has_nl:
                cmds.append("say '" + chunk + "'")
            else:
                cmds.append("call charout ,'" + chunk + "'")
    return cmds


def emit_oorexx(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = _emit_oorexx_text(left)
    cmds.append("call charout ,'" + D + "'")
    cmds.extend(_emit_oorexx_text(right))
    prog = '\n'.join(cmds) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'convex77020': [
        'Convex',
        'Stack-based golfing esolang based on GolfScript/CJam with implicit stdin, regex operators, blocks, and arrays / QuickJS WASI',
    ],
    'grammar77020': [
        'Grammar',
        'BNF-like string-rewriting esolang (pattern rules, captures, char/stdin/stdout) / QuickJS WASI',
    ],
    'renc77020': [
        'Ren-C',
        'Revolt/Ren-C (Rebol 3 derivative) with tied $words, braced/quoted strings, blocks, and functions / QuickJS WASI',
    ],
    'oorexx77020': [
        'Object Rexx',
        'Object-oriented REXX (ooRexx) with ::class/::method directives, ~ message sends, expose, use arg, and charout/say / QuickJS WASI',
    ],
}

wrap = {
    'convex77020': emit_convex,
    'grammar77020': emit_grammar,
    'renc77020': emit_renc,
    'oorexx77020': emit_oorexx,
}

tests = {
    'convex77020': [
        ('"Hello, World!', 'Hello, World!'),
        ('[1 2 3 4] {2*} % S *', '2 4 6 8'),
        ('"foo-12-bar-34" "\\d+" e& "," *', '12,34'),
    ],
    'grammar77020': [
        ('stdout = char+\n."Hello, world!"\n', 'Hello, world!'),
        ("pair ? ? = 'x {('a|'b)} {('c|'d)}\nstdout = char+\n.pair 'x 'b 'd\n", 'bd'),
        (
            'program ? 0 data ? = program 0 {(0|1)*} data (0|1) {(0|1)*}\n'
            'program ? 1 0 data 1 ? 0 = program 1 0 {(0|1)*} data 1 {(0|1)*}\n'
            'program ? 1 1 data 1 ? 1 = program 1 1 {(0|1)*} data 1 {(0|1)*}\n'
            'program ? 1 0 data ? = program 1 0 {(0|1)*} data 0 {(0|1)*}\n'
            'program ? 1 1 data ? = program 1 1 {(0|1)*} data 0 {(0|1)*}\n'
            "out 'O 'K = program 0 0 0 data\n"
            'stdout = out char+\n'
            '.program 0 0 0 data 1 0 1\n',
            'OK',
        ),
    ],
    'renc77020': [
        ('x: 1020\nneg: get $negate\nprint [x + (2 * neg 358)]\n', '304\n'),
        ('REBOL []\nf: func [n] [either n <= 1 [1] [n * f (n - 1)]]\nprint spaced ["fact5:" f 5]\n', 'fact5: 120\n'),
        ('s: copy {hi}\nrepeat i 3 [append s rejoin ["-" i]]\nprin s\n', 'hi-1-2-3'),
    ],
    'oorexx77020': [
        (
            'c = .Counter~new(10)\n'
            'c~~inc(5)~~inc(3)\n'
            'say c~value\n'
            '::class Counter\n'
            '::method init\n'
            '  expose n\n'
            '  use arg n\n'
            '::method inc\n'
            '  expose n\n'
            '  use arg d\n'
            '  n = n + d\n'
            '::method value\n'
            '  expose n\n'
            '  return n\n',
            '18\n',
        ),
        ("call charout ,'ab' || '2d'x || 'cd'\nsay ''\n", 'ab-cd\n'),
        (
            "s = 0\n"
            "do i = 1 to 5\n"
            "  if i // 2 = 1 then s = s + i\n"
            "end\n"
            "say 'oddsum=' || s || ':' || 'rexx'~reverse~upper\n",
            'oddsum=9:XXER\n',
        ),
    ],
}

bad = {
    'convex77020': '6 {7*',
    'grammar77020': 'stdout = ""\n.x\n',
    'renc77020': 'print [1 +\n',
    'oorexx77020': 'c = .MissingClass~new\n',
}

refs = {
    'convex77020': 'github.com/GamrCorps/Convex',
    'grammar77020': 'esolangs.org/wiki/Grammar',
    'renc77020': 'github.com/metaeducation/ren-c',
    'oorexx77020': 'pldb.io/concepts/object-rexx.html',
}


def register(reg):
    for k in ('convex77020', 'grammar77020', 'renc77020', 'oorexx77020'):
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp77020a_{k}.js'],
            tests[k],
            refs[k],
        )

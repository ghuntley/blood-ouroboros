import re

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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


# 1. BHL
def _esc_bhl(s):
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


def emit_bhl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main() {\n'
        f'  Write("{_esc_bhl(left)}{D}{_esc_bhl(right)}")\n'
        '}\n'
        'main()\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


# 2. Mistake-Lang
def _esc_mistake(s):
    s = s.replace('&', '&amp;')
    s = re.sub(
        r'close',
        lambda m: m.group(0)[:-1] + ('&#69;' if m.group(0)[-1] == 'E' else '&#101;'),
        s,
        flags=re.IGNORECASE,
    )
    return s


def emit_mistake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'?! string {_esc_mistake(left)}{D}{_esc_mistake(right)} close end\n'
    res = Source(prog)
    res.raw = raw
    return res


# 3. ---v (udlr)
def _split_udlr_special(s):
    # Returns list of ('S', chunk) | ('C', code_str) separating ", \n, \r
    out = []
    cur = []
    for ch in s:
        if ch == '"':
            if cur:
                out.append(('S', ''.join(cur)))
                cur = []
            out.append(('C', '34\\'))
        elif ch == '\n':
            if cur:
                out.append(('S', ''.join(cur)))
                cur = []
            out.append(('C', '`'))
        elif ch == '\r':
            if cur:
                out.append(('S', ''.join(cur)))
                cur = []
            out.append(('C', '13\\'))
        else:
            cur.append(ch)
    if cur:
        out.append(('S', ''.join(cur)))
    return out


def emit_udlr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lp = _split_udlr_special(left)
    rp = _split_udlr_special(right)

    left_tail = ''
    if lp and lp[-1][0] == 'S':
        left_tail = lp.pop()[1]
    right_head = ''
    if rp and rp[0][0] == 'S':
        right_head = rp.pop(0)[1]

    parts = []
    for kind, val in lp:
        parts.append(f'"{val}"~' if kind == 'S' else val)
    parts.append(f'"{left_tail}{D}{right_head}"~')
    for kind, val in rp:
        parts.append(f'"{val}"~' if kind == 'S' else val)
    parts.append('!')

    prog = ''.join(parts)
    res = Source(prog)
    res.raw = raw
    return res


# 4. RUM
def _split_rum_special(s):
    out = []
    cur = []
    for ch in s:
        if ch == '"':
            if cur:
                out.append(('S', ''.join(cur)))
                cur = []
            out.append(('C', '[-]34+.[-]'))
        elif ch == '\0':
            if cur:
                out.append(('S', ''.join(cur)))
                cur = []
            out.append(('C', '[-].'))
        else:
            cur.append(ch)
    if cur:
        out.append(('S', ''.join(cur)))
    return out


def emit_rum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lp = _split_rum_special(left)
    rp = _split_rum_special(right)

    left_tail = ''
    if lp and lp[-1][0] == 'S':
        left_tail = lp.pop()[1]
    right_head = ''
    if rp and rp[0][0] == 'S':
        right_head = rp.pop(0)[1]

    parts = []
    for kind, val in lp:
        parts.append(f'"{val}",[.,]' if kind == 'S' else val)
    parts.append(f'"{left_tail}{D}{right_head}",[.,]')
    for kind, val in rp:
        parts.append(f'"{val}",[.,]' if kind == 'S' else val)

    prog = ''.join(parts)
    res = Source(prog)
    res.raw = raw
    return res


# 5. Brain4Ever
def _esc_brain4ever(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def emit_brain4ever(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'"{_esc_brain4ever(left)}{D}{_esc_brain4ever(right)}"'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'bhl79062': ['BHL', 'BIT.GAMES Behaviour Highlevel Language (classes, enums, ref params, multi-return, closures, defer) / QuickJS WASI'],
    'mistakelang79062': ['Mistake-Lang', 'Non-alphabetic-identifier curried functional/OO esolang (variable/is/end, open/close, match, classes, boxes) / QuickJS WASI'],
    'udlr79062': ['---v', 'Astroide 2D stack-based directional esolang (<>^v|, multidirectional strings/numbers, slots, conditionals) / QuickJS WASI'],
    'rum79062': ['RUM', 'bRainfUck iMproved (pbrain procedures, numeric command repetitions, double-quoted input-queue strings) / QuickJS WASI'],
    'brain4ever79062': ['Brain4Ever', 'Branflakes-derived prefix-arg arbitrary-precision tape esolang (blocks, if/while, functions, string print) / QuickJS WASI'],
}

wrap = {
    'bhl79062': emit_bhl,
    'mistakelang79062': emit_mistake,
    'udlr79062': emit_udlr,
    'rum79062': emit_rum,
    'brain4ever79062': emit_brain4ever,
}

tests = {
    'bhl79062': [
        (
            'class Vec { int x\n int y }\n'
            'func int, int SwapAdd(ref int a, int b) {\n'
            '  int prev = a\n'
            '  a = a + b\n'
            '  return prev, a\n'
            '}\n'
            'int p = 10\n'
            'int o, int s = SwapAdd(ref p, 5)\n'
            'Vec v = {x: o, y: s}\n'
            'Trace(v.x)\n'
            'Trace(p)\n',
            '10\n15\n',
        ),
        (
            'enum Status { None = 0, Ready = 2 }\n'
            'func func int(int) makeAdder(int base) {\n'
            '  return func int(int x) { return base + x }\n'
            '}\n'
            'func int(int) add7 = makeAdder(7)\n'
            'int total = 0\n'
            'foreach (int k in [1, 2, 3]) {\n'
            '  total += add7(k)\n'
            '}\n'
            'if (Status.Ready == 2) { Write(total) }\n',
            '27',
        ),
        (
            'func string RunDefer() {\n'
            '  defer { Trace("cleanup") }\n'
            '  Trace("work")\n'
            '  return "done"\n'
            '}\n'
            'Trace(RunDefer())\n',
            'work\ncleanup\ndone\n',
        ),
    ],
    'mistakelang79062': [
        (
            'variable ?1 is 5 end\n'
            'variable *+ is function ?2 ?3 returns + open * ?2 ?3 close 5 close end\n'
            '?! open *+ ?1 3 close end\n',
            '20',
        ),
        (
            'variable # is 5 end\n'
            '?! match # cases\n'
            '  case = 5 @ then string # is 5 :) close close\n'
            '  otherwise string # is not 5 :( close\n'
            'close end\n',
            '# is 5 :)',
        ),
        (
            'variable #++ is class has\n'
            '  variable [#] is 10 end\n'
            '  public variable ++ is function $ returns + [#] $ close end\n'
            'close end\n'
            'variable !1 is new #++ end\n'
            '?! open member ++ of !1 7 close end\n',
            '17',
        ),
    ],
    'udlr79062': [
        (
            '"Hello World!";',
            'Hello World!\n',
        ),
        (
            '6 7+;\n',
            '13\n',
        ),
        (
            '  >4 5+~\n'
            '  ^\n'
            '@>^!\n',
            '9',
        ),
        (
            '5aA2*;"ok"~!',
            '10\nok',
        ),
    ],
    'rum79062': [
        (
            '"Hello, world!",[.,]',
            'Hello, world!',
        ),
        (
            '+(>66+.[-]<)2:[-]10+.',
            'BB\n',
        ),
        (
            '[-]72+.29+.7+..3+.[-]10+.',
            'Hello\n',
        ),
    ],
    'brain4ever79062': [
        (
            '"Hello World!\\n"',
            'Hello World!\n',
        ),
        (
            '65#3+@{1-1>1+1<}1>:',
            '68',
        ),
        (
            'f{10+}5#f2*2\\:10\\":"?{"yes"}{"no"}',
            '11110:yes',
        ),
    ],
}

bad = {
    'bhl79062': 'int x = "not_an_int"\nTrace(x)\n',
    'mistakelang79062': 'variable ?1 is 5 end\nvariable ?1 is 6 end\n',
    'udlr79062': '10V;',
    'rum79062': '++[++',
    'brain4ever79062': '37\\10#:',
}

REFS = {
    'bhl79062': 'github.com/bitdotgames/BHL',
    'mistakelang79062': 'github.com/captainexpo/Mistake-Lang',
    'udlr79062': 'github.com/Astroide/---v',
    'rum79062': 'esolangs.org/wiki/RUM',
    'brain4ever79062': 'esolangs.org/wiki/Brain4Ever',
}


def register(reg):
    for k in ('bhl79062', 'mistakelang79062', 'udlr79062', 'rum79062', 'brain4ever79062'):
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79062a_{k}.js'],
            tests[k],
            REFS[k],
        )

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


def _escape_dq(s):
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


def _emit_kfl_seg(seg):
    parts = seg.split('"')
    out = []
    at_new_cell = True
    for i, part in enumerate(parts):
        if part:
            if not at_new_cell:
                out.append('tanoshi!')
            out.append(f'"{part}"')
            at_new_cell = False
        if i + 1 < len(parts):
            if not at_new_cell:
                out.append('tanoshi!')
            out.append("'34'")
            at_new_cell = False
    return ' '.join(out)


def emit_kfl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    segs = raw.split('\0')
    chunks = ["youkoso '0'"]
    for idx, seg in enumerate(segs):
        if seg:
            chunks.append(
                'tanoshi! '
                + _emit_kfl_seg(seg)
                + " tanoshi! '0' sugoi! uwa~ sugoi! wai~ tanoshi! uwa~ omoshiro! tanoshi! wai~"
            )
        if idx + 1 < len(segs):
            chunks.append("'0' omoshiro!")
    prog = ' '.join(chunks) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_free2edit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    ea = a.replace('\\', '\\\\').replace('>>', '>>p>p><<')
    eb = b.replace('\\', '\\\\').replace('>>', '>>p>p><<')
    if eb.endswith('>'):
        prog = f'<<{ea}{D}{eb[:-1]}>>p>'
    else:
        prog = f'<<{ea}{D}{eb}>>'
    res = Source(prog)
    res.raw = raw
    return res


def emit_alanus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and raw.endswith('\n')
    a, b = raw[:-1].split(D)
    prog = f'print "{_escape_dq(a)}{D}{_escape_dq(b)}"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_marie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and raw.endswith('\n')
    a, b = raw[:-1].split(D)
    prog = f'print("{_escape_dq(a)}{D}{_escape_dq(b)}");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_queso(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1 and raw.endswith('\n')
    a, b = raw[:-1].split(D)
    prog = f"log('{_escape_py_str(a)}{D}{_escape_py_str(b)}')\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'kfl79032': [
        'KemonoFriendsLanguage',
        'Kemono Friends Language (SuGGoi2): tape-based esolang with friends/sandstar calls, tanoshi/sugoi ops, uwa~/wai~ loops, register & EN/KO/JA syntax / QuickJS WASI',
    ],
    'free2edit79032': [
        'Free2Edit',
        '2-char opcode BF-derivative with arithmetic (+/-/m/*//), multi-cell jumps, ws/wz/is/iz control flow, ds..de macros & <<...>> literals / QuickJS WASI',
    ],
    'alanus79032': [
        'Compiler',
        'Alanus (AN) imperative language with declare, if/elseif/else/endif, while/elsewhile/endwhile, loop/endloop, arrays, append & count / QuickJS WASI',
    ],
    'marie79032': [
        'marie',
        'Rust-inspired scripting language with let/mut, implicit block returns, << string concatenation, classes (pub/new) & lexical closures / QuickJS WASI',
    ],
    'queso79032': [
        'queso',
        'Expression-oriented functional language with -> lambdas, .> dot-pipes, |> pipes, _ currying, operator-values, object spread & for..in..else / QuickJS WASI',
    ],
}

wrap = {
    'kfl79032': emit_kfl,
    'free2edit79032': emit_free2edit,
    'alanus79032': emit_alanus,
    'marie79032': emit_marie,
    'queso79032': emit_queso,
}

tests = {
    'kfl79032': [
        (
            "# Print Function\n"
            "friends English\n"
            "    '0'\n"
            "    tanoshi!\n"
            '    "!dlroW ,olleH"\n'
            "    uwa~\n"
            "    omoshiro!\n"
            "    sugoi!\n"
            "    wai~\n"
            "# Main Function\n"
            "youkoso\n"
            "    sandstar English\n",
            "Hello, World!",
        ),
        (
            "# Arithmetic, register, copy & conditional loop\n"
            "youkoso\n"
            "    '1'\n"
            "    tanoshi!\n"
            "    '1'\n"
            "    ta~noshi\n"
            "    ta~-noshi\n"
            "    ta~-noshi\n"
            "    ta~noshi\n"
            "    ta~-noshi\n"
            "    ta----noshi\n"
            "    la\n"
            "    ta-noshi\n"
            "    shaberu\n"
            "    omoshiro!\n"
            "    mya\n"
            "    shabetta\n"
            "    tanoshi!\n"
            "    '65 69'\n"
            "    u-wa~~\n"
            "    omoshiro!\n"
            "    sugoi!\n"
            "    wa-i~~\n",
            "2EA2",
        ),
        (
            "# Korean & Japanese alias interoperability\n"
            "프렌즈 greet\n"
            "    '0'\n"
            "    타노시!\n"
            '    "KO/JA"\n'
            "    타노시! '0' 스고이!\n"
            "    우와~ 스고이! 와이~\n"
            "    타노시!\n"
            "    우와~ 오모시로! 타노시! 와이~\n"
            "ようこそ\n"
            "    샌드스타 greet\n",
            "KO/JA",
        ),
    ],
    'free2edit79032': [
        (
            "pHpeplplpop,p pWpoprplpdp!",
            "Hello, World!",
        ),
        (
            "# Bounded Fibonacci 1..13 using signed ints and cell loops #\n"
            "tn+7r1+1r1+1l2"
            "wsr1onp r2ws-1we+ll1+ll1ws-1wer2ws-1l2+1r2wel3-1we",
            "1 1 2 3 5 8 13 ",
        ),
        (
            "# Macro, if-zero/if-nonzero, modulo and division #\n"
            "dsdcws-1wededsad+3+2de+2adr1+4l1*cr1dcl1on/2on+1m2iz<<E>>ixis<<O>>ie",
            "2814O",
        ),
    ],
    'alanus79032': [
        (
            'print "Hello World"\n',
            "Hello World\n",
        ),
        (
            "declare n = 6\n"
            "declare t = 0\n"
            "declare tt = 1\n"
            "declare nextTerm = 0\n"
            "loop declare i = 1; i <= n; i = i + 1:\n"
            "    if i == 1:\n"
            "        print t\n"
            "    elseif i == 2:\n"
            "        print tt\n"
            "    endif\n"
            "    nextTerm = t + tt\n"
            "    t = tt\n"
            "    tt = nextTerm\n"
            "    print nextTerm\n"
            "endloop\n",
            "0\n1\n1\n2\n3\n5\n8\n13\n",
        ),
        (
            "declare collection = [10, 20, 30]\n"
            "append(collection, 40)\n"
            "declare sum = 0\n"
            "loop declare i = 0; i < count(collection); i = i + 1:\n"
            "    sum = sum + collection[i]\n"
            "endloop\n"
            "declare x = 8\n"
            "while x < 10:\n"
            "    x = x + 1\n"
            "elsewhile x < 15:\n"
            "    x = x + 5\n"
            "endwhile\n"
            'print "sum=" + sum + ",x=" + x\n',
            "sum=100,x=15\n",
        ),
    ],
    'marie79032': [
        (
            "fn fib(n) {\n"
            "  if (n < 2) return n;\n"
            "  return fib(n - 1) + fib(n - 2);\n"
            "}\n"
            "let before = clock();\n"
            "print(fib(10));\n"
            "let after = clock();\n"
            'print(after - before << "ms");\n',
            "55\n12ms\n",
        ),
        (
            "fn greet() {\n"
            '  "hey guys"\n'
            "}\n"
            "fn bump(mut x) {\n"
            "  x = x + 4;\n"
            "  x\n"
            "}\n"
            "let mut msg = greet();\n"
            'msg = msg << "!";\n'
            "print(msg);\n"
            "print(bump(6));\n",
            "hey guys!\n10\n",
        ),
        (
            "class Animal {\n"
            '  pub name = "john";\n'
            "  weight = 10;\n"
            '  pub fn speak() { return "cat"; }\n'
            "}\n"
            "let a = new Animal();\n"
            "print(a.name);\n"
            "print(a.speak());\n",
            "john\ncat\n",
        ),
    ],
    'queso79032': [
        (
            "let filterSpicySalsas = salsas -> salsas.>filter(salsa -> salsa.isSpicy);\n"
            "let salsas = [\n"
            "  {name: `fresca`, isSpicy: false},\n"
            "  {name: `roja`, isSpicy: true},\n"
            "  {name: `habanero`, isSpicy: true},\n"
            "];\n"
            "let spicySalsas = salsas |> filterSpicySalsas;\n"
            "log(spicySalsas.>map(_.name).>sort().>join(`, `));\n",
            "habanero, roja\n",
        ),
        (
            "let reduce = (list, reducer, initial) -> (\n"
            "  mut accumulator = initial;\n"
            "  for el in list => (\n"
            "    accumulator = reducer(accumulator, el)\n"
            "  );\n"
            "  accumulator\n"
            ");\n"
            "let foo = [1, 2, 3, 4];\n"
            "log(foo.>reduce(+, 0));\n"
            "let traverseKeys = [`buzz`, `yeet`];\n"
            "let bar = {buzz: {yeet: 123}};\n"
            "log(traverseKeys.>reduce(., bar));\n",
            "10\n123\n",
        ),
        (
            "let findIdx = list, predicate ->\n"
            "  for i in range(list) =>\n"
            "    list[i] |> el -> predicate(el) ? return [el, i] : continue\n"
            "  else => [null, -1];\n"
            "log([1, 2, 3].>findIdx(_ > 1));\n"
            "let sum = (a, b) -> a + b;\n"
            "let add5 = sum(5, _);\n"
            "let u = {id: 7, secret: 99};\n"
            "let clean = {++u, -secret};\n"
            "log(add5(clean.id));\n",
            "[2, 1]\n12\n",
        ),
    ],
}

bad = {
    'kfl79032': "youkoso '0' uwa~ omoshiro!",
    'free2edit79032': "<<unterminated literal",
    'alanus79032': "declare x = 1\nif x == 1:\nprint x\n",
    'marie79032': 'let x = "a";\nlet y = x + "b";\n',
    'queso79032': "let x = 1;\nx = 2;\n",
}


def register(reg):
    reg(
        'kfl79032',
        'qjs',
        ['--std', '--script', '/tools/exp79032a_kfl79032.js'],
        tests['kfl79032'],
        'https://github.com/neuwcodebox/KemonoFriendsLanguage',
    )
    reg(
        'free2edit79032',
        'qjs',
        ['--std', '--script', '/tools/exp79032a_free2edit79032.js'],
        tests['free2edit79032'],
        'https://esolangs.org/wiki/Free2Edit',
    )
    reg(
        'alanus79032',
        'qjs',
        ['--std', '--script', '/tools/exp79032a_alanus79032.js'],
        tests['alanus79032'],
        'https://github.com/AlanNunes/Compiler',
    )
    reg(
        'marie79032',
        'qjs',
        ['--std', '--script', '/tools/exp79032a_marie79032.js'],
        tests['marie79032'],
        'https://github.com/lechatthecat/marie',
    )
    reg(
        'queso79032',
        'qjs',
        ['--std', '--script', '/tools/exp79032a_queso79032.js'],
        tests['queso79032'],
        'https://github.com/queso-lang/queso',
    )

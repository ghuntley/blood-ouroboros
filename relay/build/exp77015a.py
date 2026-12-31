D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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


def _escape_c_lit(s):
    out = []
    need_break = False
    for c in s:
        o = ord(c)
        if need_break:
            if c in '0123456789abcdefABCDEF':
                out.append('""')
            need_break = False
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
            need_break = True
        else:
            out.append(c)
    return ''.join(out)


def emit_shortc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'AR"%s%s%s","{_escape_c_lit(left)}","{D}","{_escape_c_lit(right)}")\n'
    res = Source(prog)
    res.raw = raw
    return res


def _escape_hamler_lit(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x\\&' % o)
        else: out.append(c)
    return ''.join(out)


def emit_hamler(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'module Main where\n'
        'import System.IO\n'
        f'main = putStr "{_escape_hamler_lit(left)}{D}{_escape_hamler_lit(right)}"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _qbe_data_items(s):
    items = []
    cur = []
    for c in s:
        o = ord(c)
        if c == '\\': cur.append('\\\\')
        elif c == '"': cur.append('\\"')
        elif c == '\n': cur.append('\\n')
        elif c == '\r': cur.append('\\r')
        elif c == '\t': cur.append('\\t')
        elif o < 32 or o == 127:
            if cur:
                items.append('b "' + ''.join(cur) + '"')
                cur = []
            items.append(f'b {o}')
        else:
            cur.append(c)
    if cur:
        items.append('b "' + ''.join(cur) + '"')
    return items


def emit_qbe(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    items = _qbe_data_items(left) + [f'b "{D}"'] + _qbe_data_items(right) + ['b 0']
    prog = (
        'export function w $main() {\n'
        '@start\n'
        '\tcall $printf(l $fmt, ..., l $tbl)\n'
        '\tret 0\n'
        '}\n'
        'data $fmt = { b "%s", b 0 }\n'
        'data $tbl = { ' + ', '.join(items) + ' }\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _axo_raw_encode(s):
    out = []
    for c in s:
        if c == "'":
            out.append('\'"\'"\'')
        elif c == '\n':
            out.append("'55+'")
        elif c == '\r':
            out.append("'85+'")
        else:
            out.append(c)
    return ''.join(out)


def emit_axo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        f";#%1:'{_axo_raw_encode(left)}{D}{_axo_raw_encode(right)}'01-_\n"
        "  >|[1+#%\\\n"
        "  ^     (\n"
        "  ^     <\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_exec(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Exec print() requires trailing newline')
    left, right = raw[:-1].split(D)
    prog = f"print('{_escape_py_str(left)}{D}{_escape_py_str(right)}')\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'shortc77015': ['shortC', 'C code-golfing preprocessor & C subset (A/C/E/F/J/O/P/R/S/T/W macros, auto-closing) / QuickJS WASI'],
    'hamler77015': ['hamler', 'Haskell-style functional language on BEAM (ADTs, pattern matching, list comprehensions, maps) / QuickJS WASI'],
    'qbe77015': ['qbe', 'QBE SSA Intermediate Language (functions, @blocks, phi, alloc/load/store, data, printf) / QuickJS WASI'],
    'axo77015': ['Axo', 'Jannis Harder 2D Befunge-like language (command/raw/string modes, stack/deque, memory) / QuickJS WASI'],
    'exec77015': ['Exec', 'None1 string-only Python-like esolang (mutable str, ord/chr unary, non-commutative *, exec) / QuickJS WASI'],
}

wrap = {
    'shortc77015': emit_shortc,
    'hamler77015': emit_hamler,
    'qbe77015': emit_qbe,
    'axo77015': emit_axo,
    'exec77015': emit_exec,
}

tests = {
    'shortc77015': [
        ('AJ"Hello, World!', 'Hello, World!\n'),
        ('AI s=0;OI i=1;i<=5;i++){F i%2==0)s+=i;E s+=i*2;}R"%d",s)', '24'),
        ('I fact(I n){F n<=1)T 1;T n*fact(n-1);}AC*m="shortC";R"%d:%d",fact(5),S m))', '120:6'),
    ],
    'hamler77015': [
        ('module Main where\n\nimport System.IO\n\nmain = print "Hello, World!"\n', 'Hello, World!\n'),
        ('module Main where\n\nimport System.IO\n\nfib 0 = 0\nfib 1 = 1\nfib n = fib (n - 1) + fib (n - 2)\n\nmain = putStr (show [fib x | x <- [1..7], x /= 4])\n', '[1,1,2,5,8,13]'),
        ('module Main where\n\nimport System.IO\nimport Data.Map as Map\n\nmain = do\n  let m = #{"foo" => "bar", "bar" => "baz"}\n  let m1 = Map.put "k" "ok" m\n  let #{"foo" := a, "k" := b} = m1\n  putStr (a ++ ":" ++ b)\n', 'bar:ok'),
    ],
    'qbe77015': [
        ('function w $add(w %a, w %b) {\n@start\n\t%c =w add %a, %b\n\tret %c\n}\nexport function w $main() {\n@start\n\t%r =w call $add(w 1, w 1)\n\tcall $printf(l $fmt, ..., w %r)\n\tret 0\n}\ndata $fmt = { b "One and one make %d!\\n", b 0 }\n', 'One and one make 2!\n'),
        ('export function w $main() {\n@start\n\tjmp @loop\n@loop\n\t%i =w phi @start 1, @body %i1\n\t%s =w phi @start 0, @body %s1\n\t%cond =w csltw %i, 11\n\tjnz %cond, @body, @done\n@body\n\t%s1 =w add %s, %i\n\t%i1 =w add %i, 1\n\tjmp @loop\n@done\n\tcall $printf(l $fmt, ..., w %s)\n\tret 0\n}\ndata $fmt = { b "sum=%d", b 0 }\n', 'sum=55'),
        ('function w $fact(w %n) {\n@start\n\t%c =w cslew %n, 1\n\tjnz %c, @base, @rec\n@base\n\tret 1\n@rec\n\t%n1 =w sub %n, 1\n\t%f1 =w call $fact(w %n1)\n\t%res =w mul %n, %f1\n\tret %res\n}\nexport function w $main() {\n@start\n\t%p =l alloc4 8\n\t%f =w call $fact(w 6)\n\tstorew %f, %p\n\t%v =w loadw %p\n\tcall $printf(l $fmt, ..., w %v)\n\tret 0\n}\ndata $fmt = { b "%d", b 0 }\n', '720'),
    ],
    'axo77015': [
        ('0"!dlroW ,olleH">[#%\\\n                ^  (\n                ^  <\n', 'Hello, World!'),
        ('67*:;8=]508=+{;{\\', '4742'),
        ('\'ABC\'&(|((94/{{\\', 'BCA12'),
    ],
    'exec77015': [
        ("print('Hello, world!')\n", 'Hello, world!\n'),
        ("s = 'abc'\ns['1'] = 'Z'\na = 'x' * '111'\nprint(s + ':' + a + ':' + chr('11111' * '1111111111111'))\n", 'aZc:xxx:A\n'),
        ("c = \"t = 'hello'\\nt.reverse()\\nt.append('!')\\nprint(t.upper())\"\nexec(c)\n", 'OLLEH!\n'),
    ],
}

bad = {
    'shortc77015': 'A R 123 + ;;;',
    'hamler77015': 'main = 1 + "oops"\n',
    'qbe77015': 'export function w $main() {\n@start\n\t%x =w unknownop 1, 2\n\tret 0\n}\n',
    'axo77015': '10/\\',
    'exec77015': "for x in 'abc':\n    print(x)\n",
}

REFS = {
    'shortc77015': 'github.com/aaronryank/shortC',
    'hamler77015': 'github.com/hamler-lang/hamler',
    'qbe77015': 'c9x.me/compile',
    'axo77015': 'esolangs.org/wiki/Axo',
    'exec77015': 'esolangs.org/wiki/Exec',
}


def register(reg):
    for k in ('shortc77015', 'hamler77015', 'qbe77015', 'axo77015', 'exec77015'):
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp77015a_{k}.js'],
            tests[k],
            REFS[k],
        )

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, prog, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert prog.isascii() and prog.count(D) == 1
    res = Source(prog)
    res.raw = raw
    res.k = k
    return res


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


def emit_nopo(raw):
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'let _ = print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    else:
        left, right = raw.split(D)
        prog = 'let _ = write "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'nopo86003')


def _mininim_str_parts(s):
    if not s:
        return []
    parts = []
    segs = s.split('"')
    for idx, seg in enumerate(segs):
        if seg:
            parts.append('"' + _escape_c_double(seg) + '"')
        if idx + 1 < len(segs):
            parts.append("'\"'")
    return parts


def emit_mininim(raw):
    if not raw.endswith('\n'):
        raise ValueError('MiniNim echo wrapper expects trailing LF')
    lines = raw[:-1].split('\n')
    stmts = []
    for line in lines:
        if D in line:
            pre, post = line.split(D)
            parts = _mininim_str_parts(pre) + ['"' + D + '"'] + _mininim_str_parts(post)
        else:
            parts = _mininim_str_parts(line)
            if not parts:
                parts = ['""']
        stmts.append('echo ' + ', '.join(parts))
    prog = '\n'.join(stmts) + '\n'
    return _make_source(raw, prog, 'mininim86003')


def emit_cotowali(raw):
    left, right = raw.split(D)
    prog = "@printf('%s', '" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'cotowali86003')


wrap = {
    'nopo86003': emit_nopo,
    'mininim86003': emit_mininim,
    'cotowali86003': emit_cotowali,
}


SPECS = {
    'nopo86003': (
        'nopo',
        'Nopo functional/imperative language (let/type records/enums/tuples, if-then-else, for-in, while, \\ lambdas, := update, blocks) / QuickJS WASI',
        'https://github.com/lukechu10/nopo',
        [
            (
                'type Maybe a = Just a | Empty\n'
                'let show_opt (m: Maybe Int) = if is_some m then str (unwrap m) else "none"\n'
                'let a = Just 42\n'
                'let b = Empty\n'
                'let _ = print (show_opt a + "," + show_opt b)\n',
                '42,none\n',
            ),
            (
                'let fib (n: Int) : Int = if n <= 1 then n else fib (n - 1) + fib (n - 2)\n'
                'let apply2 f x = f (f x)\n'
                'let inc = \\x = x + 1\n'
                'let _ = print (str (fib 7) + " " + str (apply2 inc 10))\n',
                '13 12\n',
            ),
            (
                'type Point = { x: Int, y: Int, }\n'
                'let main () = {\n'
                '  let p: Point = { x: 2, y: 5, }\n'
                '  let sum = 0\n'
                '  for i in range 1 5 {\n'
                '    sum := sum + i\n'
                '  }\n'
                '  p.x := p.x + sum\n'
                '  let tup = (p.x, p.y,)\n'
                '  print (str tup[0] + ":" + str tup[1])\n'
                '}\n',
                '12:5\n',
            ),
        ],
        'let _ = print (1 + true)\n',
    ),
    'mininim86003': (
        'MiniNim',
        'MiniNim indentation-scoped Nim subset (var x: type, int/float/array[N,T], if/elif/else, while, for .., break/continue, div/mod, echo) / QuickJS WASI',
        'https://github.com/vrajp99/MiniNim',
        [
            (
                'var\n'
                '  n: int = 6\n'
                '  fact: int = 1\n'
                'for i in 1..n:\n'
                '  fact *= i\n'
                'echo "fact=", fact\n',
                'fact=720\n',
            ),
            (
                'var grid: array[2, array[2, int]]\n'
                'grid[0][0] = 3\n'
                'grid[0][1] = 4\n'
                'grid[1][0] = 5\n'
                'grid[1][1] = 6\n'
                'var acc: int = 0\n'
                'var r: int = 0\n'
                'while r < 2:\n'
                '  var c: int = 0\n'
                '  while c < 2:\n'
                '    if r == 1 and c == 1: break\n'
                '    acc += grid[r][c]\n'
                '    c += 1\n'
                '  r += 1\n'
                'var ratio: float = acc / 4\n'
                'echo acc, "|", ratio, "|", (17 div 5), "|", (17 mod 5)\n',
                '12|3|3|2\n',
            ),
            (
                'var x: int = 10\n'
                'if x < 5:\n'
                '  echo "low"\n'
                'elif x == 10:\n'
                '  var x: float = 2.5\n'
                '  echo "mid:", x\n'
                'else:\n'
                '  echo "high"\n'
                'echo "outer:", x\n',
                'mid:2.5\nouter:10\n',
            ),
        ],
        'var x = 5\necho x\n',
    ),
    'cotowali86003': (
        'cotowali',
        'Cotowali statically-typed POSIX-sh pipeline scripting language (fn, |> pipelines, yield, read(&v), seq, assert, @command) / QuickJS WASI',
        'https://github.com/cotowali/cotowali',
        [
            (
                'fn fib(n: int): int {\n'
                '  if n < 2 {\n'
                '    return n\n'
                '  }\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'fn int |> twice() |> int {\n'
                '  var n = 0\n'
                '  read(&n)\n'
                '  return n * 2\n'
                '}\n'
                'assert(fib(6) == 8)\n'
                'assert((fib(6) |> twice()) == 16)\n'
                '@printf(\'%d\\n\', fib(6) |> twice())\n',
                '16\n',
            ),
            (
                'fn ...int |> sum() |> int {\n'
                '  var v: int\n'
                '  var res = 0\n'
                '  while read(&v) {\n'
                '    res += v\n'
                '  }\n'
                '  return res\n'
                '}\n'
                'fn ...int |> twice_each() |> ...int {\n'
                '  var n: int\n'
                '  while read(&n) {\n'
                '    yield n * 2\n'
                '  }\n'
                '}\n'
                'assert((seq(3) |> sum()) == 6)\n'
                'assert((seq(3) |> twice_each() |> sum()) == 12)\n'
                '@printf(\'%d,%d\\n\', seq(4) |> sum(), seq(4) |> twice_each() |> sum())\n',
                '10,20\n',
            ),
            (
                "assert(((1, 2) |> @awk('{print $1 + $2}')) == '3')\n"
                "@printf('%s\\n', (10, 25) |> @awk('{print $1 + $2}'))\n",
                '35\n',
            ),
        ],
        'assert(1 == 2)\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp86003a_{k}.js'], tests, ref)

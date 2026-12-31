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


def _esc_c_double(s, extra=''):
    out = []
    for c in s:
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c in extra: out.append('\\' + c)
        else: out.append(c)
    return ''.join(out)


def _esc_single(s):
    out = []
    for c in s:
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        else: out.append(c)
    return ''.join(out)


def emit_oh(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'write "' + _esc_c_double(left, '$') + D + _esc_c_double(right, '$') + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_bau(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = "print('" + _esc_single(left) + D + _esc_single(right) + "')\n"
    res = Source(prog)
    res.raw = raw
    return res


def emit_otpcl(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('print "' + _esc_c_double(left, '$[') + '"')
    parts.append('print `' + D + '`')
    if right:
        parts.append('print "' + _esc_c_double(right, '$[') + '"')
    prog = '; '.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_otne(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'use stdio;\nfunc main() {\n  print("' + _esc_c_double(left) + D + _esc_c_double(right) + '");\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_poo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'use std::pout;\npout("' + _esc_c_double(left) + D + _esc_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_ez(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _esc_c_double(left) + D + _esc_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def _eli_lit_expr(s):
    parts = []
    buf = []
    for c in s:
        if c == '\n':
            if buf:
                parts.append("'" + ''.join(buf).replace("'", "''") + "'")
                buf = []
            parts.append('([]UCS 10)')
        elif c == '\r':
            if buf:
                parts.append("'" + ''.join(buf).replace("'", "''") + "'")
                buf = []
            parts.append('([]UCS 13)')
        elif c == '\t':
            if buf:
                parts.append("'" + ''.join(buf).replace("'", "''") + "'")
                buf = []
            parts.append('([]UCS 9)')
        else:
            buf.append(c)
    if buf:
        parts.append("'" + ''.join(buf).replace("'", "''") + "'")
    return parts


def emit_eli(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = _eli_lit_expr(left) + ["'" + D + "'"] + _eli_lit_expr(right)
    prog = '[]<-' + ' , '.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_kcuf(raw):
    assert raw.count(D) == 1 and raw.isascii()
    res = Source(raw)
    res.raw = raw
    return res


labels = {
    'oh79007': ['oh', 'Unix shell with Scheme-like fexprs, pipes, methods, channels / QuickJS WASI'],
    'baulang79007': ['bau-lang', 'Concise indentation-scoped static/ref-counted language / QuickJS WASI'],
    'otpcl79007': ['otpcl', 'Tcl-flavored Erlang command language with pattern-matching cmds / QuickJS WASI'],
    'otne79007': ['otne', 'Java/Go-inspired dynamically/optionally-typed interpreted language / QuickJS WASI'],
    'poo79007': ['poo', 'Rust-implemented scripting language with immutable poo and mut bindings / QuickJS WASI'],
    'ezlanguage79007': ['EZ-language', 'Natural-English scripting language with tasks, models, match / QuickJS WASI'],
    'eli79007': ['ELI', 'ASCII APL-derived array programming language with RTL evaluation / QuickJS WASI'],
    'kcufniarb_buckets79007': ['Kcufniarb (Buckets)', 'Auto-quine ASCII + non-ASCII self-modifying Brainfuck / QuickJS WASI'],
}

wrap = {
    'oh79007': emit_oh,
    'baulang79007': emit_bau,
    'otpcl79007': emit_otpcl,
    'otne79007': emit_otne,
    'poo79007': emit_poo,
    'ezlanguage79007': emit_ez,
    'eli79007': emit_eli,
    'kcufniarb_buckets79007': emit_kcuf,
}

tests = {
    'oh79007': [
        (
            "define fact (method (n) {\n"
            "  if (lt $n 2) {\n"
            "    return 1\n"
            "  } else {\n"
            "    return `(mul $n `(fact `(sub $n 1)))\n"
            "  }\n"
            "})\n"
            "echo `(fact 5)\n",
            "120\n",
        ),
        (
            "here \"alpha 10\nbeta 20\n\" | mill (k v) {\n"
            "  write \"${k}=$v;\"\n"
            "}\n",
            "alpha=10;beta=20;",
        ),
        (
            "define i 1\n"
            "define xs (list)\n"
            "while (le $i 3) {\n"
            "  write $i \"-\"\n"
            "  set i `(add $i 1)\n"
            "}\n"
            "echo done\n",
            "1-2-3-done\n",
        ),
    ],
    'baulang79007': [
        (
            "fun fact(x int) int\n"
            "    if x <= 1\n"
            "        return 1\n"
            "    return x * fact(x - 1)\n\n"
            "for i := range(1, 5)\n"
            "    println(fact(i))\n",
            "1\n2\n6\n24\n",
        ),
        (
            "type Square\n"
            "    length int\n\n"
            "fun Square.area() int\n"
            "    return length * length\n\n"
            "enum day\n"
            "    sun\n"
            "    mon\n\n"
            "s : Square(5)\n"
            "switch day.mon\n"
            "case day.sun\n"
            "    println('sun')\n"
            "case day.mon\n"
            "    println('area=' s.area())\n",
            "area=25\n",
        ),
        (
            "##\n"
            "block comment\n"
            "##\n"
            "i := 1\n"
            "loop i < 6\n"
            "    break i == 4\n"
            "    print(i)\n"
            "    i += 1\n",
            "123",
        ),
    ],
    'otpcl79007': [
        (
            "cmd multi-test {a} {\n"
            "  return \"It's an 'a'!\"\n"
            "} {1} {\n"
            "  return \"It's a 1!\"\n"
            "} {$else} {\n"
            "  return \"other\"\n"
            "}\n"
            "format \"~s|~s~n\" [multi-test a] [multi-test 42]\n",
            "It's an 'a'!|other\n",
        ),
        (
            "set x 10; incr x 5; decr x 3\n"
            "if [gt $x 10] {\n"
            "  print \"big:\" $x\n"
            "} else {\n"
            "  print \"small\"\n"
            "}\n",
            "big:12",
        ),
        (
            "uppercase \"foo,bar,baz\" | split \",\" | join \"-\" | print\n",
            "FOO-BAR-BAZ",
        ),
    ],
    'otne79007': [
        (
            "use stdio;\n"
            "func fib(n: int) : int {\n"
            "  if (n <= 1) { ret n; }\n"
            "  ret fib(n - 1) + fib(n - 2);\n"
            "}\n"
            "func main() {\n"
            "  println(fib(7));\n"
            "}\n",
            "13\n",
        ),
        (
            "use stdio;\n"
            "func main() {\n"
            "  let s: string = \"\";\n"
            "  for (let i = 1; i <= 5; i += 1) {\n"
            "    if (i == 3) { continue; }\n"
            "    elif (i == 5) { break; }\n"
            "    s += i;\n"
            "  }\n"
            "  print(s);\n"
            "}\n",
            "124",
        ),
        (
            "use stdio;\n"
            "func add2(x: int) : int { return x + 2; }\n"
            "func main() {\n"
            "  let f = add2;\n"
            "  let n = 0;\n"
            "  while (n < 3) { n += 1; }\n"
            "  println(\"val=\" + f(n));\n"
            "}\n",
            "val=5\n",
        ),
    ],
    'poo79007': [
        (
            "use std::pout;\n"
            "poof sumTo(n int) >> int {\n"
            "  mut acc int = 0;\n"
            "  mut i <: 1;\n"
            "  while i <= n {\n"
            "    acc = acc + i;\n"
            "    i = i + 1;\n"
            "  }\n"
            "  return acc;\n"
            "}\n"
            "pout(\"sum=\", sumTo(5));\n",
            "sum=15",
        ),
        (
            "use std::pout;\n"
            "poo tag <: \"step:\";\n"
            "pout(tag);\n"
            "for i in 0..6 step 2 {\n"
            "  if i == 2 {\n"
            "    pout(\"two,\");\n"
            "  } else {\n"
            "    pout(i, \",\");\n"
            "  }\n"
            "}\n",
            "step:0,two,4,",
        ),
        (
            "use std::pout;\n"
            "poo x <: 10;\n"
            "mut y int = 5 + 2 * 3;\n"
            "poo res int = x + y * 2 - 10 / 2;\n"
            "pout(res, \"\\n\");\n",
            "27\n",
        ),
    ],
    'ezlanguage79007': [
        (
            "task classify(n) {\n"
            "  when n >= 90 { give \"A\" }\n"
            "  other when n >= 80 { give \"B\" }\n"
            "  other { give \"C\" }\n"
            "}\n"
            "out classify(85)\n",
            "B\n",
        ),
        (
            "repeat i = 5 to 1 {\n"
            "  when i == 2 { escape }\n"
            "  when i == 4 { skip }\n"
            "  print(`{i}:`)\n"
            "}\n",
            "5:3:",
        ),
        (
            "enum Status { OK = 200, NOT_FOUND = 404 }\n"
            "model Box {\n"
            "  init(v) { self.v = v }\n"
            "  shown getv() { give self.v }\n"
            "}\n"
            "b = Box(Status.OK)\n"
            "dbl = |x| x * 2\n"
            "try {\n"
            "  throw \"boom\"\n"
            "} catch e {\n"
            "  out `{b.getv()}:{dbl(5)}:{e}`\n"
            "}\n",
            "200:10:boom\n",
        ),
    ],
    'eli79007': [
        (
            "5 * 2 + 10\n"
            "$!5\n",
            "60\n5 4 3 2 1\n",
        ),
        (
            "{add: x+y}\n"
            "10 add !4\n"
            "+/!5\n",
            "add\n11 12 13 14\n15\n",
        ),
        (
            "x <- !6\n"
            "(0 = 2|x) / x\n"
            "2 2#!4\n",
            "2 4 6\n1 2\n3 4\n",
        ),
    ],
    'kcufniarb_buckets79007': [
        (
            "Hello, World!",
            "Hello, World!",
        ),
        (
            "AāBĀǴ",
            "ABA",
        ),
        (
            "ZфʻśǴāŝK",
            "ZZK",
        ),
    ],
}

bad = {
    'oh79007': 'set undefined_var 123\n',
    'baulang79007': "PI : 3\nPI = 4\n",
    'otpcl79007': 'nonexistent_otpcl_cmd 1 2 3\n',
    'otne79007': 'func main() {\n  let x: int = 10 / 0;\n}\n',
    'poo79007': "poo x <: 10;\nx = 20;\n",
    'ezlanguage79007': 'throw "unhandled error"\n',
    'eli79007': '1 2 + 3 4 5\n',
    'kcufniarb_buckets79007': 'śĀ',
}


def register(reg):
    specs = [
        ('oh79007', 'github.com/michaelmacinnis/oh'),
        ('baulang79007', 'github.com/thomasmueller/bau-lang'),
        ('otpcl79007', 'github.com/otpcl/otpcl'),
        ('otne79007', 'github.com/uxnt-naxe/otne'),
        ('poo79007', 'github.com/shayyz-code/poo'),
        ('ezlanguage79007', 'github.com/imabd645/EZ-language'),
        ('eli79007', 'en.wikipedia.org/wiki/ELI_(programming_language)'),
        ('kcufniarb_buckets79007', 'esolangs.org/wiki/Kcufniarb_(Buckets)'),
    ]
    for k, ref in specs:
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79007a_{k}.js'],
            tests[k],
            ref,
        )

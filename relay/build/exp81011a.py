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


def emit_ixion(raw):
    assert raw.endswith('\n'), 'ixion wrapper requires trailing LF'
    left, right = raw[:-1].split(D)
    prog = (
        'use <std>\n'
        'def main() {\n'
        '  std::println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ixion81011')


def emit_magelang(raw):
    left, right = raw.split(D)
    prog = (
        'import fmt "std/fmt";\n'
        '@main()\n'
        'fn main() {\n'
        '  fmt.print_str("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'magelang81011')


def emit_leola(raw):
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'leola81011')


def emit_hoot(raw):
    assert raw.endswith('\n'), 'hoot-language wrapper requires trailing LF'
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'hoot81011')


def emit_dna(raw):
    assert raw.endswith('\n'), 'dna-lang wrapper requires trailing LF'
    left, right = raw[:-1].split(D)
    prog = (
        'action void main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'dna81011')


def emit_creact(raw):
    assert '</log>' not in raw, 'creact wrapper cannot embed literal </log>'
    left, right = raw.split(D)
    prog = (
        '<htpl>\n'
        '<main>\n'
        '<log>' + _escape_c_double(left) + D + _escape_c_double(right) + '</log>\n'
        '</main>\n'
        '</htpl>\n'
    )
    return _make_source(raw, prog, 'creact81011')


wrap = {
    'ixion81011': emit_ixion,
    'magelang81011': emit_magelang,
    'leola81011': emit_leola,
    'hoot81011': emit_hoot,
    'dna81011': emit_dna,
    'creact81011': emit_creact,
}

labels = {
    'ixion81011': [
        'ixion',
        'ixionlang functional/compiled JVM language (use <std>, type enum ADTs, def, let, case pattern matching, lambda closures, Option/Result, std::println) / CPython WASI',
    ],
    'magelang81011': [
        'magelang',
        'jauhararifin Magelang Wasm-targeting systems language (@main(), fn, struct, tuple, var shadowing, if/else, while/for, defer, fmt.print_str) / CPython WASI',
    ],
    'leola81011': [
        'leola',
        'tonysparks Leola dynamic OOP/functional scripting language (var, def, gen/yield, class/namespace, switch/case, try/catch, elvis ?, explode *, @decorators) / CPython WASI',
    ],
    'hoot81011': [
        'hoot-language',
        'healeycodes Hoot Lox-extension event-loop scripting language (let, string/list/map methods, fun closures, class inheritance with super, delay() tasks, print) / CPython WASI',
    ],
    'dna81011': [
        'dna-lang',
        'itzabhishekgour DNA statically typed compiled language (action functions, int/bool/void/String, if/else, while/for/break/continue, postfix ++/--, print) / CPython WASI',
    ],
    'creact81011': [
        'CReact-Esoteric-Language',
        'Shaviaditya CReact HTML-tag esoteric language (<htpl>/<main>/<log> ${var}, <in>/<ch>, <% %> math, <?/<??> conditionals, <#/<##> loops, <fx>/<throw>, <<stream::(in)>>) / CPython WASI',
    ],
}

tests = {
    'ixion81011': [
        (
            'use <std>\n'
            'type Tree[T] = enum {\n'
            '  Leaf(value: T),\n'
            '  Node(left: Tree[T], right: Tree[T]),\n'
            '}\n'
            'def mapTree[A, B](tree: Tree[A], f: (A) => B): Tree[B] {\n'
            '  return case tree {\n'
            '    Tree::Leaf(value) => Tree::Leaf(f(value)),\n'
            '    Tree::Node(left, right) => Tree::Node(mapTree(left, f), mapTree(right, f)),\n'
            '  }\n'
            '}\n'
            'def main() {\n'
            '  let tree = Tree::Node(Tree::Leaf(-1), Tree::Leaf(7))\n'
            '  std::println(mapTree(tree, lambda (n) { return n > 0 }))\n'
            '}\n',
            'Node(Leaf(false), Leaf(true))\n',
        ),
        (
            'use <std>\n'
            'def mapResult[A, B, E](result: Result[A, E], f: (A) => B): Result[B, E] {\n'
            '  return case result {\n'
            '    Result::Ok(value) => Result::Ok(f(value)),\n'
            '    Result::Err(error) => Result::Err(error),\n'
            '  }\n'
            '}\n'
            'def main() {\n'
            '  let success: Result[int, string] = Result::Ok(21)\n'
            '  let failure: Result[int, string] = Result::Err("offline")\n'
            '  std::println(mapResult(success, lambda (n) { return n >= 18 }))\n'
            '  std::println(mapResult(failure, lambda (n) { return n >= 18 }))\n'
            '}\n',
            'Ok(true)\nErr(offline)\n',
        ),
        (
            'use <std>\n'
            'def makeAdder(k: int): (int) => int {\n'
            '  return lambda (x) { return x + k }\n'
            '}\n'
            'def fib(n: int): int {\n'
            '  if n <= 1 {\n'
            '    return n\n'
            '  }\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'def main() {\n'
            '  let add5 = makeAdder(5)\n'
            '  std::println(add5(fib(7)))\n'
            '}\n',
            '18\n',
        ),
    ],
    'magelang81011': [
        (
            'import fmt "std/fmt";\n'
            'fn gcd(a: i64, b: i64): i64 {\n'
            '  while b != 0 {\n'
            '    var t: i64 = b;\n'
            '    b = a % b;\n'
            '    a = t;\n'
            '  }\n'
            '  return a;\n'
            '}\n'
            '@main()\n'
            'fn main() {\n'
            '  var a: i64 = 1260;\n'
            '  var b: i64 = 165;\n'
            '  var c: i64 = gcd(a, b);\n'
            '  fmt.print_i64(c);\n'
            '  fmt.print_str("\\n");\n'
            '}\n',
            '15\n',
        ),
        (
            'import fmt "std/fmt";\n'
            'struct Pair {\n'
            '  x: i32,\n'
            '  y: i32,\n'
            '}\n'
            'fn trace_defer() {\n'
            '  var a: i32 = 10;\n'
            '  defer fmt.print_i32(a);\n'
            '  {\n'
            '    defer fmt.print_str("inner;");\n'
            '    fmt.print_str("body;");\n'
            '  }\n'
            '  fmt.print_str("end;");\n'
            '}\n'
            '@main()\n'
            'fn main() {\n'
            '  var p = Pair{x: 3, y: 4};\n'
            '  var t: (i32, bool) = (p.x * p.y, true);\n'
            '  fmt.print_i32(t.0);\n'
            '  fmt.print_str(":");\n'
            '  fmt.print_bool(t.1);\n'
            '  fmt.print_str(":");\n'
            '  trace_defer();\n'
            '  fmt.print_str("\\n");\n'
            '}\n',
            '12:true:body;inner;end;10\n',
        ),
        (
            'import fmt "std/fmt";\n'
            '@main()\n'
            'fn main() {\n'
            '  var sum: i32 = 0;\n'
            '  for var i = 0; i < 10; i = i + 1 {\n'
            '    if i % 2 == 0 {\n'
            '      continue;\n'
            '    } else if i == 7 {\n'
            '      break;\n'
            '    }\n'
            '    sum = sum + i;\n'
            '  }\n'
            '  var sum_val = sum;\n'
            '  var sum = "shadow:";\n'
            '  fmt.print_str(sum);\n'
            '  fmt.print_i32(sum_val);\n'
            '  var hex = 0x10;\n'
            '  fmt.print_str(":");\n'
            '  fmt.print_i32(hex);\n'
            '}\n',
            'shadow:9:16',
        ),
    ],
    'leola81011': [
        (
            'namespace calc {\n'
            '  class Accum(start) {\n'
            '    var total = start\n'
            '    var add = def(x) {\n'
            '      total += x\n'
            '      return total\n'
            '    }\n'
            '  }\n'
            '}\n'
            'var acc = new calc:Accum(10)\n'
            'var sub = def(a, b) return a - b\n'
            'println(acc.add(5) + ":" + sub(*[9, 4]))\n',
            '15:5\n',
        ),
        (
            'var count = gen(n) {\n'
            '  var i = 0\n'
            '  while i < n {\n'
            '    yield i\n'
            '    i += 1\n'
            '  }\n'
            '}\n'
            'while true {\n'
            '  var v = count(5)\n'
            '  if v != null {\n'
            '    print(v + " ")\n'
            '  } else {\n'
            '    break\n'
            '  }\n'
            '}\n',
            '0 1 2 3 4 ',
        ),
        (
            'var info = { header -> { data -> { text -> "Hello" } } }\n'
            'var color = "red"\n'
            'var kind = case color {\n'
            '  when "red" -> "R"\n'
            '  when "blue" -> "B"\n'
            '  else "O"\n'
            '}\n'
            'var tag = ""\n'
            'try {\n'
            '  throw "boom"\n'
            '} catch e {\n'
            '  tag = e\n'
            '}\n'
            'print(info?header?data?text + ":" + info?header?missing + ":" + kind + ":" + tag + ":" + (color is String))\n',
            'Hello:null:R:boom:true',
        ),
    ],
    'hoot81011': [
        (
            'fun bubble_sort(numbers) {\n'
            '    for (let i = 0; i < numbers.length() - 1; i = i + 1) {\n'
            '        for (let j = 0; j < numbers.length() - 1; j = j + 1) {\n'
            '            if (numbers.at(j) > numbers.at(j + 1)) {\n'
            '                let tmp = numbers.at(j);\n'
            '                numbers.alter(j, numbers.at(j + 1));\n'
            '                numbers.alter(j + 1, tmp);\n'
            '            }\n'
            '        }\n'
            '    }\n'
            '    return numbers;\n'
            '}\n'
            'let xs = list(3, -1, 2, 0);\n'
            'print bubble_sort(xs);\n',
            '[-1, 0, 2, 3]\n',
        ),
        (
            'class Doughnut {\n'
            '  init() {\n'
            '    this.mark = "!";\n'
            '  }\n'
            '  cook() {\n'
            '    print "Fry";\n'
            '  }\n'
            '}\n'
            'class BostonCream < Doughnut {\n'
            '  cook() {\n'
            '    super.cook();\n'
            '    print "Glaze" + this.mark;\n'
            '  }\n'
            '}\n'
            'BostonCream().cook();\n',
            'Fry\nGlaze!\n',
        ),
        (
            'fun make_logger(ms) {\n'
            '    fun logger() {\n'
            '        print string(ms) + "ms";\n'
            '    }\n'
            '    return logger;\n'
            '}\n'
            'delay(make_logger(50), 50);\n'
            'delay(make_logger(10), 10);\n'
            'let s = string("Hoot?");\n'
            's.alter(4, "!");\n'
            'print s;\n',
            'Hoot!\n10ms\n50ms\n',
        ),
    ],
    'dna81011': [
        (
            'action void main() {\n'
            '    int i = 0\n'
            '    while (i < 4) {\n'
            '        print(i)\n'
            '        i++\n'
            '    }\n'
            '}\n',
            '0\n1\n2\n3\n',
        ),
        (
            'action int fact(int n) {\n'
            '    if (n <= 1) {\n'
            '        return 1\n'
            '    } else {\n'
            '        return n * fact(n - 1)\n'
            '    }\n'
            '}\n'
            'action void main() {\n'
            '    int f = fact(6)\n'
            '    print(f)\n'
            '}\n',
            '720\n',
        ),
        (
            'action void main() {\n'
            '    int acc = 0\n'
            '    for (int k = 1; k <= 10; k++) {\n'
            '        if (k % 2 == 0) {\n'
            '            continue\n'
            '        }\n'
            '        if (k > 7) {\n'
            '            break\n'
            '        }\n'
            '        acc = acc + k\n'
            '    }\n'
            '    bool ok = (acc == 16)\n'
            '    if (ok && true) {\n'
            '        print("ok")\n'
            '    }\n'
            '}\n',
            'ok\n',
        ),
    ],
    'creact81011': [
        (
            '<htpl>\n'
            '<main>\n'
            '  <in res=0, val1=48, val2=18 />\n'
            '  <fx res=gcd_algo(val1, val2) />\n'
            '  <log>gcd=${res}\\n</log>\n'
            '</main>\n'
            '<fx in gcd_algo(in a, in b)>\n'
            '  <? if(a==0)\n'
            '    <throw b/>\n'
            '  ?>\n'
            '  <? else\n'
            '    <throw gcd_algo(b%a, a)/>\n'
            '  ?>\n'
            '</gcd_algo>\n'
            '</htpl>\n',
            'gcd=6\n',
        ),
        (
            '<htpl>\n'
            '<main>\n'
            '  <in sum=0, i=1 />\n'
            '  <# f(i=1, i<=5, i++)\n'
            '    <? if(i%2==1)\n'
            '      <% sum = sum + i %>\n'
            '    ?>\n'
            '    <? elif(i==4)\n'
            '      <% sum = sum + 10 %>\n'
            '    ?>\n'
            '  #>\n'
            '  <log>sum=${sum}</log>\n'
            '</main>\n'
            '</htpl>\n',
            'sum=19',
        ),
        (
            '<htpl>\n'
            '<main>\n'
            '  <<stream::(in) v>>\n'
            '  <in x=0 />\n'
            '  v.plus(10);\n'
            '  v.plus(25);\n'
            '  v.plus(99);\n'
            '  v.minus();\n'
            '  <% x = v[1] %>\n'
            '  v.show();\n'
            '  <log>:${x}</log>\n'
            '</main>\n'
            '</htpl>\n',
            '10 25:25',
        ),
    ],
}

bad = {
    'ixion81011': [
        'use <std>\ndef main() {\n  std::println(missing_var)\n}\n',
        'use <std>\ndef main() {\n  let x = 1 +\n}\n',
    ],
    'magelang81011': [
        'import fmt "std/fmt";\nfn helper() { fmt.print_i32(1); }\n',
        'import fmt "std/fmt";\n@main()\nfn main() { fmt.print_i32(undeclared); }\n',
    ],
    'leola81011': [
        'println(unknown_symbol)\n',
        'var x = 1 / 0\nprintln(x)\n',
    ],
    'hoot81011': [
        'print missing_ident;\n',
        'for (let i = 0; i < 3; i = i + 1) { print i;\n',
    ],
    'dna81011': [
        'action void helper() { print(1) }\n',
        'action void main() { print(missing_var) }\n',
    ],
    'creact81011': [
        '<main><log>no_htpl</log></main>\n',
        '<htpl><main><% x = missing_var + 1 %></main></htpl>\n',
    ],
}

REFS = {
    'ixion81011': 'https://github.com/ixionlang/ixion',
    'magelang81011': 'https://github.com/jauhararifin/magelang',
    'leola81011': 'https://github.com/tonysparks/leola',
    'hoot81011': 'https://github.com/healeycodes/hoot-language',
    'dna81011': 'https://github.com/itzabhishekgour/dna-lang',
    'creact81011': 'https://github.com/Shaviaditya/CReact-Esoteric-Language',
}


def register(reg):
    for k, ref in REFS.items():
        reg(k, 'python', ['-B', '/tools/exp81011a.py', k], tests[k], ref)

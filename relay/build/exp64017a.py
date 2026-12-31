import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw):
    assert raw.isascii() and raw.count(D) == 1
    out = Source(code)
    out.raw = raw
    assert out.isascii() and out.count(D) == 1
    return out


def _dq_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)


def _opa_dq_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '{':
            out.append('\\{')
        elif ch == '}':
            out.append('\\}')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)


def emit_nim(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('  stdout.write("' + _dq_escape(left) + '")')
    parts.append('  stdout.write("' + D + '")')
    if right:
        parts.append('  stdout.write("' + _dq_escape(right) + '")')
    code = 'when isMainModule:\n' + '\n'.join(parts) + '\n'
    return _make_source(code, raw)


def emit_koka(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('  print("' + _dq_escape(left) + '")')
    parts.append('  print("' + D + '")')
    if right:
        parts.append('  print("' + _dq_escape(right) + '")')
    code = 'fun main() {\n' + '\n'.join(parts) + '\n}\n'
    return _make_source(code, raw)


def emit_opa(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('print("' + _opa_dq_escape(left) + '");')
    parts.append('print("' + D + '");')
    if right:
        parts.append('print("' + _opa_dq_escape(right) + '");')
    return _make_source('\n'.join(parts) + '\n', raw)


def emit_whiley(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('    console.out.print("' + _dq_escape(left) + '")')
    parts.append('    console.out.print("' + D + '")')
    if right:
        parts.append('    console.out.print("' + _dq_escape(right) + '")')
    code = 'import whiley.lang.System\n\nmethod main(System.Console console):\n' + '\n'.join(parts) + '\n'
    return _make_source(code, raw)


def emit_calcit(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('print "' + _dq_escape(left) + '"')
    parts.append('print "' + D + '"')
    if right:
        parts.append('print "' + _dq_escape(right) + '"')
    return _make_source('\n'.join(parts) + '\n', raw)


def emit_dreamlisp(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('(print "' + _dq_escape(left) + '")')
    parts.append('(print "' + D + '")')
    if right:
        parts.append('(print "' + _dq_escape(right) + '")')
    return _make_source('\n'.join(parts) + '\n', raw)


def emit_nomad(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('write "' + _dq_escape(left) + '"')
    parts.append('write "' + D + '"')
    if right:
        parts.append('write "' + _dq_escape(right) + '"')
    code = 'main = ' + ' >> '.join(parts) + '\n'
    return _make_source(code, raw)


def _trawl_chunks(s):
    out = []
    run = []
    for ch in s:
        o = ord(ch)
        if (32 <= o <= 126 and ch != '"') or ch == '\n':
            run.append(ch)
        else:
            if run:
                out.append('." ' + ''.join(run) + '"')
                run = []
            out.append(f'{o} emit')
    if run:
        out.append('." ' + ''.join(run) + '"')
    return out


def emit_trawl(raw):
    left, right = raw.split(D)
    items = _trawl_chunks(left)
    items.append('." ' + D + '"')
    items.extend(_trawl_chunks(right))
    return _make_source(' '.join(items) + '\n', raw)


def _unused_tag(s):
    i = 0
    while f'@@T{i}@@' in s:
        i += 1
    return f'@@T{i}@@'


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({json.dumps(body)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {
    'nim64017': emit_nim,
    'koka64017': emit_koka,
    'opa64017': emit_opa,
    'whiley64017': emit_whiley,
    'calcit64017': emit_calcit,
    'dreamlisp64017': emit_dreamlisp,
    'nomad64017': emit_nomad,
    'trawl64017': emit_trawl,
}

labels = {
    'nim64017': ['Nim', 'Nim imperative and metaprogramming subset / CPython WASI'],
    'koka64017': ['Koka', 'Koka effect-typed functional subset / CPython WASI'],
    'opa64017': ['Opa', 'Opa full-stack functional subset / CPython WASI'],
    'whiley64017': ['Whiley', 'Whiley verified imperative subset / CPython WASI'],
    'calcit64017': ['Calcit', 'Calcit Cirru-Lisp functional subset / CPython WASI'],
    'dreamlisp64017': ['dreamlisp', 'DreamLisp Clojure-inspired Lisp subset / CPython WASI'],
    'nomad64017': ['Nomad', 'Nomad functional/lattice esolang subset / CPython WASI'],
    'trawl64017': ['Trawl', 'Trawl number-theory stack subset / CPython WASI'],
}

tests = {
    'nim64017': [
        (
            'proc sumTo(n: int): int =\n'
            '  var acc = 0\n'
            '  for i in 1..n:\n'
            '    acc += i\n'
            '  return acc\n'
            'echo "sum=", sumTo(5)\n',
            'sum=15\n',
        ),
        (
            'let xs = @["A", "B"]\n'
            'var ys = xs\n'
            'ys.add("C")\n'
            'for idx, item in ys:\n'
            '  if idx == 1:\n'
            '    stdout.write(item & ":")\n'
            '  elif idx == 2:\n'
            '    stdout.write(item)\n',
            'B:C',
        ),
        (
            'when isMainModule:\n'
            '  var k = 17\n'
            '  while k > 5:\n'
            '    k = k div 2\n'
            '  echo $k & ":" & $(17 mod 5)\n',
            '4:2\n',
        ),
    ],
    'koka64017': [
        (
            'effect choice {\n'
            '  ctl choose(q: string): bool\n'
            '}\n'
            'fun coffee(): <choice,console> int {\n'
            '  val a = choose("sugar?")\n'
            '  val b = choose("milk?")\n'
            '  if a then (if b then 3 else 2) else 1\n'
            '}\n'
            'fun main() {\n'
            '  val r = handle( { coffee() } ) {\n'
            '    ctl choose(req) {\n'
            '      println(req)\n'
            '      resume(True)\n'
            '    }\n'
            '  }\n'
            '  print(show(r))\n'
            '}\n',
            'sugar?\nmilk?\n3',
        ),
        (
            'fun fact(n: int): int {\n'
            '  if n <= 1 then 1 else n * fact(n - 1)\n'
            '}\n'
            'fun main() {\n'
            '  println("5!=" ++ show(fact(5)))\n'
            '}\n',
            '5!=120\n',
        ),
        (
            'effect ask {\n'
            '  ctl pick(tag: string): string\n'
            '}\n'
            'fun main() {\n'
            '  var count := 0\n'
            '  with ctl pick(t) {\n'
            '    count := count + 1\n'
            '    resume(t ++ "!")\n'
            '  }\n'
            '  val out = pick("ok")\n'
            '  print(out ++ ":" ++ show(count))\n'
            '}\n',
            'ok!:1',
        ),
    ],
    'opa64017': [
        (
            'lang = "Opa";\n'
            'ver = 1;\n'
            'println("I love {lang} v{ver}!");\n',
            'I love Opa v1!\n',
        ),
        (
            'function label(n) {\n'
            '  match (n) {\n'
            '    | 0: "zero"\n'
            '    | 1: "one"\n'
            '    | _: "many"\n'
            '  }\n'
            '}\n'
            'print(String.concat("-", [label(0), label(1), label(7)]));\n',
            'zero-one-many',
        ),
        (
            'rec = {name: "opa", val: 42};\n'
            'if (rec.val > 40) print(rec.name <> "=" <> Int.to_string(rec.val)) else print("no");\n',
            'opa=42',
        ),
    ],
    'whiley64017': [
        (
            'import whiley.lang.System\n\n'
            'method main(System.Console console):\n'
            '    int i = 0\n'
            '    int sum = 0\n'
            '    while i < 5:\n'
            '        sum = sum + i\n'
            '        i = i + 1\n'
            '    console.out.println(sum)\n',
            '10\n',
        ),
        (
            'import whiley.lang.System\n\n'
            'function abs(int x) -> int:\n'
            '    if x < 0:\n'
            '        return -x\n'
            '    else:\n'
            '        return x\n\n'
            'method main(System.Console console):\n'
            '    console.out.print(abs(-42))\n',
            '42',
        ),
        (
            'import whiley.lang.System\n\n'
            'method main(System.Console console):\n'
            '    int[] xs = [10, 20, 30]\n'
            '    console.out.print(|xs|)\n'
            '    console.out.print(":")\n'
            '    console.out.print(xs[1])\n',
            '3:20',
        ),
    ],
    'calcit64017': [
        (
            'defn greet (name)\n'
            '  println $ str |"Hello, " name\n'
            'greet |Calcit\n',
            'Hello, Calcit\n',
        ),
        (
            'let\n'
            '  (xs (range 1 5))\n'
            '  println $ foldl (map xs (fn (x) (* x 2))) 0 +\n',
            '20\n',
        ),
        (
            'defn fib (n)\n'
            '  if (< n 2) n\n'
            '    + (fib (- n 1)) (fib (- n 2))\n'
            'print (fib 7)\n',
            '13',
        ),
    ],
    'dreamlisp64017': [
        (
            '(defn square [x] (* x x))\n'
            '(let [a 3 b 4]\n'
            '  (println (str (+ (square a) (square b)))))\n',
            '25\n',
        ),
        (
            '(def nums [1 2 3 4])\n'
            '(println (reduce + 0 (map (fn [x] (* x 10)) nums)))\n',
            '100\n',
        ),
        (
            '(defn fact [n] (if (= n 0) 1 (* n (fact (- n 1)))))\n'
            '(print (fact 5))\n',
            '120',
        ),
    ],
    'nomad64017': [
        (
            'main = "hello, " ++ "nomad" |> writeLine\n',
            'hello, nomad\n',
        ),
        (
            'fact n = match n with | 0 -> 1 | k -> k * fact (k - 1)\n'
            'main = fact 5 |> toString |> writeLine\n',
            '120\n',
        ),
        (
            'rec = {a = 6, b = 7}\n'
            'main = let p = rec.a * rec.b in write "p=" >> write (toString p)\n',
            'p=42',
        ),
    ],
    'trawl64017': [
        (
            ': flow dup 10 digsum dup * + ;\n'
            '1 4 [ swap dup . flow swap 1 - ] drop drop\n',
            '1 2 6 42 ',
        ),
        (
            '." hi" 34 emit ." !"\n',
            'hi"!',
        ),
        (
            '5 3 > if ." yes" else ." no" then\n',
            'yes',
        ),
    ],
}

bad = {
    'nim64017': [
        'if 1 == 1\n  echo "no colon"\n',
        'echo "unclosed\n',
        'unknown_proc(1)\n',
    ],
    'koka64017': [
        'fun main() {\n  println("unclosed")\n',
        'effect e { ctl ping(x: int): int }\nfun main() { ping(1) }\n',
        'fun main() { println(missing_var) }\n',
    ],
    'opa64017': [
        'println("bad {interp");\n',
        'function f(x) { return x;\n',
        'println(unknown_var);\n',
    ],
    'whiley64017': [
        'import whiley.lang.System\nmethod main(System.Console console):\n',
        'import whiley.lang.System\nmethod main(System.Console console)\n    console.out.print(1)\n',
        'import whiley.lang.System\nmethod main(System.Console console):\n    nope(1)\n',
    ],
    'calcit64017': [
        '(println |unclosed\n',
        '(no-such-fn 1)\n',
        'defn f (a b) (+ a b)\n(f 1)\n',
    ],
    'dreamlisp64017': [
        '(println [1 2)\n',
        '(unknown-sym 1)\n',
        '(let [a] a)\n',
    ],
    'nomad64017': [
        'x = 42\n',
        'main = match 9 with | 0 -> write "zero"\n',
        'main = write "unclosed\n',
    ],
    'trawl64017': [
        '." unclosed\n',
        ': broken dup\n',
        'drop\n',
    ],
}

refs = {
    'nim64017': 'en.wikipedia.org/wiki/Nim_(programming_language)',
    'koka64017': 'github.com/koka-lang/koka',
    'opa64017': 'github.com/MLstate/opalang',
    'whiley64017': 'github.com/Whiley/WhileyCompiler',
    'calcit64017': 'github.com/calcit-lang/calcit',
    'dreamlisp64017': 'github.com/jsloop42/dreamlisp',
    'nomad64017': 'esolangs.org/wiki/Nomad',
    'trawl64017': 'github.com/connabyss/trawl',
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(s)) >= 2 for s in zip(*ts)), k
        reg(k, 'python', ['-B', '/tools/exp64017a.py', k], ts, refs[k])

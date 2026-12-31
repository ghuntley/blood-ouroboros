D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    if not s:
        return ''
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_almide(s):
    return _esc_dq(s).replace('$', '\\$')


def _esc_parser3(s):
    if not s:
        return ''
    out = []
    for ch in s:
        o = ord(ch)
        if ch in '^$#{}()[];@':
            out.append('^' + ch)
        elif ch != '\n' and (o < 32 or o >= 127):
            out.append(f'^x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_almide(raw):
    left, right = raw.split(D)
    parts = ['effect fn main() -> Result[Unit, String] = {.\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_almide(ch) + '")\n')
    parts.append('  print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_almide(ch) + '")\n')
    parts.append('  ok(())\n}\n')
    return _make_source(raw, ''.join(parts), 'almide64006')


def emit_datascript(raw):
    left, right = raw.split(D)
    parts = ['(print\n']
    for ch in _chunk(left):
        parts.append('  "' + _esc_dq(ch) + '"\n')
    parts.append('  "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  "' + _esc_dq(ch) + '"\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'datascript64006')


def emit_ela(raw):
    left, right = raw.split(D)
    parts = ['open monad io\n\n_ = do\n']
    for ch in _chunk(left):
        parts.append('  putStr "' + _esc_dq(ch) + '"\n')
    parts.append('  putStr "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  putStr "' + _esc_dq(ch) + '"\n')
    parts.append('  ::: IO\n')
    return _make_source(raw, ''.join(parts), 'ela64006')


def emit_kalyn(raw):
    left, right = raw.split(D)
    parts = ['(def main (do\n']
    for ch in _chunk(left):
        parts.append('  (put-str "' + _esc_dq(ch) + '")\n')
    parts.append('  (put-str "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (put-str "' + _esc_dq(ch) + '")\n')
    parts.append('))\n')
    return _make_source(raw, ''.join(parts), 'kalyn64006')


def emit_oz(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('{System.printInfo "' + _esc_dq(ch) + '"}\n')
    parts.append('{System.printInfo "' + D + '"}\n')
    for ch in _chunk(right):
        parts.append('{System.printInfo "' + _esc_dq(ch) + '"}\n')
    return _make_source(raw, ''.join(parts), 'oz64006')


def emit_parser3(raw):
    left, right = raw.split(D)
    text = _esc_parser3(left) + D + _esc_parser3(right)
    return _make_source(raw, text, 'parser364006')


def emit_slash(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'slash64006')


def emit_z3(raw):
    if not raw.endswith('\n'):
        raise ValueError('Z3 SMT-LIB echo requires trailing LF')
    left, right = raw[:-1].split(D)
    text = '(echo "' + left.replace('"', '""') + D + right.replace('"', '""') + '")\n'
    return _make_source(raw, text, 'z364006')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'almide64006': emit_almide,
    'datascript64006': emit_datascript,
    'ela64006': emit_ela,
    'kalyn64006': emit_kalyn,
    'oz64006': emit_oz,
    'parser364006': emit_parser3,
    'slash64006': emit_slash,
    'z364006': emit_z3,
}


SPECS = {
    'almide64006': (
        'Almide',
        'Effect-tracked functional language with fn vs effect fn, ${...} interpolation, pipes |> and match / CPython WASI',
        'github.com/almide/almide',
        [
            (
                'fn greet(name: String) -> String = "Hello, ${name}!"\n'
                'fn fact(n: Int) -> Int = if n <= 1 then 1 else n * fact(n - 1)\n'
                'effect fn main() -> Result[Unit, String] = {.\n'
                '  let msg = greet("Almide")\n'
                '  println("${msg} 5!=${fact(5)}")\n'
                '  ok(())\n'
                '}\n',
                'Hello, Almide! 5!=120\n',
            ),
            (
                'fn double(x: Int) -> Int = x * 2\n'
                'fn gt4(x: Int) -> Bool = x > 4\n'
                'effect fn main() -> Result[Unit, String] = {.\n'
                '  let total = [1, 2, 3, 4] |> map(double) |> filter(gt4) |> sum()\n'
                '  println("sum=${total}")\n'
                '  ok(())\n'
                '}\n',
                'sum=14\n',
            ),
            (
                'fn unwrap_or(r: Result[Int, String], fallback: Int) -> Int = match r {\n'
                '  ok(v) => v,\n'
                '  err(_) => fallback\n'
                '}\n'
                'effect fn main() -> Result[Unit, String] = {.\n'
                '  println("${unwrap_or(ok(42), 0)}:${unwrap_or(err("x"), 9)}")\n'
                '  ok(())\n'
                '}\n',
                '42:9\n',
            ),
            (
                emit_almide('a"b\\c$d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c$d\nZ',
            ),
        ],
        'fn illegal() -> Unit = println("pure violation")\neffect fn main() -> Result[Unit, String] = {.\n  illegal()\n  ok(())\n}\n',
    ),
    'datascript64006': (
        'datascript',
        'Immutable Clojure/EDN Datalog database & query engine with create-conn, transact! and q :find/:where / CPython WASI',
        'github.com/tonsky/DataScript',
        [
            (
                '(def schema {:person/friend {:db/cardinality :db.cardinality/many}})\n'
                '(def conn (d/create-conn schema))\n'
                '(d/transact! conn [[:db/add 1 :person/name "Alice"]\n'
                '                   [:db/add 1 :person/age 30]\n'
                '                   [:db/add 2 :person/name "Bob"]\n'
                '                   [:db/add 2 :person/age 25]])\n'
                '(println (d/q \'[:find ?name ?age :where [?e :person/name ?name] [?e :person/age ?age] [(> ?age 26)]] @conn))\n',
                '#{["Alice" 30]}\n',
            ),
            (
                '(def conn (d/create-conn))\n'
                '(d/transact! conn [{:db/id 1 :dept "eng" :lead 2}\n'
                '                   {:db/id 2 :name "Ada"}])\n'
                '(println (d/q \'[:find ?n . :where [?d :dept "eng"] [?d :lead ?l] [?l :name ?n]] @conn))\n',
                'Ada\n',
            ),
            (
                '(def conn (d/create-conn {:tag {:db/cardinality :db.cardinality/many}}))\n'
                '(d/transact! conn [[:db/add 10 :tag "a"] [:db/add 10 :tag "b"] [:db/retract 10 :tag "a"]])\n'
                '(println (d/q \'[:find [?t ...] :where [10 :tag ?t]] @conn))\n',
                '["b"]\n',
            ),
            (
                emit_datascript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(d/q \'[:find ?x :where [?x :missing]] missing_db)\n',
    ),
    'ela64006': (
        'Ela',
        'Voronkov strict/lazy functional ML/Haskell language with open monad io, pattern match, & thunks and putStr / CPython WASI',
        'rosettacode.org/wiki/Category:Ela',
        [
            (
                'open monad io\n\n'
                'fib n | n <= 1 = n\n'
                '      | otherwise = fib (n - 1) + fib (n - 2)\n\n'
                '_ = do\n'
                '  putStr "fib8="\n'
                '  putStrLn (show (fib 8))\n'
                '  ::: IO\n',
                'fib8=21\n',
            ),
            (
                'open monad io\n\n'
                'evalLazy x = match x with\n'
                '  | (a, b) -> force a + force b\n\n'
                '_ = putStrLn (show (evalLazy (& (3 * 4), & (5 + 6)))) ::: IO\n',
                '23\n',
            ),
            (
                'open monad io\n\n'
                'res = [x * x | x <- [1..5], x % 2 == 1] |> sum\n'
                '_ = putStrLn (show res) ::: IO\n',
                '35\n',
            ),
            (
                emit_ela('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '_ = putStrLn "missing open monad io" ::: IO\n',
    ),
    'kalyn64006': (
        'Kalyn',
        'Radon Rosborough strict Haskell-in-S-expressions language with def, let, lambda, list ops and put-str / CPython WASI',
        'github.com/radian-software/kalyn',
        [
            (
                '(def (fact n)\n'
                '  (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(def main (do\n'
                '  (put-str "6!=")\n'
                '  (print (fact 6))))\n',
                '6!=720\n',
            ),
            (
                '(def (even? x) (= (mod x 2) 0))\n'
                '(def main\n'
                '  (let ((xs (filter even? (range 1 6)))\n'
                '        (sq (map (lambda (n) (* n n)) xs)))\n'
                '    (print (foldl + 0 sq))))\n',
                '56\n',
            ),
            (
                '(def main\n'
                '  (cond\n'
                '    ((= 1 2) (put-str-ln "no"))\n'
                '    (else (put-str-ln (str-cat "len=" (show (len (list 10 20 30))))))))\n',
                'len=3\n',
            ),
            (
                emit_kalyn('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(def main (print (head (list))))\n',
    ),
    'oz64006': (
        'Oz',
        'Mozart/Oz multiparadigm language with fun/proc, local dataflow threads, pattern case and System.printInfo / CPython WASI',
        'en.wikipedia.org/wiki/Oz_(programming_language)',
        [
            (
                'fun {Fact N}\n'
                '  if N == 0 then 1 else N * {Fact N - 1} end\n'
                'end\n'
                '{System.showInfo "5!="# {Fact 5}}\n',
                '5!=120\n',
            ),
            (
                'local X Y in\n'
                '  thread {System.printInfo X# Y# "\\n"} end\n'
                '  Y = 42\n'
                '  X = "val="\n'
                'end\n',
                'val=42\n',
            ),
            (
                'fun {SumList Xs}\n'
                '  case Xs of nil then 0\n'
                '  [] H|T then H + {SumList T}\n'
                '  end\n'
                'end\n'
                '{System.show {SumList [10 20 30]}}\n',
                '60\n',
            ),
            (
                emit_oz('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'local X in {System.show X} end\n',
    ),
    'parser364006': (
        'Parser3',
        'Art. Lebedev macro-template OOP language with literal text, ^if, ^for, $var, @method and ^ escapes / CPython WASI',
        'parser.ru',
        [
            (
                '@greet[who]\n'
                'Hello, $who!\n'
                '@end\n'
                '$n(21)\n'
                '^if($n * 2 == 42){^greet[Parser3]}{bad}\n',
                'Hello, Parser3!\n',
            ),
            (
                '# Loop demo\n'
                '$sum(0)\n'
                '^for[i](1;4){$sum($sum + $i)$i^;}\n'
                'sum=^eval($sum)\n',
                '1;2;3;4;\nsum=10\n',
            ),
            (
                '^rem{ignored comment}lit:^^$$^#\n',
                'lit:^$#\n',
            ),
            (
                emit_parser3('a^b$c#d{e}[f](g);h@i\n__INSERT_TABLE__').replace(D, 'Z'),
                'a^b$c#d{e}[f](g);h@i\nZ',
            ),
        ],
        '^if(1){unclosed\n',
    ),
    'slash64006': (
        'Slash',
        'Somerville Ruby/PHP-inspired web scripting language with def, class, if/elsif, while, for, echo and print / CPython WASI',
        'github.com/slash-lang/slash',
        [
            (
                'class Acc {\n'
                '  def init(start) { @v = start; }\n'
                '  def add(x) { @v = @v + x; return @v; }\n'
                '}\n'
                'a = new Acc(10);\n'
                'a.add(5);\n'
                'echo("acc=" + a.add(7));\n',
                'acc=22\n',
            ),
            (
                'def fib(n) {\n'
                '  if n <= 1 { return n; }\n'
                '  return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                's = 0;\n'
                'for i in [1..5] { s = s + fib(i); }\n'
                'echo("sum=" + s);\n',
                'sum=12\n',
            ),
            (
                'x = 3;\n'
                'if x == 1 { echo("one"); } elsif x == 3 { echo("three"); } else { echo("other"); }\n',
                'three\n',
            ),
            (
                emit_slash('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'echo(missing_var);\n',
    ),
    'z364006': (
        'Z3',
        'SMT-LIB 2.0 constraint solver with declare-const, assert, push/pop, QF_LIA solving, check-sat, get-value and echo / CPython WASI',
        'github.com/Z3Prover/z3',
        [
            (
                '(set-logic QF_LIA)\n'
                '(declare-const x Int)\n'
                '(declare-const y Int)\n'
                '(assert (= (+ x y) 10))\n'
                '(assert (= (- x y) 4))\n'
                '(check-sat)\n'
                '(get-value (x y))\n',
                'sat\n((x 7) (y 3))\n',
            ),
            (
                '(declare-const p Bool)\n'
                '(declare-const q Bool)\n'
                '(assert (=> p q))\n'
                '(assert p)\n'
                '(push 1)\n'
                '(assert (not q))\n'
                '(check-sat)\n'
                '(pop 1)\n'
                '(check-sat)\n',
                'unsat\nsat\n',
            ),
            (
                '(declare-const a Int)\n'
                '(declare-const b Int)\n'
                '(assert (>= a 2))\n'
                '(assert (<= b 5))\n'
                '(assert (= (* a b) 15))\n'
                '(check-sat)\n'
                '(get-value (a b))\n',
                'sat\n((a 3) (b 5))\n',
            ),
            (
                emit_z3('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        '(check-sat\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64006a.py', k], tests, ref)

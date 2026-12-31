D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1 and raw.isascii()
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_str(s, quote='"'):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == quote:
            out.append('\\' + quote)
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif c == '\0':
            out.append('\\0')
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


def _escape_py_single(s):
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


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    res = "std.out.puts('" + _escape_js_single(left) + D + _escape_js_single(right) + "');\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    res = "print('" + _escape_py_single(left) + D + _escape_py_single(right) + "', end='')\n"
    assert res.count(D) == 1
    return res


def emit_clo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    return _make_source(
        raw,
        '(.putstr "' + _escape_str(left, '"') + D + _escape_str(right, '"') + '")\n',
        'clo81057',
    )


def emit_mappy(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    return _make_source(
        raw,
        'main = [give :print "' + _escape_str(left, '"') + D + _escape_str(right, '"') + '" io]\n',
        'mappy81057',
    )


def emit_klar(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Klar wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(
        raw,
        "print('" + _escape_str(left, "'") + D + _escape_str(right, "'") + "')\n",
        'klar81057',
    )


def emit_xmin(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print("' + _escape_str(left, '"') + D + _escape_str(right, '"') + '")\n',
        'xmin81057',
    )


def emit_ntl(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print "' + _escape_str(left, '"') + D + _escape_str(right, '"') + '"\n',
        'ntl81057',
    )


def emit_bars(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Bars wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(
        raw,
        '(defn main [] (println "' + _escape_str(left, '"') + D + _escape_str(right, '"') + '"))\n',
        'bars81057',
    )


def emit_mispasm(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'global _start\n\n'
        '_start\n'
        '    mov s0 "' + _escape_str(left, '"') + D + _escape_str(right, '"') + '"\n'
        '    push s0\n'
        '    call "std.print"\n'
        '    pop s0\n'
        '    hlt\n'
    )
    return _make_source(raw, prog, 'mispasm81057')


SPECS = {
    'clo81057': (
        'clo',
        'Lisp-like functional language with lambda/letrec/@ closure env and .forkstate/.eval continuations / CPython WASI',
        'https://github.com/sdingcn/clo',
        [
            (
                '{\n'
                '    (.putstr "0\\n")\n'
                '    (.putstr "1\\n")\n'
                '    letrec (state (.forkstate)) {\n'
                '        (.putstr "2\\n")\n'
                '        if (.= (.type state) 0)\n'
                '           (.putstr "3\\n")\n'
                '           (.eval state)\n'
                '    }\n'
                '}\n',
                '0\n1\n2\n2\n3\n',
            ),
            (
                'letrec (\n'
                '    fib lambda (n) if (.< n 2) n (.+ (fib (.- n 1)) (fib (.- n 2)))\n'
                '    fact lambda (n) if (.<= n 1) 1 (.* n (fact (.- n 1)))\n'
                ') {\n'
                '    (.putstr (.itos (fib 10)))\n'
                '    (.putstr ",")\n'
                '    (.putstr (.itos (fact 5)))\n'
                '}\n',
                '55,120',
            ),
            (
                'letrec (\n'
                '    mkpt lambda (x y) lambda (msg) if (.= msg 0) x y\n'
                '    p (mkpt 12 18)\n'
                ') {\n'
                '    (.putint (.+ @ x p @ y p))\n'
                '}\n',
                '30',
            ),
        ],
        [
            'undefined_var\n',
            '(.putstr "unterminated\n',
        ],
    ),
    'mappy81057': (
        'mappy',
        'Map-centric Lisp-like functional language with :keywords/(k v) maps/lazy args/partial application/give-take / CPython WASI',
        'https://github.com/PolyglotSymposium/mappy',
        [
            (
                'person = (:type :person, :job (:title :hacker-pro, :role :builder))\n'
                'updated = [give :title :arch [take :job person]]\n'
                'main = [give :print [to-str [:title updated]] io]\n',
                ':arch',
            ),
            (
                'if cond (then) (else) = [[default-take [take :truthy cond] (:false else) then]]\n'
                'boolify b = [default-take b (:true true) false]\n'
                'sum-list xs = [if [boolify [empty? xs]] 0 let first = [take :head xs] rest = [take :tail xs] in [add first [sum-list rest]]]\n'
                'main = [give :print [to-str [sum-list (| 10 20 12 |)]] io]\n',
                '42',
            ),
            (
                'add-two = [add 2]\n'
                'apply-twice f x = [f [f x]]\n'
                'main = [give :print [str-cat "v=" [to-str [apply-twice add-two 5]]] io]\n',
                'v=9',
            ),
        ],
        [
            'main = [take :missing (:a :b)]\n',
            'x = (:only_one_item)\nmain = x\n',
        ],
    ),
    'klar81057': (
        'klar',
        'Statically typed progressive language with func/when pattern matching/for-in/lists/maps/string interpolation / CPython WASI',
        'https://github.com/klarlanguage/klar',
        [
            (
                'func factorial(n: Int) = when n {\n'
                '    <= 1 -> 1\n'
                '    _ -> n * factorial(n - 1)\n'
                '}\n'
                'numbers := [2, 3, 4, 5]\n'
                'for num in numbers {\n'
                '    print("Factorial of {num}: {factorial(num)}")\n'
                '}\n',
                'Factorial of 2: 2\nFactorial of 3: 6\nFactorial of 4: 24\nFactorial of 5: 120\n',
            ),
            (
                'public func sum(a, b: Int) = a + b\n'
                'func describe(pair: (String, Int)?) -> String {\n'
                '    when pair {\n'
                '        none -> return "empty"\n'
                '        (lang, _) -> return lang\n'
                '    }\n'
                '}\n'
                'print(describe(("klar", sum(3, 4))))\n'
                'print(describe(none))\n',
                'klar\nempty\n',
            ),
            (
                'counts := #{"a": 10, "b": 25}\n'
                'url := \'https://example.org/{raw}\'\n'
                'if counts["a"] + counts["b"] > 30 {\n'
                '    print("{url}:{counts[\'b\']}")\n'
                '} else {\n'
                '    print("low")\n'
                '}\n',
                'https://example.org/{raw}:25\n',
            ),
        ],
        [
            'print(no_such_var)\n',
            'x := when 5 { 1 -> 10 }\n',
        ],
    ),
    'xmin81057': (
        'extended-min',
        'Indentation-sensitive 8/16/32-bit systems language with char/int/long/:=/sized buffers/hex blobs/def & ref / CPython WASI',
        'https://github.com/michaelkamprath/extended-min',
        [
            (
                'def push_double(int &s, int x):\n'
                '  append(s, x * 2)\n'
                'int stack[16]\n'
                'empty(stack)\n'
                'append(stack, 10)\n'
                'push_double(&stack, 15)\n'
                'print(len(stack), "/", sizeof(stack), "/", pop(stack), "/", pop(stack), "\\n")\n',
                '2/16/30/10\n',
            ),
            (
                'char v = 224\n'
                'if v == 0xe0:\n'
                '  print(v - 5, ":", (v - 5) and 0xff, ":", int(v), "\\n")\n'
                'char blob = $(\n'
                '  0x4f, 0x4b\n'
                ')\n'
                'print(blob)\n',
                '-37:219:-32\nOK',
            ),
            (
                'long Big := 70000\n'
                'char Tag := "XM"\n'
                'long acc = Big\n'
                'int i = 3\n'
                'while i > 0:\n'
                '  acc += 500\n'
                '  i -= 1\n'
                'print(Tag _ ":" , acc)\n',
                'XM:71500',
            ),
        ],
        [
            'char buf[2] = 1, 2, 3\n',
            'char c = 300\n',
        ],
    ),
    'ntl81057': (
        'non-turing-lang',
        'Shunting-Yard infix-to-RPN scripting language with indented if/bounded while loops/read/print/println / CPython WASI',
        'https://github.com/Ahmad-Faraj/non-turing-lang',
        [
            (
                'a = 3 + 5 * 2 ** 3 - 4 % 3\n'
                'b = (12 ^ 5) | 2\n'
                'print a\n'
                'print ":"\n'
                'println b\n',
                '42:11\n',
            ),
            (
                'n = 5\n'
                'acc = 1\n'
                'while n > 1\n'
                '    acc = acc * n\n'
                '    n = n - 1\n'
                'if acc == 120 && 1 < 2\n'
                '    println acc\n',
                '120\n',
            ),
            (
                'x = -7\n'
                'y = !0 || 0\n'
                'if x < 0 && y == 1\n'
                '    print "neg="\n'
                '    println x + 10\n',
                'neg=3\n',
            ),
        ],
        [
            'x = 10 / 0\n',
            'println undefined_var\n',
        ],
    ),
    'bars81057': (
        'bars-lang',
        'Clojure-syntax systems language with defn/let/cond/loop-recur/fn/vectors/maps/sets/deftype-match / CPython WASI',
        'https://github.com/katehonz/bars-lang',
        [
            (
                '(defn factorial [n]\n'
                '  (loop [i n acc 1]\n'
                '    (if (= i 0)\n'
                '      acc\n'
                '      (recur (- i 1) (* acc i)))))\n'
                '(defn classify [x]\n'
                '  (cond\n'
                '    (= x 120) "five-fact"\n'
                '    :else "other"))\n'
                '(defn main []\n'
                '  (println (str-concat (classify (factorial 5)) ":" (factorial 6))))\n',
                'five-fact:720\n',
            ),
            (
                '(defn main []\n'
                '  (let [v [1 [2 3] 4]\n'
                '        m (map)\n'
                '        s (set)]\n'
                '    (push v 5)\n'
                '    (map-set m 1 (get (get v 1) 1))\n'
                '    (set-add s 9)\n'
                '    (println (str-concat (count v) "," (map-get m 1) "," (set-contains? s 9)))))\n',
                '4,3,1\n',
            ),
            (
                '(deftype Result [Ok i64] [Err i64])\n'
                '(defn handle [res]\n'
                '  (match res\n'
                '    (Ok v) (+ v 1)\n'
                '    (Err e) (* e -1)))\n'
                '(defn main []\n'
                '  (let [incfn (fn [x] (+ x 10))]\n'
                '    (println (str-concat (handle (Ok 41)) "/" (incfn (handle (Err -5)))))))\n',
                '42/15\n',
            ),
        ],
        [
            '(defn main [] (println missing_sym))\n',
            '(deftype Opt [Some i64] [None])\n(defn main [] (match None (Some x) x))\n',
        ],
    ),
    'mispasm81057': (
        'MispASM',
        'High-level assembly-syntax language with const/var/global _start/typed registers/cmp-branch/fcal-ret/std.print / CPython WASI',
        'https://github.com/antosmichael07/MispASM',
        [
            (
                'const:\n'
                '    prefix "sum="\n'
                'var:\n'
                '    acc 0\n'
                'global _start\n\n'
                '_start\n'
                '    set acc 10\n'
                '    add acc 32\n'
                '    mov s0 prefix\n'
                '    push s0\n'
                '    call "std.print"\n'
                '    pop s0\n'
                '    push rli\n'
                '    call "std.print"\n'
                '    pop li0\n'
                '    hlt\n',
                'sum=42',
            ),
            (
                'global _start\n\n'
                '_start\n'
                '    mov li0 1\n'
                '    mov li1 1\n'
                '    label loop\n'
                '    cmp li1 5\n'
                '    jg done\n'
                '    mul li0 li1\n'
                '    mov li0 rli\n'
                '    inc li1\n'
                '    jmp loop\n'
                '    label done\n'
                '    push li0\n'
                '    call "std.print"\n'
                '    pop li0\n'
                '    hlt\n',
                '120',
            ),
            (
                'global _start\n\n'
                '_calc\n'
                '    xor lli0 i64-15\n'
                '    shl rlli 2\n'
                '    ret\n\n'
                '_start\n'
                '    mov lli0 i64-6\n'
                '    fcal _calc\n'
                '    push rlli\n'
                '    call "std.print"\n'
                '    pop lli1\n'
                '    hlt\n',
                '36',
            ),
        ],
        [
            'const:\n    c 1\nglobal _start\n_start\n    set c 2\n    hlt\n',
            'global _start\n_start\n    pop s0\n    hlt\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}

wrap = {
    'clo81057': emit_clo,
    'mappy81057': emit_mappy,
    'klar81057': emit_klar,
    'xmin81057': emit_xmin,
    'ntl81057': emit_ntl,
    'bars81057': emit_bars,
    'mispasm81057': emit_mispasm,
}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81057a.py', k], tests, ref)

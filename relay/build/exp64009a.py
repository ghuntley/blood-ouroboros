D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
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


def _esc_snowball(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch in ("'", '{', '}') or o < 32 or o >= 127:
            out.append(f'{{{o:02x}}}')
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


def emit_clips(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(printout t "' + _esc_dq(ch) + '")\n')
    parts.append('(printout t "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(printout t "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'clips64009')


def emit_verilog(raw):
    left, right = raw.split(D)
    parts = ['module Emit;\ninitial begin\n']
    for ch in _chunk(left):
        parts.append('  $write("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  $write("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  $write("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('end\nendmodule\n')
    return _make_source(raw, ''.join(parts), 'verilog64009')


def emit_quint(raw):
    left, right = raw.split(D)
    parts = ['module Emit {\n  run emit = all {\n']
    for ch in _chunk(left):
        parts.append('    write("' + _esc_dq(ch) + '"),\n')
    parts.append('    write("' + D + '"),\n')
    for ch in _chunk(right):
        parts.append('    write("' + _esc_dq(ch) + '"),\n')
    parts.append('    true\n  }\n}\n')
    return _make_source(raw, ''.join(parts), 'quint64009')


def emit_snowball(raw):
    left, right = raw.split(D)
    parts = ['define stem as (\n']
    for ch in _chunk(left):
        parts.append("  write '" + _esc_snowball(ch) + "'\n")
    parts.append("  write '" + D + "'\n")
    for ch in _chunk(right):
        parts.append("  write '" + _esc_snowball(ch) + "'\n")
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'snowball64009')


def emit_borgo(raw):
    left, right = raw.split(D)
    parts = ['use fmt\nfn main() {\n']
    for ch in _chunk(left):
        parts.append('  fmt.Print("' + _esc_dq(ch) + '")\n')
    parts.append('  fmt.Print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  fmt.Print("' + _esc_dq(ch) + '")\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'borgo64009')


def emit_alumina(raw):
    left, right = raw.split(D)
    parts = ['fn main() {\n']
    for ch in _chunk(left):
        parts.append('  print!("{}", "' + _esc_dq(ch) + '");\n')
    parts.append('  print!("{}", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print!("{}", "' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'alumina64009')


def emit_flatline(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(print "' + _esc_dq(ch) + '")\n')
    parts.append('(print "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(print "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'flatline64009')


def emit_dern(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(print "' + _esc_dq(ch) + '")\n')
    parts.append('(print "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(print "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'dern64009')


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
    'clips64009': emit_clips,
    'verilog64009': emit_verilog,
    'quint64009': emit_quint,
    'snowball64009': emit_snowball,
    'borgo64009': emit_borgo,
    'alumina64009': emit_alumina,
    'flatline64009': emit_flatline,
    'dern64009': emit_dern,
}

SPECS = {
    'clips64009': (
        'CLIPS',
        'NASA forward-chaining production rule agenda with deffacts, defrule salience, pattern binding, retract, assert and printout / CPython WASI',
        'en.wikipedia.org/wiki/CLIPS_(programming_language)',
        [
            (
                '(deffacts init (count 1) (limit 3))\n'
                '(defrule step\n'
                '  ?f <- (count ?n)\n'
                '  (limit ?m)\n'
                '  (test (< ?n ?m))\n'
                '=>\n'
                '  (retract ?f)\n'
                '  (assert (count (+ ?n 1)))\n'
                '  (printout t "step=" ?n crlf))\n'
                '(defrule done\n'
                '  (declare (salience -10))\n'
                '  (count ?n)\n'
                '=>\n'
                '  (printout t "final=" ?n crlf))\n'
                '(reset)\n'
                '(run)\n',
                'step=1\nstep=2\nfinal=3\n',
            ),
            (
                '(defrule high\n'
                '  (declare (salience 10))\n'
                '  (alert ?x)\n'
                '=>\n'
                '  (printout t "HI:" ?x crlf))\n'
                '(defrule low\n'
                '  (declare (salience 1))\n'
                '  (alert ?x)\n'
                '=>\n'
                '  (printout t "LO:" ?x crlf))\n'
                '(assert (alert fire))\n'
                '(run)\n',
                'HI:fire\nLO:fire\n',
            ),
            (
                '(defrule missing\n'
                '  (item ?x)\n'
                '  (not (done ?x))\n'
                '=>\n'
                '  (assert (done ?x))\n'
                '  (printout t "proc:" ?x crlf))\n'
                '(assert (item A))\n'
                '(assert (item B))\n'
                '(assert (done A))\n'
                '(run)\n',
                'proc:B\n',
            ),
            (
                emit_clips('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(defrule bad (item ?x) => (printout t ?unbound crlf))\n(assert (item 1))\n(run)\n',
    ),
    'verilog64009': (
        'Verilog',
        'IEEE 1364 HDL simulator with reg/wire/parameter, initial/always @(posedge), #delay, <= non-blocking and $display / CPython WASI',
        'en.wikipedia.org/wiki/Verilog',
        [
            (
                'module Counter;\n'
                'reg clk = 0;\n'
                'reg [3:0] cnt = 0;\n'
                'initial begin\n'
                '  #5 clk = 1;\n'
                '  #5 clk = 0;\n'
                '  #5 clk = 1;\n'
                '  #5 clk = 0;\n'
                '  #1 $display("CNT=%d", cnt);\n'
                '  $finish;\n'
                'end\n'
                'always @(posedge clk) begin\n'
                '  cnt <= cnt + 1;\n'
                'end\n'
                'endmodule\n',
                'CNT=2\n',
            ),
            (
                'module NBA;\n'
                'reg [7:0] a = 8\'h0A;\n'
                'reg [7:0] b = 8\'h14;\n'
                'initial begin\n'
                '  a <= b;\n'
                '  b <= a;\n'
                '  #1 $display("a=%d b=%d", a, b);\n'
                'end\n'
                'endmodule\n',
                'a=20 b=10\n',
            ),
            (
                'module Loop;\n'
                'integer i;\n'
                'integer acc = 0;\n'
                'initial begin\n'
                '  for (i = 1; i <= 5; i = i + 1) begin\n'
                '    acc = acc + i;\n'
                '  end\n'
                '  $display("SUM=%d", acc);\n'
                'end\n'
                'endmodule\n',
                'SUM=15\n',
            ),
            (
                emit_verilog('a"b\\c\nd%e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd%e\nZ',
            ),
        ],
        'module Bad;\ninitial begin\n  x = 1;\nend\nendmodule\n',
    ),
    'quint64009': (
        'Quint',
        'Informal Systems TLA+-based specification language with Set/Map/List, pure def, action transitions, forall/exists/fold and run / CPython WASI',
        'github.com/informalsystems/quint',
        [
            (
                'module Spec {\n'
                '  pure val S = Set(1, 2, 3, 4)\n'
                '  pure def evenSum = S.filter(x => x % 2 == 0).fold(0, (a, x) => a + x)\n'
                '  run check = all {\n'
                '    assert(S.exists(x => x == 3)),\n'
                '    print(evenSum)\n'
                '  }\n'
                '}\n',
                '6\n',
            ),
            (
                'module Bank {\n'
                '  var bal: str -> int\n'
                '  action init = {\n'
                '    bal\' = Map("alice" -> 10, "bob" -> 5)\n'
                '  }\n'
                '  action send(from, to, amt) = {\n'
                '    bal\' = bal.put(from, bal.get(from) - amt).put(to, bal.get(to) + amt)\n'
                '  }\n'
                '  run sim = init.then(send("alice", "bob", 4)).then(print(bal.get("bob")))\n'
                '}\n',
                '9\n',
            ),
            (
                'module Quant {\n'
                '  pure val R = 1.to(4)\n'
                '  run main = all {\n'
                '    assert(R.forall(x => x > 0)),\n'
                '    print(R.map(x => x * x))\n'
                '  }\n'
                '}\n',
                'Set(1, 4, 9, 16)\n',
            ),
            (
                emit_quint('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'module Fail {\n  run test = assert(1 == 2)\n}\n',
    ),
    'snowball64009': (
        'Snowball',
        'Martin Porter Snowball string-processing & stemming language with among, backwardmode, [substring], <- and write / CPython WASI',
        'en.wikipedia.org/wiki/Snowball_programming_language',
        [
            (
                '// @input running jumped cats\n'
                'externals ( stem )\n'
                'backwardmode (\n'
                '  define stem as (\n'
                '    [substring] among (\n'
                "      'ing' (delete)\n"
                "      'ed'  (delete)\n"
                "      's'   (delete)\n"
                '    )\n'
                '  )\n'
                ')\n',
                'runn\njump\ncat\n',
            ),
            (
                '// @input happiness\n'
                'externals ( stem )\n'
                'backwardmode (\n'
                '  define stem as (\n'
                '    [substring] among (\n'
                "      'iness' (<- 'y')\n"
                "      'ness'  (delete)\n"
                '    )\n'
                '  )\n'
                ')\n',
                'happy\n',
            ),
            (
                '// @input preheat\n'
                'externals ( stem )\n'
                'define stem as (\n'
                '  try (\n'
                "    ['pre'] <- 're'\n"
                '  )\n'
                ')\n',
                'reheat\n',
            ),
            (
                emit_snowball("a'b{c}d\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b{c}d\nZ",
            ),
        ],
        'define stem as ( unknown_routine )\n',
    ),
    'borgo64009': (
        'Borgo',
        'Rust-syntax Go-interop language with enum ADTs, struct, match destructuring, Option/Result ? propagation and fmt / CPython WASI',
        'github.com/borgo-lang/borgo',
        [
            (
                'use fmt\n'
                'enum NetState<T> {\n'
                '  Loading,\n'
                '  Failed(int),\n'
                '  Ok(T),\n'
                '}\n'
                'struct Resp { title: string }\n'
                'fn main() {\n'
                '  let s = NetState.Ok(Resp { title: "borgo" })\n'
                '  let msg = match s {\n'
                '    NetState.Loading => "wait",\n'
                '    NetState.Failed(c) => fmt.Sprintf("err:%d", c),\n'
                '    NetState.Ok(r) => r.title,\n'
                '  }\n'
                '  fmt.Println(msg)\n'
                '}\n',
                'borgo\n',
            ),
            (
                'use fmt\n'
                'fn safe_div(a: int, b: int) -> Result<int, string> {\n'
                '  if b == 0 { return Result.Err("div0") }\n'
                '  Result.Ok(a / b)\n'
                '}\n'
                'fn calc(x: int) -> Result<int, string> {\n'
                '  let q = safe_div(100, x)?\n'
                '  Result.Ok(q + 5)\n'
                '}\n'
                'fn main() {\n'
                '  let r1 = match calc(4) { Result.Ok(v) => v, Result.Err(_) => -1 }\n'
                '  let r2 = match calc(0) { Result.Ok(v) => v, Result.Err(e) => 0 }\n'
                '  fmt.Println(fmt.Sprintf("%d,%d", r1, r2))\n'
                '}\n',
                '30,0\n',
            ),
            (
                'use fmt\n'
                'fn main() {\n'
                '  let mut sum = 0\n'
                '  for i in 1..6 {\n'
                '    sum = sum + i\n'
                '  }\n'
                '  fmt.Println(sum)\n'
                '}\n',
                '15\n',
            ),
            (
                emit_borgo('a"b\\c\nd%e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd%e\nZ',
            ),
        ],
        'use fmt\nfn main() {\n  let x = match 3 { 1 => "one" }\n}\n',
    ),
    'alumina64009': (
        'Alumina',
        'Potpara Rust-like systems language with struct, impl methods, UFCS resolution, loops and println!/print! macros / CPython WASI',
        'github.com/tibordp/alumina',
        [
            (
                'struct Vec2 { x: i32, y: i32 }\n'
                'impl Vec2 {\n'
                '  fn dot(self: Vec2, other: Vec2) -> i32 {\n'
                '    return self.x * other.x + self.y * other.y;\n'
                '  }\n'
                '}\n'
                'fn main() {\n'
                '  let a = Vec2 { x: 3, y: 4 };\n'
                '  let b = Vec2 { x: 2, y: 5 };\n'
                '  println!("DOT={}", a.dot(b));\n'
                '}\n',
                'DOT=26\n',
            ),
            (
                'fn triple(x: i32) -> i32 { return x * 3; }\n'
                'fn main() {\n'
                '  let v = 7;\n'
                '  println!("UFCS={}", v.triple());\n'
                '}\n',
                'UFCS=21\n',
            ),
            (
                'fn main() {\n'
                '  let mut acc = 1;\n'
                '  for i in 1..6 {\n'
                '    acc = acc * i;\n'
                '  }\n'
                '  println!("FAC={}", acc);\n'
                '}\n',
                'FAC=120\n',
            ),
            (
                emit_alumina('a"b\\c\nd{}\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd{}\nZ',
            ),
        ],
        'fn main() {\n  println!("{}", missing_var);\n}\n',
    ),
    'flatline64009': (
        'Flatline',
        'BigML Lisp/S-expr dataset transformation DSL with row field access (f), cond, let, lambda, map/filter/reduce / CPython WASI',
        'github.com/bigmlcom/flatline',
        [
            (
                '; @row {"age": 25, "score": 10}\n'
                '(println (if (< (f "age") 30) (+ (f "score") 5) (f "score")))\n',
                '15\n',
            ),
            (
                '(println (reduce (lambda (a b) (+ a b)) 0 (map (lambda (x) (* x x)) (filter (lambda (x) (> x 1)) (list 1 2 3)))))',
                '13\n',
            ),
            (
                '(let (x 4 y 9) (println (cond (< x 2) "low" (= y 9) (str "ok:" (+ x y)) else "other")))',
                'ok:13\n',
            ),
            (
                emit_flatline('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(f "nonexistent_field")\n',
    ),
    'dern64009': (
        'Dern',
        'Octaspire C99 embeddable Lisp-C hybrid scripting language with define, how-to, while, vector/at/length and print / CPython WASI',
        'github.com/octaspire/dern',
        [
            (
                '(how-to fib (n) (if (<= n 1) n (+ (fib (- n 1)) (fib (- n 2)))))\n'
                '(println (fib 7))\n',
                '13\n',
            ),
            (
                '(define v (vector 10 20 30))\n'
                '(define i 0)\n'
                '(define sum 0)\n'
                '(while (< i (length v)) (set! sum (+ sum (at v i))) (set! i (+ i 1)))\n'
                '(println sum)\n',
                '60\n',
            ),
            (
                '(define mk (how-to (k) (how-to (x) (* k x))))\n'
                '(define quad (mk 4))\n'
                '(println (quad 9))\n',
                '36\n',
            ),
            (
                emit_dern('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(set! unbound_x 10)\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64009a.py', k], tests, ref)

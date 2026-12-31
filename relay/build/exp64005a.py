"""Module contract for exp640 lane 05: GAP, Pure, Cyclone, PROMELA, Nit, Bloom, Alma, Dasm, co2."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s: str) -> str:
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


def _chunk(s: str, size: int = 65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_gap(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Print("' + _esc_dq(ch) + '");\n')
    parts.append('Print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('Print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'gap64005')


def emit_pure(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write_raw "' + _esc_dq(ch) + '";\n')
    parts.append('write_raw "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('write_raw "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'pure64005')


def emit_cyclone(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['int main(void) {\n']
    for ch in _chunk(left):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'cyclone64005')


def emit_promela(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['init {\n']
    for ch in _chunk(left):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'promela64005')


def emit_nit(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('printn("' + _esc_dq(ch) + '")\n')
    parts.append('printn("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('printn("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'nit64005')


def emit_bloom(raw: str) -> Source:
    left, right = raw.split(D)
    rows = ['["' + _esc_dq(ch) + '"]' for ch in _chunk(left)]
    rows.append('["' + D + '"]')
    rows.extend('["' + _esc_dq(ch) + '"]' for ch in _chunk(right))
    text = 'bloom do\n  stdio <~ [' + ', '.join(rows) + ']\nend\n'
    return _make_source(raw, text, 'bloom64005')


def emit_alma(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'alma64005')


def emit_dasm(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['  processor 6502\n']
    # Note: ECHO takes a single-line string literal, so split chunks at newlines or encode \n cleanly via _esc_dq
    for ch in _chunk(left):
        parts.append('  echo "' + _esc_dq(ch) + '"\n')
    parts.append('  echo "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  echo "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'dasm64005')


def emit_co2(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['(begin\n']
    for ch in _chunk(left):
        parts.append('  (emit "' + _esc_dq(ch) + '")\n')
    parts.append('  (emit "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (emit "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'co264005')


def _wrap_common(t: str):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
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


def js_wrap(t: str) -> str:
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


def py_wrap(t: str) -> str:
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
    'gap64005': emit_gap,
    'pure64005': emit_pure,
    'cyclone64005': emit_cyclone,
    'promela64005': emit_promela,
    'nit64005': emit_nit,
    'bloom64005': emit_bloom,
    'alma64005': emit_alma,
    'dasm64005': emit_dasm,
    'co264005': emit_co2,
}

SPECS = {
    'gap64005': (
        'GAP',
        'GAP computer algebra: permutation groups, cycle composition, Order/Size, Filtered and functions / CPython WASI',
        'https://en.wikipedia.org/wiki/GAP_computer_algebra_system',
        [
            (
                'G := Group((1, 2, 3), (1, 2));\n'
                'p := (1, 2) * (2, 3);\n'
                'Print(Size(G), " ", Order(p), " ", p, "\\n");\n',
                '6 3 (1,3,2)\n',
            ),
            (
                'isEven := function(n) return n mod 2 = 0; end;\n'
                'xs := Filtered([1..8], isEven);\n'
                'Print(Sum(xs), "\\n");\n',
                '20\n',
            ),
            (
                'fact := function(n)\n'
                '  local i, acc;\n'
                '  acc := 1;\n'
                '  for i in [1..n] do acc := acc * i; od;\n'
                '  return acc;\n'
                'end;\n'
                'Print(fact(6), "\\n");\n',
                '720\n',
            ),
            (
                emit_gap('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'Print(undefVar);\n',
            'for i in [1..3] do Print(i);\n',
        ],
    ),
    'pure64005': (
        'Pure',
        'Albert Graef Pure equational term-rewriting functional language: pattern equations, symbolic terms and comprehensions / CPython WASI',
        'https://en.wikipedia.org/wiki/Pure_(programming_language)',
        [
            (
                'qsort [] = [];\n'
                'qsort (x:xs) = qsort [y | y = xs; y < x] + [x] + qsort [y | y = xs; y >= x];\n'
                'sum [] = 0;\n'
                'sum (x:xs) = x + sum xs;\n'
                'sum (map (\\x -> x * x) [1, 2, 3, 4]);\n',
                '30\n',
            ),
            (
                'eval (add a b) = eval a + eval b;\n'
                'eval (mul a b) = eval a * eval b;\n'
                'eval (lit n) = n;\n'
                'eval (mul (add (lit 2) (lit 3)) (lit 4));\n',
                '20\n',
            ),
            (
                'fib 0 = 0;\n'
                'fib 1 = 1;\n'
                'fib n = fib (n - 1) + fib (n - 2) if n > 1;\n'
                'fib 8;\n',
                '21\n',
            ),
            (
                emit_pure('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'f x = x + 1\n',
            'if 1 then 2;\n',
        ],
    ),
    'cyclone64005': (
        'Cyclone',
        'AT&T Cyclone safe C dialect: @ non-null pointers, ? fat pointers with numelts/bounds, regions and datatype / CPython WASI',
        'https://en.wikipedia.org/wiki/Cyclone_(programming_language)',
        [
            (
                'int sum_fat(int ?p) {\n'
                '  int n = numelts(p);\n'
                '  int s = 0;\n'
                '  for (int i = 0; i < n; i++) { s = s + p[i]; }\n'
                '  return s;\n'
                '}\n'
                'int main(void) {\n'
                '  int ?arr = new {10, 20, 30, 12};\n'
                '  printf("%d\\n", sum_fat(arr));\n'
                '  return 0;\n'
                '}\n',
                '72\n',
            ),
            (
                'datatype Expr { Lit(int); Add(int, int); };\n'
                'int eval(datatype Expr e) {\n'
                '  switch (e) {\n'
                '    case Lit(v): return v;\n'
                '    case Add(a, b): return a + b;\n'
                '  }\n'
                '  return 0;\n'
                '}\n'
                'int main(void) {\n'
                '  region r {\n'
                '    int @p = rnew(r) 19;\n'
                '    printf("%d\\n", eval(Add(*p, 23)));\n'
                '  }\n'
                '  return 0;\n'
                '}\n',
                '42\n',
            ),
            (
                'int main(void) {\n'
                '  try {\n'
                '    throw 99;\n'
                '  } catch (int code) {\n'
                '    printf("ERR=%d\\n", code);\n'
                '  }\n'
                '  return 0;\n'
                '}\n',
                'ERR=99\n',
            ),
            (
                emit_cyclone('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'int main(void) {\n  int @p = NULL;\n  return 0;\n}\n',
            'int main(void) {\n  int ?a = new {1, 2};\n  return a[5];\n}\n',
            'int main(void) {\n  int @escaped = new 1;\n  region r { escaped = rnew(r) 7; }\n  return *escaped;\n}\n',
        ],
    ),
    'promela64005': (
        'PROMELA',
        'SPIN PROMELA verification language: active proctypes, buffered channels (!/?), atomic, do..od and assertions / CPython WASI',
        'https://en.wikipedia.org/wiki/Promela',
        [
            (
                'chan q = [2] of { int };\n'
                'active proctype Sender() {\n'
                '  q ! 10;\n'
                '  q ! 32;\n'
                '}\n'
                'active proctype Receiver() {\n'
                '  int a; int b;\n'
                '  q ? a;\n'
                '  q ? b;\n'
                '  assert(a + b == 42);\n'
                '  printf("SUM=%d\\n", a + b);\n'
                '}\n',
                'SUM=42\n',
            ),
            (
                'init {\n'
                '  int i = 1; int s = 0;\n'
                '  do\n'
                '  :: i <= 5 -> s = s + i; i++\n'
                '  :: else -> break\n'
                '  od;\n'
                '  printf("%d\\n", s);\n'
                '}\n',
                '15\n',
            ),
            (
                'mtype = { PING, PONG };\n'
                'chan ch = [1] of { mtype };\n'
                'init {\n'
                '  mtype m;\n'
                '  atomic { ch ! PING; ch ? m; }\n'
                '  if\n'
                '  :: m == PING -> printf("OK\\n")\n'
                '  :: else -> assert(0)\n'
                '  fi;\n'
                '}\n',
                'OK\n',
            ),
            (
                emit_promela('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'init { assert(1 == 2); }\n',
            'chan q = [1] of { int };\ninit { int x; q ? x; }\n',
        ],
    ),
    'nit64005': (
        'Nit',
        'UQAM Nit object-oriented language: class inheritance, redef polymorphism, nullable safety and loops / CPython WASI',
        'https://pldb.io/concepts/nit.html',
        [
            (
                'module demo\n'
                'class Animal\n'
                '  var name: String\n'
                '  init(n: String) do self.name = n end\n'
                '  fun speak: String do return "..." end\n'
                'end\n'
                'class Dog super Animal\n'
                '  redef fun speak: String do return "Woof:" + self.name end\n'
                'end\n'
                'var d = new Dog("Rex")\n'
                'print(d.speak)\n',
                'Woof:Rex\n',
            ),
            (
                'var s: nullable String = "Safe"\n'
                'if s != null then\n'
                '  print(s.as(not null))\n'
                'end\n',
                'Safe\n',
            ),
            (
                'var sum = 0\n'
                'for i in 1..6 do\n'
                '  sum = sum + i\n'
                'end\n'
                'print(sum)\n',
                '21\n',
            ),
            (
                emit_nit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'var x: nullable Int = null\nprint(x.as(not null))\n',
            'class A fun f do end end\nclass B super A fun f do end end\n',
        ],
    ),
    'bloom64005': (
        'Bloom',
        'UC Berkeley BOOM Bloom/Bud disorderly logic: state tables, <= fixpoint, <+ next-tick, <- delete and joins / CPython WASI',
        'https://github.com/bloom-lang/bud',
        [
            (
                'state {\n'
                '  table :edge, [:src, :dst]\n'
                '  table :reach, [:src, :dst]\n'
                '}\n'
                'bloom do\n'
                '  reach <= edge\n'
                '  reach <= (edge * reach).pairs(:dst => :src).map { |e, r| [e[0], r[1]] }\n'
                'end\n'
                'edge <= [[1, 2], [2, 3], [3, 4]]\n'
                'tick()\n'
                'puts(reach)\n',
                '[[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]\n',
            ),
            (
                'state {\n'
                '  table :buf, [:v]\n'
                '  scratch :inp, [:v]\n'
                '}\n'
                'bloom do\n'
                '  buf <+ inp\n'
                'end\n'
                'inp <= [[10], [20]]\n'
                'tick()\n'
                'puts(buf)\n'
                'tick()\n'
                'puts(buf)\n',
                '[]\n[[10], [20]]\n',
            ),
            (
                'state {\n'
                '  table :items, [:k] => [:v]\n'
                '}\n'
                'bloom do\n'
                '  stdio <~ items.select { |r| r[1] >= 10 }.map { |r| [r[0] + "\\n"] }\n'
                'end\n'
                'items <= [["low", 3], ["high", 15]]\n'
                'tick()\n',
                'high\n',
            ),
            (
                emit_bloom('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'bloom do\n  missing <= [[1]]\nend\ntick()\n',
            'state { table :a, [:x] }\n',
        ],
    ),
    'alma64005': (
        'Alma',
        'Carl Masak Alma (007) Algoloid-with-Macros: my, func, hygienic quasi/unquote {{{ }}} AST macros and loops / CPython WASI',
        'https://github.com/masak/alma',
        [
            (
                'macro swap_print(a, b) {\n'
                '  return quasi { say({{{ b }}}, ",", {{{ a }}}); };\n'
                '}\n'
                'my x = 10;\n'
                'my y = 25;\n'
                'swap_print(x, y);\n',
                '25,10\n',
            ),
            (
                'func fact(n) {\n'
                '  if n <= 1 { return 1; }\n'
                '  return n * fact(n - 1);\n'
                '}\n'
                'my acc = 0;\n'
                'for 1..4 -> i {\n'
                '  acc = acc + fact(i);\n'
                '}\n'
                'say(acc);\n',
                '33\n',
            ),
            (
                'my i = 1;\n'
                'my s = 0;\n'
                'while i <= 5 {\n'
                '  s = s + i * 2;\n'
                '  i = i + 1;\n'
                '}\n'
                'say("S=" ~ s);\n',
                'S=30\n',
            ),
            (
                emit_alma('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'undeclared = 1;\n',
            'if 1 { say("x");\n',
        ],
    ),
    'dasm64005': (
        'Dasm',
        'Dillon 1988 6502 macro assembler & 6502 runtime: mac/endm, repeat/repend, dc.b, echo and 6502 opcodes / CPython WASI',
        'https://github.com/dasm-assembler/dasm',
        [
            (
                '  processor 6502\n'
                '  org $0600\n'
                'OUTCHR = $F001\n'
                '  ldx #0\n'
                'loop:\n'
                '  lda msg,x\n'
                '  beq done\n'
                '  sta OUTCHR\n'
                '  inx\n'
                '  jmp loop\n'
                'done:\n'
                '  brk\n'
                'msg:\n'
                '  dc.b "HI6502", 10, 0\n',
                'HI6502\n',
            ),
            (
                '  processor 6502\n'
                '  org $0600\n'
                'OUTDEC = $F002\n'
                '  mac ADDK\n'
                '    clc\n'
                '    adc #{1}\n'
                '  endm\n'
                '  lda #10\n'
                '  repeat 4\n'
                '    ADDK 8\n'
                '  repend\n'
                '  sta OUTDEC\n'
                '  brk\n',
                '42',
            ),
            (
                '  processor 6502\n'
                '  if 1\n'
                '    echo "TRUE\\n"\n'
                '  else\n'
                '    echo "FALSE\\n"\n'
                '  endif\n',
                'TRUE\n',
            ),
            (
                emit_dasm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  processor z80\n',
            '  processor 6502\n  lda MISSING_SYM\n',
        ],
    ),
    'co264005': (
        'co2',
        'Dustmop co2 Lisp-to-6502 compiled-stack language: defsub, defvar, let, set!, loop and hex literals / CPython WASI',
        'https://github.com/dustmop/co2',
        [
            (
                '(defvar total 0)\n'
                '(defsub (add-range start end)\n'
                '  (loop i start end\n'
                '    (set! total (+ total i))))\n'
                '(defsub (main)\n'
                '  (add-range 1 6)\n'
                '  (println total))\n',
                '15\n',
            ),
            (
                '(defsub (fact n)\n'
                '  (if (<= n 1)\n'
                '    1\n'
                '    (* n (fact (- n 1)))))\n'
                '(println (fact 5) " " (bitand #xff #x0f))\n',
                '120 15\n',
            ),
            (
                '(let ((x 10) (y 32))\n'
                '  (println (+ x y)))\n',
                '42\n',
            ),
            (
                emit_co2('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(unknown-fn 1 2)\n',
            '(let ((x 1)) (println x)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64005a.py', k], tests, ref)

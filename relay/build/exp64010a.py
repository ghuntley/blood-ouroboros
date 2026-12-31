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


def _esc_llvm(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\5C')
        elif ch == '"':
            out.append('\\22')
        elif o < 32 or o >= 127:
            out.append(f'\\{o:02X}')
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


def emit_dylan(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('format-out("%s", "' + _esc_dq(c) + '");\n')
    parts.append('format-out("%s", "' + D + '");\n')
    for c in _chunk(right):
        parts.append('format-out("%s", "' + _esc_dq(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'dylan64010')


def emit_aspectj(raw):
    left, right = raw.split(D)
    parts = ['class Emit {\n  public static void main(String[] args) {\n']
    for c in _chunk(left):
        parts.append('    System.out.print("' + _esc_dq(c) + '");\n')
    parts.append('    System.out.print("' + D + '");\n')
    for c in _chunk(right):
        parts.append('    System.out.print("' + _esc_dq(c) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'aspectj64010')


def emit_llvmir(raw):
    left, right = raw.split(D)
    decls = []
    calls = []
    idx = 0
    for c in _chunk(left):
        decls.append(f'@{idx} = constant [{len(c) + 1} x i8] c"' + _esc_llvm(c) + '\\00"\n')
        calls.append(f'call i32 @write_raw(i8* @{idx})\n')
        idx += 1
    decls.append(f'@{idx} = constant [0 x i8] c"{D}\\00"\n')
    calls.append(f'call i32 @write_raw(i8* @{idx})\n')
    idx += 1
    for c in _chunk(right):
        decls.append(f'@{idx} = constant [{len(c) + 1} x i8] c"' + _esc_llvm(c) + '\\00"\n')
        calls.append(f'call i32 @write_raw(i8* @{idx})\n')
        idx += 1
    body = ''.join(decls) + 'define i32 @main() {\n' + ''.join(calls) + 'ret i32 0\n}\n'
    return _make_source(raw, body, 'llvmir64010')


def emit_ratfor(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('putstr("' + _esc_dq(c) + '")\n')
    parts.append('putstr("' + D + '")\n')
    for c in _chunk(right):
        parts.append('putstr("' + _esc_dq(c) + '")\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'ratfor64010')


def emit_sourcepawn(raw):
    left, right = raw.split(D)
    parts = ['public void OnPluginStart()\n{\n']
    for c in _chunk(left):
        parts.append('  PrintRaw("' + _esc_dq(c) + '");\n')
    parts.append('  PrintRaw("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  PrintRaw("' + _esc_dq(c) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'sourcepawn64010')


def emit_bosque(raw):
    left, right = raw.split(D)
    parts = ['namespace NSMain;\nentrypoint function main(): None {\n']
    for c in _chunk(left):
        parts.append('  Environment::write("' + _esc_dq(c) + '");\n')
    parts.append('  Environment::write("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  Environment::write("' + _esc_dq(c) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'bosque64010')


def emit_dex(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('emit "' + _esc_dq(c) + '"\n')
    parts.append('emit "' + D + '"\n')
    for c in _chunk(right):
        parts.append('emit "' + _esc_dq(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'dex64010')


def emit_nearley(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('@emit "' + _esc_dq(c) + '"\n')
    parts.append('@emit "' + D + '"\n')
    for c in _chunk(right):
        parts.append('@emit "' + _esc_dq(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'nearley64010')


def emit_flex(raw):
    left, right = raw.split(D)
    parts = ['%%\n. { ECHO; }\n%%\n']
    for c in _chunk(left):
        parts.append('@emit "' + _esc_dq(c) + '"\n')
    parts.append('@emit "' + D + '"\n')
    for c in _chunk(right):
        parts.append('@emit "' + _esc_dq(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'flex64010')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'dylan64010': emit_dylan,
    'aspectj64010': emit_aspectj,
    'llvmir64010': emit_llvmir,
    'ratfor64010': emit_ratfor,
    'sourcepawn64010': emit_sourcepawn,
    'bosque64010': emit_bosque,
    'dex64010': emit_dex,
    'nearley64010': emit_nearley,
    'flex64010': emit_flex,
}


SPECS = {
    'dylan64010': (
        'Dylan',
        'Apple/Harlequin dynamic OOP Lisp-family language (define class/method, multiple dispatch, make, format-out) / CPython WASI',
        'https://en.wikipedia.org/wiki/Dylan_(programming_language)',
        [
            (
                'module: example\n'
                'define class <person> (<object>)\n'
                '  slot name :: <string>, required-init-keyword: name:;\n'
                '  slot age :: <integer>, init-value: 0, init-keyword: age:;\n'
                'end class <person>;\n'
                'define method greet (p :: <person>) => ()\n'
                '  format-out("Hi %s (%d)\\n", p.name, p.age);\n'
                'end method greet;\n'
                'define method main (prog :: <string>, #rest args) => ()\n'
                '  let u = make(<person>, name: "Alice", age: 30);\n'
                '  greet(u);\n'
                'end method main;\n',
                'Hi Alice (30)\n',
            ),
            (
                'define class <shape> (<object>) end class;\n'
                'define class <circle> (<shape>)\n'
                '  slot r :: <integer>, init-keyword: r:;\n'
                'end class;\n'
                'define class <rect> (<shape>)\n'
                '  slot w :: <integer>, init-keyword: w:;\n'
                '  slot h :: <integer>, init-keyword: h:;\n'
                'end class;\n'
                'define method info (s :: <circle>) => ()\n'
                '  format-out("C:%d\\n", s.r * s.r);\n'
                'end method;\n'
                'define method info (s :: <rect>) => ()\n'
                '  format-out("R:%d\\n", s.w * s.h);\n'
                'end method;\n'
                'info(make(<circle>, r: 4));\n'
                'info(make(<rect>, w: 3, h: 5));\n',
                'C:16\nR:15\n',
            ),
            (
                'let total = 0;\n'
                'for (i from 1 to 6)\n'
                '  total := total + i;\n'
                'end for;\n'
                'format-out("SUM=%d\\n", total);\n',
                'SUM=21\n',
            ),
            (
                'format-out("%s", "DYLAN-OK\\n");\n',
                'DYLAN-OK\n',
            ),
        ],
        [
            'make(<Missing>);',
            'format-out("%d", undef_var);',
        ],
    ),
    'aspectj64010': (
        'AspectJ',
        'Xerox PARC aspect-oriented programming (aspect, pointcut, before/after/around advice, proceed) / CPython WASI',
        'https://en.wikipedia.org/wiki/AspectJ',
        [
            (
                'class Calc {\n'
                '  public static int doubleIt(int x) {\n'
                '    System.out.println("body:" + x);\n'
                '    return x * 2;\n'
                '  }\n'
                '  public static void main(String[] args) {\n'
                '    System.out.println("res=" + doubleIt(10));\n'
                '  }\n'
                '}\n'
                'aspect Trace {\n'
                '  pointcut dcall(int n) : execution(* Calc.doubleIt(..)) && args(n);\n'
                '  before(int n) : dcall(n) { System.out.println("before:" + n); }\n'
                '  int around(int n) : dcall(n) {\n'
                '    int r = proceed(n + 1);\n'
                '    return r + 100;\n'
                '  }\n'
                '  after(int n) : dcall(n) { System.out.println("after:" + n); }\n'
                '}\n',
                'before:10\nbody:11\nafter:10\nres=122\n',
            ),
            (
                'class Bank {\n'
                '  public static int deposit(int amt) { return amt; }\n'
                '  public static void main(String[] args) {\n'
                '    System.out.println(deposit(50));\n'
                '  }\n'
                '}\n'
                'aspect Fee {\n'
                '  pointcut dep(int a) : execution(* Bank.deposit(..)) && args(a);\n'
                '  int around(int a) : dep(a) { return proceed(a - 5); }\n'
                '}\n',
                '45\n',
            ),
            (
                'class Loop {\n'
                '  public static void main(String[] args) {\n'
                '    int s = 0;\n'
                '    for (int i = 1; i <= 5; i++) {\n'
                '      s = s + i * i;\n'
                '    }\n'
                '    System.out.println(s);\n'
                '  }\n'
                '}\n',
                '55\n',
            ),
            (
                'class Hello {\n'
                '  public static void main(String[] args) {\n'
                '    System.out.print("ASPECTJ\\n");\n'
                '  }\n'
                '}\n',
                'ASPECTJ\n',
            ),
        ],
        [
            'class NoMain { public static void f() {} }',
            'class Bad { public static void main(String[] args) { System.out.println(missing); } }',
        ],
    ),
    'llvmir64010': (
        'LLVM IR',
        'SSA LLVM Intermediate Representation (@constants, alloca/load/store, icmp, br, phi, call, ret) / CPython WASI',
        'https://llvm.org/docs/LangRef.html',
        [
            (
                '@fmt = private unnamed_addr constant [4 x i8] c"%d\\0A\\00"\n'
                'define i32 @sum_loop(i32 %n) {\n'
                'entry:\n'
                '  br label %loop\n'
                'loop:\n'
                '  %i = phi i32 [ 1, %entry ], [ %next_i, %loop ]\n'
                '  %acc = phi i32 [ 0, %entry ], [ %next_acc, %loop ]\n'
                '  %next_acc = add i32 %acc, %i\n'
                '  %next_i = add i32 %i, 1\n'
                '  %cond = icmp sle i32 %next_i, %n\n'
                '  br i1 %cond, label %loop, label %done\n'
                'done:\n'
                '  ret i32 %next_acc\n'
                '}\n'
                'define i32 @main() {\n'
                'entry:\n'
                '  %res = call i32 @sum_loop(i32 6)\n'
                '  call i32 @printf(i8* @fmt, i32 %res)\n'
                '  ret i32 0\n'
                '}\n',
                '21\n',
            ),
            (
                '@msg = private unnamed_addr constant [7 x i8] c"MEM=%d\\00"\n'
                'define i32 @main() {\n'
                'entry:\n'
                '  %p = alloca i32\n'
                '  store i32 40, i32* %p\n'
                '  %v = load i32, i32* %p\n'
                '  %v2 = add i32 %v, 2\n'
                '  call i32 @printf(i8* @msg, i32 %v2)\n'
                '  ret i32 0\n'
                '}\n',
                'MEM=42',
            ),
            (
                '@hi = private unnamed_addr constant [9 x i8] c"LLVM-IR!\\00"\n'
                'define i32 @main() {\n'
                'entry:\n'
                '  call i32 @puts(i8* @hi)\n'
                '  ret i32 0\n'
                '}\n',
                'LLVM-IR!\n',
            ),
            (
                'define i32 @fact(i32 %n) {\n'
                'entry:\n'
                '  %c = icmp sle i32 %n, 1\n'
                '  br i1 %c, label %base, label %rec\n'
                'base:\n'
                '  ret i32 1\n'
                'rec:\n'
                '  %n1 = sub i32 %n, 1\n'
                '  %f1 = call i32 @fact(i32 %n1)\n'
                '  %r = mul i32 %n, %f1\n'
                '  ret i32 %r\n'
                '}\n'
                '@out = private unnamed_addr constant [4 x i8] c"%d\\0A\\00"\n'
                'define i32 @main() {\n'
                'entry:\n'
                '  %f = call i32 @fact(i32 5)\n'
                '  call i32 @printf(i8* @out, i32 %f)\n'
                '  ret i32 0\n'
                '}\n',
                '120\n',
            ),
        ],
        [
            'define i32 @other() { ret i32 0 }',
            'define i32 @main() { %x = add i32 %undef, 1\n ret i32 %x }',
        ],
    ),
    'ratfor64010': (
        'Ratfor',
        'Kernighan Rational Fortran (structured for/while/repeat-until/switch, break/next, define macros) / CPython WASI',
        'https://en.wikipedia.org/wiki/Ratfor',
        [
            (
                'define(LIMIT, 6)\n'
                'integer i, s\n'
                's = 0\n'
                'for (i = 1; i <= LIMIT; i = i + 1) {\n'
                '  if (mod(i, 2) == 0)\n'
                '    next\n'
                '  s = s + i\n'
                '}\n'
                'print("ODD_SUM=", s)\n'
                'end\n',
                'ODD_SUM= 9\n',
            ),
            (
                'integer n, f\n'
                'n = 5\n'
                'f = 1\n'
                'repeat {\n'
                '  f = f * n\n'
                '  n = n - 1\n'
                '} until (n <= 1)\n'
                'print(f)\n'
                'end\n',
                '120\n',
            ),
            (
                'integer x\n'
                'x = 2\n'
                'switch (x) {\n'
                '  case 1: print("ONE"); break\n'
                '  case 2: print("TWO"); break\n'
                '  default: print("OTHER")\n'
                '}\n'
                'end\n',
                'TWO\n',
            ),
            (
                'putstr("RATFOR-OK\\n")\n'
                'end\n',
                'RATFOR-OK\n',
            ),
        ],
        [
            'print(missing_var)\nend\n',
            'integer a(3)\na(5) = 1\nend\n',
        ],
    ),
    'sourcepawn64010': (
        'SourcePawn',
        'AlliedModders typed Pawn scripting (public/stock, enum, switch/case, PrintToServer) / CPython WASI',
        'https://github.com/alliedmodders/sourcepawn',
        [
            (
                '#include <sourcemod>\n'
                'enum TeamState { Team_None = 0, Team_Spec, Team_CT };\n'
                'stock int AddBonus(int x)\n'
                '{\n'
                '  return x + 40;\n'
                '}\n'
                'public void OnPluginStart()\n'
                '{\n'
                '  PrintToServer("TEAM=%d VAL=%d", Team_CT, AddBonus(Team_CT));\n'
                '}\n',
                'TEAM=2 VAL=42\n',
            ),
            (
                'public void OnPluginStart()\n'
                '{\n'
                '  int sum = 0;\n'
                '  for (int i = 1; i <= 5; i++) {\n'
                '    if (i == 3) continue;\n'
                '    sum = sum + i;\n'
                '  }\n'
                '  PrintToServer("SUM=%d", sum);\n'
                '}\n',
                'SUM=12\n',
            ),
            (
                'public void OnPluginStart()\n'
                '{\n'
                '  int mode = 2;\n'
                '  switch (mode) {\n'
                '    case 1: { PrintToServer("M1"); }\n'
                '    case 2: { PrintToServer("M2"); }\n'
                '    default: { PrintToServer("DEF"); }\n'
                '  }\n'
                '}\n',
                'M2\n',
            ),
            (
                'public void OnPluginStart()\n'
                '{\n'
                '  PrintRaw("SP-RAW\\n");\n'
                '}\n',
                'SP-RAW\n',
            ),
        ],
        [
            'public void Other() {}',
            'public void OnPluginStart() { PrintToServer("%d", missing); }',
        ],
    ),
    'bosque64010': (
        'bosque',
        'Microsoft Research regularized language (namespace, entrypoint, var vs var!, check, |> pipe) / CPython WASI',
        'https://github.com/Microsoft/BosqueLanguage',
        [
            (
                'namespace NSMain;\n'
                'function add10(x: Int): Int { return x + 10; }\n'
                'function mul2(x: Int): Int { return x * 2; }\n'
                'entrypoint function main(): Int {\n'
                '  var base = 11;\n'
                '  var res = base |> add10 |> mul2;\n'
                '  check res == 42;\n'
                '  return res;\n'
                '}\n',
                '42\n',
            ),
            (
                'namespace NSMain;\n'
                'entrypoint function main(): String {\n'
                '  var! msg = "Hello";\n'
                '  msg = msg + ", Bosque!";\n'
                '  return msg;\n'
                '}\n',
                'Hello, Bosque!\n',
            ),
            (
                'namespace NSMain;\n'
                'function classify(n: Int): String {\n'
                '  if (n < 0) { return "neg"; }\n'
                '  elif (n == 0) { return "zero"; }\n'
                '  else { return "pos"; }\n'
                '}\n'
                'entrypoint function main(): None {\n'
                '  Environment::print(classify(-3), classify(0), classify(7));\n'
                '}\n',
                'neg zero pos\n',
            ),
            (
                'namespace NSMain;\n'
                'entrypoint function main(): None {\n'
                '  Environment::write("BOSQUE-OK\\n");\n'
                '}\n',
                'BOSQUE-OK\n',
            ),
        ],
        [
            'namespace NSMain;\nentrypoint function main(): Int {\n  var x = 1;\n  x = 2;\n  return x;\n}\n',
            'namespace NSMain;\nentrypoint function main(): Int {\n  check 1 == 2;\n  return 0;\n}\n',
        ],
    ),
    'dex64010': (
        'dex',
        'Google Research functional typed array language (Fin index sets, for-tables, sum/prod, iota) / CPython WASI',
        'https://github.com/google-research/dex-lang',
        [
            (
                'my_table : (Fin 4) => Float = for i:(Fin 4). (ordinal i) + 1\n'
                '%show (sum my_table)\n',
                '10\n',
            ),
            (
                'def sq (x: Int) : Int = x * x\n'
                'xs = for i:(Fin 5). sq (ordinal i)\n'
                '%show xs\n',
                '[0, 1, 4, 9, 16]\n',
            ),
            (
                'p = (10, 32)\n'
                'res = (fst p) + (snd p)\n'
                '%show res\n',
                '42\n',
            ),
            (
                'emit "DEX-OK\\n"\n',
                'DEX-OK\n',
            ),
        ],
        [
            'xs = [1, 2]\n%show (xs.5)\n',
            '%show unknown_dex_var\n',
        ],
    ),
    'nearley64010': (
        'Nearley',
        'Hardmath123 Earley parser grammar specification (-> rules, char classes, {% %} postprocessors) / CPython WASI',
        'https://nearley.js.org/',
        [
            (
                '@input "12+30"\n'
                'expr -> num "+" num {% ([a, _, b]) => a + b %}\n'
                'num -> digit digit {% ([a, b]) => Number(a + b) %}\n'
                'digit -> [0-9] {% id %}\n',
                '42\n',
            ),
            (
                '@input "abc"\n'
                'word -> letter letter letter {% ([a, b, c]) => a + b + c %}\n'
                'letter -> [a-z] {% id %}\n',
                'abc\n',
            ),
            (
                '@input "7*6"\n'
                'expr -> digit "*" digit {% ([a, _, b]) => Number(a) * Number(b) %}\n'
                '     | digit "+" digit {% ([a, _, b]) => Number(a) + Number(b) %}\n'
                'digit -> [0-9] {% id %}\n',
                '42\n',
            ),
            (
                '@emit "NEARLEY-OK\\n"\n',
                'NEARLEY-OK\n',
            ),
        ],
        [
            '@input "xyz"\nrule -> [0-9] {% id %}\n',
            'rule -> missing_nt\n@input "a"\n',
        ],
    ),
    'flex64010': (
        'FLEX',
        'Fast Lexical Analyzer generator (%{...%}, macro defs, %% regex rules, yytext/yyleng/ECHO/printf) / CPython WASI',
        'https://en.wikipedia.org/wiki/Flex_(lexical_analyser_generator)',
        [
            (
                'DIGIT [0-9]\n'
                'ID [a-zA-Z_][a-zA-Z0-9_]*\n'
                '%%\n'
                '{DIGIT}+ { printf("NUM(%s)", yytext); }\n'
                '{ID} { printf("ID(%s:%d)", yytext, yyleng); }\n'
                '[ \\t]+ { }\n'
                '"+" { printf("PLUS"); }\n'
                '%%\n'
                '@input "x1 + 42"\n',
                'ID(x1:2)PLUSNUM(42)',
            ),
            (
                '%%\n'
                '[a-z]+ { ECHO; }\n'
                '[0-9]+ { printf("#"); }\n'
                '%%\n'
                '@input "ab12cd34"\n',
                'ab#cd#',
            ),
            (
                '%x STR\n'
                '%%\n'
                '"\\"" { BEGIN STR; printf("["); }\n'
                '<STR>"\\"" { BEGIN INITIAL; printf("]"); }\n'
                '<STR>. { ECHO; }\n'
                '. { }\n'
                '%%\n'
                '@input "skip \\"hi\\" skip"\n',
                '[hi]',
            ),
            (
                '%%\n'
                '. { ECHO; }\n'
                '%%\n'
                '@emit "FLEX-OK\\n"\n',
                'FLEX-OK\n',
            ),
        ],
        [
            'no_section_marker',
            '%%\n[a-z]+ { bad_action(); }\n%%\n@input "a"\n',
        ],
    ),
}

labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
bad = {k: v[4] for k, v in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64010a.py', k], tests, ref)

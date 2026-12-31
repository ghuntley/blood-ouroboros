"""Builder module for Wave 820 Lane 45 (exp82045)."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_dq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _esc_sq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_linterp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('L-Interpreter write appends LF; raw must end with LF')
    left, right = raw[:-1].split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    code = f'outputFile := "str.out"\nwrite "{enc}"\n'
    return _make_source(raw, code, 'linterp82045')


def emit_chest(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Chest show appends LF; raw must end with LF')
    left, right = raw[:-1].split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    code = (
        'building Main\n'
        '  office App\n'
        '    employee Run\n'
        '      chest out\n'
        f'        "{enc}"\n'
        '      show out\n'
    )
    return _make_source(raw, code, 'chest82045')


def emit_ceilingpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    code = f'start:\n  COUT "%s" "{enc}"\n'
    return _make_source(raw, code, 'ceilingpl82045')


def emit_ppl2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    return _make_source(raw, f'print("{enc}")\n', 'ppl282045')


def emit_neptyne(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    code = (
        'bring System;\n'
        'void main: {\n'
        f'    out("%s", "{enc}");\n'
        '}\n'
    )
    return _make_source(raw, code, 'neptyne82045')


def emit_evason(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    return _make_source(raw, f'"{enc}"\n', 'evason82045')


def emit_stackto(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('stackto output appends LF; raw must end with LF')
    left, right = raw[:-1].split(D)
    enc = _esc_sq(left) + D + _esc_sq(right)
    return _make_source(raw, f"output ['{enc}'];\n", 'stackto82045')


def emit_parsingcomp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('parsing-compiler write appends LF; raw must end with LF')
    left, right = raw[:-1].split(D)
    enc = _esc_dq(left) + D + _esc_dq(right)
    return _make_source(raw, f'write "{enc}";\n', 'parsingcomp82045')


wrap = {
    'linterp82045': emit_linterp,
    'chest82045': emit_chest,
    'ceilingpl82045': emit_ceilingpl,
    'ppl282045': emit_ppl2,
    'neptyne82045': emit_neptyne,
    'evason82045': emit_evason,
    'stackto82045': emit_stackto,
    'parsingcomp82045': emit_parsingcomp,
}


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker + '#'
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
    res = f'std.out.puts({expr});\n'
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


# ============================================================================
# Controls & Negative tests
# ============================================================================

_LINTERP_FIB = (
    'fib n <- {\n'
    '    outputFile := "logs.txt"\n'
    '    write n\n'
    '    if n == 0 || n == 1 then { 1 } else { fib(n - 1) + fib(n - 2) }\n'
    '}\n'
    'res := fib(7)\n'
    'outputFile := "str.out"\n'
    'write res\n'
)

_LINTERP_LAZY = (
    'notification message <- {\n'
    '    write "Problem: " + message\n'
    '}\n'
    'outputFile := "str.out"\n'
    'a := 5\n'
    'b := 7\n'
    'a < b || notification("5 > 7")\n'
    'a > b || notification("5 is not greater than 7")\n'
    'ok := True || (1 / 0 == 0)\n'
    'no := False && (1 / 0 == 0)\n'
    'write ok\n'
    'write no\n'
)

_LINTERP_SCOPE_WHILE = (
    'inner1 x <- {\n'
    '    helper y <- { y + 10 }\n'
    '    helper(x)\n'
    '}\n'
    'inner2 x <- {\n'
    '    helper y <- { y * y }\n'
    '    helper(x)\n'
    '}\n'
    'outputFile := "str.out"\n'
    'i := 1\n'
    'acc := 0\n'
    'while i <= 4 do {\n'
    '    acc := acc + inner1(i) + inner2(i)\n'
    '    i := i + 1\n'
    '}\n'
    'write acc\n'
)

_CHEST_OFFICE = (
    'building MyBusinessBuilding\n'
    '  office Lobby\n'
    '    employee NameChecker\n'
    '      chest name\n'
    '        "John"\n'
    '      chest rightName\n'
    '        "John"\n'
    '      go Console\n'
    '        poke WriteLine\n'
    '          "The name is {0}"\n'
    '          name\n'
    '      decide\n'
    '        name == rightName\n'
    '          go Console\n'
    '            poke WriteLine\n'
    '              "The name is John"\n'
    '        name != rightName\n'
    '          go Console\n'
    '            poke WriteLine\n'
    '              "The name is NOT John"\n'
)

_CHEST_RECEPTION = (
    'building Acme\n'
    '  office Reception\n'
    '    employee Greet\n'
    '      chest msg\n'
    '        "Hello"\n'
    '      chest upper\n'
    '        go msg\n'
    '          poke ToUpper\n'
    '      chest len\n'
    '        go msg\n'
    '          poke Length\n'
    '      show upper + ":" + len\n'
)

_CHEST_DECIDE = (
    'chest x\n'
    '  15\n'
    'decide\n'
    '  x < 10\n'
    '    show "small"\n'
    '  x >= 10 && x < 20\n'
    '    show "medium"\n'
    '  x >= 20\n'
    '    show "large"\n'
)

_CEILING_ASM = (
    'add_ten <int> int number:\n'
    '  COUT "fn:%d\\n" number\n'
    '  RETURN number + 10\n'
    'start:\n'
    '  INT res = 0\n'
    '  CALLTO add_ten 32 TO res\n'
    '  COUT "res=%d\\n" res\n'
)

_CEILING_JS_LOOP = (
    'banner:\n'
    '  cout("start\\n");\n'
    'start:\n'
    '  callin(banner);\n'
    '  int sum = 0;\n'
    '  for i = 1 in 6 then\n'
    '    sum = sum + i;\n'
    '  end\n'
    '  cout("sum=%d\\n", sum);\n'
)

_CEILING_COND_DOWHILE = (
    'start:\n'
    '  CHAR c = \'b\'\n'
    '  IF c == \'a\' THEN\n'
    '    COUT "A\\n"\n'
    '  ELIF c == \'b\' THEN\n'
    '    COUT "B\\n"\n'
    '  ELSE\n'
    '    COUT "C\\n"\n'
    '  END\n'
    '  INT k = 0\n'
    '  DO\n'
    '    k = k + 1\n'
    '  WHEN k < 3\n'
    '  COUT "k=%d\\n" k\n'
)

_PPL2_STRUCT_ENUM = (
    'enum A : byte {\n'
    '    ONE,\n'
    '    TWO = 5,\n'
    '    THREE\n'
    '}\n'
    'struct Counter {\n'
    '    int val\n'
    '    static int total = 0\n'
    '    inc { int d ->\n'
    '        val += d\n'
    '        Counter.total += d\n'
    '    }\n'
    '}\n'
    'var c = Counter(10)\n'
    'c.inc(5)\n'
    'A a = A.THREE\n'
    'println(c.val, ",", Counter.total, ",", a.value)\n'
)

_PPL2_SELECT_LOOP = (
    'loop(var i = 0; i < 6; i += 1) {\n'
    '    if(i == 2) continue\n'
    '    if(i == 5) break\n'
    '    var label = select(i) {\n'
    '        0 : "z"\n'
    '        1, 3 : "odd"\n'
    '        else : "other"\n'
    '    }\n'
    '    println(i, ":", label)\n'
    '}\n'
)

_PPL2_LAMBDA_TUPLE = (
    'var ptr = { int a -> return a * 2 + 1 }\n'
    'assert ptr(10) == 21\n'
    'var r = if(ptr(3) > 6) 100 else 200\n'
    'println(ptr(10), ":", r)\n'
)

_NEPTYNE_DOMATH = (
    'bring System;\n'
    'void main: {\n'
    '    int n = 7;\n'
    '    n = doMath(n);\n'
    '    out("The number is now %d!\\n", n);\n'
    '}\n'
    'int doMath(int n): {\n'
    '    if n == 7: {\n'
    '        n++;\n'
    '    } else: {\n'
    '        out("not 7");\n'
    '    }\n'
    '    while n > 2: {\n'
    '        n--;\n'
    '    }\n'
    '    return n;\n'
    '}\n'
)

_NEPTYNE_FACT = (
    'bring System;\n'
    'int fact(int k): {\n'
    '    if k <= 1: {\n'
    '        return 1;\n'
    '    }\n'
    '    return k * fact(k - 1);\n'
    '}\n'
    'void main: {\n'
    '    out("fact6=%d\\n", fact(6));\n'
    '}\n'
)

_NEPTYNE_BRANCH = (
    'bring System;\n'
    'void main: {\n'
    '    int a = 10;\n'
    '    int b = 4;\n'
    '    if a > b && b != 0: {\n'
    '        out("%d/%d=%d\\n", a, b, a / b);\n'
    '    } else: {\n'
    '        out("bad");\n'
    '    }\n'
    '}\n'
)

_EVASON_LIST = (
    '({ concat: # ([] rhs) => rhs\n'
    '           | ([fst ...rst] rhs) => [fst ...(concat rst rhs)]\n'
    '           #\n'
    ' , reverse: # [] => []\n'
    '            | [fst ...rst] => (concat (reverse rst) [fst])\n'
    '            #\n'
    ' , out: (reverse [1 2 3 4])\n'
    ' } \'out)\n'
)

_EVASON_POLY = (
    '({ aNumber: # n => { value: n\n'
    '                   , adds: # { value } => (aNumber (plus value n)) #\n'
    '                   , times: # { value } => (aNumber (mul value n)) #\n'
    '                   }\n'
    '            #\n'
    ' , aMagicalNumber: # n => { adds: # { value } => (aMagicalNumber (mul 10 (plus value n))) #\n'
    '                          , ...(aNumber n)\n'
    '                          }\n'
    '                   #\n'
    ' , r1: ((aNumber 10) \'times (aNumber 20) \'adds (aNumber 5) \'value)\n'
    ' , r2: ((aMagicalNumber 10) \'adds (aNumber 20) \'value)\n'
    ' , out: [r1 r2]\n'
    ' } \'out)\n'
)

_EVASON_FLUENT = (
    '({ select: # (field \'from table) =>\n'
    '             { go: ("select " field " from " table)\n'
    '             , where: (# ({ opTable } lhs op rhs \'go) =>\n'
    '                         (go " where " lhs " " (opTable op) " " rhs)\n'
    '                       # { opTable: { equals: "=", lessThan: "<" } })\n'
    '             }\n'
    '           #\n'
    ' , q: (select "*" \'from "tb_person" \'where "age" \'lessThan "10" \'go)\n'
    ' } \'q)\n'
)

_STACKTO_FIZZBUZZ = (
    'set $n [1];\n'
    'set $max [6];\n'
    'mark loop_start;\n'
    'set $out [""];\n'
    'if [$n 3 % 0 =] then\n'
    '    set $out [$out "Fizz" +];\n'
    'if [$n 5 % 0 =] then\n'
    '    set $out [$out "Buzz" +];\n'
    'if [$out "" =] then\n'
    '    set $out [$out $n str +];\n'
    'output $out;\n'
    'if [$n $max =] then\n'
    '    goto loop_end;\n'
    'set $n [$n 1 +];\n'
    'goto loop_start;\n'
    'mark loop_end;\n'
)

_STACKTO_PRIMES = (
    'set $n [5];\n'
    'set $i [2];\n'
    'set $primes [0 \\];\n'
    'mark outer;\n'
    'set $j [2];\n'
    'set $ok [true];\n'
    'mark inner;\n'
    'if [$j $i 2 / >] then goto inner_end;\n'
    'if [$i $j % 0 =] then set $ok [false];\n'
    'if [$ok !] then goto inner_end;\n'
    'set $j [$j 1 +];\n'
    'goto inner;\n'
    'mark inner_end;\n'
    'if [$ok] then set $primes [$primes $i :];\n'
    'if [$primes # $n =] then goto done;\n'
    'set $i [$i 1 +];\n'
    'goto outer;\n'
    'mark done;\n'
    'output ["primes=" $primes str +];\n'
)

_STACKTO_NEG_MATH = (
    'set $a [-7];\n'
    'set $b [3];\n'
    'output [$a $b * 5 +];\n'
    'output ["123" num 7 +];\n'
)

_PCOMP_TYPES_PROMO = (
    'int a, b;\n'
    'float f;\n'
    'string s;\n'
    'a = 7;\n'
    'b = 3;\n'
    'f = a / 2.0 + b;\n'
    's = "val=";\n'
    'write s . "ok", ":", a % b, ":", f;\n'
)

_PCOMP_WHILE = (
    'int i, sum;\n'
    'i = 1;\n'
    'sum = 0;\n'
    'while (i < 6) {\n'
    '    if (i % 2 == 0) sum = sum + i * 10;\n'
    '    else sum = sum + i;\n'
    '    i = i + 1;\n'
    '}\n'
    'write "sum=", sum;\n'
)

_PCOMP_BOOL_LOGIC = (
    'bool p, q;\n'
    'p = true;\n'
    'q = false;\n'
    'if (p && !q && (3 < 5 || 1 > 2)) {\n'
    '    write "pass";\n'
    '} else {\n'
    '    write "fail";\n'
    '}\n'
)


SPECS = {
    'linterp82045': (
        'L-Interpreter',
        'Haskell-style L language with := bindings, <- { ... } functions, lexical scope stack, lazy &&/||, and write / CPython WASI',
        'https://github.com/Fant1k34/L-Interpreter',
        [
            (_LINTERP_FIB, '21\n'),
            (_LINTERP_LAZY, 'Problem: 5 is not greater than 7\nTrue\nFalse\n'),
            (_LINTERP_SCOPE_WHILE, '80\n'),
            (emit_linterp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'mySum a b <- {\n  abs v <- { if v > 0 then { v } else { -v } }\n  abs(a) + abs(b)\n}\nwrite abs(-5)\n',
            'outputFile := "str.out"\nwrite 1 / 0\n',
            'outputFile := "str.out"\nwrite undeclared_var\n',
        ],
    ),
    'chest82045': (
        'ChestProgrammingLanguage',
        'Indentation-based OOP-metaphor language with building/office/employee/chest, show, go/poke, and decide / CPython WASI',
        'https://github.com/Liques/ChestProgrammingLanguage',
        [
            (_CHEST_OFFICE, 'The name is John\nThe name is John\n'),
            (_CHEST_RECEPTION, 'HELLO:5\n'),
            (_CHEST_DECIDE, 'medium\n'),
            (emit_chest('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'building B\n  office O\n    employee E\n      show missing_chest\n',
            'chest a\n  "ok"\n  "extra"\nshow a\n',
            'decide\n',
        ],
    ),
    'ceilingpl82045': (
        'CeilingPL',
        'Dual-syntax (assembly-like & JS/Lua-like) compiled language with start:/update:, COUT/cout, CALLIN/CALLTO, and loops / CPython WASI',
        'https://github.com/RngValue/CeilingPL',
        [
            (_CEILING_ASM, 'fn:32\nres=42\n'),
            (_CEILING_JS_LOOP, 'start\nsum=15\n'),
            (_CEILING_COND_DOWHILE, 'B\nk=3\n'),
            (emit_ceilingpl('a"b\\c%d\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c%d\nd\nZ\n'),
        ],
        [
            'helper:\n  COUT "no start"\n',
            'start:\n  INT x = 1 / 0\n',
            'start:\n  COUT "%d\\n" missing_var\n',
        ],
    ),
    'ppl282045': (
        'ppl2',
        'Prototype Programming Language with struct/enum/tuple/array, lambdas, select matching, loop(), assert, and print / CPython WASI',
        'https://github.com/pvmoore/ppl2',
        [
            (_PPL2_STRUCT_ENUM, '15,5,6\n'),
            (_PPL2_SELECT_LOOP, '0:z\n1:odd\n3:odd\n4:other\n'),
            (_PPL2_LAMBDA_TUPLE, '21:100\n'),
            (emit_ppl2('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'assert 1 == 2\n',
            'const int X = 5\nX = 6\n',
            'println(missing_var)\n',
        ],
    ),
    'neptyne82045': (
        'neptyne',
        'C/Python-hybrid language with bring System;, void main:, typed functions, ++/--, and out() / CPython WASI',
        'https://github.com/Marakusa/neptyne',
        [
            (_NEPTYNE_DOMATH, 'The number is now 2!\n'),
            (_NEPTYNE_FACT, 'fact6=720\n'),
            (_NEPTYNE_BRANCH, '10/4=2\n'),
            (emit_neptyne('a"b\\c%d\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c%d\nd\nZ\n'),
        ],
        [
            'void helper: { out("no main"); }\n',
            'void main: { int x = 1 / 0; }\n',
            'void main: { out("%d", unknown); }\n',
        ],
    ),
    'evason82045': (
        'evason',
        'Evaluative JSON functional language with # pat => body # lambdas, pattern matching, currying, and symbols / CPython WASI',
        'https://github.com/dzangfan/evason',
        [
            (_EVASON_LIST, '[4, 3, 2, 1]\n'),
            (_EVASON_POLY, '[205, 300]\n'),
            (_EVASON_FLUENT, 'select * from tb_person where age < 10'),
            (emit_evason('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '(null "Bang!")\n',
            '([1, 2] 9)\n',
            '(# 1 => "one" # 2)\n',
        ],
    ),
    'stackto82045': (
        'stackto',
        'GOTO + RPN stack-expression language with set $v [...], mark/goto, if [...] then, and output / CPython WASI',
        'https://github.com/benrosenberg/stackto',
        [
            (_STACKTO_FIZZBUZZ, '1\n2\nFizz\n4\nBuzz\nFizz\n'),
            (_STACKTO_PRIMES, 'primes=[2, 3, 5, 7, 11]\n'),
            (_STACKTO_NEG_MATH, '-16\n130\n'),
            (emit_stackto("a'b\"c\\d\ne\n__INSERT_TABLE__\n").replace(D, 'Z'), "a'b\"c\\d\ne\nZ\n"),
        ],
        [
            'goto missing_label;\n',
            'output [$undeclared];\n',
            'output [1 +];\n',
        ],
    ),
    'parsingcomp82045': (
        'parsing-compiler',
        'Statically-typed 4-stage bytecode language (int/float/bool/string) with promotion, . concat, and 26-op stack VM / CPython WASI',
        'https://github.com/Firestone82/parsing-compiler',
        [
            (_PCOMP_TYPES_PROMO, 'val=ok:1:6.5\n'),
            (_PCOMP_WHILE, 'sum=69\n'),
            (_PCOMP_BOOL_LOGIC, 'pass\n'),
            (emit_parsingcomp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'int x;\nint x;\n',
            'int x;\nx = 1.5;\n',
            'if (1) write "bad";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82045a.py', k], tests, ref)

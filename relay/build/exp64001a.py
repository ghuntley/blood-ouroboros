D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s, esc_dollar=False):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif esc_dollar and ch == '$':
            out.append('\\$')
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


def _esc_rf(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '$':
            out.append('\\$')
        elif ch == ' ':
            out.append('\\ ')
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


def emit_haskell(raw):
    left, right = raw.split(D)
    parts = ['main = do\n']
    for ch in _chunk(left):
        parts.append('  putStr "' + _esc_dq(ch) + '"\n')
    parts.append('  putStr "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  putStr "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'haskell64001')


def emit_julia(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch, esc_dollar=True) + '")\n')
    parts.append('print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch, esc_dollar=True) + '")\n')
    return _make_source(raw, ''.join(parts), 'julia64001')


def emit_focal(raw):
    left, right = raw.split(D)
    parts = []
    ln = 10
    for ch in _chunk(left):
        grp, sub = divmod(ln, 100)
        parts.append(f'{grp + 1:02d}.{sub:02d} TYPE "' + _esc_dq(ch) + '"\n')
        ln += 1
    grp, sub = divmod(ln, 100)
    parts.append(f'{grp + 1:02d}.{sub:02d} TYPE "' + D + '"\n')
    ln += 1
    for ch in _chunk(right):
        grp, sub = divmod(ln, 100)
        parts.append(f'{grp + 1:02d}.{sub:02d} TYPE "' + _esc_dq(ch) + '"\n')
        ln += 1
    grp, sub = divmod(ln, 100)
    parts.append(f'{grp + 1:02d}.{sub:02d} QUIT\n')
    return _make_source(raw, ''.join(parts), 'focal6964001')


def emit_charm(raw):
    left, right = raw.split(D)
    parts = ['import lib.Out;\nmodule Emit {\n  export proc ~start () {\n']
    for ch in _chunk(left):
        parts.append('    Out.vdu.str("' + _esc_dq(ch) + '");\n')
    parts.append('    Out.vdu.str("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    Out.vdu.str("' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'charm64001')


def emit_algol68(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  SKIP\nEND\n')
    return _make_source(raw, ''.join(parts), 'algol68g64001')


def emit_robotfw(raw):
    left, right = raw.split(D)
    parts = ['*** Test Cases ***\nEmit\n']
    for ch in _chunk(left):
        parts.append('    Log To Console    ' + _esc_rf(ch) + '    no_newline=True\n')
    parts.append('    Log To Console    ' + D + '    no_newline=True\n')
    for ch in _chunk(right):
        parts.append('    Log To Console    ' + _esc_rf(ch) + '    no_newline=True\n')
    return _make_source(raw, ''.join(parts), 'robotfw64001')


def emit_acton(raw):
    left, right = raw.split(D)
    parts = ['actor main(env):\n']
    for ch in _chunk(left):
        parts.append('    print("' + _esc_dq(ch) + '", end="")\n')
    parts.append('    print("' + D + '", end="")\n')
    for ch in _chunk(right):
        parts.append('    print("' + _esc_dq(ch) + '", end="")\n')
    parts.append('    env.exit(0)\n')
    return _make_source(raw, ''.join(parts), 'acton64001')


def emit_clay(raw):
    left, right = raw.split(D)
    parts = ['main() {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'clay64001')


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
    'haskell64001': emit_haskell,
    'julia64001': emit_julia,
    'focal6964001': emit_focal,
    'charm64001': emit_charm,
    'algol68g64001': emit_algol68,
    'robotfw64001': emit_robotfw,
    'acton64001': emit_acton,
    'clay64001': emit_clay,
}

SPECS = {
    'haskell64001': (
        'Haskell',
        'Lazy functional evaluation with data ADTs, pattern matching, list comprehensions and do IO / CPython WASI',
        'www.haskell.org/',
        [
            (
                'fibs = 0 : 1 : go 0 1\n'
                'go a b = (a + b) : go b (a + b)\n'
                'main = print (take 6 fibs)\n',
                '[0,1,1,2,3,5]\n',
            ),
            (
                'data Tree = Leaf Int | Node Tree Tree\n'
                'tsum (Leaf x) = x\n'
                'tsum (Node l r) = tsum l + tsum r\n'
                'main = print (tsum (Node (Leaf 10) (Node (Leaf 12) (Leaf 20))))\n',
                '42\n',
            ),
            (
                'main = print [x * x | x <- [1..5], x mod 2 == 1]\n',
                '[1,9,25]\n',
            ),
            (
                emit_haskell('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'f 0 = 1\nmain = print (f 2)\n',
    ),
    'julia64001': (
        'Julia',
        'Multiple dispatch by concrete type, structs, comprehensions and broadcasting / CPython WASI',
        'julialang.org/',
        [
            (
                'function combine(a::Int64, b::Int64)\n'
                '  return a * b\n'
                'end\n'
                'function combine(a::String, b::String)\n'
                '  return a * ":" * b\n'
                'end\n'
                'println(combine(6, 7))\n'
                'println(combine("Ju", "lia"))\n',
                '42\nJu:lia\n',
            ),
            (
                'xs = [x^2 for x in 1:4]\n'
                'ys = xs .* 2\n'
                'println(sum(ys))\n',
                '60\n',
            ),
            (
                's = 0\n'
                'for i in 1:5\n'
                '  if i % 2 == 1\n'
                '    s = s + i\n'
                '  end\n'
                'end\n'
                'println(s)\n',
                '9\n',
            ),
            (
                emit_julia('a"b\\c$x\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c$x\nd\nZ',
            ),
        ],
        'function f(x::Int64) return x end\nprintln(f("nope"))\n',
    ),
    'focal6964001': (
        'FOCAL-69',
        'DEC PDP-8 FOCAL-69 Group.Line control flow, 3-way IF, FOR, DO subroutines and TYPE / CPython WASI',
        'en.wikipedia.org/wiki/FOCAL_(programming_language)',
        [
            (
                '01.10 SET S = 0\n'
                '01.20 FOR I = 1, 1, 4; SET S = S + I\n'
                '01.30 TYPE "SUM=", S, !\n'
                '01.40 QUIT\n',
                'SUM=10\n',
            ),
            (
                '01.10 SET X = 5\n'
                '01.20 IF (X - 5) 2.10, 2.20, 2.30\n'
                '02.10 TYPE "NEG", !\n'
                '02.15 QUIT\n'
                '02.20 TYPE "ZERO", !\n'
                '02.25 QUIT\n'
                '02.30 TYPE "POS", !\n'
                '02.35 QUIT\n',
                'ZERO\n',
            ),
            (
                '01.10 SET A = 6; DO 5\n'
                '01.20 TYPE B, !\n'
                '01.30 QUIT\n'
                '05.10 SET B = A * 7\n',
                '42\n',
            ),
            (
                emit_focal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '01.10 GOTO 99.99\n',
    ),
    'charm64001': (
        'Charm',
        'Acorn/RISC OS block-structured modules, export proc ~start, while loops and Out.vdu / CPython WASI',
        'en.wikipedia.org/wiki/Charm_(language)',
        [
            (
                'import lib.Out;\n'
                'module Calc {\n'
                '  int acc := 1;\n'
                '  proc step(int n) {\n'
                '    acc := acc * n;\n'
                '  }\n'
                '  export proc ~start () {\n'
                '    int i := 1;\n'
                '    while (i <= 5) {\n'
                '      step(i);\n'
                '      i := i + 1;\n'
                '    }\n'
                '    Out.vdu.int(acc);\n'
                '    nl();\n'
                '  }\n'
                '}\n',
                '120\n',
            ),
            (
                'import lib.Out;\n'
                'module Branch {\n'
                '  export proc ~start () {\n'
                '    int x := 10;\n'
                '    if (x > 5) {\n'
                '      Out.vdu.str("GT5");\n'
                '    } else {\n'
                '      Out.vdu.str("LE5");\n'
                '    }\n'
                '    nl();\n'
                '  }\n'
                '}\n',
                'GT5\n',
            ),
            (
                'import lib.Out;\n'
                'module Hello {\n'
                '  export proc ~start () {\n'
                '    Out.vdu.str("Hello Charm");\n'
                '    nl();\n'
                '  }\n'
                '}\n',
                'Hello Charm\n',
            ),
            (
                emit_charm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'module Bad { proc nope() { Out.vdu.str("x"); } }\n',
    ),
    'algol68g64001': (
        'ALGOL 68 (Genie)',
        'ALGOL 68 BEGIN/END, PROC, IF/ELIF/FI, FOR..FROM..TO..DO..OD, CASE..ESAC and print / CPython WASI',
        'jmvdveer.home.xs4all.nl/algol.html',
        [
            (
                'BEGIN\n'
                '  INT sum := 0;\n'
                '  FOR i FROM 1 BY 2 TO 7 DO\n'
                '    sum := sum + i\n'
                '  OD;\n'
                '  print((sum, newline))\n'
                'END\n',
                '16\n',
            ),
            (
                'BEGIN\n'
                '  PROC mul = (INT a, INT b) INT: a * b;\n'
                '  CASE 2 IN\n'
                '    print(("one", newline)),\n'
                '    print((mul(6, 7), newline))\n'
                '  ESAC\n'
                'END\n',
                '42\n',
            ),
            (
                'BEGIN\n'
                '  INT x := 3;\n'
                '  IF x = 1 THEN print("A") ELIF x = 3 THEN print(("B", newline)) ELSE print("C") FI\n'
                'END\n',
                'B\n',
            ),
            (
                emit_algol68('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BEGIN INT x := 1; CASE 9 IN print("a") ESAC END\n',
    ),
    'robotfw64001': (
        'RobotFramework',
        'Robot Framework tabular Settings/Variables/Test Cases/Keywords, Set Variable, Evaluate and Log / CPython WASI',
        'robotframework.org/',
        [
            (
                '*** Settings ***\n'
                'Documentation    Greeting test\n'
                '*** Variables ***\n'
                '${GREET}    welcome\n'
                '*** Keywords ***\n'
                'FormatMsg\n'
                '    [Arguments]    ${msg}\n'
                '    ${up}=    Convert To Upper Case    ${msg}\n'
                '    ${out}=    Catenate    SEPARATOR=    ${up}    !\n'
                '    [Return]    ${out}\n'
                '*** Test Cases ***\n'
                'Greet\n'
                '    ${res}=    FormatMsg    ${GREET}\n'
                '    Should Be Equal    ${res}    WELCOME!\n'
                '    Log To Console    ${res}\n',
                'WELCOME!\n',
            ),
            (
                '*** Test Cases ***\n'
                'LoopCalc\n'
                '    ${sum}=    Set Variable    0\n'
                '    FOR    ${i}    IN RANGE    1    5\n'
                '        ${sum}=    Evaluate    ${sum} + ${i}\n'
                '    END\n'
                '    Log To Console    ${sum}\n',
                '10\n',
            ),
            (
                '*** Test Cases ***\n'
                'CheckMath\n'
                '    ${v}=    Evaluate    6 * 7\n'
                '    Log    ANS=${v}\n',
                'ANS=42\n',
            ),
            (
                emit_robotfw('a"b\\c  $x\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c  $x\nd\nZ',
            ),
        ],
        '*** Test Cases ***\nFail\n    Should Be Equal    a    b\n',
    ),
    'acton64001': (
        'Acton',
        'Python-syntax actor concurrency with actor/def/action def and async mailbox / CPython WASI',
        'github.com/actonlang/acton',
        [
            (
                'actor Worker(tag):\n'
                '    action def run(n):\n'
                '        print(tag, n * 2)\n'
                'actor main(env):\n'
                '    w = Worker("VAL")\n'
                '    w.run(21)\n'
                '    env.exit(0)\n',
                'VAL 42\n',
            ),
            (
                'def fact(n):\n'
                '    if n <= 1:\n'
                '        return 1\n'
                '    return n * fact(n - 1)\n'
                'actor main(env):\n'
                '    print(fact(5))\n'
                '    env.exit(0)\n',
                '120\n',
            ),
            (
                'actor main(env):\n'
                '    var s = 0\n'
                '    for i in range(1, 5):\n'
                '        s = s + i\n'
                '    print(s)\n'
                '    env.exit(0)\n',
                '10\n',
            ),
            (
                emit_acton('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'actor Helper():\n    def f():\n        return 1\n',
    ),
    'clay64001': (
        'clay',
        'Generic systems language with decoupled define/overload, pattern guards and records / CPython WASI',
        'github.com/jckarter/clay',
        [
            (
                'define show;\n'
                'overload show(s: String) { println(s); }\n'
                'overload show(n: Int) { println("INT:", n); }\n'
                'main() {\n'
                '  show("hi");\n'
                '  show(42);\n'
                '}\n',
                'hi\nINT:42\n',
            ),
            (
                '[T | Numeric?(T)] define myabs(x: T);\n'
                '[T | Integer?(T)] overload myabs(x: T) = if (x < 0) -x else x;\n'
                'main() {\n'
                '  println(myabs(-15));\n'
                '}\n',
                '15\n',
            ),
            (
                'record Point(x: Int, y: Int);\n'
                'main() {\n'
                '  var p = Point(3, 4);\n'
                '  println(p.x * p.x + p.y * p.y);\n'
                '}\n',
                '25\n',
            ),
            (
                emit_clay('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '[T | Integer?(T)] define f(x: T);\n[T | Integer?(T)] overload f(x: T) = x;\nmain() { println(f("not_int")); }\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64001a.py', k], tests, ref)

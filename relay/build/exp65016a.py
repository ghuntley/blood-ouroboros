import json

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
        elif ch == '\b':
            out.append('\\b')
        elif ch == '\f':
            out.append('\\f')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_pascal_pieces(s):
    parts = []
    buf = []
    def flush():
        if buf:
            parts.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            parts.append(f'#{o}')
        else:
            buf.append(ch)
    flush()
    return parts


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_sail(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'BEGIN\n  OUTSTR("' + _esc_dq(a) + D + _esc_dq(b) + '");\nEND\n', 'sail65016')


def emit_pathpascal(raw):
    a, b = raw.split(D)
    pa = _esc_pascal_pieces(a)
    pb = _esc_pascal_pieces(b)
    # Place D inside a single-quoted literal directly flanked by pa and pb
    args = pa + ["'" + D + "'"] + pb
    return _make_source(raw, 'begin\n  write(' + ','.join(args) + ');\nend.\n', 'pathpascal65016')


def emit_lex(raw):
    a, b = raw.split(D)
    return _make_source(raw, '%%\n%%\nvoid main() {\n  printf("%s", "' + _esc_dq(a) + D + _esc_dq(b) + '");\n}\n', 'lex65016')


def emit_gf(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'putStr("' + _esc_dq(a) + D + _esc_dq(b) + '");\n', 'gf65016')


def emit_blitzbasic(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'Write "' + _esc_dq(a) + D + _esc_dq(b) + '"\n', 'blitzbasic65016')


def emit_skip(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'fun main(): void {\n  print_raw("' + _esc_dq(a) + D + _esc_dq(b) + '");\n}\n', 'skip65016')


def emit_fo(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'package main\nfunc main() {\n  fmt.Print("' + _esc_dq(a) + D + _esc_dq(b) + '")\n}\n', 'fo65016')


def emit_tridash(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'write("' + _esc_dq(a) + D + _esc_dq(b) + '")\n', 'tridash65016')


def dyn(d, k='sail65016'):
    if k == 'pathpascal65016':
        return d.replace("'", "''")
    return _esc_dq(d)


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


SPECS = {
    'sail65016': (
        'SAIL',
        'Stanford Artificial Intelligence Language (LEAP associative triples, DEFINE macros, ALGOL blocks) / CPython WASI',
        'en.wikipedia.org/wiki/SAIL_(programming_language)',
        emit_sail,
        [
            (
                'BEGIN\n'
                '  COMMENT LEAP associative store demo;\n'
                '  ITEM COLOR, SKY, GRASS, BLUE, GREEN;\n'
                '  MAKE COLOR XOR SKY EQV BLUE;\n'
                '  MAKE COLOR XOR GRASS EQV GREEN;\n'
                '  FOREACH X | COLOR XOR SKY EQV X DO PRINT(X);\n'
                'END\n',
                'BLUE\n',
            ),
            (
                'BEGIN\n'
                '  DEFINE INC(X) = X + 1;\n'
                '  INTEGER S, I;\n'
                '  S := 0;\n'
                '  FOR I := 1 STEP 1 UNTIL 5 DO S := S + I * 2;\n'
                '  OUTSTR(S + INC(11));\n'
                'END\n',
                '42',
            ),
            (
                'BEGIN\n'
                '  PROCEDURE FACT(INTEGER N);\n'
                '    IF N <= 1 THEN RETURN 1 ELSE RETURN N * FACT(N - 1);\n'
                '  PRINT(FACT(5));\n'
                'END\n',
                '120\n',
            ),
            (
                emit_sail('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BEGIN\n  OUTSTR(undefined_sail_var);\nEND\n',
    ),
    'pathpascal65016': (
        'Path Pascal',
        'UIUC Concurrent Pascal with path expression object synchronization (path ; + , end, entry procedures) / CPython WASI',
        'pldb.io/concepts/path-pascal.html',
        emit_pathpascal,
        [
            (
                'program BufDemo;\n'
                'type\n'
                '  Stack = object\n'
                '    path push; pop end;\n'
                '    var slot: integer;\n'
                '    entry procedure push(v: integer);\n'
                '    begin\n'
                '      slot := v;\n'
                '    end;\n'
                '    entry function pop: integer;\n'
                '    begin\n'
                '      pop := slot;\n'
                '    end;\n'
                '  end;\n'
                'var\n'
                '  s: Stack;\n'
                'begin\n'
                '  s.push(42);\n'
                '  writeln(s.pop);\n'
                'end.\n',
                '42\n',
            ),
            (
                'program ChoiceDemo;\n'
                'type\n'
                '  Gate = object\n'
                '    path open + close end;\n'
                '    var flag: integer;\n'
                '    entry procedure open; begin flag := 1; end;\n'
                '    entry procedure close; begin flag := 0; end;\n'
                '    entry function readFlag: integer; begin readFlag := flag; end;\n'
                '  end;\n'
                'var g: Gate;\n'
                'begin\n'
                '  g.open;\n'
                '  g.close;\n'
                '  g.open;\n'
                '  write(7 * 6);\n'
                'end.\n',
                '42',
            ),
            (
                'program FactDemo;\n'
                'function fact(n: integer): integer;\n'
                'begin\n'
                '  if n <= 1 then fact := 1 else fact := n * fact(n - 1);\n'
                'end;\n'
                'begin\n'
                '  writeln(fact(5));\n'
                'end.\n',
                '120\n',
            ),
            (
                emit_pathpascal("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        'program BadPath;\ntype\n  Seq = object\n    path step1; step2 end;\n    entry procedure step1; begin end;\n    entry procedure step2; begin end;\n  end;\nvar s: Seq;\nbegin\n  s.step2;\nend.\n',
    ),
    'lex65016': (
        'Lex',
        'Bell Labs 1975 lexical analyzer generator (%{ %}, named macros, %% regex rules, ECHO, BEGIN states) / CPython WASI',
        'pldb.io/concepts/lex.html',
        emit_lex,
        [
            (
                '%{\nint sum = 0;\n%}\n'
                'DIGIT [0-9]+\n'
                '%%\n'
                '{DIGIT} { sum += atoi(yytext); }\n'
                '[a-z]+  { ; }\n'
                '\\s+     { ; }\n'
                '%%\n'
                'int main() {\n'
                '  yylex_str("foo 10 bar 32");\n'
                '  printf("%d\\n", sum);\n'
                '  return 0;\n'
                '}\n',
                '42\n',
            ),
            (
                '%x STRMODE\n'
                '%%\n'
                '"<"          { BEGIN(STRMODE); }\n'
                '<STRMODE>">" { BEGIN(INITIAL); }\n'
                '<STRMODE>[A-Z]+ { ECHO; }\n'
                '.|\\n        { ; }\n'
                '%%\n'
                'int main() {\n'
                '  yylex_str("ignore <OK> skip <YES>");\n'
                '  return 0;\n'
                '}\n',
                'OKYES',
            ),
            (
                '%%\n'
                '[a-z]+ { printf("[%s:%d]", yytext, yyleng); }\n'
                '%%\n'
                'int main() {\n'
                '  yylex_str("hi a");\n'
                '  return 0;\n'
                '}\n',
                '[hi:2] [a:1]',
            ),
            (
                emit_lex('a"b%c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b%c\\d\ne\nZ',
            ),
        ],
        '%%\n%%\nvoid helper() { puts("no main"); }\n',
    ),
    'gf65016': (
        'Grammatical Framework',
        'Aarne Ranta type-theoretical multilingual grammar formalism (abstract/concrete, param, table, ++, linearize) / CPython WASI',
        'pldb.io/concepts/grammatical-framework.html',
        emit_gf,
        [
            (
                'abstract Greet = {\n'
                '  cat Phrase; Name;\n'
                '  fun hello : Name -> Phrase; world : Name;\n'
                '}\n'
                'concrete GreetEn of Greet = {\n'
                '  lincat Phrase = { s : Str }; Name = { s : Str };\n'
                '  lin world = { s = "World" };\n'
                '  lin hello n = { s = "Hello " ++ n.s };\n'
                '}\n'
                'linearize GreetEn (hello world);\n',
                'Hello World\n',
            ),
            (
                'abstract NumG = {\n'
                '  cat Noun; Sent;\n'
                '  fun cat : Noun; mkPl : Noun -> Sent;\n'
                '}\n'
                'concrete NumEn of NumG = {\n'
                '  param Number = Sg | Pl;\n'
                '  lincat Noun = { s : Number => Str }; Sent = { s : Str };\n'
                '  lin cat = { s = table { Sg => "cat"; Pl => "cats" } };\n'
                '  lin mkPl n = { s = "two " ++ (n.s ! Pl) };\n'
                '}\n'
                'linearize NumEn (mkPl cat);\n',
                'two cats\n',
            ),
            (
                'abstract A = { cat S; fun ok : S; }\n'
                'concrete AC of A = {\n'
                '  lincat S = { s : Str };\n'
                '  oper wrap x = "[" ++ x ++ "]";\n'
                '  lin ok = { s = wrap "GF" };\n'
                '}\n'
                'putStr(linearize AC ok);\n',
                '[GF]',
            ),
            (
                emit_gf('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'abstract A = { cat S; fun ok : S; }\nconcrete AC of A = { lin ok = "x"; }\n',
    ),
    'blitzbasic65016': (
        'BlitzBasic',
        'Mark Sibly structured Amiga/PC BASIC (Type/Field/Each, Function, Select/Case, Write/Print) / CPython WASI',
        'pldb.io/concepts/blitzbasic.html',
        emit_blitzbasic,
        [
            (
                'Type Item\n'
                '  Field val\n'
                'End Type\n'
                'a.Item = New Item\n'
                'a\\val = 12\n'
                'b.Item = New Item\n'
                'b\\val = 30\n'
                'tot = 0\n'
                'For cur.Item = Each Item\n'
                '  tot = tot + cur\\val\n'
                'Next\n'
                'Print tot\n',
                '42\n',
            ),
            (
                'Function Fact(n)\n'
                '  If n <= 1 Then Return 1\n'
                '  Return n * Fact(n - 1)\n'
                'End Function\n'
                'Write Fact(5)\n',
                '120',
            ),
            (
                'x = 2\n'
                'Select x\n'
                '  Case 1\n'
                '    Write "ONE"\n'
                '  Case 2, 3\n'
                '    Write "TWO"\n'
                '  Default\n'
                '    Write "OTHER"\n'
                'End Select\n',
                'TWO',
            ),
            (
                emit_blitzbasic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Print undefined_blitz_var\n',
    ),
    'skip65016': (
        'skip',
        'Facebook/SkipLabs reactive memoized statically-typed language (base class, memoized fun, match, print_raw) / CPython WASI',
        'pldb.io/concepts/skip.html',
        emit_skip,
        [
            (
                'base class Named(name: String) {\n'
                '  overridable fun describe(): String { "Entity:" + this.name }\n'
                '}\n'
                'class Person(name: String, age: Int) extends Named {\n'
                '  overridable fun describe(): String { super.describe() + ":" + this.age.toString() }\n'
                '}\n'
                'fun main(): void {\n'
                '  p = Person("Ada", 36);\n'
                '  print_string(p.describe());\n'
                '}\n',
                'Entity:Ada:36\n',
            ),
            (
                'memoized fun fib(n: Int): Int {\n'
                '  if (n < 2) { return n; };\n'
                '  return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'fun main(): void {\n'
                '  print_raw(fib(10).toString());\n'
                '}\n',
                '55',
            ),
            (
                'base class Expr()\n'
                'class Lit(v: Int) extends Expr()\n'
                'class Add(a: Int, b: Int) extends Expr()\n'
                'fun eval(e: Expr): Int {\n'
                '  return e match {\n'
                '    Lit(x) -> x,\n'
                '    Add(x, y) -> x + y\n'
                '  };\n'
                '}\n'
                'fun main(): void {\n'
                '  print_raw(eval(Add(20, 22)).toString());\n'
                '}\n',
                '42',
            ),
            (
                emit_skip('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'fun helper(): void { print_raw("no main"); }\n',
    ),
    'fo65016': (
        'fo',
        'Functional Go with generic structs, methods, and functions (type Box[T], func Map[T, U], fmt.Print) / CPython WASI',
        'github.com/albrow/fo',
        emit_fo,
        [
            (
                'package main\n'
                'type Box[T] struct {\n'
                '  v T\n'
                '}\n'
                'func (b Box[T]) Get() T {\n'
                '  return b.v\n'
                '}\n'
                'func Double[T](x T) T {\n'
                '  return x * 2\n'
                '}\n'
                'func main() {\n'
                '  b := Box[int]{v: 21}\n'
                '  fmt.Println(Double[int](b.Get()))\n'
                '}\n',
                '42\n',
            ),
            (
                'package main\n'
                'func fact(n int) int {\n'
                '  if n <= 1 { return 1 }\n'
                '  return n * fact(n - 1)\n'
                '}\n'
                'func main() {\n'
                '  fmt.Print(fact(5))\n'
                '}\n',
                '120',
            ),
            (
                'package main\n'
                'func main() {\n'
                '  sum := 0\n'
                '  for i := 1; i <= 5; i++ {\n'
                '    sum = sum + i\n'
                '  }\n'
                '  fmt.Print(sum, "ok")\n'
                '}\n',
                '15ok',
            ),
            (
                emit_fo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'package main\nfunc helper() { fmt.Println("no main") }\n',
    ),
    'tridash65016': (
        'tridash',
        'Alex Gutev functional reactive dataflow language (node -> target, meta-nodes, /set propagation) / CPython WASI',
        'github.com/alex-gutev/tridash',
        emit_tridash,
        [
            (
                '10 -> a\n'
                '32 -> b\n'
                'add(a, b) -> sum\n'
                'mul(sum, 2) -> doubled\n'
                '/print doubled\n'
                '/set a 20\n'
                '/write sum\n',
                '84\n52',
            ),
            (
                'calc(x, y) : {\n'
                '  mul(x, x) -> x2\n'
                '  plus(x2, y) -> self\n'
                '}\n'
                '5 -> u\n'
                '17 -> v\n'
                'calc(u, v) -> out\n'
                'print(out)\n',
                '42\n',
            ),
            (
                '4 -> x\n'
                'if(>(x, 3), "BIG", "SMALL") -> lbl\n'
                'write(lbl)\n'
                '/set x 1\n'
                'write(lbl)\n',
                'BIGSMALL',
            ),
            (
                emit_tridash('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '/print unbound_tridash_node\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
refs = {k: ref for k, (_, _, ref, _, _, _) in SPECS.items()}
tests = {k: tlist for k, (_, _, _, _, tlist, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tlist, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65016a.py', k], tlist, ref)

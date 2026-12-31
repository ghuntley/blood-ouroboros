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


def emit_algol68(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'algol6864025')


def emit_wolfram(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WriteString["stdout", "' + _esc_dq(ch) + '"];\n')
    parts.append('WriteString["stdout", "' + D + '"];\n')
    for ch in _chunk(right):
        parts.append('WriteString["stdout", "' + _esc_dq(ch) + '"];\n')
    return _make_source(raw, ''.join(parts), 'wolfram64025')


def emit_elpi(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('std.output "' + _esc_dq(ch) + '".\n')
    parts.append('std.output "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('std.output "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'elpi64025')


def emit_pegjs(raw):
    left, right = raw.split(D)
    parts = ['{\n']
    for ch in _chunk(left):
        parts.append('  std.out.puts("' + _esc_dq(ch) + '");\n')
    parts.append('  std.out.puts("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  std.out.puts("' + _esc_dq(ch) + '");\n')
    parts.append('}\nstart = ""\n')
    return _make_source(raw, ''.join(parts), 'pegjs64025')


def emit_jflex(raw):
    left, right = raw.split(D)
    parts = ['%%\n%%\n<<EOF>> {\n']
    for ch in _chunk(left):
        parts.append('  System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('  System.out.print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'jflex64025')


def emit_cql(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('pragma write "' + _esc_dq(ch) + '"\n')
    parts.append('pragma write "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('pragma write "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'cql64025')


def emit_vyper(raw):
    left, right = raw.split(D)
    parts = ['# @version ^0.4.0\n']
    for ch in _chunk(left):
        parts.append('raw_log("' + _esc_dq(ch) + '")\n')
    parts.append('raw_log("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('raw_log("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'vyper64025')


def emit_cairo(raw):
    left, right = raw.split(D)
    parts = ['fn main() {\n']
    for ch in _chunk(left):
        parts.append('  print!("{}", "' + _esc_dq(ch) + '");\n')
    parts.append('  print!("{}", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print!("{}", "' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'cairo64025')


def emit_carbon(raw):
    left, right = raw.split(D)
    parts = ['package Emit api;\nfn Main() -> i32 {\n']
    for ch in _chunk(left):
        parts.append('  Write("' + _esc_dq(ch) + '");\n')
    parts.append('  Write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  Write("' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'carbon64025')


def emit_bato(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('sulat "' + _esc_dq(ch) + '"\n')
    parts.append('sulat "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('sulat "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'bato64025')


wrap = {
    'algol6864025': emit_algol68,
    'wolfram64025': emit_wolfram,
    'elpi64025': emit_elpi,
    'pegjs64025': emit_pegjs,
    'jflex64025': emit_jflex,
    'cql64025': emit_cql,
    'vyper64025': emit_vyper,
    'cairo64025': emit_cairo,
    'carbon64025': emit_carbon,
    'bato64025': emit_bato,
}


def dyn(d, k=None):
    assert d.isascii()
    return _esc_dq(d)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    tag = '@@EXP64025_SLOT@@'
    while tag in t:
        tag = '@' + tag + '@'
    return (
        f"const d={json.dumps(D)};"
        f"const e=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(e));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    tag = '@@EXP64025_SLOT@@'
    while tag in t:
        tag = '@' + tag + '@'
    return (
        f"d={D!r}\n"
        f"e=d.replace('\\\\','\\\\\\\\').replace('\"','\\\\\"').replace('\\n','\\\\n').replace('\\r','\\\\r').replace('\\t','\\\\t')\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},e),end='')\n"
    )


SPECS = {
    'algol6864025': (
        'ALGOL 68',
        'algol6864025',
        'pldb.io/concepts/algol-68.html',
        [
            (
                'BEGIN\n'
                '  INT a := 6, b := 7;\n'
                '  print((a * b, newline))\n'
                'END\n',
                '42\n',
            ),
            (
                'BEGIN\n'
                '  PROC fib = (INT n) INT:\n'
                '    IF n <= 1 THEN n ELSE fib(n - 1) + fib(n - 2) FI;\n'
                '  FOR i FROM 1 TO 6 DO\n'
                '    write((fib(i), " "))\n'
                '  OD;\n'
                '  write(newline)\n'
                'END\n',
                '1 1 2 3 5 8 \n',
            ),
            (
                'BEGIN\n'
                '  INT acc := 2;\n'
                '  CASE acc IN\n'
                '    write(("one", newline)),\n'
                '    write(("two", newline))\n'
                '  OUT\n'
                '    write(("other", newline))\n'
                '  ESAC\n'
                'END\n',
                'two\n',
            ),
            (
                'BEGIN\n'
                '  [4] INT arr := (3, 1, 4, 1);\n'
                '  INT s := 0;\n'
                '  FOR i TO 4 DO s +:= arr[i] OD;\n'
                '  print((s, newline))\n'
                'END\n',
                '9\n',
            ),
        ],
        [
            'BEGIN\n  INT x := 1 / 0;\nEND\n',
            'BEGIN write("unclosed)\nEND\n',
        ],
    ),
    'wolfram64025': (
        'Wolfram Language',
        'wolfram64025',
        'pldb.io/concepts/wolfram.html',
        [
            (
                '(* Wolfram arithmetic and Map *)\n'
                'Print[Total[Map[#^2 &, Range[5]]]];\n',
                '55\n',
            ),
            (
                'f[0] := 1;\n'
                'f[n_Integer] := n * f[n - 1];\n'
                'Print[f[6]];\n',
                '720\n',
            ),
            (
                'xs = NestList[2 # + 1 &, 1, 4];\n'
                'Print[Select[xs, # > 5 &]];\n',
                '{7, 15, 31}\n',
            ),
            (
                'n = 4;\n'
                'Print[n + 1 /. x_Integer :> x * 10];\n',
                '50\n',
            ),
        ],
        [
            '1 / 0\n',
            'Print[1 + ]\n',
        ],
    ),
    'elpi64025': (
        'Elpi',
        'elpi64025',
        'pldb.io/concepts/elpi.html',
        [
            (
                'pred append i:list int, i:list int, o:list int.\n'
                'append [] Ys Ys.\n'
                'append [X|Xs] Ys [X|Zs] :- append Xs Ys Zs.\n'
                'main :- append [1, 2] [3, 4] R, print R.\n',
                '(:: 1 (:: 2 (:: 3 (:: 4 []))))\n',
            ),
            (
                'fact 0 1.\n'
                'fact N F :- N > 0, N1 is N - 1, fact N1 F1, F is N * F1.\n'
                'main :- fact 5 R, std.output R, std.output "\\n".\n',
                '120\n',
            ),
            (
                'type lam (term -> term) -> term.\n'
                'type app term -> term -> term.\n'
                'eval (app (lam F) A) V :- !, eval (F A) V.\n'
                'eval X X.\n'
                'main :- pi c\\ (eval (app (lam x\\ app x x) c) R, print R).\n',
                '(app c$1 c$1)\n',
            ),
            (
                '% Hypothetical implication =>\n'
                'main :- (p 42 => (p X, std.output X)), std.output "\\n".\n',
                '42\n',
            ),
        ],
        [
            'main :- nope_pred 1.\n',
            'main :- 1 is 2.\n',
        ],
    ),
    'pegjs64025': (
        'PEG.js',
        'pegjs64025',
        'pldb.io/concepts/pegjs.html',
        [
            (
                '// @input 2+3*4\n'
                'expr = left:term "+" right:expr { return left + right; }\n'
                '     / term\n'
                'term = left:num "*" right:term { return left * right; }\n'
                '     / num\n'
                'num  = d:[0-9]+ { return parseInt(text(), 10); }\n',
                '14\n',
            ),
            (
                '// @input a,b,c\n'
                'list = head:word tail:("," w:word { return w; })* { return [head].concat(tail).join(":"); }\n'
                'word = [a-z]+ { return text(); }\n',
                'a:b:c',
            ),
            (
                '// @input hello world\n'
                '{\n'
                '  function wrap(s) { return "[" + s + "]"; }\n'
                '}\n'
                'start = "hello" ws w:[a-z]+ { return wrap(w.join("")); }\n'
                'ws    = [ \\t]+\n',
                '[world]',
            ),
            (
                '// @input abba\n'
                'start = !("c") s:([ab]+) { return s.join("").toUpperCase(); }\n',
                'ABBA',
            ),
        ],
        [
            '// @input xyz\nstart = [0-9]+\n',
            'invalid syntax without equals',
        ],
    ),
    'jflex64025': (
        'JFlex',
        'jflex64025',
        'pldb.io/concepts/jflex.html',
        [
            (
                '// @input sum 12 and 30!\n'
                '%%\n'
                '%class Lexer\n'
                '%{\n'
                '  int total = 0;\n'
                '%}\n'
                '%%\n'
                '[0-9]+   { total += Integer.parseInt(yytext()); }\n'
                '[a-z]+   { }\n'
                '\\s+      { }\n'
                '<<EOF>>  { System.out.println(total); }\n'
                '.        { }\n',
                '42\n',
            ),
            (
                '// @input hello "world" 123\n'
                '%%\n'
                '%state STR\n'
                '%%\n'
                '<YYINITIAL> "hello"   { System.out.print("GREET "); }\n'
                '<YYINITIAL> \\"        { yybegin(STR); }\n'
                '<STR>       [^\\"]+    { System.out.print("S:" + yytext() + " "); }\n'
                '<STR>       \\"        { yybegin(YYINITIAL); }\n'
                '<YYINITIAL> [0-9]+    { System.out.println("N:" + yytext()); }\n'
                '<YYINITIAL> \\s+       { }\n',
                'GREET S:world N:123\n',
            ),
            (
                '// @input 98765\n'
                '%%\n'
                'DIGIT = [0-9]\n'
                '%%\n'
                '{DIGIT}+ { System.out.println("NUM=" + yylength()); }\n'
                '\\s+      { }\n'
                '.        { }\n',
                'NUM=5\n',
            ),
            (
                '// @input a|bb|ccc\n'
                '%%\n'
                '%{\n'
                '  int n = 0;\n'
                '%}\n'
                '%%\n'
                '[a-z]+   { n++; System.out.print(n + ":" + yytext() + ";"); }\n'
                '\\|       { }\n'
                '<<EOF>>  { System.out.println("done"); }\n',
                '1:a;2:bb;3:ccc;done\n',
            ),
        ],
        [
            'no section delimiter at all',
            '// @input @\n%%\n%%\n[a-z]+ { }\n',
        ],
    ),
    'cql64025': (
        'categorical-query-language',
        'cql64025',
        'pldb.io/concepts/categorical-query-language.html',
        [
            (
                'typeside Ty = literal {\n'
                '  java_types\n'
                '    String = "java.lang.String"\n'
                '}\n'
                'schema S = literal : Ty {\n'
                '  entities\n'
                '    Person\n'
                '  attributes\n'
                '    name : Person -> String\n'
                '}\n'
                'instance I = literal : S {\n'
                '  generators\n'
                '    p1 p2 : Person\n'
                '  equations\n'
                '    name(p1) = "Ada"\n'
                '    name(p2) = "Grace"\n'
                '}\n'
                'pragma print I\n',
                'Person(p1): name=Ada\n'
                'Person(p2): name=Grace\n',
            ),
            (
                'typeside Ty = literal {\n'
                '  java_types\n'
                '    String = "java.lang.String"\n'
                '}\n'
                'schema Src = literal : Ty {\n'
                '  entities\n'
                '    Emp Dept\n'
                '  foreign_keys\n'
                '    worksIn : Emp -> Dept\n'
                '  attributes\n'
                '    ename : Emp -> String\n'
                '    dname : Dept -> String\n'
                '}\n'
                'schema Dst = literal : Ty {\n'
                '  entities\n'
                '    Staff\n'
                '  attributes\n'
                '    ename : Staff -> String\n'
                '    dname : Staff -> String\n'
                '}\n'
                'instance I = literal : Src {\n'
                '  generators\n'
                '    e1 : Emp\n'
                '    d1 : Dept\n'
                '  equations\n'
                '    worksIn(e1) = d1\n'
                '    ename(e1) = "Lin"\n'
                '    dname(d1) = "CS"\n'
                '}\n'
                'query Q = literal : Src -> Dst {\n'
                '  entity Staff -> {\n'
                '    from e : Emp\n'
                '    attributes\n'
                '      ename -> ename(e)\n'
                '      dname -> dname(worksIn(e))\n'
                '  }\n'
                '}\n'
                'instance Out = eval Q I\n'
                'pragma print Out\n',
                'Staff(e1): ename=Lin, dname=CS\n',
            ),
            (
                'typeside Ty = literal {\n'
                '  java_types\n'
                '    String = "java.lang.String"\n'
                '}\n'
                'schema G = literal : Ty {\n'
                '  entities\n'
                '    N\n'
                '  foreign_keys\n'
                '    f : N -> N\n'
                '  path_equations\n'
                '    N.f.f = N.f\n'
                '}\n'
                'instance K = literal : G {\n'
                '  generators\n'
                '    a b : N\n'
                '  equations\n'
                '    a = b\n'
                '    f(a) = b\n'
                '}\n'
                'pragma print K\n',
                'N(a): f->a\n',
            ),
            (
                'pragma write "CQL-OK\\n"\n',
                'CQL-OK\n',
            ),
        ],
        [
            'instance Bad = eval MissingQuery MissingInst\n',
            'schema Broken = literal : MissingTy { entities A }\n',
        ],
    ),
    'vyper64025': (
        'Vyper',
        'vyper64025',
        'pldb.io/concepts/vyper.html',
        [
            (
                '# @version ^0.4.0\n'
                'count: public(uint256)\n'
                'event Incremented:\n'
                '    by: uint256\n'
                '    new_val: uint256\n'
                '\n'
                '@deploy\n'
                'def __init__(start: uint256):\n'
                '    self.count = start\n'
                '\n'
                '@external\n'
                'def inc(delta: uint256) -> uint256:\n'
                '    self.count += delta\n'
                '    log Incremented(by=delta, new_val=self.count)\n'
                '    return self.count\n'
                '\n'
                '# @call __init__(10)\n'
                '# @call inc(32)\n',
                'LOG Incremented(by=32, new_val=42)\n'
                '42\n',
            ),
            (
                '# @version ^0.4.0\n'
                'balances: HashMap[address, uint256]\n'
                '\n'
                '@external\n'
                'def deposit(who: address, amt: uint256):\n'
                '    assert amt > 0, "positive"\n'
                '    self.balances[who] += amt\n'
                '\n'
                '@view\n'
                '@external\n'
                'def balance_of(who: address) -> uint256:\n'
                '    return self.balances[who]\n'
                '\n'
                '# @call deposit("0x01", 25)\n'
                '# @call deposit("0x01", 17)\n'
                '# @call balance_of("0x01")\n',
                '42\n',
            ),
            (
                '# @version ^0.4.0\n'
                '@pure\n'
                '@external\n'
                'def sum_to(n: uint256) -> uint256:\n'
                '    acc: uint256 = 0\n'
                '    for i: uint256 in range(n):\n'
                '        acc += i\n'
                '    return acc\n'
                '\n'
                '# @call sum_to(6)\n',
                '15\n',
            ),
            (
                '# @version ^0.4.0\n'
                'items: DynArray[uint256, 10]\n'
                '\n'
                '@external\n'
                'def push_and_len(x: uint256) -> uint256:\n'
                '    self.items.append(x)\n'
                '    return len(self.items)\n'
                '\n'
                '# @call push_and_len(7)\n'
                '# @call push_and_len(9)\n',
                '1\n2\n',
            ),
        ],
        [
            '# @version ^0.4.0\n@external\ndef fail():\n    assert 1 == 2, "boom"\n# @call fail()\n',
            '',
        ],
    ),
    'cairo64025': (
        'Cairo',
        'cairo64025',
        'pldb.io/concepts/cairo.html',
        [
            (
                'use core::array::ArrayTrait;\n'
                'fn fib(n: felt252) -> felt252 {\n'
                '    if n == 0 { return 0; }\n'
                '    if n == 1 { return 1; }\n'
                '    fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'fn main() {\n'
                '    println!("fib(7)={}", fib(7));\n'
                '}\n',
                'fib(7)=13\n',
            ),
            (
                'enum Msg {\n'
                '    Quit,\n'
                '    Echo: felt252,\n'
                '}\n'
                'fn main() {\n'
                '    let m = Msg::Echo(99);\n'
                '    match m {\n'
                '        Msg::Quit => println!("quit"),\n'
                '        Msg::Echo(v) => println!("val={}", v),\n'
                '    }\n'
                '}\n',
                'val=99\n',
            ),
            (
                'struct Point { x: felt252, y: felt252 }\n'
                'fn main() {\n'
                '    let p = Point { x: 3, y: 4 };\n'
                '    let mut arr = ArrayTrait::new();\n'
                '    arr.append(p.x);\n'
                '    arr.append(p.y);\n'
                '    println!("len={} sum={}", arr.len(), *arr.at(0) + *arr.at(1));\n'
                '}\n',
                'len=2 sum=7\n',
            ),
            (
                'fn main() {\n'
                '    let neg: felt252 = 0 - 1;\n'
                '    assert!(neg + 1 == 0);\n'
                '    let mut i = 0;\n'
                '    let mut s = 0;\n'
                '    loop {\n'
                '        if i == 5 { break; }\n'
                '        s = s + i;\n'
                '        i = i + 1;\n'
                '    };\n'
                '    println!("{}", s);\n'
                '}\n',
                '10\n',
            ),
        ],
        [
            'fn main() { assert!(1 == 2); }\n',
            'fn main() { let x = 1 / 0; }\n',
        ],
    ),
    'carbon64025': (
        'Carbon',
        'carbon64025',
        'pldb.io/concepts/carbon.html',
        [
            (
                'package Demo api;\n'
                'class Point {\n'
                '  var x: i32;\n'
                '  var y: i32;\n'
                '  fn Sum[me: Self]() -> i32 {\n'
                '    return me.x + me.y;\n'
                '  }\n'
                '}\n'
                'fn Main() -> i32 {\n'
                '  var p: Point = {.x = 19, .y = 23};\n'
                '  Print("sum={0}", p.Sum());\n'
                '  return 0;\n'
                '}\n',
                'sum=42\n',
            ),
            (
                'package Fact api;\n'
                'fn Fact(n: i32) -> i32 {\n'
                '  if (n <= 1) {\n'
                '    return 1;\n'
                '  }\n'
                '  return n * Fact(n - 1);\n'
                '}\n'
                'fn Main() -> i32 {\n'
                '  Print("5!={0}", Fact(5));\n'
                '  return 0;\n'
                '}\n',
                '5!=120\n',
            ),
            (
                'package MatchDemo api;\n'
                'fn Label(x: i32) -> String {\n'
                '  match (x) {\n'
                '    case 1 => return "one";\n'
                '    case 2 => return "two";\n'
                '    case default => return "many";\n'
                '  }\n'
                '}\n'
                'fn Main() -> i32 {\n'
                '  Print("{0}:{1}", Label(2), Label(9));\n'
                '  return 0;\n'
                '}\n',
                'two:many\n',
            ),
            (
                'package LoopDemo api;\n'
                'fn Main() -> i32 {\n'
                '  var i: i32 = 1;\n'
                '  var acc: i32 = 0;\n'
                '  while (i <= 4) {\n'
                '    acc = acc + i;\n'
                '    i = i + 1;\n'
                '  }\n'
                '  Print("acc={0}", acc);\n'
                '  return 0;\n'
                '}\n',
                'acc=10\n',
            ),
        ],
        [
            'package Bad api;\nfn NoMain() -> i32 { return 0; }\n',
            'package Bad api;\nfn Main() -> i32 { return 1 / 0; }\n',
        ],
    ),
    'bato64025': (
        'Bato',
        'bato64025',
        'pldb.io/concepts/bato.html',
        [
            (
                'depinisyon paktoryal(n)\n'
                '  kapag n <= 1\n'
                '    ibalik 1\n'
                '  kung_hindi\n'
                '    ibalik n * paktoryal(n - 1)\n'
                '  wakas\n'
                'wakas\n'
                'mag_print paktoryal(6)\n',
                '720\n',
            ),
            (
                'kabuuan = 0\n'
                'para_sa x sa [3, 5, 7, 9]\n'
                '  kabuuan = kabuuan + x\n'
                'wakas\n'
                'mag_print kabuuan\n',
                '24\n',
            ),
            (
                'simula\n'
                '  iangat "may_mali"\n'
                'iligtas => err\n'
                '  sulat "nahuli:" + err\n'
                'sigurahing\n'
                '  mag_print ":tapos"\n'
                'wakas\n',
                'nahuli:may_mali:tapos\n',
            ),
            (
                'x = 5\n'
                'y = kapag x > 3 dapat "malaki" kung_hindi "maliit"\n'
                'kapag tama at hindi mali\n'
                '  mag_print y\n'
                'wakas\n',
                'malaki\n',
            ),
        ],
        [
            'iangat "hindi_nahuli"\n',
            'mag_print hindi_kilalang_var\n',
        ],
    ),
}

labels = {
    k: [name, f'{name} ({ref})']
    for k, (name, _mod, ref, _tests, _bad) in SPECS.items()
}

bad = {
    k: negs
    for k, (_name, _mod, _ref, _tests, negs) in SPECS.items()
}


def register(reg):
    for k, (_name, _mod, ref, tests, _negs) in SPECS.items():
        if k == 'pegjs64025':
            reg(k, 'qjs', ['--std', '--script', '/tools/exp64025a_pegjs64025.js'], tests, ref)
        else:
            reg(k, 'python', ['-B', '/tools/exp64025a.py', k], tests, ref)

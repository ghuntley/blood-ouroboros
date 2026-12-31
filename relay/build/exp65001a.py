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


def emit_asm8051(raw):
    left, right = raw.split(D)
    parts = ['ORG 0000H\n']
    for ch in _chunk(left):
        parts.append(f'OUT "{_esc_dq(ch)}"\n')
    parts.append(f'OUT "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'OUT "{_esc_dq(ch)}"\n')
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'asm805165001')


def _emit_algolw_text(parts, s):
    buf = []
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            if buf:
                for chunk in _chunk(''.join(buf)):
                    parts.append(f'  WRITEON("{chunk}");\n')
                buf = []
            parts.append(f'  WRITEON(CODE({o}));\n')
        elif ch == '"':
            buf.append('""')
        else:
            buf.append(ch)
    if buf:
        for chunk in _chunk(''.join(buf)):
            parts.append(f'  WRITEON("{chunk}");\n')


def emit_algolw(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    _emit_algolw_text(parts, left)
    parts.append(f'  WRITEON("{D}");\n')
    _emit_algolw_text(parts, right)
    parts.append('END.\n')
    return _make_source(raw, ''.join(parts), 'algolw65001')


def emit_eve(raw):
    left, right = raw.split(D)
    parts = ['commit\n']
    for ch in _chunk(left):
        parts.append(f'  emit "{_esc_dq(ch)}"\n')
    parts.append(f'  emit "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  emit "{_esc_dq(ch)}"\n')
    return _make_source(raw, ''.join(parts), 'eve65001')


def emit_little(raw):
    left, right = raw.split(D)
    parts = ['void main() {\n']
    for ch in _chunk(left):
        parts.append(f'  puts(nonl: "{_esc_dq(ch)}");\n')
    parts.append(f'  puts(nonl: "{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  puts(nonl: "{_esc_dq(ch)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'little65001')


def emit_miniml(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'print_string "{_esc_dq(ch)}";;\n')
    parts.append(f'print_string "{D}";;\n')
    for ch in _chunk(right):
        parts.append(f'print_string "{_esc_dq(ch)}";;\n')
    return _make_source(raw, ''.join(parts), 'miniml65001')


def emit_mobl(raw):
    left, right = raw.split(D)
    parts = ['application tblwrap\nscreen root() {\n']
    for ch in _chunk(left):
        parts.append(f'  emit("{_esc_dq(ch)}")\n')
    parts.append(f'  emit("{D}")\n')
    for ch in _chunk(right):
        parts.append(f'  emit("{_esc_dq(ch)}")\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'mobl65001')


def emit_refal(raw):
    left, right = raw.split(D)
    parts = ['$ENTRY Go {\n  =\n']
    for ch in _chunk(left):
        parts.append(f'  <Putout 0 "{_esc_dq(ch)}">\n')
    parts.append(f'  <Putout 0 "{D}">\n')
    for ch in _chunk(right):
        parts.append(f'  <Putout 0 "{_esc_dq(ch)}">\n')
    if parts[-1].endswith('\n'):
        parts[-1] = parts[-1][:-1] + ';\n'
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'refal65001')


def emit_relva(raw):
    left, right = raw.split(D)
    parts = ['fn main() {\n']
    for ch in _chunk(left):
        parts.append(f'  emit("{_esc_dq(ch)}");\n')
    parts.append(f'  emit("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  emit("{_esc_dq(ch)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'relva65001')


def emit_srl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'emit "{_esc_dq(ch)}"\n')
    parts.append(f'emit "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'emit "{_esc_dq(ch)}"\n')
    return _make_source(raw, ''.join(parts), 'srl65001')


wrap = {
    'asm805165001': emit_asm8051,
    'algolw65001': emit_algolw,
    'eve65001': emit_eve,
    'little65001': emit_little,
    'miniml65001': emit_miniml,
    'mobl65001': emit_mobl,
    'refal65001': emit_refal,
    'relva65001': emit_relva,
    'srl65001': emit_srl,
}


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
    assert res.count('\n') == 1 and res.count(D) == 1
    return res


SPECS = {
    'asm805165001': (
        '8051 Assembly',
        'Intel MCS-51 assembly with registers, MOVC ROM tables, DJNZ/CJNE loops, and SBUF serial output',
        'https://rosettacode.org/wiki/Category:8051_Assembly',
        [
            (
                'ORG 0000H\n'
                'MOV DPTR, #MSG\n'
                'LOOP:\n'
                '  CLR A\n'
                '  MOVC A, @A+DPTR\n'
                '  JZ DONE\n'
                '  MOV SBUF, A\n'
                '  INC DPTR\n'
                '  SJMP LOOP\n'
                'DONE:\n'
                '  MOV SBUF, #10\n'
                '  SJMP HALT\n'
                'MSG: DB "MCS51", 0\n'
                'HALT:\n'
                'END\n',
                'MCS51\n',
            ),
            (
                'ORG 0000H\n'
                'MOV A, #6\n'
                'MOV B, #7\n'
                'MUL AB\n'
                'ADD A, #23\n'
                'MOV SBUF, A\n'
                'MOV R0, #3\n'
                'REP:\n'
                '  MOV SBUF, #33\n'
                '  DJNZ R0, REP\n'
                'END\n',
                'A!!!',
            ),
            (
                'ORG 0000H\n'
                'ACALL EMIT_HI\n'
                'SJMP FIN\n'
                'EMIT_HI:\n'
                '  MOV A, #0FH\n'
                '  SWAP A\n'
                '  ORL A, #05H\n'
                '  CJNE A, #0F5H, BAD\n'
                '  MOV SBUF, #79\n'
                '  MOV SBUF, #75\n'
                '  RET\n'
                'BAD:\n'
                '  MOV SBUF, #78\n'
                '  RET\n'
                'FIN:\n'
                'END\n',
                'OK',
            ),
            (
                emit_asm8051('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'ORG 0000H\nMOV A, #5\n',  # missing END
            'ORG 0000H\nMOV A, #10\nMOV B, #0\nDIV AB\nEND\n',
        ],
    ),
    'algolw65001': (
        'ALGOL W',
        'Wirth and Hoare 1966 ALGOL successor with records, value/result params, CASE, FOR STEP UNTIL, and WRITE',
        'https://en.wikipedia.org/wiki/ALGOL_W',
        [
            (
                'BEGIN\n'
                '  INTEGER PROCEDURE FACT(INTEGER VALUE N);\n'
                '    IF N <= 1 THEN 1 ELSE N * FACT(N - 1);\n'
                '  WRITE("F=", FACT(5));\n'
                'END.\n',
                'F=120\n',
            ),
            (
                'BEGIN\n'
                '  INTEGER S, I;\n'
                '  PROCEDURE BUMP(INTEGER VALUE D; INTEGER VALUE RESULT ACC);\n'
                '    ACC := ACC + D;\n'
                '  S := 0;\n'
                '  FOR I := 2 STEP 2 UNTIL 10 DO\n'
                '    S := S + I;\n'
                '  BUMP(12, S);\n'
                '  WRITE(S);\n'
                'END.\n',
                '42\n',
            ),
            (
                'BEGIN\n'
                '  RECORD NODE (INTEGER VAL; STRING TAG);\n'
                '  REFERENCE(NODE) P;\n'
                '  P := NODE(7, "OK");\n'
                '  CASE 2 OF BEGIN\n'
                '    WRITE("ONE");\n'
                '    WRITE(TAG(P), ":", VAL(P));\n'
                '  END;\n'
                'END.\n',
                'OK:7\n',
            ),
            (
                emit_algolw('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'BEGIN\n  INTEGER X;\n  X := "BAD";\nEND.\n',
            'BEGIN\n  ASSERT FALSE;\nEND.\n',
        ],
    ),
    'eve65001': (
        'Eve',
        'Reactive Datalog-block language with search/bind/commit blocks, #tag records, joins, and fixpoint evaluation',
        'https://github.com/witheve/Eve',
        [
            (
                'commit\n'
                '  [#item name: "alpha" qty: 3]\n'
                '  [#item name: "beta" qty: 8]\n'
                '\n'
                'search\n'
                '  [#item name qty]\n'
                '  qty > 5\n'
                'commit\n'
                '  [#out text: "{{name}}={{qty}}\\n"]\n',
                'beta=8\n',
            ),
            (
                'commit\n'
                '  [#edge from: "A" to: "B"]\n'
                '  [#edge from: "B" to: "C"]\n'
                '\n'
                'search\n'
                '  [#edge from: a to: b]\n'
                'bind\n'
                '  [#reach from: a to: b]\n'
                '\n'
                'search\n'
                '  [#reach from: a to: mid]\n'
                '  [#edge from: mid to: c]\n'
                'bind\n'
                '  [#reach from: a to: c]\n'
                '\n'
                'search\n'
                '  [#reach from: "A" to: dst]\n'
                'commit\n'
                '  [#out text: "{{dst}},"]\n',
                'B,C,',
            ),
            (
                'commit\n'
                '  [#user name: "Ada" role: "admin"]\n'
                '  [#user name: "Bob" role: "guest"]\n'
                '  [#revoked name: "Bob"]\n'
                '\n'
                'search\n'
                '  [#user name role]\n'
                '  not([#revoked name])\n'
                'commit\n'
                '  [#out text: "ACTIVE:{{name}}({{role}})\\n"]\n',
                'ACTIVE:Ada(admin)\n',
            ),
            (
                emit_eve('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  [#orphan x: 1]\n',
            'commit\n  [#a x: (1 / 0)]\n',
        ],
    ),
    'little65001': (
        'little',
        'BitKeeper statically-typed C+Perl+Tcl hybrid with associative hashes, regex matching (=~), and puts',
        'https://github.com/bitkeeper-scm/little-lang',
        [
            (
                'int sum_to(int n) {\n'
                '  int i;\n'
                '  int acc = 0;\n'
                '  for (i = 1; i <= n; i++) {\n'
                '    acc += i;\n'
                '  }\n'
                '  return acc;\n'
                '}\n'
                'void main() {\n'
                '  printf("SUM=%d\\n", sum_to(6));\n'
                '}\n',
                'SUM=21\n',
            ),
            (
                'void main() {\n'
                '  int scores{string};\n'
                '  string k;\n'
                '  int v;\n'
                '  scores{"ada"} = 10;\n'
                '  scores{"lin"} = 25;\n'
                '  foreach (k => v in scores) {\n'
                '    puts(nonl: k . ":" . v . ";");\n'
                '  }\n'
                '  puts("");\n'
                '}\n',
                'ada:10;lin:25;\n',
            ),
            (
                'void main() {\n'
                '  string s = "tag-404-ok";\n'
                '  if (s =~ /^tag-[0-9]+-ok$/ && s !~ /err/) {\n'
                '    puts("MATCH");\n'
                '  }\n'
                '}\n',
                'MATCH\n',
            ),
            (
                emit_little('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'void main() { int x = "wrong"; }\n',
            'void main() { puts(undeclared_var); }\n',
        ],
    ),
    'miniml65001': (
        'Mini-ML',
        'Clement/Despeyroux/Kahn 1986 ML kernel with Hindley-Milner type inference, let/letrec, fun, and pairs',
        'https://pldb.io/concepts/mini-ml.html',
        [
            (
                'let rec fact n = if n <= 1 then 1 else n * fact (n - 1);;\n'
                'print_int (fact 5);; print_newline ();;\n',
                '120\n',
            ),
            (
                'let apply f x = f x;;\n'
                'let swap p = (snd p, fst p);;\n'
                'let p = apply swap (10, "hi");;\n'
                'print_string (fst p);; print_string ":";; print_int (snd p);; print_newline ();;\n',
                'hi:10\n',
            ),
            (
                'let compose f g = fun x -> f (g x);;\n'
                'let inc n = n + 1;;\n'
                'let dbl n = n * 2;;\n'
                'let h = compose inc dbl;;\n'
                'print_int (h 7);;\n',
                '15',
            ),
            (
                emit_miniml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'let bad = 1 + true;;\n',
            'let omega = fun x -> x x;;\n',
        ],
    ),
    'mobl65001': (
        'Mobl',
        'TU Delft reactive mobile web DSL with entity, screen, control, function, foreach, and output emission',
        'https://github.com/mobl/mobl',
        [
            (
                'application demo\n'
                'entity Task { title : String, done : Bool }\n'
                'screen root() {\n'
                '  var t = Task(title="Ship", done=true)\n'
                '  if (t.done) {\n'
                '    log(t.title + ":OK")\n'
                '  }\n'
                '}\n',
                'Ship:OK\n',
            ),
            (
                'application fibapp\n'
                'function fib(n : Num) : Num {\n'
                '  if (n <= 1) { return n }\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'screen root() {\n'
                '  var xs = [1, 2, 3, 4]\n'
                '  foreach (x in xs) {\n'
                '    emit(fib(x) + ",")\n'
                '  }\n'
                '}\n',
                '1,1,2,3,',
            ),
            (
                'application ctrlapp\n'
                'control badge(name : String, n : Num) {\n'
                '  emit("[" + name + "=" + n + "]")\n'
                '}\n'
                'screen root() {\n'
                '  badge("v", 9)\n'
                '}\n',
                '[v=9]',
            ),
            (
                emit_mobl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'entity MissingApp { x : Num }\n',
            'application noroot\nvar x = 1\n',
        ],
    ),
    'refal65001': (
        'Refal',
        'Turchin 1968 pattern-matching language over ground expressions with s.X/t.X/e.X variables and backtracking',
        'https://en.wikipedia.org/wiki/Refal',
        [
            (
                '$ENTRY Go {\n'
                '  = <Prout <Rev \'ABCDE\'>>;\n'
                '}\n'
                'Rev {\n'
                '  = ;\n'
                '  s.C e.Rest = <Rev e.Rest> s.C;\n'
                '}\n',
                'EDCBA\n',
            ),
            (
                '$ENTRY Go {\n'
                '  = <Prout <Pal \'racecar\'> <Pal \'ab\'>>;\n'
                '}\n'
                'Pal {\n'
                '  = Yes;\n'
                '  s.A = Yes;\n'
                '  s.A e.Mid s.A = <Pal e.Mid>;\n'
                '  e.Other = No;\n'
                '}\n',
                'Yes No\n',
            ),
            (
                '$ENTRY Go {\n'
                '  = <Prout <Fact 6>>;\n'
                '}\n'
                'Fact {\n'
                '  0 = 1;\n'
                '  s.N = <Mul (s.N) <Fact <Sub (s.N) 1>>>;\n'
                '}\n',
                '720\n',
            ),
            (
                emit_refal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '$ENTRY Go { = <OnlyZero 1>; }\nOnlyZero { 0 = ok; }\n',
            '$ENTRY Go { = <Prout s.Unbound>; }\n',
        ],
    ),
    'relva65001': (
        'Relva',
        'Transactional relational table language with typed tables, Link foreign keys, and rollback of mutations and output',
        'https://github.com/ReverbDesigns/Relva',
        [
            (
                'table User { name: String, score: Int }\n'
                'insert User { name: "Ada", score: 10 }\n'
                'insert User { name: "Bob", score: 20 }\n'
                'transaction {\n'
                '  insert User { name: "Ghost", score: 99 }\n'
                '  emit("SHOULD_NOT_APPEAR")\n'
                '  reject\n'
                '}\n'
                'transaction {\n'
                '  update User set score = score + 5 where name == "Ada"\n'
                '  emit("OK:")\n'
                '  commit\n'
                '}\n'
                'for u in User {\n'
                '  emit(u.name + "=" + u.score + ";")\n'
                '}\n',
                'OK:Ada=15;Bob=20;',
            ),
            (
                'table Dept { title: String }\n'
                'table Emp { name: String, dept: Link<Dept> }\n'
                'insert Dept { id: 1, title: "Eng" }\n'
                'insert Emp { name: "Grace", dept: 1 }\n'
                'println("N=" + count(Emp))\n',
                'N=1\n',
            ),
            (
                'table Item { k: String, v: Int }\n'
                'fn add_pair(a: String, n: Int) {\n'
                '  insert Item { k: a, v: n }\n'
                '}\n'
                'add_pair("x", 4)\n'
                'add_pair("y", 9)\n'
                'delete Item where v < 5\n'
                'for it in Item { println(it.k + ":" + it.v) }\n',
                'y:9\n',
            ),
            (
                emit_relva('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'table User { score: Int }\ninsert User { score: "bad" }\n',
            'table A { x: Int }\ntable B { ref: Link<A> }\ninsert B { ref: 999 }\n',
        ],
    ),
    'srl65001': (
        'SRL',
        'Simple Regex Language (English-like regex builder with begin with, literally, capture ... as, quantifiers, must end)',
        'https://github.com/SimpleRegex/SRL-PHP',
        [
            (
                'pattern email {\n'
                '  begin with\n'
                '  capture ( either of ( letter, digit, one of "._-" ) once or more ) as "user"\n'
                '  literally "@"\n'
                '  capture ( letter once or more, literally ".", letter between 2 and 4 times ) as "host"\n'
                '  must end\n'
                '}\n'
                'match email against "ada@example.org"\n'
                'match email against "bad@123.x"\n'
                'extract email from "ada@example.org"\n',
                'true\nfalse\nuser=ada,host=example.org\n',
            ),
            (
                'pattern code {\n'
                '  uppercase letter exactly 2 times\n'
                '  literally "-"\n'
                '  digit between 3 and 5 times\n'
                '}\n'
                'match code against "AB-1234"\n'
                'replace code in "id=XY-999!" with "[CODE]"\n',
                'true\nid=[CODE]!\n',
            ),
            (
                'pattern tok {\n'
                '  letter\n'
                '  if followed by ( digit )\n'
                '}\n'
                'contains tok in "a1"\n'
                'contains tok in "ab"\n',
                'true\nfalse\n',
            ),
            (
                emit_srl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'pattern bad { digit between 5 and 2 times }\n',
            'pattern bad2 { once or more }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65001a.py', k], tests, ref)

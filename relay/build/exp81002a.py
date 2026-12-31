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


def _c_escape_seg(s):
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


def _c_escape_with_d(raw):
    left, right = raw.split(D)
    return _c_escape_seg(left) + D + _c_escape_seg(right)


def emit_aelys(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('aelys_lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    lines = (left + D + right).split('\n')
    parts = ['fn main() {\n']
    for ln in lines:
        if D in ln:
            parts.append('    println!("{}", "' + _c_escape_with_d(ln) + '");\n')
        else:
            parts.append('    println!("{}", "' + _c_escape_seg(ln) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'aelyslang81002')


def _uwu_encode_seg(s):
    terms = []
    buf = []

    def flush():
        if buf:
            terms.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in s:
        if ch == '"':
            flush()
            terms.append('`"`')
        elif ch == '\n':
            flush()
            terms.append('~n')
        elif ch == '\t':
            flush()
            terms.append('~t')
        else:
            buf.append(ch)
    flush()
    return ' + '.join(terms) if terms else '""'


def emit_uwu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_uwu_encode_seg(left))
    parts.append('"' + D + '"')
    if right:
        parts.append(_uwu_encode_seg(right))
    body = 'ouo ' + ' + '.join(parts) + ' >>\n'
    return _make_source(raw, body, 'uwu81002')


def emit_rudralang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rudralang wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = ['ns!(ouroboros,\n  {} =>\n  defn!(main!, {}, [_] =>\n']
    for ln in lines:
        if D in ln:
            parts.append('    println!("' + _c_escape_with_d(ln) + '")\n')
        else:
            parts.append('    println!("' + _c_escape_seg(ln) + '")\n')
    parts.append('  )\n)\n')
    return _make_source(raw, ''.join(parts), 'rudralang81002')


def emit_puffscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    body = 'def main() {\n    print "' + _c_escape_with_d(raw) + '";\n}\n'
    return _make_source(raw, body, 'puffscript81002')


def emit_oiscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('oiscript wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = []
    for ln in lines:
        if D in ln:
            parts.append('print("' + _c_escape_with_d(ln) + '")\n')
        else:
            parts.append('print("' + _c_escape_seg(ln) + '")\n')
    return _make_source(raw, ''.join(parts), 'oiscript81002')


def emit_wati(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    body = 'inclue "std.wati";\n!print("' + _c_escape_with_d(raw) + '");\n'
    return _make_source(raw, body, 'watilangage81002')


def emit_aevix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('AevixLanguage wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = []
    for ln in lines:
        if D in ln:
            parts.append('print "' + _c_escape_with_d(ln) + '";\n')
        else:
            parts.append('print "' + _c_escape_seg(ln) + '";\n')
    return _make_source(raw, ''.join(parts), 'aevixlanguage81002')


def emit_raaawr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('raaawr-lang wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = ['GRRRRRRR!\n']
    for ln in lines:
        if D in ln:
            parts.append('ROAR "' + _c_escape_with_d(ln) + '"\n')
        else:
            parts.append('ROAR "' + _c_escape_seg(ln) + '"\n')
    parts.append('HSSSSSSS!\n')
    return _make_source(raw, ''.join(parts), 'raaawrlang81002')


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
    'aelyslang81002': emit_aelys,
    'uwu81002': emit_uwu,
    'rudralang81002': emit_rudralang,
    'puffscript81002': emit_puffscript,
    'oiscript81002': emit_oiscript,
    'watilangage81002': emit_wati,
    'aevixlanguage81002': emit_aevix,
    'raaawrlang81002': emit_raaawr,
}


# ----------------------------------------------------------------------------
# Positive & Negative Test Suites
# ----------------------------------------------------------------------------

_AELYS_COW = (
    '#[derive(Debug)]\n'
    'struct Player {\n'
    '    name: String,\n'
    '    items: Vec<String>,\n'
    '}\n'
    'fn main() {\n'
    '    let mut player = Player {\n'
    '        name: "Ada",\n'
    '        items: vec!["lamp"],\n'
    '    };\n'
    '    let save = player;\n'
    '    player.items.push("rope");\n'
    '    println!("{player:?}");\n'
    '    println!("{save:?}");\n'
    '}\n'
)

_AELYS_FIB = (
    'noalloc fn add_pair(a: i64, b: i64) -> i64 {\n'
    '    a + b\n'
    '}\n'
    'noalloc fn fib(n: i64) -> i64 {\n'
    '    if n <= 1 {\n'
    '        return n;\n'
    '    }\n'
    '    add_pair(fib(n - 1), fib(n - 2))\n'
    '}\n'
    'fn label(n: i64) -> String {\n'
    '    format!("fib={n}")\n'
    '}\n'
    'fn main() {\n'
    '    let v = fib(9);\n'
    '    println!("{}", label(v));\n'
    '}\n'
)

_AELYS_LOOP = (
    'fn main() {\n'
    '    let mut xs = vec![10, 20, 30];\n'
    '    let mut i = 0;\n'
    '    let mut acc = 0;\n'
    '    while i < xs.len() {\n'
    '        acc = acc + xs[i];\n'
    '        i = i + 1;\n'
    '    }\n'
    '    println!("{}", acc);\n'
    '}\n'
)

_UWU_POWER = (
    'fwun power(b, e) [:\n'
    '    uwu r := 1\n'
    '    untiw e = 0 [:\n'
    '        r := r * b\n'
    '        e := e - 1\n'
    '    :]\n'
    '    out r >>\n'
    ':]\n'
    'ouo power(2, 10), ~n >>\n'
)

_UWU_FIB = (
    '{: Fibonacci with untiw and scope :}\n'
    'uwu t1 := 0\n'
    'uwu t2 := 1\n'
    'uwu n := 7\n'
    'uwu i := 1\n'
    'untiw i > n [:\n'
    '    ouo t1, " " >>\n'
    '    uwu nxt := t1 + t2\n'
    '    t1 := t2\n'
    '    t2 := nxt\n'
    '    i := i + 1\n'
    ':]\n'
    'ouo ~n >>\n'
)

_UWU_COND_BUILTIN = (
    'uwu x := -9\n'
    '?w? abs(x) = 9 awnd !fawse [:\n'
    '    ouo powew(3, 2) + floow(sqwt(16)), `:` + "ok" + ~n >>\n'
    ':] ewe [:\n'
    '    ouo "fail", ~n >>\n'
    ':]\n'
)

_RUDRA_ACKERMANN = (
    'ns!(ackermann,\n'
    '  {} =>\n'
    '  letfn A := [m, n] =>\n'
    '    cond(\n'
    '      zero?(m) => inc(n)\n'
    '      zero?(n) => A(dec(m), 1)\n'
    '      :else    => A(dec(m), A(m, dec(n)))\n'
    '    )\n'
    '  defn!(main!, {}, [_, m, n] =>\n'
    '    let [m, n] := map(string->number, ["3", "4"])\n'
    '    println!("A(" m ", " n ") = " A(m, n))\n'
    '  )\n'
    ')\n'
)

_RUDRA_MAP = (
    'ns!(mapper,\n'
    '  {} =>\n'
    '  letfn sq := [x] => *(x, x)\n'
    '  defn!(main!, {}, [_] =>\n'
    '    let nums := map(sq, [2, 3, 4])\n'
    '    let [a, b, c] := nums\n'
    '    println!(a "-" b "-" c)\n'
    '  )\n'
    ')\n'
)

_RUDRA_COND = (
    'ns!(logic,\n'
    '  {} =>\n'
    '  letfn fact := [n] =>\n'
    '    cond(\n'
    '      =(n, 0) => 1\n'
    '      :else   => *(n, fact(dec(n)))\n'
    '    )\n'
    '  defn!(main!, {}, [_] =>\n'
    '    println!("6!=" fact(6))\n'
    '  )\n'
    ')\n'
)

_PUFF_FIB = (
    'def fib(n int) int {\n'
    '  if (n == 0 || n == 1) {\n'
    '    return 1;\n'
    '  }\n'
    '  return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'def main() {\n'
    '  print fib(10);\n'
    '}\n'
)

_PUFF_PTR_STRUCT = (
    'struct Point { x float, y float }\n'
    'def inc(int~ p) {\n'
    '  p~ = p~ + 1;\n'
    '}\n'
    'def inc_arr([int; 3]~ p) {\n'
    '  for (var i = 0; i < 3; i++) {\n'
    '    p~[i] = p~[i] + 1;\n'
    '  }\n'
    '}\n'
    'def main() {\n'
    '  var arr = [1, 2, 3];\n'
    '  var first int~ = &arr[0];\n'
    '  first~ = 42;\n'
    '  inc_arr(&arr);\n'
    '  var p1 = Point{1, 2};\n'
    '  var p2 = p1;\n'
    '  p2.x = 999;\n'
    '  print arr;\n'
    '  print " ";\n'
    '  print p1.x;\n'
    '}\n'
)

_PUFF_LOOP = (
    'var g = 0x10;\n'
    'def main() {\n'
    '  var acc = 0;\n'
    '  for (var i = 0; i < 10; i++) {\n'
    '    if (i % 2 == 0) continue;\n'
    '    if (i > 7) break;\n'
    '    acc += i;\n'
    '  }\n'
    '  print acc + g;\n'
    '}\n'
)

_OI_FACT = (
    'func factorial(num):\n'
    '    if num == 1:\n'
    '        return 1\n'
    '    return num * factorial(num - 1)\n'
    '\n'
    'a = (func(x, y): return x + y)(50, 43)\n'
    'print(factorial(10))\n'
    'print(a)\n'
)

_OI_STRINGS = (
    'print("text"[::-1])\n'
    'print(", ".join(1 to 5))\n'
    'print("txt".lfill(8, \'.\'))\n'
    'print(`before \\n after`)\n'
)

_OI_LOOPS = (
    'obj = {"fieldA": 174, "fieldB": 42}\n'
    'r = 2000 to 2023\n'
    'print(obj.fieldA, r.fit(0.5))\n'
    'out = []\n'
    'for i=5; i>=0; i-=1:\n'
    '    out = out + [i]\n'
    'print(out)\n'
)

_WATI_FACT = (
    'inclue "std.wati";\n'
    'fonction <ent> carre (<ent> x) fait\n'
    '  renvoie x^2;\n'
    'fin\n'
    'fonction <ent> fact (<ent> n) fait\n'
    '  si n <= 1 fait\n'
    '    renvoie 1;\n'
    '  fin sinon fait\n'
    '    renvoie n * !fact(n - 1);\n'
    '  fin\n'
    'fin\n'
    '!println(!carre(5), ":", !fact(6));\n'
)

_WATI_ITER = (
    'inclue "std.wati";\n'
    'classe plage IT contient\n'
    '   <ent> debut;\n'
    '   <ent> fin;\n'
    '   <ent> courant;\n'
    '   methode <*plage> constructeur (<ent> deb, <ent> fin) fait\n'
    '       soit = <*plage>!mallom(24);\n'
    '       soit.debut = deb;\n'
    '       soit.fin = fin;\n'
    '       soit.courant = deb;\n'
    '   fin\n'
    '   methode <rien> debut () fait\n'
    '       soit.courant = soit.debut;\n'
    '   fin\n'
    '   methode <ent> suivant () fait\n'
    '       s = soit.courant;\n'
    '       soit.courant = soit.courant + 1;\n'
    '       renvoie s;\n'
    '   fin\n'
    '   methode <bool> fin () fait\n'
    '       renvoie soit.courant == soit.fin;\n'
    '   fin\n'
    'fin\n'
    'pour i dans plage(0, 5) fait\n'
    '    !print(i);\n'
    'fin\n'
    '!println("");\n'
)

_WATI_COND_LIST = (
    'inclue "std.wati";\n'
    '<ent> x = 65;\n'
    '<chr> y = <chr>x;\n'
    '<bool> ok = Vrai;\n'
    '!println(y, ":", ? "oui" si ok sinon "non");\n'
    '<liste<ent>> l = <ent>liste();\n'
    '!l.ajoute(10);\n'
    '!l.ajoute(20);\n'
    '!l.ajoute(30);\n'
    '!println(!l.index(1), ":", !l.pop(2));\n'
)

_AEVIX_QUICK = (
    'let x = 10;\n'
    'let y = 20;\n'
    'let z = x + y;\n'
    'let w = z * 2;\n'
    'let n = -w;\n'
    'hot {\n'
    '    let t = n + 1;\n'
    '    print t;\n'
    '}\n'
)

_AEVIX_FIB = (
    'func fib(n: int) -> int {\n'
    '    if (n <= 1) {\n'
    '        return n;\n'
    '    }\n'
    '    return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'let res = fib(8);\n'
    'print f"fib(8)={res}";\n'
)

_AEVIX_STR = (
    'let raw = "  hello aevix  ";\n'
    'let clean = upper(trim(raw));\n'
    'let i = 0;\n'
    'let sum = 0;\n'
    'while (i < len(clean)) {\n'
    '    sum = sum + i;\n'
    '    i = i + 1;\n'
    '}\n'
    'print replace(clean, "AEVIX", "LANG") + f":{sum}";\n'
)

_RAAAWR_README = (
    'GRRRRRRR!\n'
    '    RAAAWR! MY_VARIABLE RAAWR 10\n'
    '    ROAR "My variable is: " ROOOOAAR MY_VARIABLE\n'
    '    IF_ROAR (MY_VARIABLE RAAWR> 5) THEN_CHOMP\n'
    '        ROAR "It is greater than 5!"\n'
    '    ELSE_STOMP\n'
    '        ROAR "It is not greater than 5!"\n'
    '    END_HUNT\n'
    '    DEFINE_TERRITORY GREET_HUNTER (hunter_name)\n'
    '        ROAR "Hello, " ROOOOAAR hunter_name ROOOOAAR "!"\n'
    '    END_TERRITORY\n'
    '    CALL_TERRITORY GREET_HUNTER ("Rex")\n'
    'HSSSSSSS!\n'
)

_RAAAWR_FACT = (
    'GRRRRRRR!\n'
    '    RAAAWR! n RAAWR 5\n'
    '    RAAAWR! acc RAAWR 1\n'
    '    WHILE_ROAR (n RAAWR> 1) KEEP_MIGRATING\n'
    '        RAAAWR. acc RAAWR acc RAAWR* n\n'
    '        RAAAWR. n RAAWR n RAAWR- 1\n'
    '    END_MIGRATION\n'
    '    ROAR acc\n'
    'HSSSSSSS!\n'
)

_RAAAWR_ARITH = (
    'GRRRRRRR!\n'
    '    DEFINE_TERRITORY CHECK (a, b)\n'
    '        IF_ROAR ((a RAAWR% b) RAAWR== 2) THEN_CHOMP\n'
    '            ROAR (a RAAWR+ b) RAAWR/ 2\n'
    '        END_HUNT\n'
    '    END_TERRITORY\n'
    '    CALL_TERRITORY CHECK (17, 5)\n'
    'HSSSSSSS!\n'
)


SPECS = {
    'aelyslang81002': (
        'aelys_lang',
        'COW value-semantic systems language with struct/vec!/noalloc effect checking / CPython WASI',
        'https://github.com/vbxq/aelys_lang',
        [
            (
                _AELYS_COW,
                'Player { name: "Ada", items: ["lamp", "rope"] }\n'
                'Player { name: "Ada", items: ["lamp"] }\n',
            ),
            (_AELYS_FIB, 'fib=34\n'),
            (_AELYS_LOOP, '60\n'),
            (emit_aelys('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn label(n: i64) -> String { format!("sample {n}") }\nnoalloc fn process(n: i64) -> i64 { label(n).len() }\nfn main() {}\n',
            'fn helper() { }\n',
            'fn main() { println!("{}", unknown_var); }\n',
        ],
    ),
    'uwu81002': (
        'UwU',
        'Esoteric imperative language with [: :] scopes, ?w?/untiw, fwun, and ouo >> / CPython WASI',
        'https://github.com/PhoenXHO/UwU',
        [
            (_UWU_POWER, '1024\n'),
            (_UWU_FIB, '0 1 1 2 3 5 8 \n'),
            (_UWU_COND_BUILTIN, '13:ok\n'),
            (emit_uwu('a"b\tc\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\tc\nd\nZ\n'),
        ],
        [
            'ouo missing_var >>\n',
            '{: unclosed comment\n',
            'ouo 10 / 0 >>\n',
            'ouo nope(1) >>\n',
        ],
    ),
    'rudralang81002': (
        'rudralang',
        'Functional language with ns!, letfn, defn!, cond, destructuring, and println! / CPython WASI',
        'https://github.com/divs1210/rudralang',
        [
            (_RUDRA_ACKERMANN, 'A(3, 4) = 125\n'),
            (_RUDRA_MAP, '4-9-16\n'),
            (_RUDRA_COND, '6!=720\n'),
            (emit_rudralang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'defn!(main!, {}, [_] => println!("no ns"))\n',
            'ns!(t, {} => defn!(main!, {}, [_] => nope(1)))\n',
            'ns!(t, {} => defn!(main!, {}, [_] => cond(zero?(1) => 42)))\n',
        ],
    ),
    'puffscript81002': (
        'puffscript',
        'Statically typed imperative language with structs, [T; N] arrays, and T~ pointers / CPython WASI',
        'https://github.com/andrewkchan/puffscript',
        [
            (_PUFF_FIB, '89'),
            (_PUFF_PTR_STRUCT, '[43, 3, 4] 1'),
            (_PUFF_LOOP, '32'),
            (emit_puffscript('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'def foo() { }\n',
            'def main() { print nope; }\n',
            'def main() { print 5 / 0; }\n',
        ],
    ),
    'oiscript81002': (
        'oiscript',
        'Python-like scripting language with slices, ranges, raw strings, and std/math / CPython WASI',
        'https://github.com/MihailRis/oiscript',
        [
            (_OI_FACT, '3628800\n93\n'),
            (_OI_STRINGS, 'txet\n1, 2, 3, 4, 5\n.....txt\nbefore \\n after\n'),
            (_OI_LOOPS, '174 2011.5\n[5, 4, 3, 2, 1, 0]\n'),
            (emit_oiscript('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'if true:\nprint(1)\n',
            'print(unknown_var)\n',
            'print(1 // 0)\n',
        ],
    ),
    'watilangage81002': (
        'wati-langage',
        'French statically typed language with <ent>, fonction, !call, si/sinon, and classe IT / CPython WASI',
        'https://github.com/wartonbega/wati-langage',
        [
            (_WATI_FACT, '25:720\n'),
            (_WATI_ITER, '01234\n'),
            (_WATI_COND_LIST, 'A:oui\n20:30\n'),
            (emit_wati('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'si Vrai fait !println(1);\n',
            'inclue "std.wati";\n!erreur("boom");\n',
            '!inexistant();\n',
        ],
    ),
    'aevixlanguage81002': (
        'AevixLanguage',
        'Systems language with let, func, hot blocks, f-strings, and string builtins / CPython WASI',
        'https://github.com/AevixLang/AevixLanguage',
        [
            (_AEVIX_QUICK, '-59\n'),
            (_AEVIX_FIB, 'fib(8)=21\n'),
            (_AEVIX_STR, 'HELLO LANG:55\n'),
            (emit_aevix('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print missing;\n',
            'print "unterminated;\n',
            'hot { func nested() { } }\n',
        ],
    ),
    'raaawrlang81002': (
        'raaawr-lang',
        'Dinosaur-themed esolang with GRRRRRRR!/HSSSSSSS!, IF_ROAR, WHILE_ROAR, and territories / CPython WASI',
        'https://github.com/SajagIN/raaawr-lang',
        [
            (_RAAAWR_README, 'My variable is: 10\nIt is greater than 5!\nHello, Rex!\n'),
            (_RAAAWR_FACT, '120\n'),
            (_RAAAWR_ARITH, '11\n'),
            (emit_raaawr('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'ROAR "missing delimiters"\n',
            'GRRRRRRR!\nROAR MISSING_VAR\nHSSSSSSS!\n',
            'GRRRRRRR!\nIF_ROAR (1 RAAWR== 1) THEN_CHOMP\nROAR 1\nHSSSSSSS!\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81002a.py', k], tests, ref)

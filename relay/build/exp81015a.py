"""Module contract for exp810 lane 15: TaffyScript, Falcon-Programming-Language, xpl, dyn, Gen, TPPL, Nona, gov."""
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    assert text.count(D) == 1, 'wrapped source must contain __INSERT_TABLE__ exactly once'
    assert text.isascii(), 'wrapped source must be pure ASCII'
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _line(raw, name):
    if not raw.endswith('\n'):
        raise ValueError(f'{name} wrapper requires trailing LF')
    return raw[:-1]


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


def _wrap_dq_line(raw, k, name, prefix, suffix):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    body = _line(raw, name)
    left, right = body.split(D)
    return _make_source(raw, f'{prefix}{_esc_dq(left)}{D}{_esc_dq(right)}{suffix}', k)


def emit_taffyscript(raw):
    return _wrap_dq_line(raw, 'taffyscript81015', 'TaffyScript', 'script main {\nprint("', '");\n}\n')


def emit_falconpl(raw):
    return _wrap_dq_line(raw, 'falconpl81015', 'Falcon-Programming-Language', 'print("', '")\n')


def emit_xpl(raw):
    return _wrap_dq_line(raw, 'xpl81015', 'xpl', 'print("', '");\n')


def emit_dyn(raw):
    return _wrap_dq_line(raw, 'dyn81015', 'dyn', 'print("', '")\n')


def emit_gen(raw):
    return _wrap_dq_line(raw, 'gen81015', 'Gen', 'println("', '")\n')


def emit_tppl(raw):
    return _wrap_dq_line(
        raw,
        'tppl81015',
        'pseudo-programming-language',
        'int main() {\nprint("',
        '");\nreturn 0;\n}\n',
    )


def emit_nona(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(raw, f'(print "{_esc_dq(left)}{D}{_esc_dq(right)}")\n', 'nona81015')


def emit_gov(raw):
    return _wrap_dq_line(raw, 'gov81015', 'gov', '!I_LOVE_GOVERNMENT\nPRAISE_LEADER "', '"\n')


wrap = {
    'taffyscript81015': emit_taffyscript,
    'falconpl81015': emit_falconpl,
    'xpl81015': emit_xpl,
    'dyn81015': emit_dyn,
    'gen81015': emit_gen,
    'tppl81015': emit_tppl,
    'nona81015': emit_nona,
    'gov81015': emit_gov,
}


def _slot(t):
    m = '@@EXP81015_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    res = (
        "const d = '__INSERT_TABLE__';\n"
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )
    assert res.count(D) == 1 and res.isascii()
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    res = (
        "d = '__INSERT_TABLE__'\n"
        f"print({body!r}.replace({slot!r}, d), end='')\n"
    )
    assert res.count(D) == 1 and res.isascii()
    return res


SPECS = {
    'taffyscript81015': (
        'TaffyScript',
        'Dynamic GML-inspired scripting and OOP language (script, object, var, new, self) / QuickJS',
        '/tools/exp81015a_taffyscript.js',
        'https://github.com/mystborn/TaffyScript',
        [
            (
                'script main {\n'
                '    var user = new User("Script");\n'
                '    user.greet();\n'
                '    user.name = "Taffy";\n'
                '    user.greet();\n'
                '}\n'
                'object User {\n'
                '    script create(n) {\n'
                '        self.name = n;\n'
                '    }\n'
                '    script greet {\n'
                '        print("Hello, " + name);\n'
                '    }\n'
                '}\n',
                'Hello, Script\nHello, Taffy\n',
            ),
            (
                'script fib(n) {\n'
                '    if (n <= 1) { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'script main {\n'
                '    var sum = 0;\n'
                '    for (var i = 1; i <= 6; i += 1) { sum += fib(i); }\n'
                '    print(sum);\n'
                '}\n',
                '20\n',
            ),
            (
                emit_taffyscript('alpha\n__INSERT_TABLE__\nomega\n').replace(D, 'XYZ123'),
                'alpha\nXYZ123\nomega\n',
            ),
        ],
        [
            'script main { print(missing_var); }\n',
            'script main { var x = 1 / 0; }\n',
            'script main { print("unterminated); }\n',
        ],
    ),
    'falconpl81015': (
        'Falcon-Programming-Language',
        'Python/C hybrid OOP language with classes, inheritance, try/except, lists, dicts and ^ xor / QuickJS',
        '/tools/exp81015a_falconpl.js',
        'https://github.com/EricLBuehler/Falcon-Programming-Language',
        [
            (
                'func fib(n) {\n'
                '    if (n <= 1) { return n }\n'
                '    else { return fib(n - 1) + fib(n - 2) }\n'
                '}\n'
                'print(fib(10))\n'
                'print(100 ^ 2 * 3)\n',
                '55\n98\n',
            ),
            (
                'class Animal {\n'
                '    func speak(self) { print("sound") }\n'
                '}\n'
                'class Falcon(Animal) {\n'
                '    func __init__(self, name) { self.name = name }\n'
                '    func show(self) { print(self.name) }\n'
                '}\n'
                'f = Falcon("Peregrine")\n'
                'f.show()\n'
                'f.speak()\n',
                'Peregrine\nsound\n',
            ),
            (
                'try {\n'
                '    if 5 is 5 { raise ValueError("matched") }\n'
                '}\n'
                'except Exception e {\n'
                '    print(e)\n'
                '}\n'
                'd = {"k": [10, 20, 30]}\n'
                'print(d["k"][1])\n',
                'matched\n20\n',
            ),
            (
                emit_falconpl('line1\n__INSERT_TABLE__\nline2\n').replace(D, 'FALCON_DATA'),
                'line1\nFALCON_DATA\nline2\n',
            ),
        ],
        [
            'print(not_defined)\n',
            'raise ValueError("uncaught")\n',
            'x = 1 / 0\n',
        ],
    ),
    'xpl81015': (
        'xpl',
        'C-like dynamically typed language with integer/float/string, loops and assignment expressions / QuickJS',
        '/tools/exp81015a_xpl.js',
        'https://github.com/phorward/xpl',
        [
            (
                'n = 3;\n'
                'while( n > 0 )\n'
                '{\n'
                '    if( n > 1 )\n'
                '        print( n + " items" );\n'
                '    else\n'
                '        print( "one item" );\n'
                '    if( ( n = n - 1 ) == 0 )\n'
                '        print( "done" );\n'
                '}\n',
                '3 items\n2 items\none item\ndone\n',
            ),
            (
                'print( integer( "40" ) + 2 );\n'
                'print( float( "1.5" ) * 4 );\n'
                'print( "x=" + string( 7 * 6 ) );\n',
                '42\n6\nx=42\n',
            ),
            (
                emit_xpl('hdr\n__INSERT_TABLE__\nftr\n').replace(D, 'XPL_TABLE_99'),
                'hdr\nXPL_TABLE_99\nftr\n',
            ),
        ],
        [
            'exit(1);\n',
            'print(10 / 0);\n',
            'if (1) { print("unclosed");\n',
        ],
    ),
    'dyn81015': (
        'dyn',
        'Dynamic scripting language with let/let! mutability, if expressions and iter...of loops / QuickJS',
        '/tools/exp81015a_dyn.js',
        'https://github.com/abiriadev/dyn',
        [
            (
                'let x = 5\n'
                'let! acc = 0\n'
                'acc = x + 10\n'
                'acc += 2\n'
                'print(acc)\n'
                'print(36 % 5)\n',
                '17\n1\n',
            ),
            (
                'let today = "Sunday"\n'
                'if today == "Saturday" || today == "Sunday" {\n'
                '    print("weekend")\n'
                '} else {\n'
                '    print("weekday")\n'
                '}\n',
                'weekend\n',
            ),
            (
                'let friends = [\n'
                '    "ada"\n'
                '    "grace"\n'
                ']\n'
                'iter friends of person {\n'
                '    print("hi " + person)\n'
                '}\n',
                'hi ada\nhi grace\n',
            ),
            (
                emit_dyn('top\n__INSERT_TABLE__\nbot\n').replace(D, 'DYN_BLOB'),
                'top\nDYN_BLOB\nbot\n',
            ),
        ],
        [
            'let x = 1\nx = 2\n',
            'print(unknown_var)\n',
            'let z = 10 / 0\n',
        ],
    ),
    'gen81015': (
        'Gen',
        'Ruby/Python-inspired procedural language with defunc, for...through, @ indexing and ; lines / QuickJS',
        '/tools/exp81015a_gen.js',
        'https://github.com/Gen-lang/Gen',
        [
            (
                'defunc bubble_sort(arr)\n'
                '    for i=0 through size(arr) then\n'
                '        for j=0 through size(arr)-i-1 then\n'
                '            jpls1 = j + 1\n'
                '            if (arr@j) > (arr@jpls1) then\n'
                '                temp = arr@j\n'
                '                arr@j = arr@jpls1\n'
                '                arr@jpls1 = temp\n'
                '            end\n'
                '        end\n'
                '    end\n'
                'end\n'
                'array = [5, 1, 4, 2, 8]\n'
                'bubble_sort(array)\n'
                'println(array)\n',
                '[1, 2, 4, 5, 8]\n',
            ),
            (
                'defunc fact(n) if n <= 1 then return 1 else return n * fact(n - 1) end end; println(fact(6))\n',
                '720\n',
            ),
            (
                emit_gen('g0\n__INSERT_TABLE__\ng1\n').replace(D, 'GEN_123'),
                'g0\nGEN_123\ng1\n',
            ),
        ],
        [
            'if 1 then println("missing end")\n',
            'a = [1, 2]; println(a@5)\n',
            'missing_fn(1)\n',
        ],
    ),
    'tppl81015': (
        'pseudo-programming-language',
        'TPPL statically typed competitive programming language with vector<T>, ranges and checked indexing / QuickJS',
        '/tools/exp81015a_tppl.js',
        'https://github.com/koljaPl/pseudo-programming-language',
        [
            (
                'int square(int x) {\n'
                '    return x * x;\n'
                '}\n'
                'int main() {\n'
                '    vector<int> answers = vector<int>(5, 0);\n'
                '    for i in 0..5 {\n'
                '        answers[i] = square(i + 1);\n'
                '    }\n'
                '    for answer in answers {\n'
                '        print(answer);\n'
                '    }\n'
                '    return 0;\n'
                '}\n',
                '1\n4\n9\n16\n25\n',
            ),
            (
                'int gcd(int a, int b) {\n'
                '    while b != 0 {\n'
                '        int t = a % b;\n'
                '        a = b;\n'
                '        b = t;\n'
                '    }\n'
                '    return a;\n'
                '}\n'
                'int main() {\n'
                '    print(gcd(84, 30));\n'
                '    return 0;\n'
                '}\n',
                '6\n',
            ),
            (
                emit_tppl('p0\n__INSERT_TABLE__\np1\n').replace(D, 'TPPL_VEC'),
                'p0\nTPPL_VEC\np1\n',
            ),
        ],
        [
            'int main() { int x = "wrong"; return 0; }\n',
            'int main() { vector<int> v = vector<int>(2, 0); print(v[5]); return 0; }\n',
            'int helper() { return 1; }\n',
        ],
    ),
    'nona81015': (
        'Nona',
        'Lazy dependently-typed S-expression functional language (Module, =, =o, \\, ::/head/tail) / QuickJS',
        '/tools/exp81015a_nona.js',
        'https://github.com/Comcx/Nona',
        [
            (
                '(Module Test (\n'
                '  (=o ((: fact (-> Int Int)) n)\n'
                '    (if (== n 0) 1 (* n (fact (- n 1)))))\n'
                '  (println (fact 5))\n'
                '))\n',
                '120\n',
            ),
            (
                '(Module Lists (\n'
                '  (= (: id (-> (: a Set) a a)) (\\ (a x) x))\n'
                '  (=o (foldl-Int b h x xs)\n'
                '    (if (== (head Int xs) 0) x\n'
                '      (foldl-Int b h (h x (head Int xs)) (tail Int xs))))\n'
                '  (= add (\\ (x y) (+ x y)))\n'
                '  (= nums (:: Int 10 (:: Int 20 (:: Int 12 (() Int)))))\n'
                '  (println (id Int (foldl-Int Int add 0 nums)))\n'
                '))\n',
                '42\n',
            ),
            (
                emit_nona('n0\n__INSERT_TABLE__\nn1\n').replace(D, 'NONA_RAW'),
                'n0\nNONA_RAW\nn1\n',
            ),
        ],
        [
            '(print unbound_symbol)\n',
            '(= x (+ 1 2)\n',
            '(print (/ 10 0))\n',
        ],
    ),
    'gov81015': (
        'gov',
        'Satirical bureaucratic statically-typed language (!I_LOVE_GOVERNMENT, PRAISE_LEADER, PLEASE) / QuickJS',
        '/tools/exp81015a_gov.js',
        'https://github.com/fresh-milkshake/gov',
        [
            (
                '!I_LOVE_GOVERNMENT\n'
                'PRAISE_LEADER "Hello, World!"\n'
                'PLEASE DECLARE_VARIABLE "Counter" AS INTEGER\n'
                'PLEASE SET Counter TO 0\n'
                'FOR_THE_PEOPLE Counter LESS_THAN 3 DO\n'
                '    PRAISE_LEADER Counter\n'
                '    PLEASE INCREMENT Counter BY 1\n'
                'END_FOR_THE_PEOPLE\n',
                'Hello, World!\n0\n1\n2\n',
            ),
            (
                '!I_LOVE_GOVERNMENT\n'
                'PLEASE DECLARE_VARIABLE "I" AS INTEGER\n'
                'PLEASE DECLARE_VARIABLE "Sum" AS INTEGER\n'
                'PLEASE SET I TO 1\n'
                'PLEASE SET Sum TO 0\n'
                'FOR_THE_PEOPLE I LESS_THAN 11 DO\n'
                '    PLEASE INCREMENT Sum BY I\n'
                '    PLEASE INCREMENT I BY 1\n'
                'END_FOR_THE_PEOPLE\n'
                'PRAISE_LEADER Sum\n',
                '55\n',
            ),
            (
                emit_gov('g_start\n__INSERT_TABLE__\ng_end\n').replace(D, 'GOV_TABLE'),
                'g_start\nGOV_TABLE\ng_end\n',
            ),
        ],
        [
            'PRAISE_LEADER "no header"\n',
            '!I_LOVE_GOVERNMENT\nPLEASE DECLARE_VARIABLE "X" AS INTEGER\nPLEASE SET X TO "bad"\n',
            '!I_LOVE_GOVERNMENT\nPLEASE SET Missing TO 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, script, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', script], tests, ref)

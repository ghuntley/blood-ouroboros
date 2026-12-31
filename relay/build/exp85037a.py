D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_py_str(s):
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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_goblang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'goblang85037')


def emit_trishul(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('trishul wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'likho "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'trishul85037')


def emit_sadscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'sadscript85037')


def emit_wordbuilder(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('wordbuilder-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'wordbuilder85037')


def emit_hem(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hem-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'hem85037')


wrap = {
    'goblang85037': emit_goblang,
    'trishul85037': emit_trishul,
    'sadscript85037': emit_sadscript,
    'wordbuilder85037': emit_wordbuilder,
    'hem85037': emit_hem,
}

SPECS = {
    'goblang85037': (
        'GobLang',
        'Stack-based scripting language with local/global scope, ref strings/arrays, while/elif/func / CPython WASI',
        'https://github.com/MetalPizzaCat/GobLang',
        [
            (
                '# Call function before definition and mutate reference string\n'
                'let a = "hello";\n'
                'let b = a;\n'
                'a[0] = \'j\';\n'
                'print_line(b, ":", sizeof(a), ":", add3(2, 5, 7));\n'
                'func add3(x, y, z) {\n'
                '    return x + y + z;\n'
                '}\n',
                'jello:5:14\n',
            ),
            (
                'let arr = array(4);\n'
                'let i = 0;\n'
                'while (i < sizeof(arr)) {\n'
                '    if (i == 2) {\n'
                '        arr[i] = 99;\n'
                '    } elif (i == 3) {\n'
                '        break;\n'
                '    } else {\n'
                '        arr[i] = i * 10;\n'
                '    }\n'
                '    i = i + 1;\n'
                '}\n'
                'print_line(arr[0], ",", arr[1], ",", arr[2], ",", arr[3]);\n',
                '0,10,99,null\n',
            ),
            (
                'let x = 5;\n'
                'if (x > 3) {\n'
                '    let inner = 42;\n'
                '    print_line(inner);\n'
                '}\n'
                'g = 7;\n'
                'func bump() {\n'
                '    g = g + 3;\n'
                '}\n'
                'bump();\n'
                'print(g);\n',
                '42\n10',
            ),
            (
                emit_goblang('p"q\\r\n__INSERT_TABLE__\nend').replace(D, 'OK'),
                'p"q\\r\nOK\nend',
            ),
        ],
        [
            'func outer() { func inner() { return 1; } }\n',
            'print(missing_var);\n',
            'let a = [1, 2]; print(a[5]);\n',
        ],
    ),
    'trishul85037': (
        'trishul',
        'Romanized Hindi game-backend scripting language with entities, components, state_badlo, agar/jabtak, likho / CPython WASI',
        'https://github.com/nisoma-hack/trishul',
        [
            (
                'entity banao "hero" { health: 100, mana: 50, level: 1 }\n'
                'component add_karo hero: Position { x: 10, y: 20 }\n'
                'state_badlo hero { health: 45 }\n'
                'action trigger_karo hero: attack { target: "enemy_1", damage: 15 }\n'
                'agar hero.health < 50 to {\n'
                '    likho "Low:" + hero.Position.x\n'
                '} warna {\n'
                '    likho "Ready"\n'
                '}\n',
                'Low:10\n',
            ),
            (
                'sum ko 0 rakho\n'
                'i ko 1 rakho\n'
                'jabtak i <= 4 to {\n'
                '    sum ko sum + i rakho\n'
                '    i ko i + 1 rakho\n'
                '}\n'
                'likho sum\n',
                '10\n',
            ),
            (
                'entity banao "goblin" { health: 30 }\n'
                'dmg ko 15 rakho\n'
                'state_badlo goblin { health: goblin.health - dmg }\n'
                'agar goblin.health <= 0 to {\n'
                '    likho "Defeated"\n'
                '} warna {\n'
                '    likho "Alive:" + goblin.health\n'
                '}\n',
                'Alive:15\n',
            ),
            (
                emit_trishul('a"b\\c\n__INSERT_TABLE__\nend\n').replace(D, 'TRI'),
                'a"b\\c\nTRI\nend\n',
            ),
        ],
        [
            'state_badlo ghost { health: 10 }\n',
            'x ko 5\n',
            'likho missing_ident\n',
        ],
    ),
    'sadscript85037': (
        'sad-script',
        'Dynamic prefix/infix Lisp-brace language with lazy ranges, match, closures, and pipe / CPython WASI',
        'https://github.com/plinki/sad-script',
        [
            (
                'function fibonacci (n) = match {\n'
                '    case 0: 0\n'
                '    case 1: 1\n'
                '    default: [(fibonacci [n - 1]) + (fibonacci [n - 2])]\n'
                '}\n'
                'function even? (x) = (zero? [x % 2])\n'
                'var evens = (pipe [0 ...] (map fibonacci) (filter even?) (take 5))\n'
                '(println evens)\n',
                '[0, 2, 8, 34, 144]\n',
            ),
            (
                'for i from 1 to 5 {\n'
                '    var m3 = (zero? [i % 3])\n'
                '    var m5 = (zero? [i % 5])\n'
                '    (println match m3 m5 {\n'
                '        case true false: "Fizz"\n'
                '        case false true: "Buzz"\n'
                '        default: i\n'
                '    })\n'
                '}\n',
                '1\n2\nFizz\n4\nBuzz\n',
            ),
            (
                'function returns-list () = (list 10 20 30)\n'
                'var (a b c) = (returns-list)\n'
                'var x = [6 + a]\n'
                'var y = (+ b c)\n'
                '(print x y)\n',
                '16 50',
            ),
            (
                emit_sadscript('x"y\\z\n__INSERT_TABLE__\nend').replace(D, 'SAD'),
                'x"y\\z\nSAD\nend',
            ),
        ],
        [
            '(println undefined_var)\n',
            'var (a b) = (list 1 2 3)\n',
            '(println match 99 { case 1: "one" })\n',
        ],
    ),
    'wordbuilder85037': (
        'wordbuilder-lang',
        'Domain-specific scripting language for word/ref/quote records, arrays, conditionals, and puts / CPython WASI',
        'https://github.com/leogtzr/wordbuilder-lang',
        [
            (
                'word: "arenga" {"oratory"};\n'
                'word: "irredento";\n'
                'ref: "Musil";\n'
                'ref: "Lessing";\n'
                'if (exists("irredento") == true) {\n'
                '    word: "irredento" {"unredeemed"};\n'
                '}\n'
                'puts(wordcount());\n'
                'puts(refcount());\n'
                'puts(trcount());\n',
                '2\n2\n2\n',
            ),
            (
                'me: {"note one"};\n'
                'quote: "Han" {"text one"};\n'
                'let x = thoughts()[0];\n'
                'let q = quotes()[0];\n'
                'puts(x);\n'
                'puts(q);\n',
                'note one\nHan: text one\n',
            ),
            (
                'puts(max(1, 2) + 7);\n'
                'puts([3, 4][1]);\n'
                'word: "boato" {"pomp"};\n'
                'puts(boato);\n',
                '9\n4\npomp\n',
            ),
            (
                emit_wordbuilder('w"b\\l\n__INSERT_TABLE__\nend\n').replace(D, 'WB'),
                'w"b\\l\nWB\nend\n',
            ),
        ],
        [
            'puts(missing_word);\n',
            'puts([1, 2][9]);\n',
            'word: "abc" "missing_braces";\n',
        ],
    ),
    'hem85037': (
        'hem-lang',
        'Statically-structured English-keyword language with struct, enum, match, arrays, for-in, print / CPython WASI',
        'https://github.com/Hemba-singh/hem-lang',
        [
            (
                'enum Option {\n'
                '    Some(int),\n'
                '    None,\n'
                '}\n'
                'fn double_if_present(v: Option) -> int {\n'
                '    return match v {\n'
                '        Option::Some(n) => n * 2,\n'
                '        _ => 0,\n'
                '    };\n'
                '}\n'
                'fn main() {\n'
                '    print(double_if_present(Option::Some(5)));\n'
                '    print(double_if_present(Option::None));\n'
                '}\n',
                '10\n0\n',
            ),
            (
                'struct Point { x: int, y: int }\n'
                'fn main() {\n'
                '    let p = Point { x: 3, y: 4 };\n'
                '    let arr = [10, 20, 30];\n'
                '    let sum = p.x + p.y + arr.len();\n'
                '    for i in 1..4 {\n'
                '        sum = sum + i;\n'
                '    }\n'
                '    print(sum);\n'
                '}\n',
                '16\n',
            ),
            (
                'fn main() {\n'
                '    let s = "Hem";\n'
                '    let i = 0;\n'
                '    while i < 2 {\n'
                '        s = s + "!";\n'
                '        i = i + 1;\n'
                '    }\n'
                '    if s.len() == 5 {\n'
                '        print(s);\n'
                '    } else {\n'
                '        print("no");\n'
                '    }\n'
                '}\n',
                'Hem!!\n',
            ),
            (
                emit_hem('h"e\\m\n__INSERT_TABLE__\nend\n').replace(D, 'HEM'),
                'h"e\\m\nHEM\nend\n',
            ),
        ],
        [
            'fn helper() { print(1); }\n',
            'fn main() { print(1 + "two"); }\n',
            'enum E { A } fn main() { let x = E::A; print(match x { _ => 1 }); print(E::B); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85037a.py', k], tests, ref)

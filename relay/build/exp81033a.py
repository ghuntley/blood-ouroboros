D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s, esc_hash=False, esc_dollar=False):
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
        elif esc_hash and c == '#':
            out.append('\\#')
        elif esc_dollar and c == '$':
            out.append('\\$')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_iyi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('iyi puts wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'module main\n'
        'puts("' + _escape_c_double(left, esc_hash=True) + D + _escape_c_double(right, esc_hash=True) + '")\n'
    )
    return _make_source(raw, prog, 'iyi81033')


def emit_enact(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('enact print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'enact81033')


def emit_vsl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('VSL print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'vsl81033')


def emit_beast(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('beast-dragon stdout.writeln wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'Void main() {\n'
        '  stdout.writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'beast81033')


def emit_staticlit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('static-lit print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'staticlit81033')


def emit_islash(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ISlash say wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left, esc_dollar=True) + D + _escape_c_double(right, esc_dollar=True) + '"\n'
    return _make_source(raw, prog, 'islash81033')


def emit_syclun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '&io;\n'
        '$Program {\n'
        '    @::[{\n'
        '        io::out << "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '    }];\n'
        '}\n'
    )
    return _make_source(raw, prog, 'syclun81033')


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
    'iyi81033': emit_iyi,
    'enact81033': emit_enact,
    'vsl81033': emit_vsl,
    'beast81033': emit_beast,
    'staticlit81033': emit_staticlit,
    'islash81033': emit_islash,
    'syclun81033': emit_syclun,
}


SPECS = {
    'iyi81033': (
        'iyi',
        'Crystal-derived statically typed module language (module/pub def, case/when, #{expr} interpolation, puts) / CPython WASI',
        'https://github.com/iyilang/iyi',
        [
            (
                'module app/greeter\n'
                'pub def polite(name : String) : String\n'
                '  "Hello, #{name}."\n'
                'end\n'
                'puts polite("world")\n',
                'Hello, world.\n',
            ),
            (
                'module main\n'
                'def fib(n : Int32) : Int32\n'
                '  if n <= 1\n'
                '    return n\n'
                '  end\n'
                '  fib(n - 1) + fib(n - 2)\n'
                'end\n'
                'puts fib(10)\n',
                '55\n',
            ),
            (
                'module main\n'
                'acc = 0\n'
                'i = 1\n'
                'while i <= 5\n'
                '  case i\n'
                '  when 3\n'
                '    acc = acc + 10\n'
                '  else\n'
                '    acc = acc + i\n'
                '  end\n'
                '  i = i + 1\n'
                'end\n'
                'puts "sum=#{acc}"\n',
                'sum=22\n',
            ),
            (
                emit_iyi('a#b"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a#b"c\\d\nZ\n',
            ),
        ],
        [
            'module main\nputs unknown_var\n',
            'module main\ndef broken(x : Int32)\n  puts x\n',
            'module main\nputs 10 // 0\n',
        ],
    ),
    'enact81033': (
        'enact',
        'Statically typed compiled language with func, for-range, tuple switch/case =>, and print / CPython WASI',
        'https://github.com/enact-lang/enact',
        [
            (
                '// FizzBuzz in Enact\n'
                'func fizzBuzz(n int) {\n'
                '    for i in 1...n {\n'
                '        switch (i % 3 == 0, i % 5 == 0) {\n'
                '            case (true, false) => print("Fizz");\n'
                '            case (false, true) => print("Buzz");\n'
                '            case (true, true)  => print("FizzBuzz");\n'
                '            default            => print(i);\n'
                '        }\n'
                '    }\n'
                '}\n'
                'fizzBuzz(6);\n',
                '1\n2\nFizz\n4\nBuzz\nFizz\n',
            ),
            (
                'func fact(n int) int {\n'
                '    if n <= 1 {\n'
                '        return 1;\n'
                '    }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'func main() {\n'
                '    print(fact(5));\n'
                '}\n',
                '120\n',
            ),
            (
                'func main() {\n'
                '    var x int = 7 * 6 - 20 / 4;\n'
                '    if x == 37 {\n'
                '        print("ok=37");\n'
                '    } else {\n'
                '        print("bad");\n'
                '    }\n'
                '}\n',
                'ok=37\n',
            ),
            (
                emit_enact('x"y\\z\n__INSERT_TABLE__\n').replace(D, 'Q'),
                'x"y\\z\nQ\n',
            ),
        ],
        [
            'func main() { print(missing_var); }\n',
            'func main() { print(10 / 0); }\n',
            'func broken() {\n',
        ],
    ),
    'vsl81033': (
        'VSL',
        'Versatile Scripting Language with func main, let :: signatures, where-guarded clauses, and print / CPython WASI',
        'https://github.com/vsl-lang/VSL',
        [
            (
                'let fizzbuzz :: (of: Int) -> String\n'
                'fizzbuzz(i where i % 15 == 0) -> "FizzBuzz"\n'
                'fizzbuzz(i where i % 3 == 0) -> "Fizz"\n'
                'fizzbuzz(i where i % 5 == 0) -> "Buzz"\n'
                'fizzbuzz(i) -> String(for: i)\n'
                'for i in 1...5 {\n'
                '    print(fizzbuzz(i))\n'
                '}\n',
                '1\n2\nFizz\n4\nBuzz\n',
            ),
            (
                'func fib(n: Int) -> Int {\n'
                '    if n <= 1 {\n'
                '        return n\n'
                '    }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'func main(args: String[]) {\n'
                '    print(fib(8))\n'
                '}\n',
                '21\n',
            ),
            (
                'let x = 6 * 7 - 5\n'
                'if x > 30 {\n'
                '    print(x)\n'
                '} else {\n'
                '    print(0)\n'
                '}\n',
                '37\n',
            ),
            (
                emit_vsl('v"s\\l\n__INSERT_TABLE__\n').replace(D, 'W'),
                'v"s\\l\nW\n',
            ),
        ],
        [
            'print(undefined_ident)\n',
            'print(5 % 0)\n',
            'func main(args: String[]) {\n',
        ],
    ),
    'beast81033': (
        'beast-dragon',
        'Beast D/C++-inspired language with class, #opBinary, enum, @ctime evaluation, #identifier, and stdout.writeln / CPython WASI',
        'https://github.com/beast-lang/beast-dragon',
        [
            (
                'class C {\n'
                '@public:\n'
                '  Int! x;\n'
                '@public:\n'
                '  Int #opBinary( Operator.binPlus, Int other ) {\n'
                '    return x + other;\n'
                '  }\n'
                '}\n'
                'Void main() {\n'
                '  @ctime Type T! = Int;\n'
                '  T x = 3;\n'
                '  T = C;\n'
                '  T!? c := new auto();\n'
                '  c.x = 5;\n'
                '  stdout.writeln( c + x );\n'
                '}\n',
                '8\n',
            ),
            (
                'enum Enum {\n'
                '  a, b, c;\n'
                '}\n'
                'String foo( Enum e, @ctime Type T ) {\n'
                '  return e.to( String ) + ":" + T.#identifier;\n'
                '}\n'
                'Void main() {\n'
                '  @ctime String s = foo( :a, Int );\n'
                '  stdout.writeln( s );\n'
                '}\n',
                'a:Int\n',
            ),
            (
                'Int fact( Int n ) {\n'
                '  if ( n <= 1 ) { return 1; }\n'
                '  return n * fact( n - 1 );\n'
                '}\n'
                'Void main() {\n'
                '  Int! acc = 0;\n'
                '  Int! i = 1;\n'
                '  while ( i <= 5 ) {\n'
                '    acc = acc + i;\n'
                '    i = i + 1;\n'
                '  }\n'
                '  stdout.writeln( fact(5) + acc );\n'
                '}\n',
                '135\n',
            ),
            (
                emit_beast('b"e\\a\n__INSERT_TABLE__\n').replace(D, 'D'),
                'b"e\\a\nD\n',
            ),
        ],
        [
            'Void not_main() { stdout.writeln(1); }\n',
            'Void main() { stdout.writeln(missing); }\n',
            'Void main() { stdout.writeln(1 / 0); }\n',
        ],
    ),
    'staticlit81033': (
        'static-lit',
        'Statically typed stack-VM scripting language (int/void/String/var, class with this, paren-optional if, print) / CPython WASI',
        'https://github.com/egordorichev/static-lit',
        [
            (
                'int do_thing(String a) {\n'
                '  print(a)\n'
                '  return 3\n'
                '}\n'
                'var x = 10\n'
                'var a = do_thing("10")\n'
                'class Awesome {\n'
                '  var test = "Awesome"\n'
                '  void doStuff() {\n'
                '    print(this.test)\n'
                '  }\n'
                '}\n'
                'var obj = Awesome()\n'
                'obj.doStuff()\n'
                'if !(true && false) {\n'
                '  print("Truth is right!")\n'
                '}\n',
                '10\nAwesome\nTruth is right!\n',
            ),
            (
                'int fact(int n) {\n'
                '  if n <= 1 {\n'
                '    return 1\n'
                '  }\n'
                '  return n * fact(n - 1)\n'
                '}\n'
                'print(fact(6))\n',
                '720\n',
            ),
            (
                'var sum = 0\n'
                'var i = 1\n'
                'while i <= 10 {\n'
                '  sum = sum + i\n'
                '  i = i + 1\n'
                '}\n'
                'print(sum)\n',
                '55\n',
            ),
            (
                emit_staticlit('s"t\\l\n__INSERT_TABLE__\n').replace(D, 'L'),
                's"t\\l\nL\n',
            ),
        ],
        [
            'print(missing_name)\n',
            'print(10 / 0)\n',
            'class Broken {\n',
        ],
    ),
    'islash81033': (
        'ISlash-Programming-Language',
        'Case-insensitive assembly-like scripting language with VAR/ADD/MULT/IF/WHILE/FOREACH/SAY and $(var) interpolation / CPython WASI',
        'https://github.com/ArthurSudbrackIbarra/ISlash-Programming-Language',
        [
            (
                '# Interpolation and string ops\n'
                'var name "Arthur"\n'
                'var age 20\n'
                'say "My name is $(name) and I am $(age) years old."\n'
                'say LENGTH name\n'
                'say UPPER name\n',
                'My name is Arthur and I am 20 years old.\n6\nARTHUR\n',
            ),
            (
                'VAR acc 1\n'
                'VAR i 1\n'
                'WHILE LESSEQUAL i 5\n'
                '    MULT acc i\n'
                '    INCREMENT i\n'
                'ENDWHILE\n'
                'SAY acc\n',
                '120\n',
            ),
            (
                'VAR sum 0\n'
                'VAR out []number\n'
                'FOREACH elem [1,2,3,4]\n'
                '    ADD sum elem\n'
                '    IF GREATER elem 2\n'
                '        APPEND out elem\n'
                '    ENDIF\n'
                'ENDFOREACH\n'
                'SAY "sum=$(sum)"\n'
                'SAY out\n',
                'sum=10\n[3,4]\n',
            ),
            (
                emit_islash('i$s"l\\a\n__INSERT_TABLE__\n').replace(D, 'S'),
                'i$s"l\\a\nS\n',
            ),
        ],
        [
            'VAR bad []\n',
            'VAR mix [1,"two"]\n',
            'SAY missing_var\n',
        ],
    ),
    'syclun81033': (
        'Syclun',
        'Synth-OOP object-flow language (&io;/&maths;, $Program, << flows, .+/.*, :@ injection, .#() freeze) / CPython WASI',
        'https://github.com/VP-xudon/Syclun',
        [
            (
                '&io;\n'
                '$Program {\n'
                '    @::[{\n'
                '        -(std::String s);\n'
                '        s:@shout[() ~> (out[std::String]) { out << s.+("!!"); }];\n'
                '        s << "hello";\n'
                '        io::out.push_line(s.shout());\n'
                '        s.#();\n'
                '    }];\n'
                '}\n',
                'hello!!\n',
            ),
            (
                '&io;\n'
                '&maths;\n'
                '$Program {\n'
                '    @::[{\n'
                '        -(std::Number r) << 3;\n'
                '        -(std::Number area) << maths::math.pi().*(r).*(r);\n'
                '        io::out.push_line(area);\n'
                '        -(std::Number one) << 1;\n'
                '        -(std::Number zero);\n'
                '        io::out.push_line(one./(zero));\n'
                '    }];\n'
                '}\n',
                '28.274333882308138\nInfinity\n',
            ),
            (
                '&io;\n'
                '$Program {\n'
                '    @::[{\n'
                '        -(std::Number i) << 1;\n'
                '        -(std::Number acc) << 0;\n'
                '        std::While[{ i.<=(5); }].do[{\n'
                '            acc << acc.+(i);\n'
                '            i << i.+(1);\n'
                '        }];\n'
                '        std::If(acc.==(15)).then[{\n'
                '            io::out.push_line(acc);\n'
                '        }].else[{\n'
                '            io::out.push_line("bad");\n'
                '        }];\n'
                '    }];\n'
                '}\n',
                '15\n',
            ),
            (
                emit_syclun('s"y\\c\n__INSERT_TABLE__\n').replace(D, 'Y'),
                's"y\\c\nY\n',
            ),
        ],
        [
            '&io;\n$Program { @::[{ -(std::String s) << "hi"; s.#(); s:@m[() ~> (o[std::String]) { o << "x"; }]; }]; }\n',
            '$Program { @::[{ io::out.push_line("no_import"); }]; }\n',
            '&io;\n-(std::Number global_forbidden) << 1;\n$Program { @::[{ io::out.push_line(1); }]; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81033a.py', k], tests, ref)

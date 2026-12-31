D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    return raw.split(D)


def _esc_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 0: out.append('\\0')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _esc_promit_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '$': out.append('\\$')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 0: out.append('\\0')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _esc_i4(s):
    out = []
    for c in s:
        if c == '\\': out.append('\\\\\\')
        elif c == '"': out.append('\\"\\')
        elif c == '\n': out.append('\\n\\')
        elif c == '\r': out.append('\\r\\')
        elif c == '\t': out.append('\\t\\')
        elif c == '\0': out.append('\\0\\')
        else: out.append(c)
    return ''.join(out)


def emit_terlang(raw):
    left, right = _check_raw(raw)
    prog = f'out("{_esc_dq(left)}{D}{_esc_dq(right)}");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_promit(raw):
    left, right = _check_raw(raw)
    prog = f"System::stdout.write('{_esc_promit_sq(left)}{D}{_esc_promit_sq(right)}');\n"
    res = Source(prog)
    res.raw = raw
    return res


def emit_biz(raw):
    left, right = _check_raw(raw)
    prog = f'oingo echoes "{_esc_dq(left)}{D}{_esc_dq(right)}" jo\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_i4(raw):
    left, right = _check_raw(raw)
    prog = f'. "{_esc_i4(left)}{D}{_esc_i4(right)}"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'terlang79056': ['terlang', 'terroo terlang C++-like scripting language (auto, arrays, for/while, set functions, classes, out/output) / QuickJS WASI'],
    'promit79056': ['promit', 'singul4ri7y promit OOP bytecode language (take/const, class/is/super, closures, switch-continue, System::stdout) / QuickJS WASI'],
    'biz79056': ['biz', 'gsavini biz JoJo-themed esolang (kono/da, oingo/boingo, doppio, gold/ger loops, stands, echoes) / QuickJS WASI'],
    'i479056': ['i4', 'wesbanq i4 backwards-evaluated two-stack concatenative esolang (def, labels, palindrome escapes, stack ops) / QuickJS WASI'],
}

wrap = {
    'terlang79056': emit_terlang,
    'promit79056': emit_promit,
    'biz79056': emit_biz,
    'i479056': emit_i4,
}

tests = {
    'terlang79056': [
        (
            '// Loops and array indexing\n'
            'auto list = {13, 2, 8, 4, 17, 12, 11, 9};\n'
            'output(list[6]);\n'
            'for(auto i = 0; i < 4; ++i){\n'
            '  out(to_string(i) + "|")\n'
            '}\n'
            'out("\\n")\n',
            '11\n0|1|2|3|\n',
        ),
        (
            'set add(x, y){\n'
            '  return x + y;\n'
            '}\n'
            'set increment(a){\n'
            '  return ++a;\n'
            '}\n'
            'auto x = 9\n'
            'output(add(3, x))\n'
            'output(increment(6))\n',
            '12\n7\n',
        ),
        (
            'class Animal {\n'
            '  cat(name){\n'
            '    output("Cat: " + name);\n'
            '  }\n'
            '  descAnimal(human){\n'
            '    return "Human: " + human;\n'
            '  }\n'
            '}\n'
            'Animal().cat("Bob");\n'
            'auto obj = Animal();\n'
            'output(obj.descAnimal("Peter"));\n',
            'Cat: Bob\nHuman: Peter\n',
        ),
    ],
    'promit79056': [
        (
            "const class Breakfast {\n"
            "    have() {\n"
            "        System::stdout.write_line('Astronomical!');\n"
            "    }\n"
            "};\n"
            "class Soup is Breakfast {\n"
            "    have() {\n"
            "        System::stdout.write_line('Soup');\n"
            "        super.have();\n"
            "    }\n"
            "};\n"
            "take b = Soup();\n"
            "b.have();\n"
            "System::stdout.write('${typeof b}:${b instof Breakfast}');\n",
            "Soup\nAstronomical!\ninstance:true",
        ),
        (
            "const fn makeCounter() {\n"
            "    take n = 0;\n"
            "    return fn() {\n"
            "        n = n + 1;\n"
            "        return n;\n"
            "    };\n"
            "}\n"
            "take c = makeCounter();\n"
            "show '${c()},${c()},${c()}';\n",
            "1,2,3",
        ),
        (
            "take bird = 'Mockingbird';\n"
            "switch(bird) {\n"
            "    case 'Koel' : { System::stdout.write('K'); break; }\n"
            "    case 'Mockingbird' : {\n"
            "        System::stdout.write('M-');\n"
            "        continue;\n"
            "        System::stdout.write('SKIP');\n"
            "        break;\n"
            "    }\n"
            "    case 'Fall' : System::stdout.write('F'); break;\n"
            "    default : break;\n"
            "}\n",
            "M-F",
        ),
    ],
    'biz79056': [
        (
            'speedwagon factorial and conditional\n'
            'boingo fact number : {\n'
            '   which fist oingo < number 0 :\n'
            '   right arrivederci -1\n'
            '   will i hit you with my right fist or my left oingo = number 0 jo\n'
            '   right 1\n'
            '   left oingo * number oingo fact oingo - number 1 jojojo\n'
            '}\n'
            'oingo echoes oingo fact 5 jo jo\n',
            '120',
        ),
        (
            'kono gio dop "g" "i" "o" "v" "a" "n" "n" "a" pio da\n'
            'kono fixed dururururururururu moshimoshi "i" gio da\n'
            'oingo echoes oingo ++ rudu fixed "," jo jo\n'
            'ger x dop 1 2 3 pio\n'
            '    oingo echoes x jo\n',
            'i,123',
        ),
        (
            '{\n'
            '   oingo echoes "A" jo\n'
            '   oingo echoes "B" jo\n'
            '   oingo echoes "C" jo\n'
            '   moody blues 2\n'
            '   oingo echoes "D" jo\n'
            '}\n',
            'ABCBC D'.replace(' ', ''),
        ),
    ],
    'i479056': [
        (
            '. "Hello, World!\\n\\"\n',
            'Hello, World!\n',
        ),
        (
            'p . + "dlroW" " olleH" p - 5 3\n',
            'Hello World',
        ),
        (
            '. = 2 - 5 3 . ":" . greet "4i" . "Hi, "\n'
            'def >< greet "><"\n',
            'Hi, i4:1',
        ),
    ],
}

bad = {
    'terlang79056': 'auto x = "unterminated\n',
    'promit79056': 'const x = 1; x = 2;\n',
    'biz79056': 'kono x 1 da kono reliable x da kono x 2 da\n',
    'i479056': '1\n',
}


def register(reg):
    reg(
        'terlang79056',
        'qjs',
        ['--std', '--script', '/tools/exp79056a_terlang79056.js'],
        tests['terlang79056'],
        'github.com/terroo/terlang',
    )
    reg(
        'promit79056',
        'qjs',
        ['--std', '--script', '/tools/exp79056a_promit79056.js'],
        tests['promit79056'],
        'github.com/singul4ri7y/promit',
    )
    reg(
        'biz79056',
        'qjs',
        ['--std', '--script', '/tools/exp79056a_biz79056.js'],
        tests['biz79056'],
        'github.com/gsavini/biz',
    )
    reg(
        'i479056',
        'qjs',
        ['--std', '--script', '/tools/exp79056a_i479056.js'],
        tests['i479056'],
        'github.com/wesbanq/i4',
    )

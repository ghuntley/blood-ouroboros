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


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_c_single(s):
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


def _escape_trix_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '(': out.append('\\(')
        elif c == ')': out.append('\\)')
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


def emit_mcscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'modaljs _t(){return "' + _escape_c_double(left) + D + _escape_c_double(right) + '";}\n_t()\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_trix(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '(' + _escape_trix_str(left) + D + _escape_trix_str(right) + ') print\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_pilang(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_zhaba(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = "fn main: out '" + _escape_c_single(left) + D + _escape_c_single(right) + "'\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mcscript81021': [
        'mcscript',
        'Minecraft Script language (var, bool, const, Map/Array, for/while/forEach, if/switch, modal, modaljs, function) / QuickJS WASI',
    ],
    'trix81021': [
        'trix',
        'Concatenative PostScript/Forth-style stack language (procs, arrays, dicts, infix $(), lazy seqs, reactive cells, logic unify, try) / QuickJS WASI',
    ],
    'pilang81021': [
        'pilang',
        'General-purpose scripting language (closures, arrow functions, classes, inheritance, comprehensions, slicing, sets, println) / QuickJS WASI',
    ],
    'zhaba81021': [
        'zhaba-script',
        'Indentation/colon-scoped statically typed language (fn/<<<, out/<</put, :=, type/impl/slf, ?|\\ conditionals, @ loops) / QuickJS WASI',
    ],
}

wrap = {
    'mcscript81021': emit_mcscript,
    'trix81021': emit_trix,
    'pilang81021': emit_pilang,
    'zhaba81021': emit_zhaba,
}

tests = {
    'mcscript81021': [
        (
            'const msg = "hi"\n'
            'const mp = Map{"k": "val"}\n'
            'const arr = Array{"zero", "one"}\n'
            'modal sayIt(who = "world") {\n'
            '  /say $(msg) $(who) $(mp).k $(arr).1\n'
            '}\n'
            'sayIt("steve")\n'
            'for(1, 3, x) {\n'
            '  /say step $(x)\n'
            '}\n',
            'say hi steve val one\n'
            'say step 1\n'
            'say step 2\n'
            'say step 3\n',
        ),
        (
            'var score = 5\n'
            'score += 2\n'
            'as(@p), at(@s) {\n'
            '  if(score >= 7) {\n'
            '    /say ready\n'
            '  } else {\n'
            '    /say wait\n'
            '  }\n'
            '}\n',
            'scoreboard objectives add score dummy\n'
            'scoreboard players set @s score 5\n'
            'scoreboard players add @s score 2\n'
            'execute as @p at @s if score @s score matches 7.. run say ready\n'
            'execute as @p at @s unless score @s score matches 7.. run say wait\n',
        ),
        (
            'forEach(var k = 2; k <= 4; k++) {\n'
            '  run: summon zombie ~$(k) ~ ~\n'
            '}\n'
            'modaljs mk(a, b) {\n'
            '  return "say " + a + ":" + b + "\\n";\n'
            '}\n'
            'mk("ok", 42)\n',
            'summon zombie ~2 ~ ~\n'
            'summon zombie ~3 ~ ~\n'
            'summon zombie ~4 ~ ~\n'
            'say ok:42\n',
        ),
        (
            emit_mcscript('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'trix81021': [
        (
            '/square { dup mul } def\n'
            '[1 2 3] { square } map ==\n'
            '/fact { dup 1 le { pop 1 } { dup 1 sub fact mul } if-else } def\n'
            '6 fact =\n'
            '$(3 + 4 * 2) =\n',
            '[1i 4i 9i]\n'
            '720\n'
            '11\n',
        ),
        (
            '1 lazy-from { dup mul } lazy-map\n'
            '{ 2 mod 0 eq } lazy-filter\n'
            '4 lazy-take lazy-to-array ==\n'
            '/width 10 cell def\n'
            '/doubled { width cell-get 2 mul } cell-computed def\n'
            'doubled cell-get =\n'
            '15 width cell-set\n'
            'doubled cell-get =\n',
            '[4i 16i 36i 64i]\n'
            '20\n'
            '30\n',
        ),
        (
            '/child logic-var def\n'
            '[\n'
            '  { [ /bob child ] [ /bob /amy ] unify guard child deref }\n'
            '  { [ /bob child ] [ /dawn /amy ] unify guard child deref }\n'
            '  { [ /bob child ] [ /bob /eve ] unify guard child deref }\n'
            '] find-all ==\n'
            '{ 2147483647 1 add } try =\n'
            '{ 3 (hello) add } try =\n',
            '[/amy /eve]\n'
            '/numerical-overflow\n'
            '/type-check\n',
        ),
        (
            emit_trix('line1 (p) \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 (p) \\b\nOK\t!\n',
        ),
    ],
    'pilang81021': [
        (
            'scores = [91, 72, 88, 64]\n'
            'curved = [min(score + 5, 100) : score in scores]\n'
            'honors = []\n'
            'for score in curved\n'
            '    if score >= 90\n'
            '        honors += score\n'
            'println("honors: " + honors)\n'
            'println("slice: " + curved[0:2])\n',
            'honors: [96, 93]\n'
            'slice: [96, 77]\n',
        ),
        (
            'fun make_counter(start = 10) {\n'
            '    let value = start\n'
            '    return () -> {\n'
            '        value += 1\n'
            '        return value\n'
            '    }\n'
            '}\n'
            'next_id = make_counter(100)\n'
            'println(next_id())\n'
            'println(next_id())\n'
            'sq = x -> x * x\n'
            'println(sq(7))\n',
            '101\n'
            '102\n'
            '49\n',
        ),
        (
            'class Shape {\n'
            '    area() { return 0 }\n'
            '}\n'
            'class Rect: Shape {\n'
            '    constructor(w, h) {\n'
            '        this.w = w\n'
            '        this.h = h\n'
            '    }\n'
            '    area() { return this.w * this.h }\n'
            '    format() { return "Rect(" + this.w + "," + this.h + ")" }\n'
            '}\n'
            'r = Rect(4, 5)\n'
            'println(r)\n'
            'println(r.area())\n',
            'Rect(4,5)\n'
            '20\n',
        ),
        (
            emit_pilang('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'zhaba81021': [
        (
            'fn fizz_buzz int mx\n'
            '  @ i 1..=mx\n'
            '    ? i %% 15: < \'FizzBuzz\' <\n'
            '    | i %% 3: < \'Fizz\' <\n'
            '    | i %% 5: < \'Buzz\' <\n'
            '    \\ < i <\n'
            'fn main: fizz_buzz(6)\n',
            '1\n'
            '2\n'
            'Fizz\n'
            '4\n'
            'Buzz\n'
            'Fizz\n',
        ),
        (
            'fn int fact int n\n'
            '  ? n <= 1: <<< 1\n'
            '  \\ <<< n * fact(n - 1)\n'
            'fn main\n'
            '  a := 0\n'
            '  @ i:=1 i<=4 i+=1\n'
            '    a += i\n'
            '  out a\n'
            '  out fact(5)\n',
            '10\n'
            '120\n',
        ),
        (
            'type Pair\n'
            '  int x\n'
            '  int y\n'
            'impl Pair\n'
            '  fn int sum\n'
            '    <<< slf.x + slf.y\n'
            'fn main\n'
            '  Pair p\n'
            '  p.x = 7\n'
            '  p.y = 8\n'
            '  out p.sum()\n',
            '15\n',
        ),
        (
            emit_zhaba("line1 'q' \\b\n__INSERT_TABLE__\t!\n").replace(D, 'OK'),
            "line1 'q' \\b\nOK\t!\n",
        ),
    ],
}

bad = {
    'mcscript81021': 'modal broken(x) {\n  /say $(x)\n',
    'trix81021': '3 (hello) add',
    'pilang81021': 'fun f(x) { return x + 1 }\nprintln(f())\n',
    'zhaba81021': 'fn int no_ret\n  x := 5\nfn main\n  no_ret()\n',
}


def register(reg):
    reg(
        'mcscript81021',
        'qjs',
        ['--std', '--script', '/tools/exp81021a_mcscript81021.js'],
        tests['mcscript81021'],
        'https://github.com/Stevertus/mcscript',
    )
    reg(
        'trix81021',
        'qjs',
        ['--std', '--script', '/tools/exp81021a_trix81021.js'],
        tests['trix81021'],
        'https://github.com/mcguidarelli/trix',
    )
    reg(
        'pilang81021',
        'qjs',
        ['--std', '--script', '/tools/exp81021a_pilang81021.js'],
        tests['pilang81021'],
        'https://github.com/rolandbrake/pilang',
    )
    reg(
        'zhaba81021',
        'qjs',
        ['--std', '--script', '/tools/exp81021a_zhaba81021.js'],
        tests['zhaba81021'],
        'https://github.com/Wgmlgz/zhaba-script',
    )

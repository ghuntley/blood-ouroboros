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


def _escape_dquote(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 7: out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_squote(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 7: out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit_dachs(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = ['func main']
    if left:
        lines.append('    print("' + _escape_dquote(left) + '")')
    lines.append('    print("' + D + '")')
    if right:
        lines.append('    print("' + _escape_dquote(right) + '")')
    lines.append('end')
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    return res


def emit_zixir(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = []
    if left:
        lines.append('print("' + _escape_dquote(left) + '")')
    lines.append('print("' + D + '")')
    if right:
        lines.append('print("' + _escape_dquote(right) + '")')
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    return res


def _rcp_items(text):
    items = []
    parts = text.split('\n')
    for idx, seg in enumerate(parts):
        if seg:
            items.append("'" + _escape_squote(seg) + "'")
        if idx < len(parts) - 1:
            items.append('wait')
    return items


def emit_recipelang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    items = _rcp_items(left) + ["'" + D + "'"] + _rcp_items(right)
    prog = (
        "Relay\n\n"
        "Ingredients\n"
        "- 1 Output\n\n"
        "Method\n"
        "1. Preheat.\n"
        "2. Shout " + ', '.join(items) + ".\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'dachs79051': ['Dachs', 'rhysd Dachs statically-typed Ruby-inspired language (func, var, UFCS, do-end blocks, for, case/when) / QuickJS WASI'],
    'zixir79051': ['Zixir', 'Zixir immutable expression-oriented AI automation language (let, |>, engine.*, maps, arrays) / QuickJS WASI'],
    'recipelang79051': ['recipe-lang', 'dxrcy recipe-lang culinary esolang (Ingredients, Method, Add/Take/Remake/Skip/Repeat/Shout) / QuickJS WASI'],
}

wrap = {
    'dachs79051': emit_dachs,
    'zixir79051': emit_zixir,
    'recipelang79051': emit_recipelang,
}

tests = {
    'dachs79051': [
        (
            'func step_to(var first, last, block)\n'
            '    for first <= last\n'
            '        block(first)\n'
            '        first += 1\n'
            '    end\n'
            'end\n\n'
            'func fizzbuzz(n, block)\n'
            '    1.step_to n do |i|\n'
            '        case\n'
            '        when i % 15 == 0\n'
            '            block("fizzbuzz")\n'
            '        when i % 3 == 0\n'
            '            block("fizz")\n'
            '        when i % 5 == 0\n'
            '            block("buzz")\n'
            '        else\n'
            '            block(i)\n'
            '        end\n'
            '    end\n'
            'end\n\n'
            'func main\n'
            '    fizzbuzz 15 do |i|\n'
            '        println(i)\n'
            '    end\n'
            'end\n',
            '1\n2\nfizz\n4\nbuzz\nfizz\n7\n8\nfizz\nbuzz\n11\nfizz\n13\n14\nfizzbuzz\n',
        ),
        (
            'func sum_arr(xs)\n'
            '    var i = 0\n'
            '    var acc = 0\n'
            '    for i < xs.size\n'
            '        acc += xs[i]\n'
            '        i += 1\n'
            '    end\n'
            '    return acc\n'
            'end\n\n'
            'func main\n'
            '    println(sum_arr([10, 12, 20]))\n'
            'end\n',
            '42\n',
        ),
        (
            'func repeat_say(msg, var n)\n'
            '    for n > 0\n'
            '        print(msg)\n'
            '        n -= 1\n'
            '    end\n'
            'end\n\n'
            'func main\n'
            '    repeat_say("hi Dachs!", 2)\n'
            'end\n',
            'hi Dachs!hi Dachs!',
        ),
    ],
    'zixir79051': [
        (
            'let x = 5\n'
            'let y = 5\n'
            'x + y\n',
            '10',
        ),
        (
            'let s = [1.0, 2.0, 3.0] |> engine.list_sum()\n'
            'let d = engine.dot_product([2, 3], [4, 5])\n'
            'println(s)\n'
            'println(d)\n',
            '6.0\n23\n',
        ),
        (
            'let cfg = {"scale": 3, "offset": 1}\n'
            'let xs = [1, 2, 3, 4]\n'
            'let ys = filter(xs, fn(n) -> n > 1)\n'
            'let zs = map(ys, fn(n) -> n * cfg["scale"] + cfg["offset"])\n'
            'println(sum(zs))\n',
            '30\n',
        ),
    ],
    'recipelang79051': [
        (
            'Countdown\n\n'
            'Ingredients\n'
            '- 1 Flour\n\n'
            'Method\n'
            '1. Preheat.\n'
            '2. Empty flour.\n'
            '3. Add 4 to flour.\n'
            '4. Shout flour.\n'
            '5. Take 1 from flour.\n'
            '6. Skip to step 8 if flour is less than 1.\n'
            '7. Shout \' \'.\n'
            '8. Repeat from step 4 if flour is more than 0.\n'
            '9. Shout wait.\n',
            '4 3 2 1\n',
        ),
        (
            'Membership\n\n'
            'Ingredients\n'
            '- 1 Word\n\n'
            'Method\n'
            '1. Preheat.\n'
            '2. Add \'cat\' to word.\n'
            '3. Skip to step 6 if \'a\' is not in word.\n'
            '4. Shout \'yes/\'.\n'
            '5. Skip to step 7.\n'
            '6. Shout \'no/\'.\n'
            '7. Skip to step 10 if \'z\' is in word.\n'
            '8. Shout \'no\', wait.\n'
            '9. Skip to step 11.\n'
            '10. Shout \'yes\', wait.\n'
            '11. Preheat.\n',
            'yes/no\n',
        ),
        (
            'MaskWord\n\n'
            'Ingredients\n'
            '- 1 Word\n'
            '- 1 Correct\n'
            '- 1 Show\n'
            '- 1 Flour\n'
            '- 1 Sugar\n\n'
            'Method\n'
            '1. Preheat.\n'
            '2. Add \'code\' to word.\n'
            '3. Add \'ce\' to correct.\n'
            '4. Remake word as flour.\n'
            '5. Empty sugar.\n'
            '6. Add first of flour to sugar.\n'
            '7. Add sugar to show if sugar is in correct.\n'
            '8. Add \'_\' to show if sugar is not empty and sugar is not in correct.\n'
            '9. Repeat from step 5 if size of show is less than size of word.\n'
            '10. Shout show, wait.\n',
            'c__e\n',
        ),
    ],
}

bad = {
    'dachs79051': (
        'func bump(x)\n'
        '    x += 1\n'
        'end\n\n'
        'func main\n'
        '    println(bump(1))\n'
        'end\n'
    ),
    'zixir79051': (
        'let x = 5\n'
        'x = 6\n'
        'x\n'
    ),
    'recipelang79051': (
        'Broken\n\n'
        'Ingredients\n'
        '- 1 Flour\n\n'
        'Method\n'
        '1. Preheat.\n'
        '3. Shout \'bad\'.\n'
    ),
}


def register(reg):
    reg(
        'dachs79051',
        'qjs',
        ['--std', '--script', '/tools/exp79051a_dachs79051.js'],
        tests['dachs79051'],
        'https://github.com/rhysd/Dachs',
    )
    reg(
        'zixir79051',
        'qjs',
        ['--std', '--script', '/tools/exp79051a_zixir79051.js'],
        tests['zixir79051'],
        'https://github.com/Zixir-lang/Zixir',
    )
    reg(
        'recipelang79051',
        'qjs',
        ['--std', '--script', '/tools/exp79051a_recipelang79051.js'],
        tests['recipelang79051'],
        'https://github.com/dxrcy/recipe-lang',
    )

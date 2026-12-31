D = '__INSERT_TABLE__'


class Source(str):
    pass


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
    return (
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


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def emit_modiscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = ['Mitrooon']
    if left:
        parts.append('bhaiyo aur behno "' + _escape_c_double(left) + '"')
    parts.append('bhaiyo aur behno "' + D + '"')
    if right:
        parts.append('bhaiyo aur behno "' + _escape_c_double(right) + '"')
    parts.append('Achhe din aa gaye')
    res = Source('\n'.join(parts) + '\n')
    res.raw = raw
    return res


def emit_tovie(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = ['proc_main']
    if left:
        parts.append('    "' + _escape_c_double(left) + '"')
        parts.append('    puts')
    parts.append('    "' + D + '"')
    parts.append('    puts')
    if right:
        parts.append('    "' + _escape_c_double(right) + '"')
        parts.append('    puts')
    parts.append('proc_end')
    res = Source('\n'.join(parts) + '\n')
    res.raw = raw
    return res


def emit_monet(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    args = []
    if left:
        args.append('"' + _escape_c_double(left) + '"')
    args.append('"' + D + '"')
    if right:
        args.append('"' + _escape_c_double(right) + '"')
    res = Source('print ' + ' '.join(args) + '\n')
    res.raw = raw
    return res


def emit_sbrain(raw):
    assert raw.count(D) == 1 and raw.isascii() and '\0' not in raw
    left, right = raw.split(D)
    res = Source('[.>]@@' + left + D + right)
    res.raw = raw
    return res


labels = {
    'modiscript79010': [
        'ModiScript',
        'ModiScript Hindi-keyword imperative language (mitrooon ... acche din aa gaye, agar/nahi toh, jab tak, bhaiyo aur behno) / QuickJS WASI',
    ],
    'tovie79010': [
        'tovie',
        'Tovie stack-based procedural language (proc_main, dec, def<>, if/do/end_if, while/while_end, for/for_end, puts) / QuickJS WASI',
    ],
    'monet79010': [
        'monet',
        'Monet BASIC/Lisp hybrid functional-imperative language (define/defmem, subroutine, if, list/head/tail/cons, print) / QuickJS WASI',
    ],
    'sbrain79010': [
        'Semantic Brain',
        'Semantic Brain BF extension with FILO stack, auxi_r register, bitwise ops, #...# comments, and @@ tape init / QuickJS WASI',
    ],
}

wrap = {
    'modiscript79010': emit_modiscript,
    'tovie79010': emit_tovie,
    'monet79010': emit_monet,
    'sbrain79010': emit_sbrain,
}

tests = {
    'modiscript79010': [
        (
            'Mitrooon\n'
            'agar baat sach hai {\n'
            '    bhaiyo aur behno "Modi sabse achhe pradhan mantri hai."\n'
            '} nahi toh {\n'
            '    bhaiyo aur behno "Rahul Gandhi ko PM banaiye"\n'
            '}\n'
            'Achhe din aa gaye\n',
            'Modi sabse achhe pradhan mantri hai.',
        ),
        (
            'MITROOON\n'
            'x 1 hai\n'
            'total 0 hai\n'
            'jab tak x zyada 5 hai {\n'
            '    total = total plus x\n'
            '    x = x plus 1\n'
            '}\n'
            'bhaiyo aur behno total\n'
            'acche din aa gaye\n',
            '15',
        ),
        (
            'mitrooon\n'
            'a 10 hai\n'
            'b 3 hai\n'
            'agar (a modi b barabar 1 aur (a substract b) taimes 2 barabar 14) {\n'
            '    bhaiyo aur behno "OK:" plus (a break b)\n'
            '} nahi toh {\n'
            '    bhaiyo aur behno "FAIL"\n'
            '}\n'
            'acche din aa gaye\n',
            'OK:3',
        ),
    ],
    'tovie79010': [
        (
            'proc_main\n'
            '    "Hello World!"\n'
            '    puts\n'
            'proc_end\n',
            'Hello World!',
        ),
        (
            'def<factorial 1>\n'
            'proc_1\n'
            '    1 memset_0\n'
            '    true while\n'
            '        dup memget_0 * memset_0\n'
            '        1 -\n'
            '        dup 0 >\n'
            '    while_end\n'
            '    memget_0\n'
            'proc_end\n'
            'proc_main\n'
            '    5 factorial call\n'
            '    println\n'
            'proc_end\n',
            '120\n',
        ),
        (
            'dec data:int[10]\n'
            'proc_main\n'
            '    dec i:int\n'
            '    0 >i\n'
            '    1\n'
            '    for_4\n'
            '        dup >data[i]\n'
            '        2 *\n'
            '        <i 1 + >i\n'
            '    for_end\n'
            '    for_4\n'
            '        <i 1 - >i\n'
            '        <data[i] println\n'
            '    for_end\n'
            'proc_end\n',
            '8\n4\n2\n1\n',
        ),
    ],
    'monet79010': [
        (
            'boolean a true\n'
            'num x (if (not a) (add 1 1) (sub 10 1))\n'
            'println "x is " x\n',
            'x is 9\n',
        ),
        (
            'defmem num fib num x\n'
            'return (if (le x 1) x (add (fib (sub x 1)) (fib (sub x 2))))\n'
            'end\n'
            'subroutine greet\n'
            'print "fib(10)=" (fib 10)\n'
            'end\n'
            'greet\n',
            'fib(10)=55',
        ),
        (
            'define num apply2 fn func num a num b\n'
            'return (func a b)\n'
            'end\n'
            'list xs (cons 7 (list 8 9))\n'
            'println (head xs) ":" (apply2 mul 3 (head (tail xs))) ":" (null (tail (tail (tail xs))))\n',
            '7:24:true\n',
        ),
    ],
    'sbrain79010': [
        (
            '[.>]@@Hello, World!',
            'Hello, World!',
        ),
        (
            '# Push 65 and 66 to stack, pop in LIFO order, output BA #\n'
            '++++++++++[>++++++<-]>+++++{+{[-]}.}.\n',
            'BA',
        ),
        (
            '# Compute (0x4c & 0x45) via auxi_r register and bitwise NOT/AND #\n'
            '(>s>).z!s)+.\n'
            '@@\x4c\x45',
            'DE',
        ),
    ],
}

bad = {
    'modiscript79010': 'Mitrooon\nbhaiyo aur behno "missing footer"\n',
    'tovie79010': 'proc_main\n    if 1 do\n        "unclosed" puts\nproc_end\n',
    'monet79010': 'define num broken num x\nreturn (add x 1)\n',
    'sbrain79010': '+(@',
}

refs = {
    'modiscript79010': 'github.com/VPanjeta/ModiScript',
    'tovie79010': 'github.com/Jaysmito101/tovie',
    'monet79010': 'github.com/hman523/monet',
    'sbrain79010': 'esolangs.org/wiki/Semantic_Brain',
}


def register(reg):
    for k in ('modiscript79010', 'tovie79010', 'monet79010', 'sbrain79010'):
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79010a_{k}.js'],
            tests[k],
            refs[k],
        )

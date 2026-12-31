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


def _escape_dquote(s):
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


def _split_raw(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    return raw.split(D)


def emit_luax(raw):
    left, right = _split_raw(raw)
    if right.endswith('\n'):
        prog = 'print("' + _escape_dquote(left) + D + _escape_dquote(right[:-1]) + '");\n'
    elif raw.endswith('\n') and not right:
        prog = 'print("' + _escape_dquote(left) + D + '");\n'
    else:
        prog = 'io.write("' + _escape_dquote(left) + D + _escape_dquote(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_enlang(raw):
    left, right = _split_raw(raw)
    if right.endswith('\n'):
        prog = 'type enlng\nshow "' + _escape_dquote(left) + D + _escape_dquote(right[:-1]) + '"\n'
    else:
        prog = 'type enlng\nwrite "' + _escape_dquote(left) + D + _escape_dquote(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_runlang(raw):
    left, right = _split_raw(raw)
    prog = 'pub fun main() {\n    fmt.print("' + _escape_dquote(left) + D + _escape_dquote(right) + '")\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_kriolu(raw):
    left, right = _split_raw(raw)
    if right.endswith('\n'):
        prog = 'imprimi "' + _escape_dquote(left) + D + _escape_dquote(right[:-1]) + '";\n'
    else:
        prog = 'skribi "' + _escape_dquote(left) + D + _escape_dquote(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_collaps(raw):
    left, right = _split_raw(raw)
    if right.endswith('\n'):
        prog = 'print("' + _escape_dquote(left) + D + _escape_dquote(right[:-1]) + '")\n'
    else:
        prog = 'write("' + _escape_dquote(left) + D + _escape_dquote(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'luax79054': ['luax', 'Lua-like dynamic language with multi-return expansion, arguments table, and metatables / QuickJS WASI'],
    'enlang79054': ['enlang-main', 'Enlng dual plain-English and symbolic programming language (remember/freeze/when/show) / QuickJS WASI'],
    'runlang79054': ['runlang', 'Systems language with structs, @/& value receivers, switch, and fmt / QuickJS WASI'],
    'kriolu79054': ['kriolu', 'Cape Verdean Kriolu imperative & OOP language (mimoria/imprimi/si/timenti/funson/klasi) / QuickJS WASI'],
    'collaps79054': ['collaps', 'Stack-based high-level language with eager prefix/infix/postfix collapsing and base pointers / QuickJS WASI'],
}

wrap = {
    'luax79054': emit_luax,
    'enlang79054': emit_enlang,
    'runlang79054': emit_runlang,
    'kriolu79054': emit_kriolu,
    'collaps79054': emit_collaps,
}

tests = {
    'luax79054': [
        (
            "local func = function(a, b)\n"
            "    return a + b, a - b;\n"
            "end;\n"
            "print(func(1, 2), 2);\n"
            "print((func(1, 2)), 2);\n",
            "3, -1, 2\n3, 2\n",
        ),
        (
            "local func_sum = function(a, b)\n"
            "    local i, sum = 0, 0;\n"
            "    while i < arguments.size then\n"
            "        sum += arguments[i];\n"
            "        i += 1;\n"
            "    end\n"
            "    return sum;\n"
            "end\n"
            "print(func_sum(1, 2, 3));\n"
            "print(func_sum(1));\n",
            "6\n1\n",
        ),
        (
            "local tab = { 'key' : 'value', 1 : false };\n"
            "local other = {};\n"
            "tab.name = \"Luax\";\n"
            "tab[true] = \"boolkey\";\n"
            "tab[other] = \"tblkey\";\n"
            "print(tab['key'], tab[1], tab.name, tab[true], tab[other]);\n",
            "value, false, Luax, boolkey, tblkey\n",
        ),
    ],
    'enlang79054': [
        (
            "type enlng\n\n"
            "remember base_salary as 65000\n"
            "remember bonus as 12000\n"
            "freeze TAX_RATE as 0.18\n\n"
            "remember gross_pay as base_salary plus bonus\n"
            "remember net_pay as gross_pay minus gross_pay times TAX_RATE\n\n"
            "when net_pay is greater than 50000:\n"
            "    show \"Higher tier\"\n"
            "otherwise:\n"
            "    show \"Standard tier\"\n\n"
            "show \"Net pay:\" net_pay\n",
            "Higher tier\nNet pay: 63140\n",
        ),
        (
            "type enlng\n\n"
            "base_salary = 30000\n"
            "bonus = 5000\n"
            "freeze TAX_RATE = 0.10\n"
            "net_pay = (base_salary + bonus) - (base_salary + bonus) * TAX_RATE\n"
            "if net_pay > 50000:\n"
            "    show \"High\"\n"
            "else:\n"
            "    show \"Standard\"\n"
            "show net_pay\n",
            "Standard\n31500\n",
        ),
        (
            "type enlng\n\n"
            "function fib(n):\n"
            "    when n is less than 2:\n"
            "        return n\n"
            "    return fib(n minus 1) plus fib(n minus 2)\n\n"
            "remember i as 0\n"
            "while i is less than 6:\n"
            "    show fib(i)\n"
            "    i = i plus 1\n",
            "0\n1\n1\n2\n3\n5\n",
        ),
    ],
    'runlang79054': [
        (
            "pub type Point struct {\n"
            "    x f64\n"
            "    y f64\n"
            "}\n\n"
            "fun (p @Point) length() f64 {\n"
            "    return math.sqrt(p.x * p.x + p.y * p.y)\n"
            "}\n\n"
            "fun (p &Point) translate(dx f64, dy f64) {\n"
            "    p.x = p.x + dx\n"
            "    p.y = p.y + dy\n"
            "}\n\n"
            "pub fun main() {\n"
            "    p := Point{ x: 3.0, y: 4.0 }\n"
            "    fmt.println(p.length())\n"
            "    p.translate(2.0, 8.0)\n"
            "    fmt.println(p.x, p.y)\n"
            "}\n",
            "5\n5 12\n",
        ),
        (
            "fun fact(n i64) i64 {\n"
            "    if n <= 1 {\n"
            "        return 1\n"
            "    }\n"
            "    return n * fact(n - 1)\n"
            "}\n\n"
            "pub fun main() {\n"
            "    i := 1\n"
            "    for i <= 5 {\n"
            "        fmt.println(fact(i))\n"
            "        i = i + 1\n"
            "    }\n"
            "}\n",
            "1\n2\n6\n24\n120\n",
        ),
        (
            "pub fun main() {\n"
            "    code := 2\n"
            "    switch code {\n"
            "    case 1:\n"
            "        fmt.println(\"one\")\n"
            "    case 2:\n"
            "        fmt.println(\"two\")\n"
            "    default:\n"
            "        fmt.println(\"other\")\n"
            "    }\n"
            "}\n",
            "two\n",
        ),
    ],
    'kriolu79054': [
        (
            "funson mensagem() {\n"
            "    mimoria texto = \"5 di julho di 1945.\";\n"
            "    fn imprimiTexto() {\n"
            "        imprimi texto;\n"
            "    }\n"
            "    divolvi imprimiTexto;\n"
            "}\n"
            "mimoria texto = mensagem();\n"
            "texto();\n",
            "5 di julho di 1945.\n",
        ),
        (
            "klasi Animal {\n"
            "    init(nomi) {\n"
            "        keli.nomi = nomi;\n"
            "    }\n"
            "    fala() {\n"
            "        imprimi keli.nomi;\n"
            "    }\n"
            "}\n"
            "klasi Catxor : Animal {\n"
            "    init(nomi) {\n"
            "        super.init(nomi);\n"
            "    }\n"
            "    ladra() {\n"
            "        imprimi keli.nomi + \": au\";\n"
            "    }\n"
            "}\n"
            "mimoria c = new Catxor(\"Bobi\");\n"
            "c.fala();\n"
            "c.ladra();\n",
            "Bobi\nBobi: au\n",
        ),
        (
            "mimoria s = 0;\n"
            "di (mimoria i = 1; i <= 5; i = i + 1) {\n"
            "    si (i =/= 3 e (i < 3 ou i > 4)) {\n"
            "        s = s + i;\n"
            "    }\n"
            "}\n"
            "imprimi s;\n"
            "imprimi ka falsu;\n",
            "8\nverdadi\n",
        ),
    ],
    'collaps79054': [
        (
            "# postfix, infix, prefix equivalence\n"
            "print(1 2 + 3 ==)\n"
            "print(1 + 2 == 3)\n"
            "print(== + 1 2 3)\n",
            "true\ntrue\ntrue\n",
        ),
        (
            "\"Hello, World!\"\n"
            "print\n"
            "print(1 + 2 * 3)\n"
            "print(1 + (2 * 3))\n",
            "Hello, World!\n9\n7\n",
        ),
        (
            "print([10, 2 + 3, * 4 5])\n"
            "print(len([1, 2, 3, 4]))\n",
            "[10, 5, 20]\n4\n",
        ),
    ],
}

bad = {
    'luax79054': "local x = 1 + ;\nprint(x);\n",
    'enlang79054': "type enlng\nfreeze PI as 3.14\nPI = 4\n",
    'runlang79054': "pub type Point struct {\n    x f64\n}\nfun (p @Point) badMut() {\n    p.x = 1.0\n}\npub fun main() {\n    p := Point{ x: 0.0 }\n    p.badMut()\n}\n",
    'kriolu79054': "mimoria x = ;\n",
    'collaps79054': "print(1 + )\n",
}


def register(reg):
    reg(
        'luax79054',
        'qjs',
        ['--std', '--script', '/tools/exp79054a_luax79054.js'],
        tests['luax79054'],
        'https://github.com/morrow1nd/luax',
    )
    reg(
        'enlang79054',
        'qjs',
        ['--std', '--script', '/tools/exp79054a_enlang79054.js'],
        tests['enlang79054'],
        'https://github.com/Aero99op/enlang-main',
    )
    reg(
        'runlang79054',
        'qjs',
        ['--std', '--script', '/tools/exp79054a_runlang79054.js'],
        tests['runlang79054'],
        'https://github.com/marsolab/runlang',
    )
    reg(
        'kriolu79054',
        'qjs',
        ['--std', '--script', '/tools/exp79054a_kriolu79054.js'],
        tests['kriolu79054'],
        'https://github.com/7amdev/kriolu',
    )
    reg(
        'collaps79054',
        'qjs',
        ['--std', '--script', '/tools/exp79054a_collaps79054.js'],
        tests['collaps79054'],
        'https://github.com/coddra/collaps',
    )

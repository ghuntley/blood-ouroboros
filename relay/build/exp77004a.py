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


def _escape_tao_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'def main = print("' + _escape_tao_str(left) + D + _escape_tao_str(right) + '")!\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'tao77004': ['Tao', 'Joshua Barretto Tao functional language (fn pattern matching, currying, -> pipelines, data ADTs, algebraic effects !) / Python WASI'],
}

wrap = {'tao77004': emit}

tests = {
    'tao77004': [
        (
            "# Arithmetic pattern matching factorial\n"
            "fn factorial =\n"
            "    | 0 => 1\n"
            "    \\ y ~ x + 1 => y * factorial(x)\n"
            "\n"
            "def main = println(factorial(6))!\n",
            '720\n',
        ),
        (
            "# Polymorphic map with algebraic effects and -> pipelines\n"
            "fn map A, B, e : (A -> e ~ B) -> [A] -> e ~ [B]\n"
            "    | _, [] => []\n"
            "    \\ f, [x .. xs] => [f(x)! .. map(f, xs)!]\n"
            "\n"
            "def total =\n"
            "    [1, 2, 3, 4]\n"
            "        -> map(fn x => x * x)\n"
            "        -> sum\n"
            "\n"
            "def main =\n"
            "    let _ = println(total)! in\n"
            "    [10, 20] -> map(fn x => print(x)!)!\n",
            '30\n1020',
        ),
        (
            "# Algebraic data types and when pattern matching\n"
            "data Expr = Lit Int | Add (Expr, Expr)\n"
            "\n"
            "fn eval e =\n"
            "    when e is\n"
            "    | Lit n => n\n"
            "    \\ Add (a, b) => eval(a) + eval(b)\n"
            "\n"
            "def main =\n"
            "    let expr = Add((Lit(7), Add((Lit(8), Lit(9))))) in\n"
            "    println(eval(expr))!\n",
            '24\n',
        ),
        (
            "# Filter, conditional equality, and curried pipeline\n"
            "def result =\n"
            "    [0, 1, 2, 3, 4, 5, 6]\n"
            "        -> filter(fn x => x % 2 == 0)\n"
            "        -> map(fn x => if x = 0 then 99 else x * 10)\n"
            "        -> sum\n"
            "\n"
            "def main = println(result)!\n",
            '219\n',
        ),
    ],
}

bad = {
    'tao77004': (
        "fn incomplete =\n"
        "    | 0 => 1\n"
        "\n"
        "def main = println(incomplete(2))!\n"
    ),
}


def register(reg):
    reg(
        'tao77004',
        'python',
        ['-B', '/tools/exp77004a.py', 'tao77004'],
        tests['tao77004'],
        'github.com/zesterer/tao',
    )

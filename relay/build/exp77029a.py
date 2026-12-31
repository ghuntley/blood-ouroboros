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

def _escape_es_sq(s):
    return s.replace("'", "''")

def emit_es(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = "echo -n '" + _escape_es_sq(left) + D + _escape_es_sq(right) + "'\n"
    res = Source(prog)
    res.raw = raw
    return res

def _escape_jed_str(s):
    out = []
    for c in s:
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        else: out.append(c)
    return ''.join(out)

def emit_jed(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '(@ "' + _escape_jed_str(left) + D + _escape_jed_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'es77029': ['es', 'Extensible shell with higher-order fragments, lexical let, lists, and pattern matching / QuickJS WASI'],
    'jed77029': ['jedlang', 'Terse Lisp-like language with sets, REDC/ARRY/FLTR/EACH, and CLSS / QuickJS WASI'],
}

wrap = {
    'es77029': emit_es,
    'jed77029': emit_jed,
}

tests = {
    'es77029': [
        (
            "let (prefix = 'hi') {\n"
            "  fn greet who { echo $prefix^'-'^$who }\n"
            "  for (x = a b) { greet $x }\n"
            "}\n",
            "hi-a\nhi-b\n",
        ),
        (
            "items = x y z\n"
            "if { ~ $#items 3 } {\n"
            "  switch y {\n"
            "    case a { echo wrong }\n"
            "    case * { echo ok^$#items }\n"
            "  }\n"
            "} { echo fail }\n",
            "ok3\n",
        ),
        (
            "apply { |a b| echo $b^':'^$a } one two\n"
            "catch { |tag msg| echo $tag^'='^$msg } {\n"
            "  throw err `{ echo -n boom }\n"
            "}\n",
            "two:one\nerr=boom\n",
        ),
    ],
    'jed77029': [
        (
            "(def sum REDC (+ e))\n"
            "(def count ARRY (+ X 1))\n"
            "(def dbl EACH (* X 2))\n"
            "(@ (sum (dbl (count 4 0))))\n",
            "20",
        ),
        (
            "(def low X (? (> X 0) 1 0))\n"
            "(def fib X (? (< X 3) (low X) (+ (fib (- X 1)) (fib (- X 2)))))\n"
            "(@ (fib 7))\n",
            "13",
        ),
        (
            '(def plant CLSS { X, Y })\n'
            '(def genus (_ 0 plant))\n'
            '(set tea (plant "Camellia" "Sinensis"))\n'
            '(set p1 {"healthy", 31})\n'
            '(set p2 {"unhealthy", 13})\n'
            '(set ps {p1, p2})\n'
            '(def healthy FLTR (= (_ 0 X) "healthy"))\n'
            '(@ (genus tea))\n'
            '(@ ":")\n'
            '(@ (. (healthy ps)))\n',
            "Camellia:1",
        ),
    ],
}

bad = {
    'es77029': "let (x = 1) { unknown_es_cmd $x }\n",
    'jed77029': "(+ 1 (undefined_fn 2))\n",
}

def register(reg):
    reg(
        'es77029',
        'qjs',
        ['--std', '--script', '/tools/exp77029a_es77029.js'],
        tests['es77029'],
        'github.com/wryun/es-shell',
    )
    reg(
        'jed77029',
        'qjs',
        ['--std', '--script', '/tools/exp77029a_jed77029.js'],
        tests['jed77029'],
        'github.com/incrediblesound/JedLang',
    )

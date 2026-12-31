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


def _escape_mal_str(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    assert raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = '(println "' + _escape_mal_str(left) + D + _escape_mal_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mal77006': [
        'mal',
        'Make a Lisp (mal), Clojure-inspired Lisp with macros, TCO, atoms, and try*/catch* / QuickJS WASI',
    ],
}

wrap = {'mal77006': emit}

tests = {
    'mal77006': [
        (
            '(def! sum-to (fn* [n acc]\n'
            '  (if (= n 0)\n'
            '    acc\n'
            '    (sum-to (- n 1) (+ acc n)))))\n'
            '(println (sum-to 100 0))\n',
            '5050\n',
        ),
        (
            '(defmacro! unless (fn* [pred a b]\n'
            '  `(if (not ~pred) ~a ~b)))\n'
            '(let* [nums (list 1 2 3 4)\n'
            '       doubled (map (fn* [x] (* x 2)) nums)]\n'
            '  (println (unless false (apply + doubled) 0)))\n',
            '20\n',
        ),
        (
            '(def! st (atom {:count 1}))\n'
            '(swap! st (fn* [m] (assoc m :count (+ (get m :count) 4))))\n'
            '(def! msg (try* (throw "boom") (catch* e (str "caught:" e))))\n'
            '(prn [(get @st :count) msg])\n',
            '[5 "caught:boom"]\n',
        ),
    ],
}

bad = {
    'mal77006': '(def! broken (+ 1 2\n',
}


def register(reg):
    reg(
        'mal77006',
        'qjs',
        ['--std', '--script', '/tools/exp77006a_mal77006.js'],
        tests['mal77006'],
        'github.com/kanaka/mal',
    )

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


def _escape_axl_str(s):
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


def emit_axolotl(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_axl_str(left) + D + _escape_axl_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


_SBJ_HEADER = ' =aA=Cc-Ca[=oA+a1=Cc-Ca]=ic     '
assert len(_SBJ_HEADER) == 32 and ord(_SBJ_HEADER[0]) == 32


def emit_silberjoder(raw):
    assert raw.count(D) == 1 and raw.isascii()
    prog = _SBJ_HEADER + raw
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'axolotl79021': [
        'axolotl',
        'Statically typed Lisp-like language (def, defun with typed params & brace blocks, variadic &, if, +i/+f, str, print) / QuickJS WASI',
    ],
    'silberjoder79021': [
        'Silberjoder',
        'Quintopia hybrid Self-modifying Brainfuck + Aubergine language (4 registers a/b/c/i, 3-char ops =+-:, dynamic tape brackets) / QuickJS WASI',
    ],
}

wrap = {
    'axolotl79021': emit_axolotl,
    'silberjoder79021': emit_silberjoder,
}

tests = {
    'axolotl79021': [
        (
            '(def name (str "hi, " "i am" " udit!"))\n'
            '(print (str name " nice to meet you"))\n'
            '(defun get-given-count [(argument-for-no-reason: int)] {\n'
            '  (+ argument-for-no-reason 1)\n'
            '})\n'
            '(def text1 "If I have ")\n'
            '(def text2 " apples to everyone, i\'ll be left with ")\n'
            '(defun arbitrary-function [(initial: int)] {\n'
            '  (print (str text1 (+ initial 2) " apples and I give " (get-given-count 2) text2 (/ (+ initial 2) (get-given-count 4)) " apples!"))\n'
            '  420\n'
            '})\n'
            '(defun variadic-example [(ability: string) &(more: string)] {\n'
            '  (print "Axolotl can also do " ability)\n'
            '  (print "Here are the remaining arguments: " more)\n'
            '})\n'
            '(print (arbitrary-function 37))\n'
            '(variadic-example "variadic functions!" "abcd" "efgh" "ijkl" "mnop")\n',
            'hi, i am udit! nice to meet you\n'
            'If I have 39 apples and I give 3 apples to everyone, i\'ll be left with 7.8 apples!\n'
            '420\n'
            'Axolotl can also do variadic functions!\n'
            'Here are the remaining arguments: ["abcd","efgh","ijkl","mnop"]\n',
        ),
        (
            '#| recursive typed factorial\n'
            '   with multiline comment |#\n'
            '(defun (factorial: int) [(num: int)] {\n'
            '  (if (== num 1) 1 (* num (factorial (- num 1)))) ; base & step\n'
            '})\n'
            '(print (factorial 5))\n',
            '120\n',
        ),
        (
            '(print (+i 2 4.95) " " (-i 2 4.95) " " (*i 2 4.95) " " (/i 2 4.95))\n'
            '(print (+ 2 4.95) " " (== 3 3) " " (!= 3 4) " " (< 2 5) " " (> 2 5))\n',
            '7 -3 10 0\n6.95 true true true false\n',
        ),
        (
            emit_axolotl('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'silberjoder79021': [
        (
            '-cc[.>]',
            '-cc[.>]',
        ),
        (
            '0>+++++++++[<++++++++>-]<+CA.',
            'x',
        ),
        (
            '0>+++[-+CA.-CA]',
            '210',
        ),
        (
            emit_silberjoder('=+-:[]<>,.aAbBcCi1\n__INSERT_TABLE__\nEND\n').replace(D, 'XYZ'),
            '=+-:[]<>,.aAbBcCi1\nXYZ\nEND\n',
        ),
    ],
}

bad = {
    'axolotl79021': '(defun (f: int) [(x: int)] { (+ x "bad") })\n(print (f 1))\n',
    'silberjoder79021': '[',
}


def register(reg):
    reg(
        'axolotl79021',
        'qjs',
        ['--std', '--script', '/tools/exp79021a_axolotl79021.js'],
        tests['axolotl79021'],
        'https://github.com/axolotl-lang/axolotl',
    )
    reg(
        'silberjoder79021',
        'qjs',
        ['--std', '--script', '/tools/exp79021a_silberjoder79021.js'],
        tests['silberjoder79021'],
        'https://esolangs.org/wiki/Silberjoder',
    )

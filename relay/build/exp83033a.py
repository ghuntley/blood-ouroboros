D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert res.count(D) == 1
    return res


def emit_nebbish(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '`' not in raw:
        prog = '"' + left + D + right + '`p\n'
    else:
        l_parts = left.split('`')
        r_parts = right.split('`')
        prefix = ''.join(('"' + p + '`p' if p else '') + '96L#p' for p in l_parts[:-1])
        suffix = ''.join('96L#p' + ('"' + p + '`p' if p else '') for p in r_parts[1:])
        prog = prefix + '"' + l_parts[-1] + D + r_parts[0] + '`p' + suffix + '\n'
    return _make_source(raw, prog, 'nebbish83033')


def emit_slsh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(pr "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'slsh83033')


wrap = {
    'nebbish83033': emit_nebbish,
    'slsh83033': emit_slsh,
}


# --- Positive controls & negative checks ---

_NEBBISH_CTRL_1 = '7X01[:}+ix=b];PN\n'

_NEBBISH_CTRL_2 = '123LI456LT+PN 106L#7-PN 9351LS2a:sP84*plPN\n'

_NEBBISH_CTRL_3 = '[[ij*P84*pj3=b]Ni3=b]25^fP84*p73%P84*p93>P39<PN\n'

_NEBBISH_CTRL_4 = '"alpha`Y"beta`y~c:p84*plPN\n'

_SLSH_CTRL_1 = """\
; Recursive factorial via recur tail call
(def fact
  (fn (n acc)
    (if (= n 0)
        acc
        (recur (- n 1) (* acc n)))))

(prn (fact 6 1))
"""

_SLSH_CTRL_2 = """\
; Lexical let, while loop, inc!/dec!, vectors, and str
(let [v (vec 1 2) i 3]
  (while (< i 5)
    (vec-push! v i)
    (inc! i))
  (let [top (vec-pop! v)
        sl (vec-slice v 1 3)]
    (prn (str v " " (vec->list sl) " " top))))
"""

_SLSH_CTRL_3 = """\
; Macros with back-quote/unquote/splice, cons pairs, xar!/xdr!, and eval
(def unless
  (macro (cond & body)
    `(if (not ~cond) (do ~@body))))

(let [cell (cons 1 (cons 2 nil))]
  (xar! cell 9)
  (xdr! cell (cons 99 nil))
  (unless (= 3 4)
    (pr (str "mutated " cell " " (eval '(+ 5 (* 4 6))) "\\n"))))
"""

_SLSH_CTRL_4 = """\
; call/cc, on-error/err, defer, dotimes, and type
(def res
  (on-error
    (fn (e) (str "caught:" e))
    (err "boom")))

(def cc-val
  (call/cc
    (fn (k)
      (k 42)
      99)))

(do
  (defer (pr " defer-ok"))
  (pr (str res " cc:" cc-val " "))
  (dotimes [i 3]
    (pr i)))
(prn "")
"""


SPECS = {
    'nebbish83033': (
        'nebbish',
        'Nebbish stack-based golfing language ("/` string/cmd mode, I/T intangibilize/tangibilize, vectorized ops, [/]/b/i/j loops, X/Y regs, p/P/N, #) / CPython WASI',
        'https://github.com/chunes3/nebbish',
        [
            (_NEBBISH_CTRL_1, '13\n'),
            (_NEBBISH_CTRL_2, '{5,7,9}\n99\n20 5\n'),
            (_NEBBISH_CTRL_3, '1 2 3 \n2 4 6 \n3 6 9 \n32 1 11\n'),
            (_NEBBISH_CTRL_4, 'alphabeta 9\n'),
        ],
        [
            '"unterminated\n',
            '10/P\n',
            '[12+@]\n',
        ],
    ),
    'slsh83033': (
        'sl-sh',
        'Simple Lisp Shell (Lisp-1 with def/set!/fn/macro/back-quote/let/while/recur/call/cc/defer/on-error/dotimes/pairs/vectors/pr/prn) / CPython WASI',
        'https://github.com/sl-sh-dev/sl-sh',
        [
            (_SLSH_CTRL_1, '720\n'),
            (_SLSH_CTRL_2, '[1 2 3] (2 3) 4\n'),
            (_SLSH_CTRL_3, 'mutated (9 99) 29\n'),
            (_SLSH_CTRL_4, 'caught:boom cc:42 012 defer-ok\n'),
        ],
        [
            '(prn (+ 1 2)\n',
            '(err "fatal")\n',
            '(prn undefined_symbol)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83033a.py', k], tests, ref)

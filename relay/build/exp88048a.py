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


def _escape_scheme_str(s):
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
            out.append('\\x%02x;' % o)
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


def emit_cedron(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(display "' + _escape_scheme_str(left) + D + _escape_scheme_str(right) + '")\n'
    return _make_source(raw, prog, 'cedron88048')


wrap = {
    'cedron88048': emit_cedron,
}


# --- Positive controls & negative checks ---

_CEDRON_CTRL_1 = """\
#!/usr/bin/env cedr
; Tail recursion, -> threading, let*, and top-level string result
(define (fact-tail n acc)
  (if (<= n 1)
      acc
      (fact-tail (- n 1) (* n acc))))

(let* ((items (list "cedron" "orbit"))
       (upper (-> items car string-upcase))
       (f6 (fact-tail 6 1)))
  (string-append upper ":" (number->string f6)))
"""

_CEDRON_CTRL_2 = """\
; Pure std modules, match, define-record-type, and syntax-rules macro
(import (std math) (std list) (std json) (std format))

(define-record-type <box> (make-box label val) box?
  (label box-label)
  (val box-val))

(define-syntax when-pos
  (syntax-rules ()
    ((when-pos x body ...)
     (if (> x 0) (begin body ...) #f))))

(define b (make-box "fib7" (fibonacci 7)))
(define j (json-parse "{\\"ok\\":true,\\"n\\":42}"))

(define desc
  (match (list (box-label b) (box-val b))
    ((list k v) (format "~a=~d" k v))
    (_ "none")))

(when-pos (json-get j "n")
  (display (format "~a ok=~a prime17=~a\\n" desc (json-get j "ok") (prime? 17))))
"""

_CEDRON_CTRL_3 = """\
; Cedron workflows (std/ai ai-run), s\"\"\"...\"\"\" data strings, and try/catch
(import (std ai) (std string))

(define payload s\"\"\"{"name":"Ada"}\"\"\")
(define total (ai-run "(= x (&) |(+ x 2)|)" "40"))
(define caught
  (try (raise "boom")
    (catch err (string-append "recovered:" err))))

(display (string-append "data=" payload " total=" total " " caught "\\n"))
"""

_CEDRON_CTRL_4 = """\
; Symbolic Orbit solver, call/cc, foldl, and hash checksums
(import (std fold) (std hash))

(define solved o[(-> x (+ 2) (* 3))]o[(<- 21)]o)
(define acc (foldl (lambda (x s) (+ (* x x) s)) 0 (list 1 2 3 4)))
(define escaped
  (call/cc
    (lambda (k)
      (for-each (lambda (n) (when (= n 7) (k (* n 6)))) (list 2 5 7 9))
      0)))

(display "orbit=")
(display solved)
(display " sumsq=")
(display acc)
(display " cc=")
(display escaped)
(display " crc=")
(display (crc32 "cedron"))
(newline)
"""


SPECS = {
    'cedron88048': (
        'cedron',
        'Cedron Scheme/AI-workflow/Orbit language (define/lambda/let*/match/define-record-type/syntax-rules, -> threading, s"..."/s"""...""" data strings, (= x (&) |...|) workflows & std/ai ai-run, o[...]o[(<- ...)]o Orbit symbolic solver, pure std/* modules, display/write & literal top-level strings) / CPython WASI',
        'https://github.com/fmzbl-studio/cedron',
        [
            (_CEDRON_CTRL_1, 'CEDRON:720\n'),
            (_CEDRON_CTRL_2, 'fib7=13 ok=#t prime17=#t\n'),
            (_CEDRON_CTRL_3, 'data={"name":"Ada"} total=42 recovered:boom\n'),
            (_CEDRON_CTRL_4, 'orbit=5 sumsq=30 cc=42 crc=3308176183\n'),
        ],
        [
            '(display "unterminated string)\n',
            '(display unknown_cedron_symbol)\n',
            'p"""Explain tail calls."""\n',
            '(import (std os))\n(display "sandboxed")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88048a.py', k], tests, ref)

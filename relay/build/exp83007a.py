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


def _escape_double(s):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and all(32 <= ord(c) < 127 for c in s)
    ):
        return s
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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


def emit_odyssey(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Odyssey wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'output "' + _escape_double(left) + D + _escape_double(right) + '"\n'
    return _make_source(raw, prog, 'odyssey83007')


def emit_elxlisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'prin1["' + _escape_double(left) + D + _escape_double(right) + '"]\n'
    return _make_source(raw, prog, 'elxlisp83007')


wrap = {
    'odyssey83007': emit_odyssey,
    'elxlisp83007': emit_elxlisp,
}


# --- Positive controls & negative checks ---

_ODYSSEY_FIZZBUZZ = """\
let counter be 1
while counter <= 16 do
    if counter modulus 15 is 0 do
        output "FizzBuzz"
    else
        if counter modulus 3 is 0 do
            output "Fizz"
        else
            if counter modulus 5 is 0 do
                output "Buzz"
            else
                output counter
            end
        end
    end
    let counter be counter plus 1
end
"""

_ODYSSEY_FIB = """\
let a be 0
let b be 1
let i be 0
while i < 8 do
    let nxt be a plus b
    let a be b
    let b be nxt
    let i be i plus 1
end
output a
"""

_ODYSSEY_ARITH = """\
let x be 7 times 6 minus 20 divided by 4
if x is 37 and x > 30 do
    output "ok=" plus x
else
    output "bad"
end
"""

_ELXLISP_RECLIST = """\
third[x] = car[cdr[cdr[x]]]
fact[n] = [eq[n; 0] -> 1; t -> times[n; fact[sub1[n]]]]
print[third[(10 20 30 40)]]
print[fact[6]]
print[append[(A B); reverse[(C D)]]]
"""

_ELXLISP_EVAL = """\
print[cons[A; B]]
print[eval[(cons x y); ((x . 1) (y . 2))]]
print[mapcar[lambda[(n); plus[times[n; n]; 1]]; (1 2 3 4)]]
"""

_ELXLISP_ARITH = """\
fib[n] = [eqlessp[n; 1] -> n; t -> plus[fib[sub1[n]]; fib[difference[n; 2]]]]
setq[res; fib[10]]
if[greaterp[res; 50]; prin1["fib10="]; prin1["bad"]]
print[res]
"""


SPECS = {
    'odyssey83007': (
        'odyssey',
        'English-like imperative language (let..be, while..do..end, if..do..else..end, modulus, plus, output) / CPython WASI',
        'https://github.com/ihavenonickname/odyssey',
        [
            (
                _ODYSSEY_FIZZBUZZ,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n16\n',
            ),
            (_ODYSSEY_FIB, '21\n'),
            (_ODYSSEY_ARITH, 'ok=37\n'),
            (
                emit_odyssey('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'),
                'a"b\\c\n\tOK\nZ\n',
            ),
        ],
        [
            'let x be 1\nif x is 1 do\noutput x\n',
            'output unknown_var\n',
            'let a be 10 modulus 0\noutput a\n',
            'output "unterminated\n',
        ],
    ),
    'elxlisp83007': (
        'Elxlisp',
        'Lisp 1.5 M-expression and S-expression language (fn[x;y], [p->e], defun, lambda, car/cdr/cons, prin1) / CPython WASI',
        'https://github.com/sasagawa888/Elxlisp',
        [
            (_ELXLISP_RECLIST, '30\n720\n(A B D C)\n'),
            (_ELXLISP_EVAL, '(A . B)\n(1 . 2)\n(2 5 10 17)\n'),
            (_ELXLISP_ARITH, 'fib10=55\n'),
            (
                emit_elxlisp('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'),
                'a"b\\c\n\tOK\nZ\n',
            ),
        ],
        [
            'car[(1 2]\n',
            'quotient[10; 0]\n',
            'prin1[unbound_sym]\n',
            'prin1["unterminated]\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83007a.py', k], tests, ref)

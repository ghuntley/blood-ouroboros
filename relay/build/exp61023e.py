import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_crl_princs(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append('(terpri)')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'(write-char {ord(part)})')
        else:
            out.append(f'(princ "{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    forms = _encode_crl_princs(a) + [f'(princ "{D}")'] + _encode_crl_princs(b)
    t = Source('(progn\n' + '\n'.join(forms) + ')\n')
    t.raw = raw
    return t


def _split_for_wrap(t):
    assert t.count(D) == 1
    a, b = t.split(D)
    i = 0
    while f'@@T{i}@@' in a or f'@@T{i}@@' in b:
        i += 1
    tag = f'@@T{i}@@'
    return tag, json.dumps(a + tag + b, ensure_ascii=True)


def js_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'std.out.puts({lit}.split({json.dumps(tag)}).join("{D}"));\n'


def py_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'print({lit}.replace({json.dumps(tag)}, "{D}"), end="")\n'


labels = {
    'crl61023': ['CRL', 'Carnegie Representation Language (schema/slot/demon Lisp) / QuickJS'],
}

wrap = {'crl61023': emit}

bad = [
    b'(princ (/ 1 0))',
    b'(get-value (quote missing) (quote slot))',
    b'(defschema incomplete (x 1)',
]

_TESTS = [
    (
        '(defschema signal (voltage 5) (active T))\n'
        '(defschema m68000-a23 (:is-a signal) (pin-number 52))\n'
        '(princ (get-value \'m68000-a23 \'pin-number))\n'
        '(princ "-")\n'
        '(princ (get-value \'m68000-a23 \'voltage))\n'
        '(terpri)\n',
        '52-5\n',
    ),
    (
        '(defschema gauge\n'
        '  (level 0 (:when-written (lambda (s sl v) (princ "SET:") (princ v) (terpri)))))\n'
        '(put-value \'gauge \'level 88)\n',
        'SET:88\n',
    ),
    (
        '(defun fib (n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))\n'
        '(princ (fib 7)) (terpri)\n',
        '13\n',
    ),
    (
        emit('CRL\n__INSERT_TABLE__\nOK\n').replace(D, 'SRL'),
        'CRL\nSRL\nOK\n',
    ),
]


def register(reg):
    reg(
        'crl61023',
        'qjs',
        ['--std', '--script', '/tools/exp61023e_crl61023.js'],
        _TESTS,
        'hopl.info/showlanguage.prx?exp=1387',
    )

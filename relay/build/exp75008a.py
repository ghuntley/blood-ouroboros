import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_arc(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'(pr "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw; s.k = 'arclang75008'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'arclang75008': ['Arc', 'Paul Graham & Robert Morris Arc Lisp (=, fn, mac, let, with, aif, zap, [...]) / Python'],
}

wrap = {
    'arclang75008': emit_arc,
}

tests = {
    'arclang75008': [
        (
            '(def sq (x) (* x x))\n'
            '(with (xs (list 1 2 3 4) ys (keep [> _ 1] (map sq xs)))\n'
            '  (prn (apply + ys)))\n',
            '29\n',
        ),
        (
            '(mac mywhen (test . body) `(if ,test (do ,@body)))\n'
            '(= n 20)\n'
            '(zap [+ _ 1] n)\n'
            '(mywhen (is n 21)\n'
            '  (aif (* n 2) (pr "AIF=" it)))\n',
            'AIF=42',
        ),
        (
            '(let xs (accum a (a 10) (a 20) (a 30))\n'
            '  (pr (len xs) ":" (car (rev xs))))\n',
            '3:30',
        ),
        (
            emit_arc('AR1\n"__INSERT_TABLE__"\\AR2\n').replace(D, 'a9X'),
            'AR1\n"a9X"\\AR2\n',
        ),
    ],
}

bad = {
    'arclang75008': '(pr unbound_arc_var)',  # unbound identifier error
}

refs = {
    'arclang75008': 'arclanguage.org',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp75008a.py', k], tests[k], refs[k])

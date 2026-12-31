"""exp69004a: Cish (from exp690/part04.csv)."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'cish69004': ['Cish', 'Strongly-typed multi-paradigm procedural/OO language (TheRealMichaelWang) with proc/thisproc, => lambdas, records, # arrays / CPython WASI'],
}

refs = {
    'cish69004': 'github.com/TheRealMichaelWang/Cish',
}

tests = {
    'cish69004': [
        (
            'record person {\n'
            '    int age = 10;\n'
            '}\n'
            'record student extends person {\n'
            '    int grade = 95;\n'
            '}\n'
            'proc main() {\n'
            '    student s = new student { grade = 99 };\n'
            '    println(to_str(s.age) + ":" + to_str(s.grade));\n'
            '}\n',
            '10:99\n',
        ),
        (
            'global readonly auto fib = proc (int n) return int {\n'
            '    if (n <= 1) { return n; }\n'
            '    return thisproc(n - 1) + thisproc(n - 2);\n'
            '};\n'
            'proc add2(int a, int b) => a + b;\n'
            'proc main() {\n'
            '    int x = 10h;\n'
            '    print(to_str(fib(7)) + ":" + to_str(add2(x, 4)));\n'
            '}\n',
            '13:20',
        ),
        (
            'proc main() {\n'
            '    array<int> xs = range(1, 10, 2);\n'
            '    int sum = 0;\n'
            '    int i = 0;\n'
            '    while (i < #xs) {\n'
            '        sum += xs[i];\n'
            '        i++;\n'
            '    }\n'
            '    println("len=" + to_str(#xs) + ";sum=" + to_str(sum));\n'
            '}\n',
            'len=5;sum=25\n',
        ),
    ],
}

bad = {
    'cish69004': [
        'int x = 3 + 4.5;',
        'readonly int k = 5;\nk = 9;',
        'proc main() { print(undef_sym); }',
    ],
}


def _make_source(raw, code, lang_key):
    s = Source(code)
    s.raw = raw
    s.k = lang_key
    return s


def _esc_c(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')


def _chunks(raw, size=16384):
    if not raw:
        return ['']
    return [raw[i : i + size] for i in range(0, len(raw), size)]


def emit_cish(raw):
    parts = ['proc main() {\n']
    for c in _chunks(raw):
        parts.append(f'    print("{_esc_c(c)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'cish69004')


wrap = {
    'cish69004': emit_cish,
}


def dyn(d, k=''):
    return d


def _split_chunks_js(s, n=4096):
    return [s[i : i + n] for i in range(0, len(s), n)] if s else ['']


def js_wrap(t):
    import json
    assert D in t
    if t == D:
        return 't'
    idx = t.index(D)
    pre, post = t[:idx], t[idx + len(D) :]
    pre_expr = '+'.join(json.dumps(c) for c in _split_chunks_js(pre))
    post_expr = '+'.join(json.dumps(c) for c in _split_chunks_js(post))
    return f'(({pre_expr})+t+({post_expr}))'


def py_wrap(t):
    assert D in t
    if t == D:
        return 't'
    idx = t.index(D)
    pre, post = t[:idx], t[idx + len(D) :]
    return f'({pre!r}+t+{post!r})'


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp69004a.py', k], tests[k], refs[k])

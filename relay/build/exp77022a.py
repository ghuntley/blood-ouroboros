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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        "rule emit:\n"
        "    run:\n"
        "        sys.stdout.write('"
        + _escape_py_str(left)
        + D
        + _escape_py_str(right)
        + "')\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'snakemake77022': [
        'snakemake',
        'Snakemake workflow DSL (rule DAG, wildcards, expand, input/output/params, shell/run) / CPython WASI',
    ],
}

wrap = {'snakemake77022': emit}

tests = {
    'snakemake77022': [
        (
            'SAMPLES = ["alpha", "beta"]\n'
            '\n'
            'rule all:\n'
            '    input:\n'
            '        expand("out/{s}.upper.txt", s=SAMPLES)\n'
            '    run:\n'
            '        res = []\n'
            '        for p in input:\n'
            '            with open(p, "r") as f:\n'
            '                res.append(f.read())\n'
            '        print(",".join(res))\n'
            '\n'
            'rule make_raw:\n'
            '    output:\n'
            '        temp("tmp/{s}.raw.txt")\n'
            '    run:\n'
            '        with open(output[0], "w") as f:\n'
            '            f.write(wildcards.s + ":" + str(len(wildcards.s)))\n'
            '\n'
            'rule to_upper:\n'
            '    input:\n'
            '        "tmp/{s}.raw.txt"\n'
            '    output:\n'
            '        "out/{s}.upper.txt"\n'
            '    run:\n'
            '        with open(input[0], "r") as fi, open(output[0], "w") as fo:\n'
            '            fo.write(fi.read().upper())\n',
            'ALPHA:5,BETA:4\n',
        ),
        (
            'rule report:\n'
            '    input:\n'
            '        "joined.txt"\n'
            '    run:\n'
            '        with open(input[0], "r") as f:\n'
            '            print(f.read(), end="")\n'
            '\n'
            'rule join_parts:\n'
            '    input:\n'
            '        a = "a.part",\n'
            '        b = "b.part"\n'
            '    output:\n'
            '        joined = "joined.txt"\n'
            '    shell:\n'
            '        "cat {input.a} {input.b} | tr a-z A-Z > {output.joined}"\n'
            '\n'
            'rule emit_a:\n'
            '    output:\n'
            '        "a.part"\n'
            '    shell:\n'
            '        "echo hello > {output}"\n'
            '\n'
            'rule emit_b:\n'
            '    output:\n'
            '        "b.part"\n'
            '    shell:\n'
            '        "echo world > {output}"\n',
            'HELLO\nWORLD\n',
        ),
        (
            'VALS = [3, 5, 7]\n'
            '\n'
            'rule summary:\n'
            '    input:\n'
            '        expand("sq/{n}.val", n=VALS)\n'
            '    run:\n'
            '        total = 0\n'
            '        for p in input:\n'
            '            lines = shell("cat " + p, iterable=True)\n'
            '            total += int(lines[0])\n'
            '        print(f"sum={total}")\n'
            '\n'
            'rule square:\n'
            '    output:\n'
            '        protected("sq/{n}.val")\n'
            '    params:\n'
            '        k = 2\n'
            '    run:\n'
            '        x = int(wildcards.n)\n'
            '        with open(output[0], "w") as f:\n'
            '            f.write(str(x * x + params.k) + "\\n")\n',
            'sum=89\n',
        ),
    ],
}

bad = {
    'snakemake77022': 'x = 1 + 2\nprint(x)\n',
}


def register(reg):
    reg(
        'snakemake77022',
        'python',
        ['-B', '/tools/exp77022a.py', 'snakemake77022'],
        tests['snakemake77022'],
        'https://pldb.io/concepts/snakemake.html',
    )

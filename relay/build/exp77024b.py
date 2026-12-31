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
        "print('" + _escape_py_str(left) + "', end='')\n"
        "print('" + D + "', end='')\n"
        "print('" + _escape_py_str(right) + "', end='')\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'seq77024': [
        'Seq',
        "Pythonic bioinformatics language (s'...' DNA literals, ~s revcomp, Kmer[N], .kmers/.split, @par) / Python WASI",
    ],
}

wrap = {'seq77024': emit}

tests = {
    'seq77024': [
        (
            "def fib(n: int):\n"
            "    a, b = 0, 1\n"
            "    while a < n:\n"
            "        print(a, end=' ')\n"
            "        a, b = b, a + b\n"
            "    print()\n"
            "fib(50)\n",
            '0 1 1 2 3 5 8 13 21 34 \n',
        ),
        (
            "from bio import *\n"
            "s = s'ACGTACGT'\n"
            "print(s[2:5])\n"
            "print(~s)\n"
            "kmer = Kmer[4](s)\n"
            "print(kmer)\n"
            "for sub in s.split(3, step=2):\n"
            "    print(sub[-1])\n"
            "    for k2 in sub.kmers(step=1, k=2):\n"
            "        print(~k2)\n",
            'GTA\nACGTACGT\nACGT\nG\nGT\nCG\nA\nAC\nTA\nG\nGT\nCG\n',
        ),
        (
            "def is_prime(n: int) -> bool:\n"
            "    factors = 0\n"
            "    for i in range(2, n):\n"
            "        if n % i == 0:\n"
            "            factors += 1\n"
            "    return factors == 0\n"
            "total = 0\n"
            "@par(schedule='dynamic', chunk_size=100, num_threads=16)\n"
            "for i in range(2, 30):\n"
            "    if is_prime(i):\n"
            "        total += 1\n"
            "print(total)\n",
            '10\n',
        ),
    ],
}

bad = {
    'seq77024': "from bio import *\ns = s'ACXZ'\nprint(s)\n",
}


def register(reg):
    reg(
        'seq77024',
        'python',
        ['-B', '/tools/exp77024b.py', 'seq77024'],
        tests['seq77024'],
        'https://github.com/seq-lang/seq',
    )

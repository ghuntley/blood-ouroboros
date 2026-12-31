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


def _escape_nova(s):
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


def emit_novapl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NOVA_PL print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'entryp Main main\n'
        'program Main {\n'
        '    function main() {\n'
        '        print("' + _escape_nova(left) + D + _escape_nova(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'novapl87047')


wrap = {
    'novapl87047': emit_novapl,
}


# --- Positive controls & negative checks ---

_NOVAPL_CTRL_1 = """\
// Variables, arithmetic, string + int concatenation, comparisons, and if/else
entryp Main main

program Main {
    function main() {
        set int x = 10;
        set int y = 3;
        set str name = "NOVA";
        print("Hello, " + name + "!");
        print("arith=" + (x + y) + "," + (x - y) + "," + (x * y) + "," + (x / y) + "," + (x % y));
        if (x > 5 && !(y == 0)) {
            print("cmp=ok");
        } else {
            print("cmp=bad");
        }
    }
}
"""

_NOVAPL_CTRL_2 = """\
/* Functions, intret, strret, recursion, and while loops */
entryp App start

program App {
    function greet(str target) {
        print("hi:" + target);
    }

    function intret fact(int n) {
        if (n <= 1) {
            ret 1;
        }
        ret n * fact(n - 1);
    }

    function strret tag(int k) {
        ret "val=" + k;
    }

    function start() {
        greet("world");
        set int i = 1;
        set int sum = 0;
        while (i <= 5) {
            sum = sum + i;
            i = i + 1;
        }
        print(tag(fact(5)) + " sum=" + sum);
    }
}
"""

_NOVAPL_CTRL_3 = """\
// Arrays, logical ||, and program-level variables
entryp Calc run

program Calc {
    set int scale = 4;

    function run() {
        set int numbers[5];
        set int idx = 0;
        while (idx < 5) {
            numbers[idx] = (idx + 1) * scale;
            idx = idx + 1;
        }
        if (numbers[0] == 99 || numbers[3] == 16) {
            print("arr=" + numbers[0] + ":" + numbers[2] + ":" + numbers[4]);
        } else {
            print("fail");
        }
    }
}
"""

_NOVAPL_CTRL_4 = """\
// Virtual file operations: file.open, file.write, file.read, file.close
entryp IoMain main

program IoMain {
    function main() {
        set file f = file.open("test.txt");
        file.write(f, "Hello from ");
        file.write(f, "NOVA!");
        set str content = file.read(f);
        print(content);
        file.close(f);
    }
}
"""


SPECS = {
    'novapl87047': (
        'NOVA_PL',
        'NOVA 1.1 imperative/compiled-to-C language (entryp, program, function/intret/strret/ret, set int/str/file & arrays, if/else, while, arithmetic/string+int/comparison/logical ops, print/file ops, // & /* */ comments) / CPython WASI',
        'https://github.com/florianpeter874-wq/NOVA_PL',
        [
            (_NOVAPL_CTRL_1, 'Hello, NOVA!\narith=13,7,30,3,1\ncmp=ok\n'),
            (_NOVAPL_CTRL_2, 'hi:world\nval=120 sum=15\n'),
            (_NOVAPL_CTRL_3, 'arr=4:12:20\n'),
            (_NOVAPL_CTRL_4, 'Hello from NOVA!\n'),
        ],
        [
            'program Main { function main() { print("no entryp"); } }\n',
            'entryp Main main\nprogram Main { function main() { print(undeclared); } }\n',
            'entryp Main main\nprogram Main { function main() { set int x = 10 / 0; print(x); } }\n',
            'entryp Main main\nprogram Main { function main() { set int a[2]; print(a[5]); } }\n',
            'entryp Main main\nprogram Main { function main() { print("unterminated); } }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87047a.py', k], tests, ref)

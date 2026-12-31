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


def emit_byteflow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'int main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'byteflow85006')


def emit_faxal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    else:
        left, right = raw.split(D)
        prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '", end = "")\n'
    return _make_source(raw, prog, 'faxal85006')


def emit_runt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('runt wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" say\n'
    return _make_source(raw, prog, 'runt85006')


wrap = {
    'byteflow85006': emit_byteflow,
    'faxal85006': emit_faxal,
    'runt85006': emit_runt,
}


# --- Positive controls & negative checks ---

_BYTEFLOW_CTRL_1 = """\
// Basic types, loops, conditionals, and printing
int main() {
    int sum = 0;
    bool flag = true;
    char sep = ':';
    for (int i = 1; i <= 5; i++) {
        if (i % 2 == 0) {
            sum += i * 10;
        } else {
            sum += i;
        }
    }
    int k = 3;
    while (k > 0) {
        if (flag) {
            print("k=");
            printint(k);
            printchar(sep);
        }
        k--;
    }
    printint(sum);
    print("\\n");
    return 0;
}
"""

_BYTEFLOW_CTRL_2 = """\
/* Recursive factorial and void helper function */
int fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

void show(int a, int b) {
    print("fact=");
    printint(a);
    print(",diff=");
    printint(a - b);
    print("\\n");
}

int main() {
    show(fact(6), fact(4));
    return 0;
}
"""

_BYTEFLOW_CTRL_3 = """\
// Arrays, switch-case, and bitwise operations
int main() {
    int arr[4] = {3, 6, 9, 12};
    int acc = 0;
    for (int i = 0; i < 4; i++) {
        switch (i) {
            case 0:
                acc |= arr[i];
                break;
            case 1:
                acc ^= (arr[i] << 2);
                break;
            case 2:
                acc += (arr[i] & 5);
                break;
            default:
                acc += (arr[i] >> 1);
                break;
        }
    }
    printint(acc);
    print("\\n");
    return 0;
}
"""

_BYTEFLOW_CTRL_4 = """\
// Global state, continue, and character arithmetic
int g_total = 100;
int g_vals[] = {5, 10, 15, 20};

void add_filtered() {
    for (int i = 0; i < 4; i++) {
        if (g_vals[i] == 10) {
            continue;
        }
        g_total += g_vals[i];
    }
}

int main() {
    add_filtered();
    char ch = 'A';
    printchar(ch + 2);
    print(":");
    printint(g_total);
    print("\\n");
    return 0;
}
"""

_FAXAL_CTRL_1 = """\
# Ranges, f-strings, lists, and conditionals
let total = 0
let items = []
for i in 0..10 by 2 {
    if i == 4 {
        continue
    }
    total += i
    push(items, i * 3)
}
print(f"total={total},items={items}")
"""

_FAXAL_CTRL_2 = """\
// Arrow functions, named/default params, pipes, nullish ??, and safe access ?.
fn scale(x, factor = 2, bias = 1) -> num {
    return x * factor + bias
}

let dbl = fn(n) => n * 2
let rec = {"meta": nil}
let fallback = rec?.meta?.tag ?? "none"
let out = 5 |> dbl() |> scale(factor = 3)
print(f"{fallback}:{out}")
"""

_FAXAL_CTRL_3 = """\
// Classes with inheritance, super.init, to_str, and try/catch
class Base {
    init(name) {
        self.name = name
    }
    to_str() {
        return f"Base({self.name})"
    }
}

class Box extends Base {
    init(name, val) {
        super.init(name)
        self.val = val
    }
    to_str() {
        return f"{self.name}={self.val}"
    }
}

let b = Box("alpha", 42)
let msg = ""
try {
    throw "oops"
} catch err {
    msg = f"caught:{err}"
}
print(f"{to_str(b)}|{msg}")
"""

_FAXAL_CTRL_4 = """\
// Coroutines (yield / resume / for-in) and closures
fn make_counter(start) {
    let n = start
    return fn() {
        n += 1
        return n
    }
}

fn gen_seq(limit) {
    let i = 0
    while i < limit {
        i += 1
        if i == 2 {
            continue
        }
        yield i * 10
    }
}

let c = make_counter(10)
let vals = []
for v in gen_seq(4) {
    push(vals, v)
}
print(f"c={c()},{c()}|gen={vals}")
"""

_RUNT_CTRL_1 = """\
"hello world!" say
1 3 + p
3 2 - p
12345 54321 * p
"""

_RUNT_CTRL_2 = """\
rec
: pow dup * ;
: quad pow pow ;
stop
5 pow p
3 quad p
"""

_RUNT_CTRL_3 = """\
10 4 / p
2 9 swap - p
rec : foo "runt is cool!" say ; stop
foo
"""

_RUNT_CTRL_4 = """\
rec
: double dup + ;
: triple dup dup + + ;
stop
7 double triple p
"done" p
"""


SPECS = {
    'byteflow85006': (
        'byteflow-compiler',
        'ByteFlow C-like language targeting Brainfuck-inspired infinite tape (int/bool/char/void, arrays, functions, if/while/for/switch) / CPython WASI',
        'https://github.com/N3trunneR404/byteflow-compiler',
        [
            (_BYTEFLOW_CTRL_1, 'k=3:k=2:k=1:69\n'),
            (_BYTEFLOW_CTRL_2, 'fact=720,diff=696\n'),
            (_BYTEFLOW_CTRL_3, '34\n'),
            (_BYTEFLOW_CTRL_4, 'C:140\n'),
        ],
        [
            'int helper() { return 1; }\n',
            'int main() { printint(missing); return 0; }\n',
            'int main() { int x = ; return 0; }\n',
        ],
    ),
    'faxal85006': (
        'faxal',
        'Faxal scripting language with compiler & bytecode VM (f-strings, ranges, fn/=>, named args, |>, ??, ?., classes, try/catch, yield) / CPython WASI',
        'https://github.com/arkdyl/faxal',
        [
            (_FAXAL_CTRL_1, 'total=16,items=[0, 6, 18, 24]\n'),
            (_FAXAL_CTRL_2, 'none:31\n'),
            (_FAXAL_CTRL_3, 'alpha=42|caught:oops\n'),
            (_FAXAL_CTRL_4, 'c=11,12|gen=[10, 30, 40]\n'),
        ],
        [
            'throw "uncaught"\n',
            'print(missing_var)\n',
            'fn bad( { }\n',
        ],
    ),
    'runt85006': (
        'runt',
        'Runt Forth-inspired stack-based language and VM (float + - * /, dup, swap, rec/: ... ;/stop words, string literals, say, p) / CPython WASI',
        'https://github.com/MuvikLabs/runt',
        [
            (_RUNT_CTRL_1, 'hello world!\n4\n1\n6.70593e+08\n'),
            (_RUNT_CTRL_2, '25\n81\n'),
            (_RUNT_CTRL_3, '2.5\n7\nrunt is cool!\n'),
            (_RUNT_CTRL_4, '42\ndone\n'),
        ],
        [
            'unknown_word\n',
            '+\n',
            'rec : broken 1 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85006a.py', k], tests, ref)

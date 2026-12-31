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


def _escape_aegis_str(s):
    out = []
    for c in s:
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
        elif c == '\0':
            out.append('\\0')
        else:
            o = ord(c)
            if o < 32 or o >= 127:
                raise ValueError(f'Unsupported control/non-ASCII char {o!r} in Aegis string literal')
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


def emit_aegis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '\0' not in left and '\0' not in right:
        prog = (
            'fn _start(){let s="'
            + _escape_aegis_str(left)
            + D
            + _escape_aegis_str(right)
            + '";let p=s;while *p{p=p+1;}syscall(1,1,s,(p as u64)-(s as u64));}'
        )
    else:
        prog = (
            'fn _start(){'
            + (f'syscall(1,1,"{_escape_aegis_str(left)}",{len(left)});' if left else '')
            + f'let m="{D}";let p=m;while *p{{p=p+1;}}syscall(1,1,m,(p as u64)-(m as u64));'
            + (f'syscall(1,1,"{_escape_aegis_str(right)}",{len(right)});' if right else '')
            + '}'
        )
    return _make_source(raw, prog, 'aegis83049')


wrap = {
    'aegis83049': emit_aegis,
}


# --- Positive controls & negative checks ---

_AEGIS_CTRL_1 = """\
// Functions, u8 wrapping at 256, widening to u64, and recursive decimal output
fn add(a: u64, b: u64) -> u64 {
    return a + b;
}

fn put_u64(n: u64) {
    if n >= 10 {
        put_u64(n / 10);
    }
    let ch: u8 = ((n % 10) + 48) as u8;
    syscall(1, 1, &ch, 1);
}

fn _start() {
    let z = add(10, 32);
    let b: u8 = 250;
    b = b + 10;
    let wide: u64 = b + 100;
    syscall(1, 1, "add=", 4);
    put_u64(z);
    syscall(1, 1, ",u8=", 4);
    put_u64(b);
    syscall(1, 1, ",wide=", 6);
    put_u64(wide);
    syscall(1, 1, "\\n", 1);
}
"""

_AEGIS_CTRL_2 = """\
/* Recursive Fibonacci and iterative GCD with if / else if / else */
fn fib(n: u64) -> u64 {
    if n == 0 {
        return 0;
    } else if n == 1 {
        return 1;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

fn gcd(a: u64, b: u64) -> u64 {
    while b != 0 {
        let t = a % b;
        a = b;
        b = t;
    }
    return a;
}

fn put_u64(n: u64) {
    if n >= 10 {
        put_u64(n / 10);
    }
    let c = ((n % 10) + 48) as u8;
    syscall(1, 1, &c, 1);
}

fn _start() {
    syscall(1, 1, "fib9=", 5);
    put_u64(fib(9));
    syscall(1, 1, ",gcd=", 5);
    put_u64(gcd(84, 30));
    syscall(1, 1, "\\n", 1);
}
"""

_AEGIS_CTRL_3 = """\
// Pointers, dereference assignment, pointer casts, bitwise ops, unary -, and block shadowing
fn put_u64(n: u64) {
    if n >= 10 {
        put_u64(n / 10);
    }
    let c = ((n % 10) + 48) as u8;
    syscall(1, 1, &c, 1);
}

fn _start() {
    let val: u64 = 510;
    let p: *u64 = &val;
    *p = *p + 5;
    let pb: *u8 = p as *u8;
    let lo: u8 = *pb;
    let hi: u8 = *(pb + 1);

    let bits: u64 = ((3 << 4) | 5) ^ (15 & 6);
    let neg_sum: u64 = -3 + 10;

    let k = 10;
    if k > 5 {
        let k = 77;
        syscall(1, 1, "in=", 3);
        put_u64(k);
    }
    syscall(1, 1, ",out=", 5);
    put_u64(k);
    syscall(1, 1, ",lo=", 4);
    put_u64(lo);
    syscall(1, 1, ",hi=", 4);
    put_u64(hi);
    syscall(1, 1, ",bits=", 6);
    put_u64(bits);
    syscall(1, 1, ",neg=", 5);
    put_u64(neg_sum);
    syscall(1, 1, "\\n", 1);
}
"""

_AEGIS_CTRL_4 = """\
// String escapes, pointer-scan print helper, and explicit syscall(60, 0, 0, 0)
fn prints(s: *u8) {
    let p = s;
    while *p != 0 {
        p = p + 1;
    }
    syscall(1, 1, s, (p as u64) - (s as u64));
}

fn _start() {
    prints("\\"ok\\"\\tline1\\n\\\\done\\\\\\n");
    syscall(60, 0, 0, 0);
}
"""


SPECS = {
    'aegis83049': (
        'aegis-lang',
        'Experimental typed systems language (u64/u8/*T/void, fn, let, if/else, while, pointers, casts, syscalls) / QuickJS WASI',
        'https://github.com/ValkyrieSentinel/aegis-lang',
        [
            (_AEGIS_CTRL_1, 'add=42,u8=4,wide=104\n'),
            (_AEGIS_CTRL_2, 'fib9=34,gcd=6\n'),
            (_AEGIS_CTRL_3, 'in=77,out=10,lo=3,hi=2,bits=51,neg=7\n'),
            (_AEGIS_CTRL_4, '"ok"\tline1\n\\done\\\n'),
        ],
        [
            'fn _start() { let b: u8 = 256; }\n',
            'fn _start() { let x: u64 = 1; let b: u8 = x; }\n',
            'fn _start() { let x = 1 }\n',
            'fn _start() { let x = 5; let y = *x; }\n',
            'fn _start() { let s = "line1\nline2"; }\n',
            'fn _start() { syscall(60, 42, 0, 0); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', '/tools/exp83049a_aegis83049.js'], tests, ref)

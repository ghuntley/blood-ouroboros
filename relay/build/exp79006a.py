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
    return (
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


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def _escape_umay_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    assert raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("'
        + _escape_umay_str(left)
        + '" + r"""'
        + D
        + '""" + "'
        + _escape_umay_str(right)
        + '")\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'umay79006': [
        'umay',
        'UMAY systems language (fn =, default/named args, requires/ensures, Option/Result, ??, chained comparisons, |>, r"""...""") / QuickJS WASI',
    ],
}

wrap = {'umay79006': emit}

tests = {
    'umay79006': [
        (
            'fn connect(host: &str, port: i64 = 5432, tls: bool = true) -> i64\n'
            '    requires { 0 < port < 65536 }\n'
            '    = port\n\n'
            'fn main() {\n'
            '    let port = connect("localhost", tls = false)\n'
            '    let maybe_name: Option<&str> = Some("Umay")\n'
            '    let name = maybe_name ?? "world"\n\n'
            '    if port in 1..=65535 {\n'
            '        print("Hello, {name} on :{port}")\n'
            '    }\n'
            '}\n',
            'Hello, Umay on :5432\n',
        ),
        (
            'fn inc(x: i64) -> i64 = x + 1\n'
            'fn mul(a, b: i64) -> i64 = a * b\n\n'
            'fn pair(n: i64) -> (i64, i64) = (n, n |> inc |> mul(3))\n\n'
            'fn main() {\n'
            '    let (a, b) = pair(4)\n'
            '    let ok = 0 <= a < b && b in 10..20\n'
            '    print("{a}:{b}:{ok}")\n'
            '}\n',
            '4:15:true\n',
        ),
        (
            'fn safe_div(a, b: i64) -> Result<i64, &str>\n'
            '    ensures { true }\n'
            '{\n'
            '    if b == 0 {\n'
            '        return Err("zero")\n'
            '    }\n'
            '    return Ok(a / b)\n'
            '}\n\n'
            'fn extract(x: i64) -> i64 {\n'
            '    let Ok(v) = safe_div(42, x) else {\n'
            '        return -1\n'
            '    }\n'
            '    return v\n'
            '}\n\n'
            'fn main() {\n'
            '    let mut i = 0\n'
            '    let mut sum = 0\n'
            '    while i < 4 {\n'
            '        sum = sum + i\n'
            '        i = i + 1\n'
            '    }\n'
            '    print("{extract(6)},{extract(0)},{sum}")\n'
            '}\n',
            '7,-1,6\n',
        ),
        (
            'fn step(n: i64) -> Option<i64> {\n'
            '    if n > 0 {\n'
            '        return Some(n - 1)\n'
            '    }\n'
            '    return None\n'
            '}\n\n'
            'fn main() {\n'
            '    let raw = r"""{a}\\n"""\n'
            '    let mut cur = Some(3)\n'
            '    let mut cnt = 0\n'
            '    while let Some(v) = cur {\n'
            '        cnt = cnt + v\n'
            '        cur = step(v)\n'
            '    }\n'
            '    print(raw + "={cnt}")\n'
            '}\n',
            '{a}\\n=6\n',
        ),
    ],
}

bad = {
    'umay79006': (
        'fn connect(host: &str, port: i64 = 5432) -> i64\n'
        '    requires { 0 < port < 65536 }\n'
        '    = port\n\n'
        'fn main() {\n'
        '    print(connect("localhost", 70000))\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'umay79006',
        'qjs',
        ['--std', '--script', '/tools/exp79006a_umay79006.js'],
        tests['umay79006'],
        'https://github.com/umaylang/umay',
    )

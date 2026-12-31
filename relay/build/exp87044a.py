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


def _escape_balance(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif c == '\r':
            out.append('\\r')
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


def emit_balance(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Balance out.writeln wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'entry(out: cap Stdout @delegate) {\n'
        '    await out.writeln("' + _escape_balance(left) + D + _escape_balance(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'balance87044')


wrap = {
    'balance87044': emit_balance,
}


# --- Positive controls & negative checks ---

_BALANCE_CTRL_1 = """\
// Functions, closures, list map/fold, and implicit entry return
fn double(x: Int) -> Int {
    x * 2
}

entry() {
    let items = [1, 2, 3, 4, 5]
    let doubled = items.map(|x| { double(x) })
    let sum = doubled.fold(0, |acc, x| { acc + x })
    sum
}
"""

_BALANCE_CTRL_2 = """\
// Result error handling, pattern matching, and recursion
fn divide(a: Int, b: Int) -> Result {
    match b {
        0 => return err("division by zero")
        _ => return ok(a / b)
    }
}

fn fact(n: Int) -> Int {
    match n {
        0 => 1
        1 => 1
        _ => n * fact(n - 1)
    }
}

entry(out: cap Stdout @delegate) {
    let r1 = divide(42, 6)
    let r2 = divide(10, 0)
    let v1 = match r1 {
        Ok(v) => v
        Err(e) => -1
    }
    let v2 = match r2 {
        Ok(v) => v
        Err(e) => e
    }
    await out.writeln(v1)
    await out.writeln(v2)
    await out.writeln(fact(5))
}
"""

_BALANCE_CTRL_3 = """\
// Ports, capabilities, services, KeyValueStore settlement, and user substrates
port KV {
    put(key: String, value: String) -> String [command]
    get(key: String) -> String? [query, visible(put_committed)]
}

service MainKV provides KV {
    publish as "kv/main"
    component store = spawn KeyValueStore("kv/store")

    command put(key: String, value: String) -> String
        via store.put(key, value)
        settle store.put_committed by ack.key

    query get(key: String) -> String?
        via store.get(key)
}

substrate Counter {
    state {
        let mut count: Int = 0
    }

    op increment(amount: Int) -> Int {
        count = count + amount
        emit count_incremented { count: count, amount: amount }
        return count
    }

    op get_count() -> Int {
        return count
    }

    emits { count_incremented }
}

entry(out: cap Stdout @delegate) {
    let kv = resolve KV["kv/main"]
    await kv.put("name", "Balance")
    await out.writeln(await kv.get("name"))
    await out.writeln(await kv.get("missing"))
    await out.writeln(Counter.increment(7))
    await out.writeln(Counter.increment(5))
    await out.writeln(Counter.get_count())
}
"""

_BALANCE_CTRL_4 = """\
/* Pure string expression evaluation */
"Hello, World!"
"""


SPECS = {
    'balance87044': (
        'balance',
        'Balance CSP capability-based distributed systems language (fn/closures, map/fold, Result/match, port/service/resolve/await, substrate state/emit, entry cap Stdout) / CPython WASI',
        'https://github.com/QuilibriumNetwork/balance',
        [
            (_BALANCE_CTRL_1, '30\n'),
            (_BALANCE_CTRL_2, '7\ndivision by zero\n120\n'),
            (_BALANCE_CTRL_3, 'Balance\nnone\n7\n12\n12\n'),
            (_BALANCE_CTRL_4, 'Hello, World!\n'),
        ],
        [
            'entry(out: cap Stdout @delegate) { await out.writeln(undefined_var) }\n',
            'entry() { let x = 5; x = 6; x }\n',
            'port P { f() -> String [query] }\nentry() { let h = resolve P["missing/svc"]; h }\n',
            'entry(out: cap Stdout @delegate) { await out.writeln("unterminated) }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87044a.py', k], tests, ref)

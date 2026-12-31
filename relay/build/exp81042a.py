import json

D = '__INSERT_TABLE__'
K = 'verum81042'


class Source(str):
    pass


def _esc(s):
    if not s:
        return s
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s:
        if all(32 <= ord(c) < 127 for c in s):
            return s
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def emit_verum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'fn main() {{\n    print("{_esc(left)}{D}{_esc(right)}");\n}}\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@VERUM_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'let enc = "";\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const c = d.charCodeAt(i);\n'
        '  if (c === 92) enc += "\\\\\\\\";\n'
        '  else if (c === 34) enc += "\\\\\\"";\n'
        '  else if (c === 10) enc += "\\\\n";\n'
        '  else if (c === 13) enc += "\\\\r";\n'
        '  else if (c === 9) enc += "\\\\t";\n'
        '  else if (c < 32 || c >= 127) enc += "\\\\x" + c.toString(16).padStart(2, "0");\n'
        '  else {\n'
        '    let j = i + 1;\n'
        '    while (j < d.length) {\n'
        '      const cc = d.charCodeAt(j);\n'
        '      if (cc === 92 || cc === 34 || cc === 10 || cc === 13 || cc === 9 || cc < 32 || cc >= 127) break;\n'
        '      j++;\n'
        '    }\n'
        '    enc += d.slice(i, j);\n'
        '    i = j - 1;\n'
        '  }\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "def _esc(s):\n"
        "    if '\\\\' not in s and '\"' not in s and '\\n' not in s and '\\r' not in s and '\\t' not in s and all(32 <= ord(c) < 127 for c in s):\n"
        "        return s\n"
        "    out = []\n"
        "    for ch in s:\n"
        "        o = ord(ch)\n"
        "        if ch == '\\\\': out.append('\\\\\\\\')\n"
        "        elif ch == '\"': out.append('\\\\\"')\n"
        "        elif ch == '\\n': out.append('\\\\n')\n"
        "        elif ch == '\\r': out.append('\\\\r')\n"
        "        elif ch == '\\t': out.append('\\\\t')\n"
        "        elif o < 32 or o >= 127: out.append(f'\\\\x{o:02x}')\n"
        "        else: out.append(ch)\n"
        "    return ''.join(out)\n"
        f"print({body!r}.replace({slot!r}, _esc(d)), end='')\n"
    )


labels = {
    K: ['verum', 'Statically-typed systems/verification language (type records/variants, context/provide/using DI, requires/ensures contracts, match, f-strings, print) / QuickJS'],
}

wrap = {K: emit_verum}

bad = {
    K: [
        'fn helper() { print("no main"); }\n',
        'fn bad_req(x: Int) -> Int requires x > 0 { x }\nfn main() { bad_req(-1); }\n',
        'type A is { n: Int { >= 0 } };\nfn main() { let a = A { n: -5 }; }\n',
    ]
}


def register(reg):
    t1 = (
        'type Account is { owner: Text, balance: Int { >= 0 } };\n'
        'type TransferError is | NonPositiveAmount | InsufficientFunds { available: Int, requested: Int };\n'
        'public context AuditLog { fn record(entry: Text); }\n'
        'fn compute_debit(balance: Int, amount: Int) -> Int\n'
        '    requires amount > 0\n'
        '    requires balance >= amount\n'
        '    ensures result == balance - amount && result >= 0\n'
        '{\n'
        '    balance - amount\n'
        '}\n'
        'fn debit(acct: Account, amount: Int) -> Result<Int, TransferError>\n'
        '    using [AuditLog]\n'
        '{\n'
        '    if amount <= 0 { return Result.Err(TransferError.NonPositiveAmount); }\n'
        '    if amount > acct.balance {\n'
        '        return Result.Err(TransferError.InsufficientFunds { available: acct.balance, requested: amount });\n'
        '    }\n'
        '    let next = compute_debit(acct.balance, amount);\n'
        '    acct.balance = next;\n'
        '    AuditLog.record(f"{acct.owner}: -{amount} -> {next}");\n'
        '    Result.Ok(next)\n'
        '}\n'
        'type StdoutAudit is {};\n'
        'implement StdoutAudit {\n'
        '    public fn record(&self, entry: Text) { print(f"[audit] {entry}\\n"); }\n'
        '}\n'
        'fn main() {\n'
        '    provide AuditLog = StdoutAudit {};\n'
        '    let mut acct = Account { owner: "treasury", balance: 1000 };\n'
        '    match debit(acct, 250) {\n'
        '        Result.Ok(next) => assert_eq(next, 750),\n'
        '        Result.Err(_) => panic("unexpected"),\n'
        '    }\n'
        '    assert(debit(acct, 900) is Result.Err(TransferError.InsufficientFunds { .. }));\n'
        '    print(f"balance={acct.balance}\\n");\n'
        '}\n'
    )
    t2 = (
        'fn fib(n: Int) -> Int requires n >= 0 ensures result >= 0 {\n'
        '    if n < 2 { return n; }\n'
        '    fib(n - 1) + fib(n - 2)\n'
        '}\n'
        'fn main() {\n'
        '    let mut i = 0;\n'
        '    while i < 7 {\n'
        '        print(f"{fib(i)} ");\n'
        '        i = i + 1;\n'
        '    }\n'
        '    print("\\n");\n'
        '}\n'
    )
    t3 = (
        'fn classify(x: Int) -> Text {\n'
        '    match x {\n'
        '        0 => "zero",\n'
        '        1 => "one",\n'
        '        _ => "many",\n'
        '    }\n'
        '}\n'
        'fn main() {\n'
        '    print(f"{classify(0)}:{classify(1)}:{classify(9)}\\n");\n'
        '}\n'
    )
    tests = [
        (t1, '[audit] treasury: -250 -> 750\nbalance=750\n'),
        (t2, '0 1 1 2 3 5 8 \n'),
        (t3, 'zero:one:many\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81042a_verum.js'], tests, 'https://github.com/verum-lang/verum')

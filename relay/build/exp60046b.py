D = '__INSERT_TABLE__'
KEY = 'starmod60046'
NAME = '*MOD'
REF = 'ieeexplore.ieee.org/document/1702783'


class Source(str):
    pass


def _esc_dq(s):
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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['MODULE Emit;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  writestring("' + _esc_dq(ch) + '");\n')
    parts.append('  writestring("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  writestring("' + _esc_dq(ch) + '");\n')
    parts.append('END Emit.\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = KEY
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


labels = {
    KEY: [NAME, 'Distributed Modula (*MOD): network/processor/interface modules, ports, regions and processes / CPython WASI'],
}
wrap = {KEY: emit}
bad = {
    KEY: [
        'PROCESSOR MODULE A; VAR secret: INTEGER; BEGIN secret := 7 END A.\n'
        'PROCESSOR MODULE B; IMPORT A; BEGIN writeint(A.secret) END B.\n',
        'MODULE Broken; BEGIN writeint(1) END WrongName.\n',
        'MODULE Unterminated; BEGIN writestring("hi")\n',
    ]
}
tests = [
    (
        '(* Distributed *MOD network with processor modules, export, port and processes *)\n'
        'NETWORK MODULE DistDemo = (ClientNode, ServerNode);\n'
        '  PROCESSOR MODULE ServerNode;\n'
        '    EXPORT ReqPort;\n'
        '    PORT ReqPort(val: INTEGER);\n'
        '    PROCESS Server;\n'
        '      VAR x: INTEGER;\n'
        '    BEGIN\n'
        '      ACCEPT ReqPort(x) DO\n'
        '        writeln("ACK:", x * 2)\n'
        '      END\n'
        '    END Server;\n'
        '  END ServerNode;\n'
        '  PROCESSOR MODULE ClientNode;\n'
        '    FROM ServerNode IMPORT ReqPort;\n'
        '    PROCESS Client;\n'
        '    BEGIN\n'
        '      SEND ReqPort(21)\n'
        '    END Client;\n'
        '  END ClientNode;\n'
        'END DistDemo.\n',
        'ACK:42\n',
    ),
    (
        'INTERFACE MODULE Sync;\n'
        '  EXPORT Chan, Done;\n'
        '  PORT Chan(n: INTEGER);\n'
        '  VAR total, Done: INTEGER;\n'
        '  PROCESS Producer;\n'
        '    VAR i: INTEGER;\n'
        '  BEGIN\n'
        '    FOR i := 1 TO 4 DO\n'
        '      SEND Chan(i * 10)\n'
        '    END;\n'
        '    Done := 1\n'
        '  END Producer;\n'
        '  PROCESS Consumer;\n'
        '    VAR k, v: INTEGER;\n'
        '  BEGIN\n'
        '    total := 0;\n'
        '    FOR k := 1 TO 4 DO\n'
        '      RECEIVE Chan(v);\n'
        '      total := total + v\n'
        '    END;\n'
        '    AWAIT(Done = 1);\n'
        '    write("SUM=", total)\n'
        '  END Consumer;\n'
        'END Sync.\n',
        'SUM=100',
    ),
    (
        'MODULE Alg;\n'
        '  VAR a: ARRAY [1..5] OF INTEGER;\n'
        '  PROCEDURE gcd(x, y: INTEGER): INTEGER;\n'
        '  BEGIN\n'
        '    IF y = 0 THEN RETURN x ELSE RETURN gcd(y, x MOD y) END\n'
        '  END gcd;\n'
        '  VAR i: INTEGER;\n'
        'BEGIN\n'
        '  FOR i := 1 TO 5 DO a[i] := i * 6 END;\n'
        '  writeint(gcd(a[5], a[3]))\n'
        'END Alg.\n',
        '6',
    ),
    (
        emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\nd\nZ',
    ),
]


def register(reg):
    reg(KEY, 'python', ['-B', '/tools/exp60046b.py', KEY], tests, REF)

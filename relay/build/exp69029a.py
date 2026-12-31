import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape_st(s):
    out = []
    for ch in s:
        if ch == '$':
            out.append('$$')
        elif ch == "'":
            out.append("$'")
        elif ch == '\n':
            out.append('$N')
        elif ch == '\r':
            out.append('$R')
        elif ch == '\t':
            out.append('$T')
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append('$%02X' % ord(ch))
        else:
            out.append(ch)
    return ''.join(out)

def _escape_cstr(s):
    out = []
    for ch in s:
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
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append('\\x%02x' % ord(ch))
        else:
            out.append(ch)
    return ''.join(out)

def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ once'

def _emit_st(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source(
        "PROGRAM Main\n"
        "WRITE('" + _escape_st(left) + D + _escape_st(right) + "');\n"
        "END_PROGRAM\n"
    )
    res.raw = raw
    res.k = 'st69029'
    return res

def _emit_quorum(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('Console:Write("' + _escape_cstr(left) + D + _escape_cstr(right) + '")\n')
    res.raw = raw
    res.k = 'quorum69029'
    return res

wrap = {
    'st69029': _emit_st,
    'quorum69029': _emit_quorum,
}

def _pick_tag(s):
    idx = 0
    while True:
        tag = f'@@TBL{idx}@@'
        if tag not in s:
            return tag
        idx += 1

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(d));"
    )

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    return (
        f"d={D!r}\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},d),end='')\n"
    )

labels = {
    'st69029': ['Structured Text', 'IEC 61131-3 Structured Text PLC language (PROGRAM/VAR/CASE/FOR) / QuickJS WASI'],
    'quorum69029': ['Quorum', 'Evidence-oriented OOP language (class/action/repeat times/not=/output) / CPython WASI'],
}

_SPECS = {
    'st69029': (
        'qjs',
        ['--std', '--script', '/tools/exp69029a_st69029.js'],
        'en.wikipedia.org/wiki/Structured_Text',
        [
            (
                'FUNCTION Fact : INT\n'
                'VAR_INPUT n : INT; END_VAR\n'
                'IF n <= 1 THEN Fact := 1; ELSE Fact := n * Fact(n - 1); END_IF;\n'
                'END_FUNCTION\n'
                'PROGRAM Main\n'
                'VAR s : INT := 0; i : INT; END_VAR\n'
                'FOR i := 1 TO 4 DO s := s + i; END_FOR;\n'
                "WRITELN(Fact(5), ':', s);\n"
                'END_PROGRAM\n',
                '120:10\n',
            ),
            (
                'PROGRAM Main\n'
                'VAR mode : INT := 2; out : INT := 0; END_VAR\n'
                'CASE mode OF\n'
                '  1: out := 10;\n'
                '  2, 3: out := 42;\n'
                '  ELSE out := 99;\n'
                'END_CASE;\n'
                'WRITE(out);\n'
                'END_PROGRAM\n',
                '42',
            ),
            (
                'PROGRAM Main\n'
                'VAR x : INT := 10; END_VAR\n'
                'REPEAT x := x - 3; UNTIL x < 3 END_REPEAT;\n'
                "WRITELN(CONCAT('X=', 'ok'), ':', x);\n"
                'END_PROGRAM\n',
                'X=ok:1\n',
            ),
        ],
    ),
    'quorum69029': (
        'python',
        ['-B', '/tools/exp69029a.py', 'quorum69029'],
        'rosettacode.org/wiki/Category:Quorum',
        [
            (
                'class Main\n'
                '    action Add(integer a, integer b) returns integer\n'
                '        return a + b\n'
                '    end\n'
                '    action Main\n'
                '        integer sum = 0\n'
                '        integer i = 1\n'
                '        repeat 5 times\n'
                '            sum = Add(sum, i)\n'
                '            i = i + 1\n'
                '        end\n'
                '        output "sum=" + sum\n'
                '    end\n'
                'end\n',
                'sum=15\n',
            ),
            (
                'integer x = 7\n'
                'if x not= 7\n'
                '    output "bad"\n'
                'elseif x = 7 and not false\n'
                '    Console:Write("mod=" + (17 mod 5))\n'
                'end\n',
                'mod=2',
            ),
            (
                'integer n = 3\n'
                'repeat while n > 0\n'
                '    Console:Write(n)\n'
                '    n = n - 1\n'
                'end\n',
                '321',
            ),
        ],
    ),
}

bad = {
    'st69029': 'PROGRAM Main\nVAR x : INT := 1; END_VAR\nx := x / 0;\nEND_PROGRAM\n',
    'quorum69029': 'if true\n    output "missing end"\n',
}

def register(reg):
    for k, (vm, args, ref, tests) in _SPECS.items():
        reg(k, vm, args, tests, ref)

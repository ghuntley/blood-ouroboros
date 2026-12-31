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


def _escape_bytec(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = []
    if left:
        lines.append('PRINTSTR ' + _escape_bytec(left))
    lines.append('PRINTSTR ' + D)
    if right:
        lines.append('PRINTSTR ' + _escape_bytec(right))
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'bytec77035': [
        'ByteC',
        'ByteC 64-bit register/stack/variable virtual assembly (a-e/ZS, MOV/ADD..MOD, CMP/JMP/JIT/JIF, PUSH/POP/STACK_SIZE, INT/VAR_GET/VAR_PUT, CALL/ARG/RET, PR, PRINTSTR) / QuickJS WASI',
    ],
}

wrap = {'bytec77035': emit}

tests = {
    'bytec77035': [
        (
            '; Variables and 64-bit arithmetic\n'
            'INT score 10\n'
            'VAR_GET score a\n'
            'PR a\n'
            'MOV b 25\n'
            'VAR_PUT score b\n'
            'VAR_GET score a\n'
            'ADD a 15\n'
            'MUL a 2\n'
            'SUB a 10\n'
            'DIV a 5\n'
            'MOD a 9\n'
            'NEG a\n'
            'PR a\n',
            '10\n-5\n',
        ),
        (
            '; Loop and conditional jump\n'
            'MOV a 1\n'
            'MOV b 5\n'
            'loop:\n'
            'CMP b <= 1\n'
            'JIT done\n'
            'MUL a b\n'
            'DEC b\n'
            'JMP loop\n'
            'done:\n'
            'PRINTSTR 5! = \n'
            'PR a\n',
            '5! = 120\n',
        ),
        (
            '; Stack operations and function call\n'
            'PUSH 10\n'
            'PUSH 20\n'
            'STACK_SIZE c\n'
            'PR c\n'
            'CALL sum_two 14 28\n'
            'PR a\n'
            'POP d\n'
            'POP e\n'
            'ADD d e\n'
            'PR d\n'
            'JMP end\n'
            'FUNC sum_two\n'
            'ARG a 0\n'
            'ARG b 1\n'
            'ADD a b\n'
            'RET a\n'
            'end:\n'
            'PRINTSTR ok\\n\n',
            '2\n42\n30\nok\n',
        ),
        (
            '; Recursive CALL and 64-bit signed arithmetic\n'
            'CALL fact 6\n'
            'PR a\n'
            'MOV b 9223372036854775800\n'
            'ADD b 7\n'
            'PR b\n'
            'JMP done\n'
            'FUNC fact\n'
            'ARG a 0\n'
            'CMP a <= 1\n'
            'JIF recurse\n'
            'MOV a 1\n'
            'RET a\n'
            'recurse:\n'
            'PUSH a\n'
            'DEC a\n'
            'CALL fact a\n'
            'POP b\n'
            'MUL a b\n'
            'RET a\n'
            'done:\n',
            '720\n9223372036854775807\n',
        ),
    ],
}

bad = {
    'bytec77035': 'MOV ZS 1\n',
}


def register(reg):
    reg(
        'bytec77035',
        'qjs',
        ['--std', '--script', '/tools/exp77035a_bytec77035.js'],
        tests['bytec77035'],
        'https://github.com/ByteCompilier/ByteC',
    )

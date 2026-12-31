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


def _escape_deemon_str(s):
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


def emit_deemon(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('print "' + _escape_deemon_str(left) + '",;')
    parts.append('print r"' + D + '",;')
    if right:
        parts.append('print "' + _escape_deemon_str(right) + '",;')
    prog = '\n'.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def _bf_emit_bytes(s, cur=0):
    out = []
    for ch in s:
        target = ord(ch) & 255
        diff = (target - cur) % 256
        if diff <= 128:
            out.append('+' * diff)
        else:
            out.append('-' * (256 - diff))
        out.append('.')
        cur = target
    return ''.join(out), cur


def emit_smbfsharp(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    left_code, left_cur = _bf_emit_bytes(left, 0)
    clear_left = '[-]' if left_cur != 0 else ''
    right_code, _ = _bf_emit_bytes(right, 0)
    bootstrap = ' [-]' + left_code + clear_left + '>[>]>[.[-]>]' + right_code
    prog = bootstrap + '\x00' + D
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'deemon79046': [
        'deemon',
        'Deemon v200+ C-inspired scripting language with Python-like runtime (print, local/final, function defaults/kwargs, lambdas, pack, sequences, exec) / CPython WASI',
    ],
    'smbfsharp79046': [
        'Self-modifying Brainfuck Sharp',
        'Self-modifying Brainfuck# (unified code/data tape with ip=0, p=0, +-<>[],., tape self-modification) / QuickJS WASI',
    ],
}

wrap = {
    'deemon79046': emit_deemon,
    'smbfsharp79046': emit_smbfsharp,
}

tests = {
    'deemon79046': [
        (
            'import * from deemon;\n'
            'function greet(a, b = 10, c?) {\n'
            '    if (c is bound) return a + ":" + string(b) + ":" + c;\n'
            '    return a + ":" + string(b);\n'
            '}\n'
            'print greet("hi", c: "ok");\n'
            'print greet pack "yo";\n',
            'hi:10:ok\nyo:10\n',
        ),
        (
            'import * from deemon;\n'
            'local x = ({ local y = 10; y + 20; });\n'
            'local s = for (local e: { 0, 1, 2, 3 }) if (e % 2 == 1) e * 10;\n'
            'local a = { 1, 2 };\n'
            'local b = { a..., 3, 4 };\n'
            'print x, s.sum(), #b, 2 ** 10;\n',
            '30 40 4 1024\n',
        ),
        (
            'import * from deemon;\n'
            'local words = { "Pear", "apple", "Banana" };\n'
            'words.sort(key: e -> e.casefold());\n'
            'local fn = exec("(a, b) -> a + b");\n'
            'print ",".join(words), fn(10, 20), r"a\\nb";\n',
            'apple,Banana,Pear 30 a\\nb\n',
        ),
    ],
    'smbfsharp79046': [
        (
            'Hello World!\n----------[++++++++++.>----------]++++++++++',
            'Hello World!',
        ),
        (
            '[.>]SMBF#!',
            '[.>]SMBF#!',
        ),
        (
            'AB+.>++.',
            'BD',
        ),
    ],
}

bad = {
    'deemon79046': 'import * from deemon;\nlocal x;\nprint x;\n',
    'smbfsharp79046': '<',
}


def register(reg):
    reg(
        'deemon79046',
        'python',
        ['-B', '/tools/exp79046a.py', 'deemon79046'],
        tests['deemon79046'],
        'github.com/GrieferAtWork/deemon',
    )
    reg(
        'smbfsharp79046',
        'qjs',
        ['--std', '--script', '/tools/exp79046a_smbfsharp79046.js'],
        tests['smbfsharp79046'],
        'esolangs.org/wiki/Self-modifying_Brainfuck_Sharp',
    )

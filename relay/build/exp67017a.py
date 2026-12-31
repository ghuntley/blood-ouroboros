import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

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

def _emit_viuavm(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ once'
    left, right = raw.split(D)
    res = Source(
        '.function: main/0\n'
        '    text %0 local "' + _escape_cstr(left) + D + _escape_cstr(right) + '"\n'
        '    echo %0 local\n'
        '    izero %0 local\n'
        '    return\n'
        '.end\n'
    )
    res.raw = raw
    res.k = 'viuavm67017'
    return res

wrap = {
    'viuavm67017': _emit_viuavm,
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
    'viuavm67017': ['Viua VM assembly', 'Register-based actor/process VM assembly language / QuickJS WASI'],
}

_SPECS = {
    'viuavm67017': (
        'qjs',
        ['--std', '--script', '/tools/exp67017a_viuavm67017.js'],
        'rosettacode.org/wiki/Category:Viua_VM_assembly',
        [
            (
                '.function: worker/2\n'
                '    iadd %0 local %0 parameters %1 parameters\n'
                '    return\n'
                '.end\n\n'
                '.function: main/0\n'
                '    istore %1 local 19\n'
                '    istore %2 local 23\n'
                '    frame %2\n'
                '    param %0 %1 local\n'
                '    param %1 %2 local\n'
                '    process %3 local worker/2\n'
                '    join %4 local %3 local\n'
                '    print %4 local\n'
                '    izero %0 local\n'
                '    return\n'
                '.end\n',
                '42\n',
            ),
            (
                '.function: main/0\n'
                '    istore %1 local 1\n'
                '    istore %2 local 0\n'
                '    istore %3 local 5\n'
                '    istore %4 local 1\n'
                '.mark: loop\n'
                '    ilte %5 local %1 local %3 local\n'
                '    if %5 local body done\n'
                '.mark: body\n'
                '    iadd %2 local %2 local %1 local\n'
                '    iadd %1 local %1 local %4 local\n'
                '    jump loop\n'
                '.mark: done\n'
                '    print %2 local\n'
                '    izero %0 local\n'
                '    return\n'
                '.end\n',
                '15\n',
            ),
            (
                '.function: main/0\n'
                '    text %1 local "Viua"\n'
                '    text %2 local ":OK"\n'
                '    textconcat %3 local %1 local %2 local\n'
                '    echo %3 local\n'
                '    izero %0 local\n'
                '    return\n'
                '.end\n',
                'Viua:OK',
            ),
        ],
    ),
}

bad = {
    'viuavm67017': '.function: main/0\n    print %9 local\n    return\n.end\n',
}

def register(reg):
    for k, (vm, args, ref, tests) in _SPECS.items():
        reg(k, vm, args, tests, ref)

"""Builder module for Wave 810 Lane 23 (exp81023b): RunFormula."""
import json

D = '__INSERT_TABLE__'
K = 'runformula81023'


class Source(str):
    pass


def _build_lut():
    lut = [None] * 128
    for o in range(128):
        ch = chr(o)
        if ch == "'":
            lut[o] = "''"
        elif o < 32 or o == 127:
            lut[o] = f"'&#{o}&'"
        else:
            lut[o] = ch
    return lut


_LUT = _build_lut()
_TRANS = {o: _LUT[o] for o in range(128)}


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return d.translate(_TRANS)


def emit_runformula(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f"'{dyn(left)}{D}{dyn(right)}'\n"
    res = Source(prog)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@RF_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    before, after = body.split(slot)
    lut_json = json.dumps(_LUT)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const lut = {lut_json};\n'
        f'std.out.puts({json.dumps(before)});\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  parts.push(lut[d.charCodeAt(i)]);\n'
        '  if (parts.length >= 65536) { std.out.puts(parts.join("")); parts.length = 0; }\n'
        '}\n'
        'if (parts.length) std.out.puts(parts.join(""));\n'
        f'std.out.puts({json.dumps(after)});\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    trans_json = json.dumps({str(o): _LUT[o] for o in range(128)})
    return (
        "d = '__INSERT_TABLE__'\n"
        f'_tr = {{int(k): v for k, v in {trans_json}.items()}}\n'
        'enc = d.translate(_tr)\n'
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: [
        'RunFormula',
        'Unit-aware math/physics scripting engine (decimal/hex/bin/sci numbers, backtick SI units, & concat, #n ASCII chars, user funcs, if/for/repeat) / QuickJS',
    ],
}

wrap = {K: emit_runformula}

bad = {
    K: [
        '1 / 0\n',
        'unknown_var + 1\n',
        "g = 9.8`m` + 5`s`\n",
        "'unterminated string\n",
        'abort()\n',
    ],
}


def register(reg):
    tests = [
        (
            "g = 9.8`N/kg`, t = 5, g * t`s` ** 2 / 2\n",
            '122.5 m',
        ),
        (
            "acc = 0, for(i, 1, 5, acc = acc + i * i), 'sum=' & acc & #10\n",
            'sum=55\n',
        ),
        (
            "define sq(x) = x * x, if($0F == 15 and %101 == 5, sq(6) + 6, 0)\n",
            '42',
        ),
        (
            "x = 1, s = '', repeat(s = s & chr(64 + x), (x = x + 1) > 4), s\n",
            'ABCD',
        ),
    ]
    reg(
        K,
        'qjs',
        ['--std', '--script', '/tools/exp81023b_runformula.js'],
        tests,
        'https://github.com/runnfla/RunFormula',
    )

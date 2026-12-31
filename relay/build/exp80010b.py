import json

D = '__INSERT_TABLE__'
K = 'wudge80010'


class Source(str):
    pass


_ALPH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+-'
_TOK = [
    ('`' + _ALPH[b]) if b < 64 else ('~' + _ALPH[b - 64])
    for b in range(128)
]
_ORDER = [b for b in range(128) if b not in (10, 96, 126)] + [96, 126]
_REPLACE_SPEC = ','.join(f'[{_TOK[b]}/{chr(b)}]' for b in _ORDER)
_NEEDED_BYTES = [9, 13] + list(range(32, 127))
_FAST_ORDER = [b for b in _NEEDED_BYTES if b not in (96, 126)] + [96, 126]
_FAST_REPLACE_SPEC = ','.join(f'[{_TOK[b]}/{chr(b)}]' for b in _FAST_ORDER)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii() and '\n' not in d
    tok = _TOK
    return ''.join(tok[ord(c)] for c in d)


def emit_wudge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n'), 'Wudge print emits trailing newline; raw must end with LF'
    body_lines = raw[:-1].split('\n')
    out_lines = []
    # Check if any non-standard control chars exist in raw
    use_full = any((ord(c) < 32 and c not in '\n\t\r') or ord(c) >= 127 for c in raw)
    spec = _REPLACE_SPEC if use_full else _FAST_REPLACE_SPEC
    for idx, ln in enumerate(body_lines):
        var = f'v{idx}'
        if D in ln:
            left, right = ln.split(D)
            enc_val = dyn(left) + D + dyn(right)
        else:
            enc_val = dyn(ln)
        out_lines.append(f'set {var} {{{enc_val}}}')
        if enc_val or D in ln:
            out_lines.append(f'replace {var} {spec} to {var}')
        out_lines.append(f'print {var}')
    text = '\n'.join(out_lines) + '\n'
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@WUDGE_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_TOK)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const lut = {lut_json};\n'
        'const parts = new Array(d.length);\n'
        'for (let i = 0; i < d.length; i++) parts[i] = lut[d.charCodeAt(i)];\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_TOK)
    return (
        "d = '__INSERT_TABLE__'\n"
        f'lut = {lut_json}\n'
        "enc = ''.join(lut[ord(c)] for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['Wudge', 'Six-command string-editing esolang (set, ask, jump, print, replace [a/b] to c, if found do) using 2.0x dyn table / CPython WASI'],
}

wrap = {K: emit_wudge}

bad = {
    K: [
        'jump 99\n',
        'print missing_var\n',
        'unknowncmd a b\n',
    ]
}


def register(reg):
    tests = [
        (
            'set a {Hello, world!}\n'
            'print a\n',
            'Hello, world!\n',
        ),
        (
            'set roman {**************}\n'
            'replace roman [*/I],[IIIII/V],[IIII/IV],[VV/X],[VIV/IX],[XXXXX/L],[XXXX/XL],[LL/C],[LXL/XC],[CCCCC/D],[CCCC/CD],[DD/M],[DCD/CM] to roman\n'
            'print roman\n',
            'XIV\n',
        ),
        (
            'set s {aaaa}\n'
            'if s found [aa] do 3\n'
            'print s\n'
            'replace s [aa/a] to s\n'
            'jump 2\n'
            'print s\n',
            'aaaa\naa\na\n',
        ),
    ]
    reg(K, 'python', ['-B', '/tools/exp80010.py', K], tests, 'https://esolangs.org/wiki/Wudge')

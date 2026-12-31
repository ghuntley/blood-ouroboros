import json

D = '__INSERT_TABLE__'
K = 'freelanguage80002'


class Source(str):
    pass


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    cur = 0
    out = []
    for c in d:
        b = ord(c)
        if b == cur:
            out.append('outc')
        else:
            out.append(f'+{b - cur}+outc')
            cur = b
    return ''.join(out)


def emit_freelanguage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + '!1!' + D + '!1!' + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@FL_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'let cur = 0;\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const b = d.charCodeAt(i);\n'
        '  if (b === cur) {\n'
        '    parts.push("outc");\n'
        '  } else {\n'
        '    parts.push("+" + (b - cur) + "+outc");\n'
        '    cur = b;\n'
        '  }\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        'cur = 0\n'
        'parts = []\n'
        'for c in d:\n'
        '    b = ord(c)\n'
        '    if b == cur:\n'
        "        parts.append('outc')\n"
        '    else:\n'
        "        parts.append(f'+{b - cur}+outc')\n"
        '        cur = b\n'
        f"print({body!r}.replace({slot!r}, ''.join(parts)), end='')\n"
    )


labels = {
    K: [
        'Freelanguage',
        'Unbounded-cell numeric/Unicode tape language (+[num]+, ![num]!, outc/outn/inc/inn, (!0)/(=0)/[!0]/[=0]) / QuickJS',
    ],
}

wrap = {K: emit_freelanguage}

bad = {
    K: [
        '+72+badcmd',
        '(!0){+1+',
        '+abc+outc',
    ]
}


def register(reg):
    tests = [
        (
            '+72+outc+29+outc+7+outcoutc+3+outc+-67+outc+-12+outc'
            '+55+outc+24+outc+3+outc+-6+outc+-8+outc+-67+outc',
            'Hello, World!',
        ),
        (
            '+83+outc+-22+outc+-61+'
            '!1!+5+(!0){!1!+3+!-1!+-1+}!1!outn'
            '!1![=0]{+44+outc}[!0]{+-44+}(=0){+10+outc}'
            '!1!+2.5+outn',
            'S=15,\n2.5',
        ),
        (
            '!1!+32+!-1!+5+(!0){outn+-1+[!0]{!1!outc!-1!}}+10+outc',
            '5 4 3 2 1\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80002a_freelanguage80002.js'], tests, 'https://esolangs.org/wiki/Freelanguage')

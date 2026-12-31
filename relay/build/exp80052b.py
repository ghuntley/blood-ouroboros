import json

D = '__INSERT_TABLE__'
K = 'folat80052'


class Source(str):
    pass


_HEADER = (
    'set 000 045\n'
    'set 001 092\n'
    'set 002 013\n'
    'set 003 009\n'
)
_FOOTER = 'ext 000 fal\n'


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    out = []
    buf = []
    n = len(d)
    i = 0
    while i < n:
        c = d[i]
        o = ord(c)
        if 32 <= o < 127 and c not in ('-', '\\'):
            buf.append(c)
            if len(buf) == 6:
                s = ''.join(buf)
                out.append(f'out {s[:3]} {s[3:]}\n')
                buf.clear()
        else:
            if buf:
                while len(buf) < 6:
                    buf.append('-')
                s = ''.join(buf)
                out.append(f'out {s[:3]} {s[3:]}\n')
                buf.clear()
            if c == '\n':
                cnt = 1
                while i + 1 < n and d[i + 1] == '\n' and cnt < 6:
                    i += 1
                    cnt += 1
                s = '\\' * cnt + '-' * (6 - cnt)
                out.append(f'out {s[:3]} {s[3:]}\n')
            elif c == '-':
                out.append('msl 000 001\n')
            elif c == '\\':
                out.append('msl 001 002\n')
            elif c == '\r':
                out.append('msl 002 003\n')
            elif c == '\t':
                out.append('msl 003 004\n')
            else:
                raise ValueError(f'unsupported byte {o} in Folat table')
        i += 1
    if buf:
        while len(buf) < 6:
            buf.append('-')
        s = ''.join(buf)
        out.append(f'out {s[:3]} {s[3:]}\n')
    return ''.join(out)


def emit_folat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _HEADER + dyn(left) + D + dyn(right) + _FOOTER
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@FOLAT_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        "const out = [];\n"
        "let buf = '';\n"
        "for (let i = 0; i < d.length; i++) {\n"
        "  const c = d[i], o = d.charCodeAt(i);\n"
        "  if (o >= 32 && o < 127 && c !== '-' && c !== '\\\\') {\n"
        "    buf += c;\n"
        "    if (buf.length === 6) { out.push('out ' + buf.slice(0, 3) + ' ' + buf.slice(3) + '\\n'); buf = ''; }\n"
        "  } else {\n"
        "    if (buf.length > 0) {\n"
        "      while (buf.length < 6) buf += '-';\n"
        "      out.push('out ' + buf.slice(0, 3) + ' ' + buf.slice(3) + '\\n'); buf = '';\n"
        "    }\n"
        "    if (c === '\\n') {\n"
        "      let cnt = 1;\n"
        "      while (i + 1 < d.length && d[i + 1] === '\\n' && cnt < 6) { i++; cnt++; }\n"
        "      const s = '\\\\'.repeat(cnt) + '-'.repeat(6 - cnt);\n"
        "      out.push('out ' + s.slice(0, 3) + ' ' + s.slice(3) + '\\n');\n"
        "    } else if (c === '-') out.push('msl 000 001\\n');\n"
        "    else if (c === '\\\\') out.push('msl 001 002\\n');\n"
        "    else if (c === '\\r') out.push('msl 002 003\\n');\n"
        "    else if (c === '\\t') out.push('msl 003 004\\n');\n"
        "  }\n"
        "}\n"
        "if (buf.length > 0) {\n"
        "  while (buf.length < 6) buf += '-';\n"
        "  out.push('out ' + buf.slice(0, 3) + ' ' + buf.slice(3) + '\\n');\n"
        "}\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(out.join('')));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "out = []\n"
        "buf = []\n"
        "n = len(d)\n"
        "i = 0\n"
        "while i < n:\n"
        "    c = d[i]\n"
        "    o = ord(c)\n"
        "    if 32 <= o < 127 and c not in ('-', '\\\\'):\n"
        "        buf.append(c)\n"
        "        if len(buf) == 6:\n"
        "            s = ''.join(buf)\n"
        "            out.append(f'out {s[:3]} {s[3:]}\\n')\n"
        "            buf.clear()\n"
        "    else:\n"
        "        if buf:\n"
        "            while len(buf) < 6:\n"
        "                buf.append('-')\n"
        "            s = ''.join(buf)\n"
        "            out.append(f'out {s[:3]} {s[3:]}\\n')\n"
        "            buf.clear()\n"
        "        if c == '\\n':\n"
        "            cnt = 1\n"
        "            while i + 1 < n and d[i + 1] == '\\n' and cnt < 6:\n"
        "                i += 1; cnt += 1\n"
        "            s = '\\\\' * cnt + '-' * (6 - cnt)\n"
        "            out.append(f'out {s[:3]} {s[3:]}\\n')\n"
        "        elif c == '-': out.append('msl 000 001\\n')\n"
        "        elif c == '\\\\': out.append('msl 001 002\\n')\n"
        "        elif c == '\\r': out.append('msl 002 003\\n')\n"
        "        elif c == '\\t': out.append('msl 003 004\\n')\n"
        "    i += 1\n"
        "if buf:\n"
        "    while len(buf) < 6:\n"
        "        buf.append('-')\n"
        "    s = ''.join(buf)\n"
        "    out.append(f'out {s[:3]} {s[3:]}\\n')\n"
        f"print({body!r}.replace({slot!r}, ''.join(out)), end='')\n"
    )


labels = {
    K: ['Folat', 'Fixed-width 11-char FSM assembly (mem[256], flg, add/sub/mul/div/mod, cmp/jwc/jmp, out/msl/ext) / QuickJS'],
}

wrap = {K: emit_folat}

bad = {
    K: [
        'out hi\n',
        'jmp nope--\n',
        'div 000 000\n',
    ]
}


def register(reg):
    tests = [
        (
            'out Hel lo-\n'
            'out -Wo rld\n'
            'out !-- ---\n'
            'ext 000 tru\n',
            'HelloWorld!\n',
        ),
        (
            'out AAA aaa\n'
            'jwc tst fal # FLG starts as false\n'
            'out BBB bbb # skipped\n'
            '--- tst ---\n'
            'out CCC ccc\n'
            'ext 000 tru\n',
            'AAAaaaCCCccc\n',
        ),
        (
            'set 000 065\n'
            'add 000 002\n'
            'sub 000 001\n'
            'set 001 075\n'
            'msl 000 002\n'
            'ext 000 fal\n',
            'BK',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80052b_folat.js'], tests, 'https://esolangs.org/wiki/Folat')

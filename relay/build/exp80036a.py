import json

D = '__INSERT_TABLE__'
K = 'echolang80036'
NAME = 'EchoLang (CamHack2026)'
REF = 'https://esolangs.org/wiki/EchoLang_%28CamHack2026%29'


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


def dyn(d, k=K):
    assert k == K
    assert isinstance(d, str) and d.isascii()
    return _esc_dq(d)


def emit_echolang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('"' + _esc_dq(left) + '"')
    parts.append('"' + D + '"')
    if right:
        parts.append('"' + _esc_dq(right) + '"')
    body = 'on_start {\n  print ' + ' .. '.join(parts) + '\n}\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@ECHOLANG36_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "const enc = d.replace(/\\\\/g, '\\\\\\\\').replace(/\"/g, '\\\\\"')"
        ".replace(/\\n/g, '\\\\n').replace(/\\r/g, '\\\\r').replace(/\\t/g, '\\\\t');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "enc = (d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"')"
        ".replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t'))\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


labels = {
    K: [NAME, 'Queue-based concurrent language (on_start/on_message/const/reg/recv/send/invoke/64-bit ops) / QuickJS'],
}

wrap = {K: emit_echolang}

bad = {
    K: [
        '',
        'on_start { print "unterminated }',
        'on_start { bogus 123 }',
        'on_start { invoke missing_proc }',
        'on_start { reg = 10 / 0 }',
    ]
}

tests = [
    (
        'const BASE = 40\n'
        'const TAG = "v="\n'
        'on_start {\n'
        '  reg = ((BASE + 2) ^ 1) + ((1 << 2) >>> 1) - 1\n'
        '  print TAG .. (reg & 63) .. "\\n"\n'
        '}\n',
        'v=44\n',
    ),
    (
        'add_to_reg {\n'
        '  reg = reg + recv\n'
        '}\n'
        'on_start {\n'
        '  reg = 10\n'
        '  send "node://self/5"\n'
        '  send "node://self/27"\n'
        '}\n'
        'on_message {\n'
        '  invoke add_to_reg\n'
        '  if reg >= 40 {\n'
        '    print "sum=" .. reg\n'
        '  } else {\n'
        '    print "step=" .. reg .. ","\n'
        '  }\n'
        '}\n',
        'step=15,sum=42',
    ),
    (
        '# Sleep sort via echo-server ping delays\n'
        'on_start {\n'
        '  send "node://self/30"\n'
        '  send "node://self/10"\n'
        '  send "node://self/20"\n'
        '}\n'
        'on_message {\n'
        '  reg = recv\n'
        '  if reg >= 1000 {\n'
        '    print (reg - 1000) .. " "\n'
        '  } else {\n'
        '    send "https://" .. (reg * 10) .. ".echo-server.siri.ws/" .. (reg + 1000)\n'
        '  }\n'
        '}\n',
        '10 20 30 ',
    ),
    (
        emit_echolang('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\nd\nZ',
    ),
]


def register(reg):
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80036a_echolang.js'], tests, REF)

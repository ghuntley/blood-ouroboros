import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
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
        elif ch == '\0':
            out.append('\\0')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk_directives(prefix, s):
    return [f'{prefix} {json.dumps(s[i:i + 65536], ensure_ascii=True)}' for i in range(0, len(s), 65536)]


def emit_svgbob(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _chunk_directives('#raw', a) + [f'#raw <<<{D}>>>'] + _chunk_directives('#raw', b)
    s = Source('\n'.join(lines) + '\n')
    s.raw = raw
    s.k = 'svgbob66010'
    return s


def emit_multiaddr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _chunk_directives('EMIT', a) + [f'EMIT <<<{D}>>>'] + _chunk_directives('EMIT', b)
    s = Source('\n'.join(lines) + '\n')
    s.raw = raw
    s.k = 'multiaddr66010'
    return s


def emit_dictapl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _chunk_directives('OUT', a) + [f'OUT <<<{D}>>>'] + _chunk_directives('OUT', b)
    s = Source('\n'.join(lines) + '\n')
    s.raw = raw
    s.k = 'dictapl66010'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'svgbob66010': ['svgbob', 'Jovansonlee Cesar (2016) ASCII-art diagram-to-SVG text markup language / QuickJS'],
    'multiaddr66010': ['multiaddr', 'Multiformats composable self-describing network address language & TLV codec / QuickJS'],
    'dictapl66010': ['Dictionary APL', 'Kenneth E. Iverson (1987) A Dictionary of APL (boxing, link, from, rank, forks) / QuickJS'],
}

wrap = {
    'svgbob66010': emit_svgbob,
    'multiaddr66010': emit_multiaddr,
    'dictapl66010': emit_dictapl,
}

tests = {
    'svgbob66010': [
        (
            '+----+\n'
            '| ok |\n'
            '+----+\n',
            '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48">\n'
            '  <rect x="4" y="8" width="40" height="32" rx="0" fill="none" stroke="black"/>\n'
            '  <text x="18" y="28">ok</text>\n'
            '</svg>\n',
        ),
        (
            'o---> .\n',
            '<svg xmlns="http://www.w3.org/2000/svg" width="56" height="16">\n'
            '  <line x1="12" y1="8" x2="36" y2="8" stroke="black"/>\n'
            '  <circle cx="4" cy="8" r="4" fill="none" stroke="black"/>\n'
            '  <polygon points="40,8 32,4 32,12" fill="black"/>\n'
            '  <text x="50" y="12">.</text>\n'
            '</svg>\n',
        ),
        (
            '.---.\n'
            '| A |\n'
            '\'---\'\n',
            '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="48">\n'
            '  <rect x="4" y="8" width="32" height="32" rx="4" fill="none" stroke="black"/>\n'
            '  <text x="18" y="28">A</text>\n'
            '</svg>\n',
        ),
        (
            emit_svgbob('SB1\n"__INSERT_TABLE__"\\SB2\n').replace(D, 'b5X'),
            'SB1\n"b5X"\\SB2\n',
        ),
    ],
    'multiaddr66010': [
        (
            'PARSE /ip4/127.0.0.1/tcp/8080\n'
            'DECODE 047f000001061f90\n',
            '/ip4/127.0.0.1/tcp/8080 [ip4,tcp] bytes=047f000001061f90\n'
            '/ip4/127.0.0.1/tcp/8080\n',
        ),
        (
            'ENCAPSULATE /ip6/::1/udp/1234 /quic-v1\n'
            'VALUE /dns4/example.com/tcp/443/https tcp\n'
            'DECAPSULATE /ip4/10.0.0.1/tcp/80/http http\n',
            '/ip6/::1/udp/1234/quic-v1\n'
            '443\n'
            '/ip4/10.0.0.1/tcp/80\n',
        ),
        (
            '/ip4/192.168.1.1/tcp/9000/ipfs/QmTest\n',
            '/ip4/192.168.1.1/tcp/9000/p2p/QmTest\n',
        ),
        (
            emit_multiaddr('MA1\n"__INSERT_TABLE__"\\MA2\n').replace(D, 'a6X'),
            'MA1\n"a6X"\\MA2\n',
        ),
    ],
    'dictapl66010': [
        (
            'mean =: +/ % #\n'
            'mean 10 20 30 40\n'
            '+\\ 1 2 3 4\n',
            '25\n'
            '1 3 6 10\n',
        ),
        (
            'b =: (10 20) ; (30 40 50)\n'
            'b\n'
            '> 1 { b\n',
            '<10 20> <30 40 50>\n'
            '30 40 50\n',
        ),
        (
            'm =: 2 3 $ i. 6\n'
            'm\n'
            '+"1 m\n',
            '0 1 2\n'
            '3 4 5\n'
            '0 1 2\n'
            '3 4 5\n',
        ),
        (
            emit_dictapl('DA1\n"__INSERT_TABLE__"\\DA2\n').replace(D, 'd7X'),
            'DA1\n"d7X"\\DA2\n',
        ),
    ],
}

bad = {
    'svgbob66010': '"unclosed string in svgbob',
    'multiaddr66010': '/ip4/999.0.0.1/tcp/80',
    'dictapl66010': '10 % 0',
}

refs = {
    'svgbob66010': 'github.com/ivanceras/svgbob',
    'multiaddr66010': 'github.com/multiformats/multiaddr',
    'dictapl66010': 'dl.acm.org/doi/10.1145/36983.36984',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp66010b_{k}.js'], tests[k], refs[k])

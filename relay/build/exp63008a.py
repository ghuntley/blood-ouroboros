D = '__INSERT_TABLE__'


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


def _esc_xml_attr(s, char_tag):
    out = []
    buf = []

    def flush():
        if buf:
            out.append('<att name="emit" value="' + ''.join(buf) + '"/>')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '&':
            buf.append('&amp;')
        elif ch == '<':
            buf.append('&lt;')
        elif ch == '>':
            buf.append('&gt;')
        elif ch == '"':
            buf.append('&quot;')
        elif ch == '\n':
            buf.append('&#10;')
        elif ch == '\t':
            buf.append('&#9;')
        elif o < 32 or o >= 127:
            flush()
            out.append(f'<{char_tag} code="{o}"/>')
        else:
            buf.append(ch)
    flush()
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_scudsp(raw):
    left, right = raw.split(D)
    decls = []
    execs = []
    idx = 0
    for ch in _chunk(left):
        lbl = f'D{idx}'
        idx += 1
        decls.append(f'{lbl}: DB "{_esc_dq(ch)}"\n')
        execs.append(f'DMA D0, {lbl}\n')
    lbl_d = f'D{idx}'
    idx += 1
    decls.append(f'{lbl_d}: DB "{D}"\n')
    execs.append(f'DMA D0, {lbl_d}\n')
    for ch in _chunk(right):
        lbl = f'D{idx}'
        idx += 1
        decls.append(f'{lbl}: DB "{_esc_dq(ch)}"\n')
        execs.append(f'DMA D0, {lbl}\n')
    text = 'ORG $00\n' + ''.join(decls) + ''.join(execs) + 'END\n'
    return _make_source(raw, text, 'scudsp63008')


def emit_shortcode(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('58 "' + _esc_dq(ch) + '"\n')
    parts.append('58 "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('58 "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'shortcode63008')


def emit_ssem(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('OUT "' + _esc_dq(ch) + '"\n')
    parts.append('OUT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('OUT "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'ssem63008')


def emit_tl0(raw):
    left, right = raw.split(D)
    parts = ['CODEBLOCK Emit\nTHREAD main:\n']
    for ch in _chunk(left):
        parts.append('  OUT "' + _esc_dq(ch) + '"\n')
    parts.append('  OUT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  OUT "' + _esc_dq(ch) + '"\n')
    parts.append('  STOP\nEND\n')
    return _make_source(raw, ''.join(parts), 'tl063008')


def emit_tsrx(raw):
    left, right = raw.split(D)
    parts = ['component Emit() @{\n  <>']
    for ch in _chunk(left):
        parts.append('{"' + _esc_dq(ch) + '"}')
    parts.append('{"' + D + '"}')
    for ch in _chunk(right):
        parts.append('{"' + _esc_dq(ch) + '"}')
    parts.append('</>\n}\n')
    return _make_source(raw, ''.join(parts), 'tsrx63008')


def emit_xgmml(raw):
    left, right = raw.split(D)
    parts = ['<graph mode="emit">']
    for ch in _chunk(left):
        parts.append(_esc_xml_attr(ch, 'Char'))
    parts.append(f'<att name="emit" value="{D}"/>')
    for ch in _chunk(right):
        parts.append(_esc_xml_attr(ch, 'Char'))
    parts.append('</graph>\n')
    return _make_source(raw, ''.join(parts), 'xgmml63008')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'scudsp63008': emit_scudsp,
    'shortcode63008': emit_shortcode,
    'ssem63008': emit_ssem,
    'tl063008': emit_tl0,
    'tsrx63008': emit_tsrx,
    'xgmml63008': emit_xgmml,
}

SPECS = {
    'scudsp63008': (
        'SCU-DSP',
        'Sega Saturn SCU 32-bit VLIW DSP assembly with RAM banks M0-M3, MC0-MC3, X*Y->P, LOP/BTM, JMP and DMA / CPython WASI',
        'rosettacode.org/wiki/Category:SCU-DSP',
        [
            (
                'ORG $00\n'
                'CLR A\n'
                'MOV #$06, X  MOV #$07, Y\n'
                'MUL X, Y  MOV #$05, A\n'
                'ADD P, A\n'
                'END\n',
                'A=47 P=42\n',
            ),
            (
                'ORG $00\n'
                'MOV #1, MC0\n'
                'MOV #2, MC0\n'
                'MOV #3, MC0\n'
                'MOV #4, MC0\n'
                'MOV #0, MC1\n'
                'MOV MC1, X\n'
                'CLR A\n'
                'LOP #4\n'
                'ADD #1, A\n'
                'BTM\n'
                'END\n',
                'A=4 P=0\n',
            ),
            (
                'ORG $00\n'
                'MSG: DB "DSP_OK\\n"\n'
                'MOV #$05, A\n'
                'SUB #$05, A\n'
                'JMP EQU, OK\n'
                'END\n'
                'OK: DMA D0, MSG\n'
                'ENDI\n',
                'DSP_OK\n',
            ),
            (
                emit_scudsp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'ORG $00\nJMP MISSING_LABEL\nEND\n',
    ),
    'shortcode63008': (
        'Short Code computer language',
        'Mauchly & Schmitt 1949/1950 UNIVAC Short Code 2-char opcode pseudocode (03 =, 07 +, 09 /, 06 abs, 20 sqrt, 58 print, 4n branch) / CPython WASI',
        'en.wikipedia.org/wiki/Short_Code_(computer_language)',
        [
            (
                'X1 03 6\n'
                'Y1 03 3\n'
                'X3 03 (X1 07 Y1) 09 (X1 Y1)\n'
                '58 X3\n',
                '0.5\n',
            ),
            (
                'X0 03 08 16\n'
                'Y0 03 20 06 X0\n'
                '58 Y0\n',
                '4\n',
            ),
            (
                'X0 03 3\n'
                'Y0 03 0\n'
                'L1: Y0 03 Y0 07 X0\n'
                'X0 03 X0 08 1\n'
                'X1 03 0 08 X0\n'
                '41 X1\n'
                '58 Y0\n',
                '6\n',
            ),
            (
                emit_shortcode('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '58 Z9\n',
    ),
    'ssem63008': (
        'SSEM',
        '1948 Manchester Baby 32-word 32-bit stored-program machine (JMP, JRP, LDN, STO, SUB, CMP, STP, NUM) / CPython WASI',
        'rosettacode.org/wiki/Category:SSEM',
        [
            (
                '-- Compute 10 + 5 via LDN/SUB/STO/LDN\n'
                '00: NUM 0\n'
                '01: LDN 20\n'
                '02: SUB 21\n'
                '03: STO 22\n'
                '04: LDN 22\n'
                '05: STP\n'
                '20: NUM 10\n'
                '21: NUM 5\n'
                '22: NUM 0\n',
                'ACC=15 CI=5\n',
            ),
            (
                '-- CMP skips next instruction when Acc < 0\n'
                '00: NUM 0\n'
                '01: LDN 20\n'
                '02: CMP\n'
                '03: JMP 22\n'
                '04: LDN 21\n'
                '05: STP\n'
                '20: NUM 7\n'
                '21: NUM -99\n'
                '22: NUM 0\n',
                'ACC=99 CI=5\n',
            ),
            (
                '-- Countdown loop using JRP\n'
                '00: NUM 0\n'
                '01: LDN 20\n'
                '02: SUB 21\n'
                '03: CMP\n'
                '04: STP\n'
                '05: JRP 22\n'
                '20: NUM 3\n'
                '21: NUM -1\n'
                '22: NUM -4\n',
                'ACC=0 CI=4\n',
            ),
            (
                emit_ssem('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '35: STP\n',
    ),
    'tl063008': (
        'TL0',
        'UC Berkeley TAM Thread Language Zero with CODEBLOCK, THREAD, FORK, SWITCH, FRAME, POST and SYNC counters / CPython WASI',
        'foldoc.org/TL0',
        [
            (
                'CODEBLOCK Main\n'
                'THREAD main:\n'
                '  FRAME SumBlock, f1\n'
                '  CONST r1, 14\n'
                '  CONST r2, 28\n'
                '  POST f1, s_a, r1, sync0, 2, add_th\n'
                '  POST f1, s_b, r2, sync0, 2, add_th\n'
                '  STOP\n'
                'END\n'
                'CODEBLOCK SumBlock\n'
                'THREAD add_th:\n'
                '  SYNC sync0, 2\n'
                '  LOAD s_a, ra\n'
                '  LOAD s_b, rb\n'
                '  ADD ra, rb, rc\n'
                '  PRINT rc\n'
                '  STOP\n'
                'END\n',
                '42\n',
            ),
            (
                'CODEBLOCK Branch\n'
                'THREAD main:\n'
                '  CONST x, 5\n'
                '  CONST y, 9\n'
                '  CMP_LT x, y, c\n'
                '  SWITCH c, t_branch, f_branch\n'
                '  STOP\n'
                'THREAD t_branch:\n'
                '  OUT "LT\\n"\n'
                '  STOP\n'
                'THREAD f_branch:\n'
                '  OUT "GE\\n"\n'
                '  STOP\n'
                'END\n',
                'LT\n',
            ),
            (
                'CODEBLOCK Mul\n'
                'THREAD main:\n'
                '  CONST a, 6\n'
                '  CONST b, 7\n'
                '  MUL a, b, p\n'
                '  SUB p, a, res\n'
                '  PRINT res\n'
                '  STOP\n'
                'END\n',
                '36\n',
            ),
            (
                emit_tl0('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'CODEBLOCK Bad\nTHREAD main:\n  SYNC s0, 2\n  STOP\nEND\n',
    ),
    'tsrx63008': (
        'TSRX',
        'TypeScript Render Extensions component @{ setup <> @if/@for {expr} </> <style> } template engine / CPython WASI',
        'tsrx.dev',
        [
            (
                'export component List() @{\n'
                '  const items = ["alpha", "beta"];\n'
                '  const show = items.length > 0;\n'
                '  <>\n'
                '    <div>\n'
                '      @if (show) {\n'
                '        <ul>\n'
                '          @for (item of items) {\n'
                '            <li>{item}</li>\n'
                '          }\n'
                '        </ul>\n'
                '      } @else {\n'
                '        <p>empty</p>\n'
                '      }\n'
                '    </div>\n'
                '    <style>.list { color: red; }</style>\n'
                '  </>\n'
                '}\n',
                '<div><ul><li>alpha</li><li>beta</li></ul></div>',
            ),
            (
                'component Badge() @{\n'
                '  const user = { name: "Ada" };\n'
                '  const active = false;\n'
                '  <>\n'
                '    @if (active) { <b>{user.name}</b> } @else { <i>guest</i> }\n'
                '  </>\n'
                '}\n',
                '<i>guest</i>',
            ),
            (
                'component MathBox() @{\n'
                '  const a = 3;\n'
                '  const b = 4;\n'
                '  const cls = "box";\n'
                '  <>\n'
                '    <span class={cls}>{a * a + b * b}</span>\n'
                '  </>\n'
                '}\n',
                '<span class="box">25</span>',
            ),
            (
                emit_tsrx('a"b\\c\nd{e}<f>\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd{e}<f>\nZ',
            ),
        ],
        'component Broken() @{ const x = 1; }\n',
    ),
    'xgmml63008': (
        'XGMML',
        'eXtensible Graph Markup and Modeling Language XML <graph>, <node>, <edge>, <att> topology and BFS path solver / CPython WASI',
        'en.wikipedia.org/wiki/XGMML',
        [
            (
                '<graph label="Net" directed="1">\n'
                '  <att name="query_path" value="1->4" type="string"/>\n'
                '  <node id="1" label="A"/>\n'
                '  <node id="2" label="B"/>\n'
                '  <node id="3" label="C"/>\n'
                '  <node id="4" label="D"/>\n'
                '  <edge source="1" target="2"/>\n'
                '  <edge source="2" target="4"/>\n'
                '  <edge source="1" target="3"/>\n'
                '</graph>\n',
                'GRAPH Net directed=1 nodes=4 edges=3\nPATH A->B->D hops=2\n',
            ),
            (
                '<graph label="Undir" directed="0">\n'
                '  <node id="n1" label="X"/>\n'
                '  <node id="n2" label="Y"/>\n'
                '  <edge source="n1" target="n2"/>\n'
                '</graph>\n',
                'GRAPH Undir directed=0 nodes=2 edges=1\nNODE n1(X) in=1 out=1\nNODE n2(Y) in=1 out=1\n',
            ),
            (
                '<graph label="Disjoint" directed="1">\n'
                '  <att name="query_path" value="1->2" type="string"/>\n'
                '  <node id="1" label="S"/>\n'
                '  <node id="2" label="T"/>\n'
                '</graph>\n',
                'GRAPH Disjoint directed=1 nodes=2 edges=0\nPATH UNREACHABLE\n',
            ),
            (
                emit_xgmml('a<b&c>"d"\n\t__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>"d"\n\tZ',
            ),
        ],
        '<graph directed="1"><node id="1" label="A"/><edge source="1" target="99"/></graph>',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63008a.py', k], tests, ref)

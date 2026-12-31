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


def _esc_sile(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '{':
            out.append('\\x7b')
        elif ch == '}':
            out.append('\\x7d')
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


def _esc_cif(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\x22')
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


def _esc_xml(s):
    return (
        s.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('\r', '&#13;')
    )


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


def emit_sile(raw):
    left, right = raw.split(D, 1)
    parts = ['\\begin[class=plain]{document}']
    for c in _chunk(left):
        parts.append(f'\\raw{{"{_esc_sile(c)}"}}')
    parts.append(f'\\raw{{"{D}"}}')
    for c in _chunk(right):
        parts.append(f'\\raw{{"{_esc_sile(c)}"}}')
    parts.append('\\end{document}\n')
    return _make_source(raw, ''.join(parts), 'sile66021')


def emit_jsonc(raw):
    left, right = raw.split(D, 1)
    items = [f'"{_esc_dq(c)}"' for c in _chunk(left)]
    items.append(f'"{D}"')
    items.extend(f'"{_esc_dq(c)}"' for c in _chunk(right))
    text = '// jsonc-raw-emit\n{"$jsonc_emit":[' + ','.join(items) + ']}\n'
    return _make_source(raw, text, 'jsonc66021')


def emit_xmi(raw):
    left, right = raw.split(D, 1)
    parts = [
        '<xmi:XMI xmi:version="2.5.1" xmlns:xmi="http://www.omg.org/spec/XMI/20131001">'
        '<xmi:Extension extender="ouroboros-raw">'
    ]
    for c in _chunk(left):
        parts.append(f'<chunk enc="esc">{_esc_xml(_esc_dq(c))}</chunk>')
    parts.append(f'<chunk>{D}</chunk>')
    for c in _chunk(right):
        parts.append(f'<chunk enc="esc">{_esc_xml(_esc_dq(c))}</chunk>')
    parts.append('</xmi:Extension></xmi:XMI>\n')
    return _make_source(raw, ''.join(parts), 'xmi66021')


def emit_rosmsg(raw):
    left, right = raw.split(D, 1)
    lines = ['# rosmsg-raw-emit']
    idx = 0
    for c in _chunk(left):
        lines.append(f'string C{idx}="{_esc_dq(c)}"')
        idx += 1
    lines.append(f'string T="{D}"')
    for c in _chunk(right):
        lines.append(f'string C{idx}="{_esc_dq(c)}"')
        idx += 1
    return _make_source(raw, '\n'.join(lines) + '\n', 'rosmsg66021')


def emit_postprod(raw):
    left, right = raw.split(D, 1)
    lines = ['Alphabet: ascii', 'Output: raw']
    for c in _chunk(left):
        lines.append(f'Axiom: "{_esc_dq(c)}"')
    lines.append(f'Axiom: "{D}"')
    for c in _chunk(right):
        lines.append(f'Axiom: "{_esc_dq(c)}"')
    lines.append('Rule: $ -> $')
    return _make_source(raw, '\n'.join(lines) + '\n', 'postprod66021')


def emit_mmcif(raw):
    left, right = raw.split(D, 1)
    lines = [
        'data_ouroboros',
        '_ouroboros.mode raw_emit',
        'loop_',
        '_ouroboros_chunk.enc',
        '_ouroboros_chunk.data',
    ]
    for c in _chunk(left):
        lines.append(f'esc "{_esc_cif(c)}"')
    lines.append(f'raw "{D}"')
    for c in _chunk(right):
        lines.append(f'esc "{_esc_cif(c)}"')
    return _make_source(raw, '\n'.join(lines) + '\n', 'mmcif66021')


wrap = {
    'sile66021': emit_sile,
    'jsonc66021': emit_jsonc,
    'xmi66021': emit_xmi,
    'rosmsg66021': emit_rosmsg,
    'postprod66021': emit_postprod,
    'mmcif66021': emit_mmcif,
}

labels = {
    'sile66021': [
        'sile',
        'SILE 2012 typesetting markup language (\\begin[opts]{env}, \\define[command=...], \\process, \\set/\\show, \\raw) / CPython WASI',
    ],
    'jsonc66021': [
        'JSON with Comments',
        'JSONC data notation (RFC 8259 JSON with // and /* */ comments and optional trailing commas) / CPython WASI',
    ],
    'xmi66021': [
        'XML Metadata Interchange',
        'OMG XMI 2.x UML/MOF model interchange XML (xmi:XMI, xmi:id, xmi:type, xmi:idref resolution) / CPython WASI',
    ],
    'rosmsg66021': [
        'ROS Message',
        'ROS .msg interface definition language (primitives, arrays, constants, defaults, fixed byte layout) / CPython WASI',
    ],
    'postprod66021': [
        'Post production',
        'Emil Post 1941 canonical string-rewriting system (alphabet, axioms, pattern-variable rules -> derivations) / CPython WASI',
    ],
    'mmcif66021': [
        'mmCIF',
        'IUCr/wwPDB Macromolecular Crystallographic Information File (data_, save_, _cat.item, ;...; blocks, loop_) / CPython WASI',
    ],
}

SPECS = {
    'sile66021': (
        'sile-typesetter.org',
        [
            (
                '% SILE macro and parameter test\n'
                '\\begin[papersize=a6]{document}\n'
                '\\set[parameter=font.size, value=12pt]\n'
                '\\define[command=greet]{Hello, \\strong{\\process}!}\n'
                '\\chapter{Guide}\n'
                '\\greet{SILE} (\\show[parameter=font.size])\n'
                '\\end{document}\n',
                '# Guide\nHello, **SILE**! (12pt)\n',
            ),
            (
                '\\begin{document}\n'
                '\\section{Items}\n'
                '\\begin{enumerate}\n'
                '\\item{\\em{alpha}}\n'
                '\\item{\\code{beta}}\n'
                '\\end{enumerate}\n'
                '\\end{document}\n',
                '## Items\n1. *alpha*\n2. `beta`\n',
            ),
            (
                '\\begin[class=plain]{document}\n'
                '\\font[weight=700]{Bold}\\par\n'
                '\\verbatim{a % b \\c}\n'
                '\\end{document}\n',
                'Bold\n\na % b \\c\n',
            ),
        ],
        [
            '\\begin{document}unclosed',
            '\\begin{document}\\unknowncmd{x}\\end{document}',
            '\\begin{document}\\error{boom}\\end{document}',
        ],
    ),
    'jsonc66021': (
        'github.com/muhammadmuzzammil1998/jsonc',
        [
            (
                '// VS Code settings\n'
                '{\n'
                '  /* editor config */\n'
                '  "tabSize": 2,\n'
                '  "url": "https://example.com/*not-a-comment*/",\n'
                '  "insertSpaces": true,\n'
                '}\n',
                '{"tabSize":2,"url":"https://example.com/*not-a-comment*/","insertSpaces":true}\n',
            ),
            (
                '[\n'
                '  1, // first\n'
                '  2, /* second */\n'
                '  {"ok": [true, false, null,],},\n'
                ']\n',
                '[1,2,{"ok":[true,false,null]}]\n',
            ),
            (
                '/* header */\n'
                '{"items": ["a//b", "c"], "count": 42}\n',
                '{"items":["a//b","c"],"count":42}\n',
            ),
        ],
        [
            '{unquoted: 1}',
            '{"a": 1 /* unclosed}',
            '[1, , 2]',
        ],
    ),
    'xmi66021': (
        'www.omg.org/spec/XMI/About-XMI/',
        [
            (
                '<xmi:XMI xmi:version="2.5.1" xmlns:xmi="http://www.omg.org/spec/XMI/20131001" xmlns:uml="http://www.omg.org/spec/UML/20131001">\n'
                '  <packagedElement xmi:type="uml:Class" xmi:id="c_node" name="Node">\n'
                '    <ownedAttribute xmi:type="uml:Property" xmi:id="p_val" name="value" type="t_int"/>\n'
                '  </packagedElement>\n'
                '  <packagedElement xmi:type="uml:PrimitiveType" xmi:id="t_int" name="Integer"/>\n'
                '</xmi:XMI>\n',
                '{"xmi_version":"2.5.1","id_count":3,"elements":[{"tag":"packagedElement","id":"c_node","type":"uml:Class","attrs":{"name":"Node"},"children":[{"tag":"ownedAttribute","id":"p_val","type":"uml:Property","attrs":{"name":"value","type":"t_int"},"resolved":{"type":{"id":"t_int","name":"Integer","type":"uml:PrimitiveType"}}}]},{"tag":"packagedElement","id":"t_int","type":"uml:PrimitiveType","attrs":{"name":"Integer"}}]}\n',
            ),
            (
                '<xmi:XMI xmi:version="2.1" xmlns:xmi="http://schema.omg.org/spec/XMI/2.1">\n'
                '  <model xmi:id="m1" name="Core">\n'
                '    <ref xmi:idref="m1"/>\n'
                '  </model>\n'
                '</xmi:XMI>\n',
                '{"xmi_version":"2.1","id_count":1,"elements":[{"tag":"model","id":"m1","attrs":{"name":"Core"},"children":[{"tag":"ref","idref":"m1","resolved":{"idref":{"id":"m1","name":"Core","type":"model"}}}]}]}\n',
            ),
            (
                '<xmi:XMI xmi:version="2.5.1" xmlns:xmi="http://www.omg.org/spec/XMI/20131001">\n'
                '  <xmi:Documentation exporter="ouroboros"/>\n'
                '  <packagedElement xmi:type="uml:Package" xmi:id="pkg1" name="App"/>\n'
                '</xmi:XMI>\n',
                '{"xmi_version":"2.5.1","id_count":1,"elements":[{"tag":"Documentation","attrs":{"exporter":"ouroboros"}},{"tag":"packagedElement","id":"pkg1","type":"uml:Package","attrs":{"name":"App"}}]}\n',
            ),
        ],
        [
            '<notxmi/>',
            '<xmi:XMI xmlns:xmi="http://www.omg.org/spec/XMI/20131001"><a xmi:id="dup"/><b xmi:id="dup"/></xmi:XMI>',
            '<xmi:XMI xmlns:xmi="http://www.omg.org/spec/XMI/20131001"><a xmi:idref="missing"/></xmi:XMI>',
        ],
    ),
    'rosmsg66021': (
        'wiki.ros.org/msg',
        [
            (
                '# Twist-like fixed message\n'
                'uint8 MODE_AUTO=1\n'
                'float64[3] linear\n'
                'float64[3] angular\n',
                '{"messages":[{"name":"Message","constants":[{"type":"uint8","name":"MODE_AUTO","value":1}],"fields":[{"type":"float64[3]","name":"linear"},{"type":"float64[3]","name":"angular"}],"fixed_bytes":48}]}\n',
            ),
            (
                'Header header\n'
                'string<=32 frame_label\n'
                'int32[] samples\n'
                'bool active true\n',
                '{"messages":[{"name":"Message","constants":[],"fields":[{"type":"Header","name":"header"},{"type":"string<=32","name":"frame_label"},{"type":"int32[]","name":"samples"},{"type":"bool","name":"active","default":"true"}],"fixed_bytes":null}]}\n',
            ),
            (
                'Point origin\n'
                'uint16 count\n'
                '================================================================================\n'
                'MSG: geometry_msgs/Point\n'
                'float32 x\n'
                'float32 y\n'
                'float32 z\n',
                '{"messages":[{"name":"Message","constants":[],"fields":[{"type":"Point","name":"origin"},{"type":"uint16","name":"count"}],"fixed_bytes":14},{"name":"geometry_msgs/Point","constants":[],"fields":[{"type":"float32","name":"x"},{"type":"float32","name":"y"},{"type":"float32","name":"z"}],"fixed_bytes":12}]}\n',
            ),
        ],
        [
            'int99 bogus\n',
            'int32[0] bad_arr\n',
            'uint8 BAD_CONST=-5\n',
        ],
    ),
    'postprod66021': (
        'en.wikipedia.org/wiki/Post_canonical_system',
        [
            (
                'Alphabet: {[, ]}\n'
                'Initial word: []\n'
                'Production rules:\n'
                '(1) $ -> [$]\n'
                '(2) $ -> $$\n'
                '(3) $1$2 -> $1[]$2\n'
                'Steps: 1\n',
                'step 0: []\nstep 1: [[]] [][]\n',
            ),
            (
                'Alphabet: {a, b}\n'
                'Axiom: a\n'
                'Rule: a$ -> $b\n'
                'Rule: $b -> b$a\n'
                'Steps: 2\n',
                'step 0: a\nstep 1: b\nstep 2: ba\n',
            ),
            (
                'Alphabet: {|, +}\n'
                'Axioms: |, ||\n'
                'Production rules:\n'
                '$1 ; $2 -> $1+$2\n'
                'Target: ||+|\n'
                'Steps: 2\n',
                'DERIVED:1:||+|\n',
            ),
        ],
        [
            'Alphabet: {a}\nAxiom: a\nRule: $1 -> $2\n',
            'Alphabet: {a}\nAxiom: b\nRule: a -> a\n',
            'Axiom: a\n',
        ],
    ),
    'mmcif66021': (
        'mmcif.wwpdb.org',
        [
            (
                'data_1BNA\n'
                '_entry.id 1BNA\n'
                '_struct.title\n'
                ';NMR Structure of a DNA Dodecamer\n'
                ';\n'
                'loop_\n'
                '_atom_site.id\n'
                '_atom_site.type_symbol\n'
                '_atom_site.label_atom_id\n'
                "1 C C1'\n"
                '2 N N9\n',
                '{"blocks":{"1BNA":{"items":{"_entry.id":"1BNA","_struct.title":"NMR Structure of a DNA Dodecamer"},"loops":[{"columns":["_atom_site.id","_atom_site.type_symbol","_atom_site.label_atom_id"],"rows":[{"_atom_site.id":"1","_atom_site.type_symbol":"C","_atom_site.label_atom_id":"C1\'"},{"_atom_site.id":"2","_atom_site.type_symbol":"N","_atom_site.label_atom_id":"N9"}]}],"save_frames":{}}}}\n',
            ),
            (
                '# Crystallographic cell parameters\n'
                'data_CELL\n'
                "_cell.space_group 'P 21 21 21'\n"
                '_cell.length_a 24.85\n'
                '_cell.remark ?\n',
                '{"blocks":{"CELL":{"items":{"_cell.space_group":"P 21 21 21","_cell.length_a":"24.85","_cell.remark":null},"loops":[],"save_frames":{}}}}\n',
            ),
            (
                'data_DICT\n'
                'save__entry.id\n'
                '_item.name _entry.id\n'
                '_item_type.code code\n'
                'save_\n',
                '{"blocks":{"DICT":{"items":{},"loops":[],"save_frames":{"_entry.id":{"items":{"_item.name":"_entry.id","_item_type.code":"code"},"loops":[]}}}}}\n',
            ),
        ],
        [
            '_orphan.tag 123\n',
            'data_BAD\nloop_\n_a.x\n_a.y\n1 2 3\n',
            'data_BAD\n_a.x "unclosed\n',
        ],
    ),
}

bad = {k: b for k, (_, _, b) in SPECS.items()}


def register(reg):
    for k, (ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66021a.py', k], tests, ref)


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
    assert res.count('\n') == 1 and res.count(D) == 1
    return res

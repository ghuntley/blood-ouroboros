"""Builder module for Wave 660 Lane 24 (exp66024): 8 distinct languages."""

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_cstr(s):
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


def _esc_xml_c(s):
    return (
        _esc_cstr(s)
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
    )


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_ucg(raw):
    left, right = raw.split(D)
    parts = []
    names = []
    idx = 0
    for c in _chunk(left):
        nm = f'p{idx}'
        idx += 1
        parts.append(f'let {nm} = "{_esc_cstr(c)}";\n')
        names.append(nm)
    names.append(f'"{D}"')
    for c in _chunk(right):
        nm = f'p{idx}'
        idx += 1
        parts.append(f'let {nm} = "{_esc_cstr(c)}";\n')
        names.append(nm)
    parts.append('out str (' + ' + '.join(names) + ');\n')
    return _make_source(raw, ''.join(parts), 'ucg66024')


def emit_markwhen(raw):
    left, right = raw.split(D)
    lines = []
    for c in _chunk(left):
        lines.append('emit: "' + _esc_cstr(c) + '"\n')
    lines.append(f'emit: "{D}"\n')
    for c in _chunk(right):
        lines.append('emit: "' + _esc_cstr(c) + '"\n')
    return _make_source(raw, ''.join(lines), 'markwhen66024')


def emit_jgf(raw):
    left, right = raw.split(D)
    lq = json.dumps(left)
    rq = json.dumps(right)
    payload = lq[:-1] + D + rq[1:]
    text = '{"graph":{"directed":true,"type":"emit","nodes":{},"edges":[],"metadata":{"emit":' + payload + '}}}\n'
    return _make_source(raw, text, 'jgf66024')


def emit_xcore(raw):
    left, right = raw.split(D)
    lines = ['.data\n', 'msg:\n']
    for c in _chunk(left):
        lines.append('  .ascii "' + _esc_cstr(c) + '"\n')
    lines.append(f'  .ascii "{D}"\n')
    for c in _chunk(right):
        lines.append('  .ascii "' + _esc_cstr(c) + '"\n')
    lines.extend([
        'msg_end:\n',
        '.text\n',
        '.global _start\n',
        '_start:\n',
        '  entsp 1\n',
        '  ldap r11, msg\n',
        '  mov r0, r11\n',
        '  ldap r1, msg_end\n',
        '  sub r1, r1, r0\n',
        '  bl _write\n',
        '  ldc r0, 0\n',
        '  retsp 1\n',
    ])
    return _make_source(raw, ''.join(lines), 'xcore66024')


def emit_uiml(raw):
    left, right = raw.split(D)
    text = (
        '<uiml><interface>'
        '<structure><part id="root" class="Console"/></structure>'
        '<behavior><rule>'
        '<condition><event name="init"/></condition>'
        '<action><call name="stdout.write">'
        '<param escape="c">' + _esc_xml_c(left) + D + _esc_xml_c(right) + '</param>'
        '</call></action>'
        '</rule></behavior>'
        '</interface></uiml>\n'
    )
    return _make_source(raw, text, 'uiml66024')


def emit_sbml(raw):
    left, right = raw.split(D)
    text = (
        '<sbml level="3" version="2">'
        '<model id="relay"><annotation>'
        '<emit escape="c">' + _esc_xml_c(left) + D + _esc_xml_c(right) + '</emit>'
        '</annotation></model></sbml>\n'
    )
    return _make_source(raw, text, 'sbml66024')


def emit_rlmeta(raw):
    left, right = raw.split(D)
    chunks = ['"' + _esc_cstr(c) + '"' for c in _chunk(left)]
    chunks.append(f'"{D}"')
    chunks.extend('"' + _esc_cstr(c) + '"' for c in _chunk(right))
    text = (
        'Relay {\n'
        '  main = -> [ ' + ' '.join(chunks) + ' ]\n'
        '}\n'
        '#run Relay.main ""\n'
    )
    return _make_source(raw, text, 'rlmeta66024')


def emit_omgidl(raw):
    left, right = raw.split(D)
    parts = ['@emit const string _payload =\n']
    for c in _chunk(left):
        parts.append('  "' + _esc_cstr(c) + '"\n')
    parts.append(f'  "{D}"\n')
    for c in _chunk(right):
        parts.append('  "' + _esc_cstr(c) + '"\n')
    parts.append(';\n')
    return _make_source(raw, ''.join(parts), 'omgidl66024')


wrap = {
    'ucg66024': emit_ucg,
    'markwhen66024': emit_markwhen,
    'jgf66024': emit_jgf,
    'xcore66024': emit_xcore,
    'uiml66024': emit_uiml,
    'sbml66024': emit_sbml,
    'rlmeta66024': emit_rlmeta,
    'omgidl66024': emit_omgidl,
}


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'ucg66024': (
        'UCG',
        'Universal Configuration Grammar (let, func, map/filter/reduce, select, tuple merge, format %, assert, out) / CPython WASI',
        'https://github.com/zaphar/ucg',
        [
            (
                'let nums = [1, 2, 3, 4, 5];\n'
                'let evens = filter(func(x) => x % 2 == 0, nums);\n'
                'let sq = map(func(x) => x * x, evens);\n'
                'let total = reduce(func(a, b) => a + b, 0, sq);\n'
                'out json { items = sq, total = total };\n',
                '{"items": [4, 16], "total": 20}\n',
            ),
            (
                'let base = { host = "localhost", port = 8080 };\n'
                'let prod = base { port = 9000, mode = select("prod", "dev", { prod = "release" }) };\n'
                'let banner = "http://%s:%d" % (prod.host, prod.port);\n'
                'out env { MODE = prod.mode, URL = banner };\n',
                'MODE=release\nURL=http://localhost:9000\n',
            ),
            (
                'let ok = 3 < 5 && !(false);\n'
                'assert { ok = ok, desc = "math" };\n'
                'let cfg = { verbose = true, workers = 4, debug = false };\n'
                'out flags cfg;\n',
                '--verbose --workers=4\n',
            ),
            (
                emit_ucg('U1\n"__INSERT_TABLE__"\tU2\n').replace(D, 'u9X'),
                'U1\n"u9X"\tU2\n',
            ),
        ],
        ['let x = 1; assert x == 2; out json x;', 'let x = 1 / 0; out json x;'],
    ),
    'markwhen66024': (
        'Markwhen',
        'Cascading timeline markup DSL with metadata headers, #tags, group/section blocks and date-range events / CPython WASI',
        'https://github.com/mark-when/markwhen',
        [
            (
                'title: Roadmap\n'
                '#milestone: #22aa55\n'
                'group Phase 1\n'
                '2024-01-01/2024-03-15: Launch Alpha #milestone\n'
                'endGroup\n',
                '{"events": [{"end": "2024-03-15", "group": "Phase 1", "start": "2024-01-01", "tags": ["milestone"], "text": "Launch Alpha"}], "tags": {"milestone": "#22aa55"}, "title": "Roadmap"}\n',
            ),
            (
                'timezone: UTC\n'
                'section Build\n'
                '2025-05/now: Active sprint #ops\n'
                'Continues weekly\n'
                'endSection\n',
                '{"events": [{"end": "now", "group": "Build", "start": "2025-05", "tags": ["ops"], "text": "Active sprint Continues weekly"}], "timezone": "UTC"}\n',
            ),
            (
                '2020: Founding #core #seed\n'
                '2022-11-09: Release v2 #core\n',
                '{"events": [{"end": "2020", "start": "2020", "tags": ["core", "seed"], "text": "Founding"}, {"end": "2022-11-09", "start": "2022-11-09", "tags": ["core"], "text": "Release v2"}]}\n',
            ),
            (
                emit_markwhen('M1\n"__INSERT_TABLE__"\tM2\n').replace(D, 'm8X'),
                'M1\n"m8X"\tM2\n',
            ),
        ],
        ['group Unclosed\n2020-01-01: Oops\n', '2020-13-01: Bad month\n'],
    ),
    'jgf66024': (
        'JSON Graph Spec',
        'JSON Graph Format (v1/v2) schema validator and directed/undirected degree, reachability, cycle and component analyzer / CPython WASI',
        'https://github.com/bruth/json-graph-spec',
        [
            (
                '{"graph":{"id":"dag","directed":true,"nodes":{"a":{},"b":{},"c":{}},"edges":[{"source":"a","target":"b"},{"source":"b","target":"c"}]}}\n',
                '{"components": 1, "directed": true, "edges": 2, "has_cycle": false, "id": "dag", "in_degree": {"a": 0, "b": 1, "c": 1}, "nodes": 3, "out_degree": {"a": 1, "b": 1, "c": 0}, "reachable_from_first": ["a", "b", "c"]}\n',
            ),
            (
                '{"graph":{"directed":true,"nodes":{"x":{},"y":{},"z":{}},"edges":[{"source":"x","target":"y"},{"source":"y","target":"z"},{"source":"z","target":"x"}]}}\n',
                '{"components": 1, "directed": true, "edges": 3, "has_cycle": true, "in_degree": {"x": 1, "y": 1, "z": 1}, "nodes": 3, "out_degree": {"x": 1, "y": 1, "z": 1}, "reachable_from_first": ["x", "y", "z"]}\n',
            ),
            (
                '{"graph":{"directed":false,"nodes":[{"id":"n1"},{"id":"n2"},{"id":"n3"}],"edges":[{"source":"n1","target":"n2"}]}}\n',
                '{"components": 2, "directed": false, "edges": 1, "in_degree": {"n1": 1, "n2": 1, "n3": 0}, "nodes": 3, "out_degree": {"n1": 1, "n2": 1, "n3": 0}, "reachable_from_first": ["n1", "n2"]}\n',
            ),
            (
                emit_jgf('J1\n"__INSERT_TABLE__"\\J2\n').replace(D, 'j7X'),
                'J1\n"j7X"\\J2\n',
            ),
        ],
        ['{"graph":{"nodes":{"a":{}},"edges":[{"source":"a","target":"missing"}]}}', '{"not_graph":1}'],
    ),
    'xcore66024': (
        'XCore Architecture',
        'XMOS xCORE 32-bit multi-threaded RISC ISA assembler & VM (.data/.text, r0-r11/cp/dp/sp/lr, entsp/retsp, ldap, outt) / CPython WASI',
        'https://pldb.io/concepts/xcore.html',
        [
            (
                '.text\n'
                '.global _start\n'
                'calc:\n'
                '  entsp 1\n'
                '  add r0, r0, r1\n'
                '  mul r0, r0, r2\n'
                '  retsp 1\n'
                '_start:\n'
                '  entsp 1\n'
                '  ldc r0, 4\n'
                '  ldc r1, 3\n'
                '  ldc r2, 6\n'
                '  bl calc\n'
                '  bl _putnum\n'
                '  retsp 1\n',
                '42',
            ),
            (
                '.data\n'
                'txt:\n'
                '  .asciiz "XMOS"\n'
                '.text\n'
                '_start:\n'
                '  ldap r11, txt\n'
                '  ldc r1, 0\n'
                'loop:\n'
                '  ld8u r2, r11[r1]\n'
                '  bf r2, done\n'
                '  outt r2\n'
                '  addi r1, r1, 1\n'
                '  bu loop\n'
                'done:\n'
                '  retsp 0\n',
                'XMOS',
            ),
            (
                '.text\n'
                '_start:\n'
                '  ldc r0, 1\n'
                '  shli r0, r0, 5\n'
                '  addi r0, r0, 3\n'
                '  ldc r1, 40\n'
                '  lss r2, r0, r1\n'
                '  bf r2, nope\n'
                '  bl _putnum\n'
                '  halt\n'
                'nope:\n'
                '  ldc r0, 0\n'
                '  bl _putnum\n'
                '  halt\n',
                '35',
            ),
            (
                emit_xcore('X1\n"__INSERT_TABLE__"\\X2\n').replace(D, 'x6X'),
                'X1\n"x6X"\\X2\n',
            ),
        ],
        ['.text\n_start:\n  bogusop r0, r1\n', '.text\n_start:\n  ldc r0, 5\n  ldc r1, 0\n  divs r0, r0, r1\n  retsp 0\n'],
    ),
    'uiml66024': (
        'UIML',
        'OASIS User Interface Markup Language XML parser and behavioral rule/property/event evaluator / CPython WASI',
        'https://pldb.io/concepts/uiml.html',
        [
            (
                '<uiml><interface>'
                '<structure><part id="win" class="Frame"><part id="lbl" class="Label"/></part></structure>'
                '<style><property part-name="lbl" name="text">init</property></style>'
                '<behavior><rule><condition><event name="init"/></condition>'
                '<action><property part-name="lbl" name="text">ready</property></action></rule></behavior>'
                '</interface></uiml>\n',
                '{"parts": [{"children": [{"children": [], "class": "Label", "id": "lbl", "props": {"text": "ready"}}], "class": "Frame", "id": "win", "props": {}}]}\n',
            ),
            (
                '<uiml><interface>'
                '<structure><part id="btn" class="Button"/></structure>'
                '<style><property part-name="btn" name="enabled">yes</property></style>'
                '<content><constant id="ok" value="yes"/></content>'
                '<behavior>'
                '<rule><condition><event name="init"/></condition><action><call name="event.emit"><param>clicked</param></call></action></rule>'
                '<rule><condition><op name="and"><event name="clicked"/><equal><property part-name="btn" name="enabled"/><constant id="ok"/></equal></op></condition>'
                '<action><call name="println"><param>CLICK_OK</param></call></action></rule>'
                '</behavior></interface></uiml>\n',
                'CLICK_OK\n',
            ),
            (
                '<uiml><interface>'
                '<structure><part id="box" class="Text"><style><property name="val">77</property></style></part></structure>'
                '<behavior><rule><condition><event name="init"/></condition>'
                '<action><call name="stdout.write"><param><property part-name="box" name="val"/></param></call></action></rule></behavior>'
                '</interface></uiml>\n',
                '77',
            ),
            (
                emit_uiml('<tag>&"__INSERT_TABLE__"\n</tag>').replace(D, 'i5X'),
                '<tag>&"i5X"\n</tag>',
            ),
        ],
        ['<uiml><interface></interface></uiml>', '<notuiml/>'],
    ),
    'sbml66024': (
        'Systems Biology Markup Language',
        'SBML XML biochemical reaction network parser and deterministic MathML kinetic ODE simulator / CPython WASI',
        'https://pldb.io/concepts/sbml.html',
        [
            (
                '<sbml level="3" version="2"><model id="decay">'
                '<annotation><sim steps="2" dt="0.5"/></annotation>'
                '<listOfCompartments><compartment id="c" size="1"/></listOfCompartments>'
                '<listOfSpecies>'
                '<species id="A" compartment="c" initialAmount="10"/>'
                '<species id="B" compartment="c" initialAmount="0"/>'
                '</listOfSpecies>'
                '<listOfParameters><parameter id="k" value="0.5"/></listOfParameters>'
                '<listOfReactions><reaction id="r1">'
                '<listOfReactants><speciesReference species="A" stoichiometry="1"/></listOfReactants>'
                '<listOfProducts><speciesReference species="B" stoichiometry="1"/></listOfProducts>'
                '<kineticLaw><math><apply><times/><ci>k</ci><ci>A</ci></apply></math></kineticLaw>'
                '</reaction></listOfReactions>'
                '</model></sbml>\n',
                '{"model": "decay", "rates": {"r1": 3.75}, "species": {"A": 5.625, "B": 4.375}}\n',
            ),
            (
                '<sbml level="3" version="2"><model id="dimer">'
                '<annotation><sim steps="1" dt="0.1"/></annotation>'
                '<listOfCompartments><compartment id="cell" size="2"/></listOfCompartments>'
                '<listOfSpecies>'
                '<species id="M" compartment="cell" initialConcentration="2"/>'
                '<species id="D" compartment="cell" initialAmount="1"/>'
                '</listOfSpecies>'
                '<listOfParameters><parameter id="kf" value="0.25"/></listOfParameters>'
                '<listOfReactions><reaction id="dim">'
                '<listOfReactants><speciesReference species="M" stoichiometry="2"/></listOfReactants>'
                '<listOfProducts><speciesReference species="D" stoichiometry="1"/></listOfProducts>'
                '<kineticLaw><math><apply><times/><ci>kf</ci><apply><power/><ci>M</ci><cn>2</cn></apply></apply></math></kineticLaw>'
                '</reaction></listOfReactions>'
                '</model></sbml>\n',
                '{"model": "dimer", "rates": {"dim": 4.0}, "species": {"D": 1.4, "M": 3.2}}\n',
            ),
            (
                '<sbml level="3" version="2"><model id="const_source">'
                '<annotation><sim steps="3" dt="1.0"/></annotation>'
                '<listOfSpecies>'
                '<species id="Src" initialAmount="5" boundaryCondition="true"/>'
                '<species id="Sink" initialAmount="0"/>'
                '</listOfSpecies>'
                '<listOfReactions><reaction id="flow">'
                '<listOfReactants><speciesReference species="Src" stoichiometry="1"/></listOfReactants>'
                '<listOfProducts><speciesReference species="Sink" stoichiometry="1"/></listOfProducts>'
                '<kineticLaw><math><apply><divide/><ci>Src</ci><cn>2</cn></apply></math></kineticLaw>'
                '</reaction></listOfReactions>'
                '</model></sbml>\n',
                '{"model": "const_source", "rates": {"flow": 2.5}, "species": {"Sink": 7.5, "Src": 5.0}}\n',
            ),
            (
                emit_sbml('<bio>&"__INSERT_TABLE__"\n</bio>').replace(D, 's4X'),
                '<bio>&"s4X"\n</bio>',
            ),
        ],
        [
            '<sbml><model id="bad"><listOfReactions><reaction id="r1"><listOfReactants><speciesReference species="NOPE"/></listOfReactants><kineticLaw><math><cn>1</cn></math></kineticLaw></reaction></listOfReactions></model></sbml>',
            '<sbml/>',
        ],
    ),
    'rlmeta66024': (
        'rlmeta',
        'Rickard Lindberg PEG/OMeta-style parser-compiler language with rules, ordered choice, char classes, bindings and semantic actions / CPython WASI',
        'https://pldb.io/concepts/rlmeta.html',
        [
            (
                'Calc {\n'
                '  num = [0-9]+:ds -> int(join(ds, ""))\n'
                '  expr = num:a "+" num:b -> str(a + b)\n'
                '}\n'
                '#run Calc.expr "12+30"\n',
                '42',
            ),
            (
                'Csv {\n'
                '  word = [a-z]+:cs -> join(cs, "")\n'
                '  rest = ("," word:w -> w)*\n'
                '  line = word:first rest:more -> first + "|" + join(more, "|")\n'
                '}\n'
                '#run Csv.line "foo,bar,baz"\n',
                'foo|bar|baz',
            ),
            (
                'Helpers {\n'
                '  ident = [a-z_]+:cs -> join(cs, "")\n'
                '}\n'
                'Main {\n'
                '  pair = Helpers.ident:k "=" ("true" | "false"):v -> [k ":" v]\n'
                '}\n'
                '#run Main.pair "ok=true"\n',
                'ok:true',
            ),
            (
                emit_rlmeta('R1\n"__INSERT_TABLE__"\\R2\n').replace(D, 'r3X'),
                'R1\n"r3X"\\R2\n',
            ),
        ],
        ['G { a = "x" }\n#run G.a "y"\n', 'G { a = "x" }\n'],
    ),
    'omgidl66024': (
        'OMG IDL',
        'OMG Interface Definition Language 4.2 parser, preprocessor, constant expression evaluator and schema resolver / CPython WASI',
        'https://pldb.io/concepts/omg-idl.html',
        [
            (
                '#define BASE 16\n'
                'module Math {\n'
                '  const long MASK = (BASE | 0x0a) + (1 << 4);\n'
                '  enum Kind { INT_T, STR_T };\n'
                '};\n',
                '{"definitions": [{"body": [{"kind": "const", "name": "MASK", "type": "long", "value": 42}, {"kind": "enum", "name": "Kind", "values": ["INT_T", "STR_T"]}], "kind": "module", "name": "Math"}]}\n',
            ),
            (
                'typedef sequence<octet, 16> Bytes;\n'
                'struct Point { double x; double y; };\n'
                'union Value switch (long) {\n'
                '  case 1: long i;\n'
                '  default: string s;\n'
                '};\n',
                '{"definitions": [{"kind": "typedef", "name": "Bytes", "type": "sequence<octet,16>"}, {"fields": [{"name": "x", "type": "double"}, {"name": "y", "type": "double"}], "kind": "struct", "name": "Point"}, {"arms": [{"labels": [1], "name": "i", "type": "long"}, {"labels": ["default"], "name": "s", "type": "string"}], "kind": "union", "name": "Value", "switch": "long"}]}\n',
            ),
            (
                'exception BadArg { string msg; };\n'
                'interface Base { readonly attribute long id; };\n'
                'interface Calc : Base { long add(in long a, in long b) raises (BadArg); };\n',
                '{"definitions": [{"fields": [{"name": "msg", "type": "string"}], "kind": "exception", "name": "BadArg"}, {"bases": [], "kind": "interface", "members": [{"kind": "attribute", "name": "id", "readonly": true, "type": "long"}], "name": "Base"}, {"bases": ["Base"], "kind": "interface", "members": [{"kind": "op", "name": "add", "params": [{"dir": "in", "name": "a", "type": "long"}, {"dir": "in", "name": "b", "type": "long"}], "raises": ["BadArg"], "ret": "long"}], "name": "Calc"}]}\n',
            ),
            (
                emit_omgidl('O1\n"__INSERT_TABLE__"\\O2\n').replace(D, 'o2X'),
                'O1\n"o2X"\\O2\n',
            ),
        ],
        ['interface Bad { void f(in long x) };', 'const long X = 1 / 0;'],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66024a.py', k], tests, ref)

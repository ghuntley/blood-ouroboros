"""Builder module for Wave 660 Lane 14b (exp66014b): 4 CPython WASI-hosted languages."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_cranelift(raw):
    left, right = raw.split(D)
    data_lines = []
    syms = []
    idx = 0
    for c in _chunk(left):
        data_lines.append(f'data %c{idx} = "{_esc_cstr(c)}"\n')
        syms.append(f'%c{idx}')
        idx += 1
    data_lines.append(f'data %ctbl = "{D}"\n')
    syms.append('%ctbl')
    for c in _chunk(right):
        data_lines.append(f'data %c{idx} = "{_esc_cstr(c)}"\n')
        syms.append(f'%c{idx}')
        idx += 1

    fn_lines = ['function %main() -> i64 {\n']
    for i, sym in enumerate(syms):
        fn_lines.append(f'  gv{i} = symbol {sym}\n')
    fn_lines.append('  sig0 = (i64, i64) -> i64\n')
    fn_lines.append('  fn0 = %write_bytes(sig0)\n')
    fn_lines.append('block0:\n')
    v = 0
    for i in range(len(syms)):
        fn_lines.append(f'  v{v} = symbol_value.i64 gv{i}\n')
        fn_lines.append(f'  v{v + 1} = symbol_size.i64 gv{i}\n')
        fn_lines.append(f'  call fn0(v{v}, v{v + 1})\n')
        v += 2
    fn_lines.append(f'  v{v} = iconst.i64 0\n')
    fn_lines.append(f'  return v{v}\n')
    fn_lines.append('}\n')
    return _make_source(raw, ''.join(data_lines + fn_lines), 'cranelift66014')


def _esc_mxml_script_str(s):
    return _esc_cstr(s).replace(']]>', ']\\x5d>')


def emit_mxml(raw):
    left, right = raw.split(D)
    parts = [
        '<mx:Application xmlns:mx="http://www.adobe.com/2006/mxml">\n'
        '<mx:Script><![CDATA[\n'
    ]
    for c in _chunk(left):
        parts.append(f'  write("{_esc_mxml_script_str(c)}");\n')
    parts.append(f'  write("{D}");\n')
    for c in _chunk(right):
        parts.append(f'  write("{_esc_mxml_script_str(c)}");\n')
    parts.append(']]></mx:Script>\n</mx:Application>\n')
    return _make_source(raw, ''.join(parts), 'mxml66014')


def _esc_pod6_output(s, at_line_start):
    out = []
    i = 0
    n = len(s)
    line_start = at_line_start
    while i < n:
        ch = s[i]
        o = ord(ch)
        if line_start and ch == '=':
            out.append('E<61>')
            line_start = False
            i += 1
        elif ch == 'E' and i + 1 < n and s[i + 1] == '<':
            out.append('E<69>')
            line_start = False
            i += 1
        elif ch == '\n':
            out.append('\n')
            line_start = True
            i += 1
        elif ch == '\r':
            out.append('E<13>')
            line_start = False
            i += 1
        elif o < 32 and ch != '\t':
            out.append(f'E<{o}>')
            line_start = False
            i += 1
        else:
            out.append(ch)
            line_start = False
            i += 1
    return ''.join(out), line_start


def emit_pod6(raw):
    left, right = raw.split(D)
    esc_left, ls = _esc_pod6_output(left, True)
    # D starts with '_' so line_start after D is False
    esc_right, _ = _esc_pod6_output(right, False)
    text = f'=begin output :allow<E>\n{esc_left}{D}{esc_right}\n=end output\n'
    return _make_source(raw, text, 'pod66014')


def emit_nhx(raw):
    left, right = raw.split(D)
    text = "'" + left.replace("'", "''") + D + right.replace("'", "''") + "';\n"
    return _make_source(raw, text, 'nhx66014')


wrap = {
    'cranelift66014': emit_cranelift,
    'mxml66014': emit_mxml,
    'pod66014': emit_pod6,
    'nhx66014': emit_nhx,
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
    'cranelift66014': (
        'Cranelift',
        'Cranelift SSA compiler IR (.clif) with function/block verification, icmp/brif/jump, stack slots, calls and data symbols / CPython WASI',
        'https://cranelift.readthedocs.io/en/latest/ir.html',
        [
            (
                '; Sum 1..10 via multi-block loop\n'
                'function %main() -> i64 {\n'
                '  sig0 = (i64) -> i64\n'
                '  fn0 = %write_i64(sig0)\n'
                'block0:\n'
                '  v0 = iconst.i64 1\n'
                '  v1 = iconst.i64 0\n'
                '  jump block1(v0, v1)\n'
                'block1(v2: i64, v3: i64):\n'
                '  v4 = iconst.i64 10\n'
                '  v5 = icmp sle v2, v4\n'
                '  brif v5, block2, block3\n'
                'block2:\n'
                '  v6 = iadd v3, v2\n'
                '  v7 = iadd_imm v2, 1\n'
                '  jump block1(v7, v6)\n'
                'block3:\n'
                '  call fn0(v3)\n'
                '  return v3\n'
                '}\n',
                '55',
            ),
            (
                'function %fact(i64) -> i64 {\n'
                'block0(v0: i64):\n'
                '  v1 = iconst.i64 1\n'
                '  v2 = icmp sle v0, v1\n'
                '  brif v2, block1, block2\n'
                'block1:\n'
                '  return v1\n'
                'block2:\n'
                '  v3 = isub v0, v1\n'
                '  v4 = call %fact(v3)\n'
                '  v5 = imul v0, v4\n'
                '  return v5\n'
                '}\n'
                'function %main() -> i64 {\n'
                '  ss0 = stack_slot 8\n'
                '  sig0 = (i64) -> i64\n'
                '  fn0 = %write_i64(sig0)\n'
                'block0:\n'
                '  v0 = iconst.i64 6\n'
                '  v1 = call %fact(v0)\n'
                '  stack_store v1, ss0\n'
                '  v2 = stack_load.i64 ss0\n'
                '  call fn0(v2)\n'
                '  return v2\n'
                '}\n',
                '720',
            ),
            (
                'data %lbl = "CLIF="\n'
                'function %main() -> i64 {\n'
                '  gv0 = symbol %lbl\n'
                '  sig0 = (i64, i64) -> i64\n'
                '  fn0 = %write_bytes(sig0)\n'
                '  sig1 = (i64) -> i64\n'
                '  fn1 = %write_i64(sig1)\n'
                'block0:\n'
                '  v0 = symbol_value.i64 gv0\n'
                '  v1 = symbol_size.i64 gv0\n'
                '  call fn0(v0, v1)\n'
                '  v2 = iconst.i64 6\n'
                '  v3 = iconst.i64 7\n'
                '  v4 = imul v2, v3\n'
                '  call fn1(v4)\n'
                '  return v4\n'
                '}\n',
                'CLIF=42',
            ),
            (
                emit_cranelift('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'function %bad() -> i64 {\nblock0:\n  v0 = iconst.i64 1\n  v0 = iconst.i64 2\n  return v0\n}\n',
            'function %noret() -> i64 {\nblock0:\n  v0 = iconst.i64 1\n}\n',
        ],
    ),
    'mxml66014': (
        'MXML',
        'Macromedia/Adobe Flex declarative XML UI & ActionScript application language (<mx:Application>, <mx:Script>, {binding}, Repeater, Model) / CPython WASI',
        'https://en.wikipedia.org/wiki/MXML',
        [
            (
                '<mx:Application xmlns:mx="http://www.adobe.com/2006/mxml">\n'
                '  <mx:Script><![CDATA[\n'
                '    [Bindable]\n'
                '    public var count:int = 6;\n'
                '    private function calc(n:int):int {\n'
                '      return n * (n + 1);\n'
                '    }\n'
                '  ]]></mx:Script>\n'
                '  <mx:Panel title="Demo">\n'
                '    <mx:Label text="val={calc(count)}"/>\n'
                '  </mx:Panel>\n'
                '</mx:Application>\n',
                '[Panel title=Demo]\n[Label] val=42\n',
            ),
            (
                '<mx:Application xmlns:mx="http://www.adobe.com/2006/mxml">\n'
                '  <mx:Array id="nums">\n'
                '    <mx:Number>10</mx:Number>\n'
                '    <mx:Number>20</mx:Number>\n'
                '  </mx:Array>\n'
                '  <mx:Repeater id="rp" dataProvider="{nums}">\n'
                '    <mx:Label text="item={rp.currentItem * 2}"/>\n'
                '  </mx:Repeater>\n'
                '</mx:Application>\n',
                '[Label] item=20\n[Label] item=40\n',
            ),
            (
                '<mx:Application xmlns:mx="http://www.adobe.com/2006/mxml">\n'
                '  <mx:Model id="cfg">\n'
                '    <host>flex.local</host>\n'
                '  </mx:Model>\n'
                '  <mx:Button label="Connect {cfg.host}"/>\n'
                '</mx:Application>\n',
                '[Button] Connect flex.local\n',
            ),
            (
                emit_mxml('a"b\\c]]>\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c]]>\nd\nZ',
            ),
        ],
        [
            '<mx:Application><mx:Panel></mx:VBox></mx:Application>\n',
            '<OtherRoot/>\n',
        ],
    ),
    'pod66014': (
        'Pod6',
        'Raku Plain Old Documentation markup language (=begin/=end, =headN, =para, =item, =table, =output, B<>/I<>/C<>/L<>/E<>/Z<>) / CPython WASI',
        'https://pod6.in',
        [
            (
                '=begin pod\n'
                '=head1 Guide\n'
                '=para Use B<bold>, C<code()>, and Z<hidden>L<Pod6|https://pod6.in>.\n'
                '=end pod\n',
                '# Guide\nUse **bold**, `code()`, and [Pod6](https://pod6.in).\n',
            ),
            (
                '=begin pod\n'
                '=item First\n'
                '=item2 Sub\n'
                '=begin table\n'
                'Lang | Year\n'
                '-----+-----\n'
                'Pod6 | 2019\n'
                '=end table\n'
                '=end pod\n',
                '* First\n  * Sub\n| Lang | Year |\n| Pod6 | 2019 |\n',
            ),
            (
                '=begin pod\n'
                '=comment ignored block\n'
                '=para Angle E<lt>ampE<amp>gtE<gt>.\n'
                '=end pod\n',
                'Angle <amp&gt>.\n',
            ),
            (
                emit_pod6('=head1 x\nE<lt>a\nb\r\n__INSERT_TABLE__').replace(D, 'Z'),
                '=head1 x\nE<lt>a\nb\r\nZ',
            ),
        ],
        [
            '=begin pod\n=para B<unclosed\n=end pod\n',
            '=begin pod\n=para hello\n',
        ],
    ),
    'nhx66014': (
        'The New Hampshire X Format',
        'NHX extended Newick phylogenetic tree format with clade hierarchy, branch lengths and [&&NHX:K=V] annotations / CPython WASI',
        'https://web.archive.org/web/20020819032848/http://www.genetics.wustl.edu/eddy/forester/NHX.html',
        [
            (
                '((human:0.1[&&NHX:S=HUMAN:T=9606],chimp:0.12[&&NHX:S=CHIMP]):0.3[&&NHX:B=98:D=N],mouse:0.4[&&NHX:S=MOUSE])root[&&NHX:D=Y];\n',
                '{"leaves": ["human", "chimp", "mouse"], "nodes": 5, "total_branch_length": 0.92, "annotations": {"root": {"D": "Y"}, "root.0": {"B": "98", "D": "N"}, "human": {"S": "HUMAN", "T": "9606"}, "chimp": {"S": "CHIMP"}, "mouse": {"S": "MOUSE"}}, "newick": "((human:0.1,chimp:0.12):0.3,mouse:0.4)root;"}\n',
            ),
            (
                '(A:1.5,B:2.5)AB;\n',
                '{"leaves": ["A", "B"], "nodes": 3, "total_branch_length": 4.0, "annotations": {}, "newick": "(A:1.5,B:2.5)AB;"}\n',
            ),
            (
                '(X[&&NHX:E=1.1.1.1]:0.5,(Y:0.25,Z:0.25)YZ[&&NHX:B=100]:0.5)top;\n',
                '{"leaves": ["X", "Y", "Z"], "nodes": 5, "total_branch_length": 1.5, "annotations": {"X": {"E": "1.1.1.1"}, "YZ": {"B": "100"}}, "newick": "(X:0.5,(Y:0.25,Z:0.25)YZ:0.5)top;"}\n',
            ),
            (
                emit_nhx("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        [
            '((A:0.1,B:0.2);\n',
            '(A:bad,B:0.1);\n',
            '(A[&&NHX:BADTAG],B);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66014b.py', k], tests, ref)

"""Wave 660 Lane 03 (`exp66003`): 6 distinct, publicly specified languages."""

import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    obj = Source(text)
    obj.raw = raw
    obj.k = k
    return obj


def _esc_c(s):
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


def emit_swiftpar(raw):
    left, right = raw.split(D, 1)
    code = f'tracef("%s", "{_esc_c(left)}{D}{_esc_c(right)}");\n'
    return _make_source(raw, code, 'swiftpar66003')


def _tape_emit_str(parts, s):
    # VHS strings don't use backslash escapes; pick delimiter not in run
    for run in re.findall(r"[^\n\r\t\"'`]+|.", s, re.S):
        if run == '\n':
            parts.append('Enter\n')
        elif run == '\r':
            parts.append('Ctrl+M\n')
        elif run == '\t':
            parts.append('Tab\n')
        elif '"' not in run:
            parts.append(f'Type "{run}"\n')
        elif "'" not in run:
            parts.append(f"Type '{run}'\n")
        elif '`' not in run:
            parts.append(f'Type `{run}`\n')
        else:
            # Split into individual single chars
            for ch in run:
                if ch == '"':
                    parts.append("Type '\"'\n")
                else:
                    parts.append(f'Type "{ch}"\n')


def emit_tape(raw):
    left, right = raw.split(D, 1)
    parts = []
    if left:
        _tape_emit_str(parts, left)
    parts.append(f'Type "{D}"\n')
    if right:
        _tape_emit_str(parts, right)
    return _make_source(raw, ''.join(parts), 'tape66003')


def _ninja_emit_seg(cmds, s):
    # Split on control chars (\n, \r, \t) and emit printf commands; escape $ -> $$ and ' -> '\''
    for run in re.findall(r"[^\n\r\t]+|.", s, re.S):
        if run == '\n':
            cmds.append("printf '\\n'")
        elif run == '\r':
            cmds.append("printf '\\r'")
        elif run == '\t':
            cmds.append("printf '\\t'")
        else:
            sq = run.replace("'", "'\\''").replace('$', '$$')
            cmds.append(f"printf '%s' '{sq}'")


def emit_ninja(raw):
    left, right = raw.split(D, 1)
    cmds = []
    if left:
        _ninja_emit_seg(cmds, left)
    cmds.append(f"printf '%s' '{D}'")
    if right:
        _ninja_emit_seg(cmds, right)
    code = f"rule emit\n  command = {' ; '.join(cmds)}\nbuild out: emit\ndefault out\n"
    return _make_source(raw, code, 'ninja66003')


def _xml_emit_msg(parts, s):
    for run in re.findall(r"[^\r\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+|.", s, re.S):
        o = ord(run[0])
        if o == 13 or (o < 32 and o not in (9, 10)) or o == 127:
            parts.append(f'<t:msg>&#{o};</t:msg>')
        else:
            parts.append('<t:msg><![CDATA[' + run.replace(']]>', ']]]]><![CDATA[>') + ']]></t:msg>')


def emit_trex(raw):
    left, right = raw.split(D, 1)
    parts = []
    if left:
        _xml_emit_msg(parts, left)
    parts.append(f'<t:msg>{D}</t:msg>')
    if right:
        _xml_emit_msg(parts, right)
    code = (
        '<grammar xmlns:t="urn:trex:msg">\n'
        '  <start>\n'
        f'    <notAllowed>{"".join(parts)}</notAllowed>\n'
        '  </start>\n'
        '</grammar>\n'
        '---\n'
        '<doc/>\n'
    )
    return _make_source(raw, code, 'trex66003')


def emit_linkml(raw):
    left, right = raw.split(D, 1)
    code = (
        'id: https://example.org/emit\n'
        'name: emit\n'
        'classes:\n'
        '  Emit:\n'
        '    tree_root: true\n'
        '    attributes:\n'
        '      payload:\n'
        '        required: true\n'
        f'        message: "{_esc_c(left)}{D}{_esc_c(right)}"\n'
        '---\n'
        '{}\n'
    )
    return _make_source(raw, code, 'linkml66003')


def _vbs_expr(s):
    parts = []
    for run in re.findall(r"[^\r\n\t]+|.", s, re.S):
        if run == '\n':
            parts.append('vbLf')
        elif run == '\r':
            parts.append('vbCr')
        elif run == '\t':
            parts.append('vbTab')
        else:
            parts.append('"' + run.replace('"', '""') + '"')
    return ' & '.join(parts) if parts else '""'


def emit_vbscript(raw):
    left, right = raw.split(D, 1)
    exprs = []
    if left:
        exprs.append(_vbs_expr(left))
    exprs.append(f'"{D}"')
    if right:
        exprs.append(_vbs_expr(right))
    code = f'WScript.StdOut.Write {" & ".join(exprs)}\n'
    return _make_source(raw, code, 'vbscript66003')


def _slot(s):
    tok = '@TBL66003@'
    while tok in s:
        tok = '@' + tok + '@'
    return tok


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"const d = {json.dumps(D)};\nstd.out.puts({tpl}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"d = {json.dumps(D)}\nprint({tpl}.replace({json.dumps(slot)}, d), end='')\n"


SPECS = {
    'swiftpar66003': (
        'Swift (parallel scripting language)',
        'UChicago/Argonne implicitly parallel dataflow scripting language (type, futures, foreach, iterate, tracef) / CPython WASI',
        'https://en.wikipedia.org/wiki/Swift_(parallel_scripting_language)',
        emit_swiftpar,
        [
            (
                'int y = x + 10;\n'
                'int x = 32;\n'
                'tracef("%d\\n", y);\n',
                '42\n',
            ),
            (
                '(int sum, int prod) calc(int a, int b) {\n'
                '  sum = a + b;\n'
                '  prod = a * b;\n'
                '}\n'
                'int s;\n'
                'int p;\n'
                '(s, p) = calc(6, 7);\n'
                'tracef("%d:%d\\n", s, p);\n',
                '13:42\n',
            ),
            (
                'type Person { string name; int id; }\n'
                'Person p;\n'
                'p.name = "Ada";\n'
                'p.id = 7;\n'
                'int arr[] = [1:3];\n'
                'foreach v, i in arr {\n'
                '  tracef("%s[%d]=%d;", p.name, i, v);\n'
                '}\n',
                'Ada[0]=1;Ada[1]=2;Ada[2]=3;',
            ),
            (
                'iterate i {\n'
                '  tracef("%d", i);\n'
                '} until (i >= 2);\n',
                '012',
            ),
        ],
        'int a = b + 1;\nint b = a + 1;\ntracef("%d", a);\n',
    ),
    'tape66003': (
        'Tape',
        'Charmbracelet VHS .tape terminal automation scripting language (Set, Env, Hide/Show, Type, Left, Backspace, Copy/Paste) / CPython WASI',
        'https://github.com/charmbracelet/vhs',
        emit_tape,
        [
            (
                'Output demo.gif\n'
                'Set Shell bash\n'
                'Set FontSize 20\n'
                'Type "hello"\n'
                'Space\n'
                'Type "world"\n'
                'Enter\n',
                'hello world\n',
            ),
            (
                'Hide\n'
                'Type "secret"\n'
                'Enter\n'
                'Show\n'
                'Type "abxd"\n'
                'Left 2\n'
                'Delete 1\n'
                'Type "c"\n'
                'End\n'
                'Type "!"\n',
                'abcd!',
            ),
            (
                'Env GREETING "Hi"\n'
                'Copy "Ada"\n'
                'Type "$GREETING "\n'
                'Paste\n'
                'Tab\n'
                'Type "ok"\n',
                'Hi Ada\tok',
            ),
            (
                'Type "foo12"\n'
                'Backspace 2\n'
                'Ctrl+M\n'
                'Type "bar"\n',
                'foo\rbar',
            ),
        ],
        'Type "ok"\nSet FontSize 24\n',
    ),
    'ninja66003': (
        'Ninja',
        'Ninja build dependency graph language (variables, rule, pool, build edges, phony, default, topological ordering) / CPython WASI',
        'https://ninja-build.org/manual.html',
        emit_ninja,
        [
            (
                'rule emit\n'
                '  command = printf "%s:%s\\n" "$in" "$out"\n'
                'rule step\n'
                '  command = echo "build $out"\n'
                'build mid.o: step src.c\n'
                'build app: emit mid.o\n'
                'default app\n',
                'build mid.o\nmid.o:app\n',
            ),
            (
                'cc = clang\n'
                'cflags = -O2\n'
                'pool link_pool\n'
                '  depth = 1\n'
                'rule compile\n'
                '  command = $cc $cflags -c $in -o $out\n'
                '  description = CC $out ($cflags)\n'
                'rule link\n'
                '  command = $cc $in -o $out\n'
                '  description = LD $out\n'
                '  pool = link_pool\n'
                'build a.o: compile a.c\n'
                'build b.o: compile b.c\n'
                '  cflags = -O0\n'
                'build main: link a.o b.o\n'
                'build all: phony main\n'
                'default all\n',
                'CC a.o (-O2)\nCC b.o (-O0)\nLD main\n',
            ),
            (
                'msg = Hi$$\n'
                'rule say\n'
                '  command = printf \'%s\' "$msg" ; printf \'\\n\'\n'
                'build out: say\n',
                'Hi$\n',
            ),
            (
                'rule first\n'
                '  command = echo -n "A"\n'
                'rule second\n'
                '  command = echo -n "B"\n'
                'build x: first\n'
                'build y: second || x\n'
                'default y\n',
                'AB',
            ),
        ],
        'rule r\n  command = echo $out\nbuild a: r b\nbuild b: r a\n',
    ),
    'trex66003': (
        'Trex',
        'James Clark 2001 TREX XML Tree Regular Expressions grammar & validator (<grammar>, <define>, <ref>, <element>, <interleave>) / CPython WASI',
        'https://pldb.io/concepts/trex.html',
        emit_trex,
        [
            (
                '<grammar>\n'
                '  <start><element name="book"><ref name="meta"/></element></start>\n'
                '  <define name="meta"><interleave><element name="title"><anyString/></element><element name="year"><data type="integer"/></element></interleave></define>\n'
                '</grammar>\n'
                '---\n'
                '<book><year>2001</year><title>TREX</title></book>\n',
                'valid\n',
            ),
            (
                '<element name="list">\n'
                '  <attribute name="kind"><choice><string>a</string><string>b</string></choice></attribute>\n'
                '  <oneOrMore><element name="item"><anyString/></element></oneOrMore>\n'
                '</element>\n'
                '---\n'
                '<list kind="b"><item>one</item><item>two</item></list>\n',
                'valid\n',
            ),
            (
                '<element name="pair">\n'
                '  <element name="x"><data type="integer"/></element>\n'
                '  <optional><element name="y"><string>ok</string></element></optional>\n'
                '</element>\n'
                '---\n'
                '<pair><x>42</x></pair>\n',
                'valid\n',
            ),
            (
                '<element name="cfg"><notAllowed msg="bad cfg"/></element>\n'
                '---\n'
                '<cfg/>\n',
                'bad cfg',
            ),
        ],
        '<grammar><start><ref name="missing"/></start></grammar>\n---\n<doc/>\n',
    ),
    'linkml66003': (
        'LinkML',
        'Linked Data Modeling Language YAML schema & validator (classes, is_a, mixins, slots, enums, ranges, patterns) / CPython WASI',
        'https://linkml.io/',
        emit_linkml,
        [
            (
                'id: https://example.org/p\n'
                'classes:\n'
                '  Named:\n'
                '    attributes:\n'
                '      name:\n'
                '        range: string\n'
                '        required: true\n'
                '  Person:\n'
                '    is_a: Named\n'
                '    tree_root: true\n'
                '    attributes:\n'
                '      age:\n'
                '        range: integer\n'
                '        minimum_value: 0\n'
                '---\n'
                'name: Ada\n'
                'age: 36\n',
                'valid\n',
            ),
            (
                'id: https://example.org/e\n'
                'enums:\n'
                '  Color:\n'
                '    permissible_values:\n'
                '      red: {}\n'
                '      blue: {}\n'
                'slots:\n'
                '  tags:\n'
                '    range: string\n'
                '    multivalued: true\n'
                'classes:\n'
                '  Item:\n'
                '    slots: [tags]\n'
                '    attributes:\n'
                '      color:\n'
                '        range: Color\n'
                '        required: true\n'
                '---\n'
                '{"color": "blue", "tags": ["fast", "clean"]}\n',
                'valid\n',
            ),
            (
                'id: https://example.org/r\n'
                'classes:\n'
                '  Code:\n'
                '    attributes:\n'
                '      code:\n'
                '        pattern: "^[A-Z]{3}$"\n'
                '        message: "BAD_CODE\\n"\n'
                '---\n'
                'code: "12"\n',
                'BAD_CODE\n',
            ),
            (
                'id: https://example.org/m\n'
                'classes:\n'
                '  Box:\n'
                '    attributes:\n'
                '      weight:\n'
                '        range: integer\n'
                '        maximum_value: 100\n'
                '        message: "TOO_HEAVY"\n'
                '---\n'
                'weight: 120\n',
                'TOO_HEAVY',
            ),
        ],
        'id: bad\nclasses:\n  A:\n    is_a: B\n  B:\n    is_a: A\n---\n{}\n',
    ),
    'vbscript66003': (
        'VBScript',
        'Microsoft Visual Basic Scripting Edition (Option Explicit, Variant Dim, Sub/Function, Class/Property, For Each, Execute/Eval) / CPython WASI',
        'https://en.wikipedia.org/wiki/VBScript',
        emit_vbscript,
        [
            (
                'Option Explicit\n'
                'Dim a, b\n'
                'a = 6\n'
                'b = 7\n'
                'WScript.Echo a * b\n',
                '42\n',
            ),
            (
                'Class Counter\n'
                '  Dim n\n'
                '  Sub Class_Initialize()\n'
                '    n = 10\n'
                '  End Sub\n'
                '  Sub Inc(ByVal x)\n'
                '    n = n + x\n'
                '  End Sub\n'
                '  Property Get Value()\n'
                '    Value = n\n'
                '  End Property\n'
                'End Class\n'
                'Dim c\n'
                'Set c = New Counter\n'
                'c.Inc 5\n'
                'WScript.StdOut.Write CStr(c.Value)\n',
                '15',
            ),
            (
                'Dim d, k\n'
                'Set d = CreateObject("Scripting.Dictionary")\n'
                'd.Add "Ada", 1\n'
                'd.Add "Bob", 2\n'
                'For Each k In d\n'
                '  WScript.StdOut.Write k & "=" & CStr(d.Item(k)) & ";"\n'
                'Next\n',
                'Ada=1;Bob=2;',
            ),
            (
                'On Error Resume Next\n'
                'Err.Raise 9, "test", "boom"\n'
                'If Err.Number <> 0 Then\n'
                '  WScript.StdOut.Write Err.Description\n'
                'End If\n',
                'boom',
            ),
        ],
        'Option Explicit\nx = 10\nWScript.Echo x\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66003a.py', k], tests, ref)

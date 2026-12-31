"""Builder module for Wave 660 Lane 19 (exp66019): 8 distinct languages."""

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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_tal_py_attr(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
        elif ch == '"':
            out.append('\\x22')
        elif ch == '&':
            out.append('&amp;')
        elif ch == '<':
            out.append('&lt;')
        elif ch == '>':
            out.append('&gt;')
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


def _esc_xml_text(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '&':
            out.append('&amp;')
        elif ch == '<':
            out.append('&lt;')
        elif ch == '>':
            out.append('&gt;')
        elif o == 0:
            out.append('<xt3d-char code="0"/>')
        elif (o < 32 and o not in (9, 10, 13)) or o >= 127:
            out.append(f'&#{o};')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _split_raw(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    return raw.split(D)


def _make_source(raw, text, k):
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_ppc(raw):
    left, right = _split_raw(raw)
    data = ['.data\n']
    syms = []
    idx = 0
    for c in _chunk(left):
        data.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\n')
        data.append(f'l{idx} = . - c{idx}\n')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1
    data.append(f'ctbl: .ascii "{D}"\n')
    data.append('ltbl = . - ctbl\n')
    syms.append(('ctbl', 'ltbl'))
    for c in _chunk(right):
        data.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\n')
        data.append(f'l{idx} = . - c{idx}\n')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1

    text = ['.text\n', '.globl _start\n', '_start:\n']
    for cs, ls in syms:
        text.append('  li r0, 4\n')
        text.append('  li r3, 1\n')
        text.append(f'  la r4, {cs}\n')
        text.append(f'  lis r5, {ls}@ha\n')
        text.append(f'  addi r5, r5, {ls}@l\n')
        text.append('  sc\n')
    text.append('  li r0, 1\n')
    text.append('  li r3, 0\n')
    text.append('  sc\n')
    return _make_source(raw, ''.join(data + text), 'ppc66019')


def emit_spirv(raw):
    left, right = _split_raw(raw)
    hdr = [
        'OpCapability Shader\n',
        '%dbg = OpExtInstImport "NonSemantic.DebugPrintf"\n',
        'OpMemoryModel Logical GLSL450\n',
        'OpEntryPoint GLCompute %main "main"\n',
        '%void = OpTypeVoid\n',
        '%fn_t = OpTypeFunction %void\n',
        '%fmt = OpString "%s"\n',
    ]
    sids = []
    idx = 0
    for c in _chunk(left):
        hdr.append(f'%s{idx} = OpString "{_esc_cstr(c)}"\n')
        sids.append(f'%s{idx}')
        idx += 1
    hdr.append(f'%sd = OpString "{D}"\n')
    sids.append('%sd')
    for c in _chunk(right):
        hdr.append(f'%s{idx} = OpString "{_esc_cstr(c)}"\n')
        sids.append(f'%s{idx}')
        idx += 1

    body = [
        '%main = OpFunction %void None %fn_t\n',
        '%entry = OpLabel\n',
    ]
    for sid in sids:
        body.append(f'OpExtInst %void %dbg 1 %fmt {sid}\n')
    body.extend(['OpReturn\n', 'OpFunctionEnd\n'])
    return _make_source(raw, ''.join(hdr + body), 'spirv66019')


def emit_tal(raw):
    left, right = _split_raw(raw)
    parts = ['<tal:root tal:omit-tag="">']
    for c in _chunk(left):
        parts.append(f'<tal:b tal:replace="structure python:\'{_esc_tal_py_attr(c)}\'"/>')
    parts.append(f'<tal:b tal:replace="structure python:\'{D}\'"/>')
    for c in _chunk(right):
        parts.append(f'<tal:b tal:replace="structure python:\'{_esc_tal_py_attr(c)}\'"/>')
    parts.append('</tal:root>')
    return _make_source(raw, ''.join(parts), 'tal66019')


def emit_xt3d(raw):
    left, right = _split_raw(raw)
    parts = [
        '<xt3d-program>\n'
        '<xt3d-transformation>\n'
        '  <xt3d-macro>\n'
        '    <xt3d-clause>\n'
        '      <xt3d-input><doc><chunk><xt3d-bind name="s"/></chunk><xt3d-.../></doc></xt3d-input>\n'
        '      <xt3d-output><xt3d-text><xt3d-use name="s"/><xt3d-.../></xt3d-text></xt3d-output>\n'
        '    </xt3d-clause>\n'
        '  </xt3d-macro>\n'
        '</xt3d-transformation>\n'
        '<doc>'
    ]
    for c in _chunk(left):
        parts.append(f'<chunk>{_esc_xml_text(c)}</chunk>')
    parts.append(f'<chunk>{D}</chunk>')
    for c in _chunk(right):
        parts.append(f'<chunk>{_esc_xml_text(c)}</chunk>')
    parts.append('</doc>\n</xt3d-program>\n')
    return _make_source(raw, ''.join(parts), 'xt3d66019')


def emit_jgf(raw):
    left, right = _split_raw(raw)
    nodes = {}
    edges = []
    prev = None
    idx = 0
    for c in _chunk(left):
        nid = f'n{idx}'
        nodes[nid] = {'label': c}
        if prev is not None:
            edges.append({'source': prev, 'target': nid})
        prev = nid
        idx += 1
    nodes['nd'] = {'label': D}
    if prev is not None:
        edges.append({'source': prev, 'target': 'nd'})
    prev = 'nd'
    for c in _chunk(right):
        nid = f'n{idx}'
        nodes[nid] = {'label': c}
        edges.append({'source': prev, 'target': nid})
        prev = nid
        idx += 1
    doc = {
        'graph': {
            'directed': True,
            'nodes': nodes,
            'edges': edges,
            'metadata': {'jgf_chain': True},
        }
    }
    return _make_source(raw, json.dumps(doc, separators=(',', ':'), ensure_ascii=True) + '\n', 'jgf66019')


def emit_workfl(raw):
    left, right = _split_raw(raw)
    lines = [f'#@emit {json.dumps(c, ensure_ascii=True)}' for c in _chunk(left)]
    lines.append(f'#@emit <<<{D}>>>')
    lines.extend(f'#@emit {json.dumps(c, ensure_ascii=True)}' for c in _chunk(right))
    return _make_source(raw, '\n'.join(lines) + '\n', 'workfl66019')


def emit_slashdown(raw):
    left, right = _split_raw(raw)
    lines = [f'//@emit {json.dumps(c, ensure_ascii=True)}' for c in _chunk(left)]
    lines.append(f'//@emit <<<{D}>>>')
    lines.extend(f'//@emit {json.dumps(c, ensure_ascii=True)}' for c in _chunk(right))
    return _make_source(raw, '\n'.join(lines) + '\n', 'slashdown66019')


def emit_mmd(raw):
    left, right = _split_raw(raw)
    lines = [f'%%@emit {json.dumps(c, ensure_ascii=True)}' for c in _chunk(left)]
    lines.append(f'%%@emit <<<{D}>>>')
    lines.extend(f'%%@emit {json.dumps(c, ensure_ascii=True)}' for c in _chunk(right))
    return _make_source(raw, '\n'.join(lines) + '\n', 'mmd66019')


wrap = {
    'ppc66019': emit_ppc,
    'spirv66019': emit_spirv,
    'tal66019': emit_tal,
    'xt3d66019': emit_xt3d,
    'jgf66019': emit_jgf,
    'workfl66019': emit_workfl,
    'slashdown66019': emit_slashdown,
    'mmd66019': emit_mmd,
}


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right, ensure_ascii=True)
    return f"const d = '{D}';\nstd.out.puts({body}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right, ensure_ascii=True)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"


SPECS = {
    'ppc66019': (
        'PowerPC',
        '32-bit PowerPC RISC assembly (PPC32 GAS syntax, big-endian memory, GPR/CR/LR/CTR, Linux sc syscall ABI) / CPython WASI',
        'https://en.wikipedia.org/wiki/PowerPC',
        [
            (
                '.data\n'
                'msg: .ascii "hello ppc\\n"\n'
                'len = . - msg\n'
                '.text\n'
                '.globl _start\n'
                '_start:\n'
                '  la r4, msg\n'
                '  li r6, 5\n'
                '  mtctr r6\n'
                '  li r7, 0\n'
                'up:\n'
                '  lbzx r8, r4, r7\n'
                '  subi r8, r8, 32\n'
                '  stbx r8, r4, r7\n'
                '  addi r7, r7, 1\n'
                '  bdnz up\n'
                '  li r0, 4\n'
                '  li r3, 1\n'
                '  la r4, msg\n'
                '  li r5, len\n'
                '  sc\n'
                '  li r0, 1\n'
                '  li r3, 0\n'
                '  sc\n',
                'HELLO ppc\n',
            ),
            (
                '.bss\n'
                '.lcomm outbuf, 3\n'
                '.text\n'
                '.globl _start\n'
                'fact:\n'
                '  cmpwi r3, 1\n'
                '  ble base\n'
                '  stwu r1, -16(r1)\n'
                '  mflr r0\n'
                '  stw r0, 12(r1)\n'
                '  stw r3, 8(r1)\n'
                '  subi r3, r3, 1\n'
                '  bl fact\n'
                '  lwz r4, 8(r1)\n'
                '  mullw r3, r3, r4\n'
                '  lwz r0, 12(r1)\n'
                '  mtlr r0\n'
                '  addi r1, r1, 16\n'
                '  blr\n'
                'base:\n'
                '  li r3, 1\n'
                '  blr\n'
                '_start:\n'
                '  li r3, 5\n'
                '  bl fact\n'
                '  la r4, outbuf\n'
                '  li r5, 100\n'
                '  divw r6, r3, r5\n'
                '  addi r7, r6, 48\n'
                '  stb r7, 0(r4)\n'
                '  mullw r8, r6, r5\n'
                '  sub r3, r3, r8\n'
                '  li r5, 10\n'
                '  divw r6, r3, r5\n'
                '  addi r7, r6, 48\n'
                '  stb r7, 1(r4)\n'
                '  mullw r8, r6, r5\n'
                '  sub r3, r3, r8\n'
                '  addi r7, r3, 48\n'
                '  stb r7, 2(r4)\n'
                '  li r0, 4\n'
                '  li r3, 1\n'
                '  li r5, 3\n'
                '  sc\n'
                '  li r0, 1\n'
                '  li r3, 0\n'
                '  sc\n',
                '120',
            ),
            (
                '.data\n'
                'nums: .long 10, 20, 12\n'
                '.bss\n'
                '.lcomm buf, 2\n'
                '.text\n'
                '.globl _start\n'
                '_start:\n'
                '  lis r4, nums@ha\n'
                '  addi r4, r4, nums@l\n'
                '  lwz r5, 0(r4)\n'
                '  lwz r6, 4(r4)\n'
                '  lwz r7, 8(r4)\n'
                '  add r5, r5, r6\n'
                '  add r5, r5, r7\n'
                '  cmpwi r5, 42\n'
                '  bne fail\n'
                '  la r4, buf\n'
                '  li r6, 52\n'
                '  stb r6, 0(r4)\n'
                '  li r6, 50\n'
                '  stb r6, 1(r4)\n'
                '  li r0, 4\n'
                '  li r3, 1\n'
                '  li r5, 2\n'
                '  sc\n'
                'fail:\n'
                '  li r0, 1\n'
                '  li r3, 0\n'
                '  sc\n',
                '42',
            ),
            (
                emit_ppc('a"b\'c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\nd\nZ',
            ),
        ],
        [
            '.text\n.globl _start\n_start:\n  bogusppc r3, r4\n',
            '.text\nmain:\n  li r0, 1\n  sc\n',
            '.text\n.globl _start\n_start:\n  b missing_lbl\n',
        ],
    ),
    'spirv66019': (
        'spir-v',
        'Khronos SPIR-V intermediate language assembly (SSA %ids, OpType*/OpConstant/OpVariable/OpPhi/OpBranchConditional, NonSemantic.DebugPrintf) / CPython WASI',
        'https://www.khronos.org/registry/spir-v/papers/WhitePaper.html',
        [
            (
                'OpCapability Shader\n'
                '%dbg = OpExtInstImport "NonSemantic.DebugPrintf"\n'
                'OpMemoryModel Logical GLSL450\n'
                'OpEntryPoint GLCompute %main "main"\n'
                '%void = OpTypeVoid\n'
                '%bool = OpTypeBool\n'
                '%i32 = OpTypeInt 32 1\n'
                '%fn_t = OpTypeFunction %void\n'
                '%c0 = OpConstant %i32 0\n'
                '%c1 = OpConstant %i32 1\n'
                '%c11 = OpConstant %i32 11\n'
                '%fmt = OpString "sum=%d\\n"\n'
                '%main = OpFunction %void None %fn_t\n'
                '%entry = OpLabel\n'
                'OpBranch %loop\n'
                '%loop = OpLabel\n'
                '%i = OpPhi %i32 %c1 %entry %i_next %body\n'
                '%acc = OpPhi %i32 %c0 %entry %acc_next %body\n'
                '%cond = OpSLessThan %bool %i %c11\n'
                'OpBranchConditional %cond %body %done\n'
                '%body = OpLabel\n'
                '%acc_next = OpIAdd %i32 %acc %i\n'
                '%i_next = OpIAdd %i32 %i %c1\n'
                'OpBranch %loop\n'
                '%done = OpLabel\n'
                '%p = OpExtInst %void %dbg 1 %fmt %acc\n'
                'OpReturn\n'
                'OpFunctionEnd\n',
                'sum=55\n',
            ),
            (
                'OpCapability Shader\n'
                '%dbg = OpExtInstImport "NonSemantic.DebugPrintf"\n'
                'OpMemoryModel Logical GLSL450\n'
                'OpEntryPoint GLCompute %main "main"\n'
                '%void = OpTypeVoid\n'
                '%bool = OpTypeBool\n'
                '%i32 = OpTypeInt 32 1\n'
                '%fn_main = OpTypeFunction %void\n'
                '%fn_fact = OpTypeFunction %i32 %i32\n'
                '%c1 = OpConstant %i32 1\n'
                '%c6 = OpConstant %i32 6\n'
                '%fmt = OpString "fact=%d"\n'
                '%fact = OpFunction %i32 None %fn_fact\n'
                '%n = OpFunctionParameter %i32\n'
                '%f_ent = OpLabel\n'
                '%le = OpSLessThanEqual %bool %n %c1\n'
                'OpBranchConditional %le %f_base %f_rec\n'
                '%f_base = OpLabel\n'
                'OpReturnValue %c1\n'
                '%f_rec = OpLabel\n'
                '%nm1 = OpISub %i32 %n %c1\n'
                '%sub = OpFunctionCall %i32 %fact %nm1\n'
                '%prod = OpIMul %i32 %n %sub\n'
                'OpReturnValue %prod\n'
                'OpFunctionEnd\n'
                '%main = OpFunction %void None %fn_main\n'
                '%entry = OpLabel\n'
                '%res = OpFunctionCall %i32 %fact %c6\n'
                '%p = OpExtInst %void %dbg 1 %fmt %res\n'
                'OpReturn\n'
                'OpFunctionEnd\n',
                'fact=720',
            ),
            (
                'OpCapability Shader\n'
                '%dbg = OpExtInstImport "NonSemantic.DebugPrintf"\n'
                'OpMemoryModel Logical GLSL450\n'
                'OpEntryPoint GLCompute %main "main"\n'
                '%void = OpTypeVoid\n'
                '%bool = OpTypeBool\n'
                '%i32 = OpTypeInt 32 1\n'
                '%ptr_fn = OpTypePointer Function %i32\n'
                '%fn_t = OpTypeFunction %void\n'
                '%c15 = OpConstant %i32 15\n'
                '%c27 = OpConstant %i32 27\n'
                '%c42 = OpConstant %i32 42\n'
                '%c0 = OpConstant %i32 0\n'
                '%fmt = OpString "val=%d ok=%d"\n'
                '%main = OpFunction %void None %fn_t\n'
                '%entry = OpLabel\n'
                '%v = OpVariable %ptr_fn Function\n'
                '%sum = OpIAdd %i32 %c15 %c27\n'
                'OpStore %v %sum\n'
                '%ld = OpLoad %i32 %v\n'
                '%eq = OpIEqual %bool %ld %c42\n'
                '%c1 = OpBitwiseXor %i32 %c0 %c0\n'
                '%one = OpIAdd %i32 %c1 %c15\n'
                '%flag = OpSelect %i32 %eq %one %c0\n'
                '%ok = OpSDiv %i32 %flag %c15\n'
                '%p = OpExtInst %void %dbg 1 %fmt %ld %ok\n'
                'OpReturn\n'
                'OpFunctionEnd\n',
                'val=42 ok=1',
            ),
            (
                emit_spirv('a%b"c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a%b"c\\d\nZ',
            ),
        ],
        [
            'OpCapability Shader\n%main = OpFunction %void None %fn_t\n%entry = OpLabel\nOpReturn\nOpFunctionEnd\n',
            'OpCapability Shader\nOpMemoryModel Logical GLSL450\nOpEntryPoint GLCompute %main "main"\n%void = OpTypeVoid\n%fn_t = OpTypeFunction %void\n%main = OpFunction %void None %fn_t\n%entry = OpLabel\nOpBogusInst %1 %2\nOpReturn\nOpFunctionEnd\n',
            'OpCapability Shader\nOpMemoryModel Logical GLSL450\nOpEntryPoint GLCompute %main "main"\n%void = OpTypeVoid\n%fn_t = OpTypeFunction %void\n%main = OpFunction %void None %fn_t\n%entry = OpLabel\n%x = OpIAdd %void %missing %missing\nOpReturn\nOpFunctionEnd\n',
        ],
    ),
    'tal66019': (
        'Template Attribute Language',
        'Zope Template Attribute Language (TAL 1.4 / TALES: tal:define, tal:condition, tal:repeat, tal:content, tal:replace, tal:attributes, tal:omit-tag) / CPython WASI',
        'https://en.wikipedia.org/wiki/Template_Attribute_Language',
        [
            (
                '<ul xmlns:tal="http://xml.zope.org/namespaces/tal" tal:define="items python:[10, 20, 30]">\n'
                '  <tal:block tal:repeat="it items"><li tal:condition="python:it &gt; 10" tal:attributes="class python:\'even\' if repeat[\'it\'].even else \'odd\'" tal:content="string:${repeat/it/number}:${it}">0</li></tal:block>\n'
                '</ul>',
                '<ul>\n'
                '  <li class="odd">2:20</li><li class="even">3:30</li>\n'
                '</ul>',
            ),
            (
                '<div tal:define="raw string:&lt;b&gt;hi&lt;/b&gt;" tal:omit-tag="">'
                '<span tal:condition="not:python:False" tal:content="text raw">x</span>'
                '<span tal:replace="structure raw">y</span>'
                '</div>',
                '<span>&lt;b&gt;hi&lt;/b&gt;</span><b>hi</b>',
            ),
            (
                '<p tal:define="global acc python:7 * 6">'
                '<b tal:replace="missing/x | string:ans=${acc}">0</b>'
                '</p>',
                '<p>ans=42</p>',
            ),
            (
                emit_tal('a<b&c"d\'e$f\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c"d\'e$f\nZ',
            ),
        ],
        [
            '<div tal:content="string:hi">',
            '<div tal:bogus="python:1"/>',
            '<div tal:content="python:1 +"/>',
        ],
    ),
    'xt3d66019': (
        'xt3d',
        'Krishnamurthi, Gray & Graunke (2000) XML Transformation-by-Example (xt3d-transformation/macro/micro, xt3d-bind/use, xt3d-... ellipses, xt3d-expand) / CPython WASI',
        'https://cs.brown.edu/people/sk/Publications/Papers/Published/kgg-xt3d/paper.pdf',
        [
            (
                '<xt3d-program>\n'
                '<xt3d-transformation>\n'
                '  <xt3d-macro>\n'
                '    <xt3d-clause>\n'
                '      <xt3d-input>\n'
                '        <album>\n'
                '          <xt3d-attributes><xt3d-attr name="title"><xt3d-bind name="name"/></xt3d-attr></xt3d-attributes>\n'
                '          <catalog><num><xt3d-bind name="num"/></num><fmt><xt3d-bind name="fmt"/></fmt></catalog><xt3d-.../>\n'
                '        </album>\n'
                '      </xt3d-input>\n'
                '      <xt3d-output>\n'
                '        <ul><li><xt3d-use name="name"/></li><li><b><xt3d-use name="num"/></b><i><xt3d-use name="fmt"/></i></li><xt3d-.../></ul>\n'
                '      </xt3d-output>\n'
                '    </xt3d-clause>\n'
                '  </xt3d-macro>\n'
                '</xt3d-transformation>\n'
                '<album title="Hits">\n'
                '  <catalog><num>A043</num><fmt>CD</fmt></catalog>\n'
                '  <catalog><num>BD34</num><fmt>LP</fmt></catalog>\n'
                '</album>\n'
                '</xt3d-program>',
                '<ul><li>Hits</li><li><b>A043</b><i>CD</i></li><li><b>BD34</b><i>LP</i></li></ul>',
            ),
            (
                '<xt3d-program>\n'
                '<xt3d-transformation>\n'
                '  <xt3d-macro>\n'
                '    <xt3d-clause>\n'
                '      <xt3d-input><purchase><p><xt3d-bind name="i"/></p></purchase></xt3d-input>\n'
                '      <xt3d-output><text><xt3d-use name="i"/></text></xt3d-output>\n'
                '    </xt3d-clause>\n'
                '    <xt3d-clause>\n'
                '      <xt3d-input><purchase><p><xt3d-bind name="i"/></p><p><xt3d-bind name="i2"/></p></purchase></xt3d-input>\n'
                '      <xt3d-output><text><xt3d-use name="i"/> and <purchase><p><xt3d-use name="i2"/></p></purchase></text></xt3d-output>\n'
                '    </xt3d-clause>\n'
                '    <xt3d-clause>\n'
                '      <xt3d-input><purchase><p><xt3d-bind name="i"/></p><xt3d-bind name="rst"/><xt3d-.../></purchase></xt3d-input>\n'
                '      <xt3d-output><text><xt3d-use name="i"/>, <purchase><xt3d-use name="rst"/><xt3d-.../></purchase></text></xt3d-output>\n'
                '    </xt3d-clause>\n'
                '  </xt3d-macro>\n'
                '</xt3d-transformation>\n'
                '<purchase><p>4 tinkers</p><p>5 tailors</p><p>1 spy</p></purchase>\n'
                '</xt3d-program>',
                '<text>4 tinkers, <text>5 tailors and <text>1 spy</text></text></text>',
            ),
            (
                '<xt3d-program>\n'
                '<xt3d-transformation>\n'
                '  <xt3d-micro>\n'
                '    <xt3d-clause>\n'
                '      <xt3d-input><doc><chapter><p><xt3d-bind name="t"/></p><xt3d-.../></chapter></doc></xt3d-input>\n'
                '      <xt3d-output><fo:seq><xt3d-expand><xt3d-pattern><chapter><p><xt3d-use name="t"/></p><xt3d-.../></chapter></xt3d-pattern></xt3d-expand></fo:seq></xt3d-output>\n'
                '    </xt3d-clause>\n'
                '    <xt3d-clause>\n'
                '      <xt3d-input><chapter><p><xt3d-bind name="t"/></p><xt3d-.../></chapter></xt3d-input>\n'
                '      <xt3d-output><fo:block><xt3d-use name="t"/></fo:block><xt3d-.../></xt3d-output>\n'
                '    </xt3d-clause>\n'
                '  </xt3d-micro>\n'
                '</xt3d-transformation>\n'
                '<doc><chapter><p>Veni</p><p>Vidi</p></chapter></doc>\n'
                '</xt3d-program>',
                '<fo:seq><fo:block>Veni</fo:block><fo:block>Vidi</fo:block></fo:seq>',
            ),
            (
                emit_xt3d('a<b&c]]>d"e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c]]>d"e\nZ',
            ),
        ],
        [
            '<xt3d-transformation><xt3d-macro>',
            '<xt3d-transformation><xt3d-macro><xt3d-clause><xt3d-input><a/></xt3d-input></xt3d-clause></xt3d-macro></xt3d-transformation><a/>',
            '<xt3d-transformation><xt3d-macro><xt3d-clause><xt3d-input><a/></xt3d-input><xt3d-output><xt3d-use name="unbound"/></xt3d-output></xt3d-clause></xt3d-macro></xt3d-transformation><a/>',
        ],
    ),
    'jgf66019': (
        'json-graph-format',
        'JSON Graph Format v2 (JGF: graph/graphs, nodes map, directed/undirected edges, hyperedges, metadata & graph metrics) / CPython WASI',
        'https://github.com/jsongraph/json-graph-specification',
        [
            (
                '{"graph":{"id":"dag","directed":true,"nodes":{"a":{"label":"Start"},"b":{"label":"Mid"},"c":{"label":"End"}},"edges":[{"source":"a","target":"b","relation":"next"},{"source":"b","target":"c","relation":"next"}]}}',
                '{"directed":true,"nodeCount":3,"edgeCount":2,"hyperedgeCount":0,"components":1,"id":"dag","degrees":{"a":{"in":0,"out":1},"b":{"in":1,"out":1},"c":{"in":1,"out":0}},"topoOrder":["a","b","c"]}\n',
            ),
            (
                '{"graph":{"directed":false,"nodes":{"u1":{},"u2":{},"u3":{},"u4":{}},"edges":[{"source":"u1","target":"u2"}],"hyperedges":[{"nodes":["u2","u3","u4"],"relation":"group"}]}}',
                '{"directed":false,"nodeCount":4,"edgeCount":1,"hyperedgeCount":1,"components":3,"degrees":{"u1":1,"u2":1,"u3":0,"u4":0}}\n',
            ),
            (
                '{"graphs":[{"id":"g1","nodes":{"x":{}},"edges":[]},{"id":"g2","directed":true,"nodes":{"p":{},"q":{}},"edges":[{"source":"p","target":"q"},{"source":"q","target":"p"}]}]}',
                '[{"directed":true,"nodeCount":1,"edgeCount":0,"hyperedgeCount":0,"components":1,"id":"g1","degrees":{"x":{"in":0,"out":0}},"topoOrder":["x"]},{"directed":true,"nodeCount":2,"edgeCount":2,"hyperedgeCount":0,"components":1,"id":"g2","degrees":{"p":{"in":1,"out":1},"q":{"in":1,"out":1}},"cyclic":true}]\n',
            ),
            (
                emit_jgf('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '{broken',
            '{"nodes": {}}',
            '{"graph": {"nodes": {"a": {}}, "edges": [{"source": "a"}]}}',
        ],
    ),
    'workfl66019': (
        'Workfl',
        'Adam Dullage 2019 Workflow Markup Language (node|desc|id, indented edge labels, blank-line flows, # comments, \\#\\| escapes -> Mermaid) / CPython WASI',
        'https://github.com/Dullage/workfl',
        [
            (
                'A\n'
                'B\n'
                'D\n'
                '\n'
                'A\n'
                'C\n'
                'D\n',
                'graph TB\n'
                '  0("A")-->1("B");\n'
                '  1("B")-->2("D");\n'
                '  0("A")-->3("C");\n'
                '  3("C")-->2("D");\n',
            ),
            (
                '# comment inside flow\n'
                'Start \\#1 | initial | s # inline\n'
                '  go \\| ok\n'
                'End | done | e\n',
                'graph TB\n'
                '  0("Start #1")-->|"go | ok"|1("End");\n',
            ),
            (
                '#direction: LR\n'
                'Solo\n'
                '\n'
                'Left\n'
                'Right\n',
                'graph LR\n'
                '  0("Solo");\n'
                '  1("Left")-->2("Right");\n',
            ),
            (
                emit_workfl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '   \n# only comment\n',
            'A\n  dangling edge\n',
            '#@emit "unterminated\n',
        ],
    ),
    'slashdown66019': (
        'Slashdown',
        'Nick Noble 2021 Slashdown markup (/tag.class#id attr="val" = text, indentation nesting, // comments, codefences, GFM -> HTML) / CPython WASI',
        'https://github.com/nickisnoble/slashdown',
        [
            (
                '/header.flex.justify-between\n'
                '  # Slashdown\n'
                '  [Get it](#)\n'
                '/ul.grid\n'
                '  /li = Fast\n',
                '<header class="flex justify-between"><h1>Slashdown</h1><p><a href="#">Get it</a></p></header><ul class="grid"><li>Fast</li></ul>\n',
            ),
            (
                '// comment ignored\n'
                '/#main.card data-x="1" disabled\n'
                '  /span = **bold** and `code`\n',
                '<div id="main" class="card" data-x="1" disabled><span>**bold** and `code`</span></div>\n',
            ),
            (
                '/section\n'
                '  * item1\n'
                '  * item2\n'
                '  ```python\n'
                '  print(1 < 2)\n'
                '  ```\n',
                '<section><ul><li>item1</li><li>item2</li></ul><pre><code class="language-python">print(1 &lt; 2)</code></pre></section>\n',
            ),
            (
                emit_slashdown('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '/div title="unclosed\n',
            '```js\nconsole.log(1)\n',
            '//@emit "unclosed\n',
        ],
    ),
    'mmd66019': (
        'Mathpix Markdown',
        'Mathpix Markdown STEM superset (LaTeX equations/tabular/abstract/sections, SMILES chemistry, Markdown -> HTML) / CPython WASI',
        'https://github.com/Mathpix/mathpix-markdown-it',
        [
            (
                '\\title{Wave Paper}\n'
                '\\begin{abstract}Energy $E=mc^2$.\\end{abstract}\n'
                '\\section{Intro}\n'
                '\\begin{equation}\n'
                '\\label{eq:e}\n'
                'E = mc^2\n'
                '\\end{equation}\n'
                'See Eq \\ref{eq:e}.\n',
                '<h1 class="title">Wave Paper</h1>\n'
                '<div class="abstract">Energy <span class="math inline">E=mc^2</span>.</div>\n'
                '<h2>Intro</h2>\n'
                '<div class="math equation" data-eq="1">E = mc^2 (1)</div>\n'
                '<p>See Eq <a class="eq-ref" href="#eq:e">(1)</a>.</p>\n',
            ),
            (
                '\\begin{tabular}{|l|r|}\n'
                '\\hline\n'
                'A & 1 \\\\\n'
                'B & 2 \\\\\n'
                '\\hline\n'
                '\\end{tabular}\n',
                '<table class="tabular" data-cols="|l|r|"><tbody><tr><td>A</td><td>1</td></tr><tr><td>B</td><td>2</td></tr></tbody></table>\n',
            ),
            (
                '# Ethanol\n'
                '- Formula: <smiles>CCO</smiles>\n'
                '$$x^2 + y^2 = z^2$$\n',
                '<h1>Ethanol</h1>\n'
                '<ul><li>Formula: <span class="chemistry" data-smiles="CCO">CCO</span></li></ul>\n'
                '<div class="math display">x^2 + y^2 = z^2</div>\n',
            ),
            (
                emit_mmd('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '\\begin{tabular}{|l|}\nA\n',
            '$$x + y\n',
            '%%@emit "unclosed\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66019a.py', k], tests, ref)

import json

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


def _esc_xml(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_servml(raw):
    left, right = raw.split(D)
    parts = ['<sml:model>\n']
    for ch in _chunk(left):
        parts.append('  <sml:emit>' + _esc_xml(ch) + '</sml:emit>\n')
    parts.append('  <sml:emit>' + D + '</sml:emit>\n')
    for ch in _chunk(right):
        parts.append('  <sml:emit>' + _esc_xml(ch) + '</sml:emit>\n')
    parts.append('</sml:model>\n')
    return _make_source(raw, ''.join(parts), 'servml63020')


def emit_stensor(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(prin1 "' + _esc_dq(ch) + '")\n')
    parts.append('(prin1 "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(prin1 "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'stensor63020')


def emit_ucode(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('  ldc S, "' + _esc_dq(ch) + '"\n  csp WRS\n')
    parts.append('  ldc S, "' + D + '"\n  csp WRS\n')
    for ch in _chunk(right):
        parts.append('  ldc S, "' + _esc_dq(ch) + '"\n  csp WRS\n')
    parts.append('  stp\n')
    return _make_source(raw, ''.join(parts), 'ucode63020')


def emit_whirlwind(raw):
    left, right = raw.split(D)
    code = ['  si 2\n']
    data = []
    idx = 0
    for ch in _chunk(left):
        lbl = f's{idx}'
        idx += 1
        code.append(f'  rc {lbl}\n')
        data.append(f'{lbl}: txt "{_esc_dq(ch)}"\n')
    code.append('  rc stbl\n')
    data.append(f'stbl: txt "{D}"\n')
    for ch in _chunk(right):
        lbl = f's{idx}'
        idx += 1
        code.append(f'  rc {lbl}\n')
        data.append(f'{lbl}: txt "{_esc_dq(ch)}"\n')
    code.append('  hlt\n')
    return _make_source(raw, ''.join(code) + ''.join(data), 'whirlwind63020')


def emit_yalll(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('  OUTS "' + _esc_dq(ch) + '"\n')
    parts.append('  OUTS "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  OUTS "' + _esc_dq(ch) + '"\n')
    parts.append('  HALT\n')
    return _make_source(raw, ''.join(parts), 'yalll63020')


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP63020_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + '.replace(' + json.dumps(m) + ',d),end="")\n'


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP63020_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + '.split(' + json.dumps(m) + ').join(d));\n'


wrap = {
    'servml63020': emit_servml,
    'stensor63020': emit_stensor,
    'ucode63020': emit_ucode,
    'whirlwind63020': emit_whirlwind,
    'yalll63020': emit_yalll,
}

SPECS = {
    'servml63020': (
        'Service Modeling Language',
        'W3C SML extending XML Schema & Schematron with sml:uri, sml:acyclic and sch:assert/report / CPython WASI',
        'pldb.io/concepts/service-modeling-language.html',
        [
            (
                '<sml:model>\n'
                '  <xs:schema>\n'
                '    <xs:complexType name="ServiceRef" sml:acyclic="true"/>\n'
                '    <sch:assert test="not(IsActive=\'true\') or not(DependentService) or smlfn:deref(DependentService)/IsActive=\'true\'">Inactive dependency</sch:assert>\n'
                '    <sch:report test="IsActive=\'true\'">ACTIVE:<sch:value-of select="ServiceName"/></sch:report>\n'
                '  </xs:schema>\n'
                '  <sml:document id="PayDoc">\n'
                '    <Service>\n'
                '      <ServiceName>PayGW</ServiceName>\n'
                '      <IsActive>true</IsActive>\n'
                '      <DependentService><sml:uri>AuthDoc#smlxpath1(/Service)</sml:uri></DependentService>\n'
                '    </Service>\n'
                '  </sml:document>\n'
                '  <sml:document id="AuthDoc">\n'
                '    <Service>\n'
                '      <ServiceName>Auth</ServiceName>\n'
                '      <IsActive>true</IsActive>\n'
                '    </Service>\n'
                '  </sml:document>\n'
                '</sml:model>\n',
                'ACTIVE:PayGW\nACTIVE:Auth\n',
            ),
            (
                '<sml:model>\n'
                '  <xs:schema>\n'
                '    <sch:assert test="Role=\'primary\' or Role=\'backup\'">BadRole</sch:assert>\n'
                '    <sch:report test="Role=\'primary\'">PRI=<sch:value-of select="Host"/></sch:report>\n'
                '  </xs:schema>\n'
                '  <sml:document id="N1"><Node><Host>db01</Host><Role>primary</Role></Node></sml:document>\n'
                '  <sml:document id="N2"><Node><Host>db02</Host><Role>backup</Role></Node></sml:document>\n'
                '</sml:model>\n',
                'PRI=db01\n',
            ),
            (
                '<sml:model>\n'
                '  <xs:schema><sch:report test="Status=\'UP\'">OK</sch:report></xs:schema>\n'
                '  <sml:document id="S1"><Svc><Status>UP</Status></Svc></sml:document>\n'
                '</sml:model>\n',
                'OK\n',
            ),
            (
                emit_servml('a<b&c>d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>d\nZ',
            ),
        ],
        [
            '<sml:model>\n'
            '  <xs:schema><xs:complexType name="R" sml:acyclic="true"/></xs:schema>\n'
            '  <sml:document id="A"><N><Ref><sml:uri>B</sml:uri></Ref></N></sml:document>\n'
            '  <sml:document id="B"><N><Ref><sml:uri>A</sml:uri></Ref></N></sml:document>\n'
            '</sml:model>\n',
            '<sml:model><unclosed></sml:model>\n',
        ],
    ),
    'stensor63020': (
        'STENSOR',
        'Lars Hornfeldt SHEEP/Lisp symbolic & indicial tensor algebra (tensor, sym/antisym, contract) / CPython WASI',
        'foldoc.org/STENSOR',
        [
            (
                '(dimension 4)\n'
                '(tensor S (a b))\n'
                '(tensor F (a b))\n'
                '(sym S)\n'
                '(antisym F)\n'
                '(print (contract (tmul (S i j) (F i j))))\n',
                '0\n',
            ),
            (
                '(dimension 4)\n'
                '(tensor R (a b c d))\n'
                '(setvar expr (tmul (delta i k) (R k j m n)))\n'
                '(print (contract expr))\n',
                'R(i,j,m,n)\n',
            ),
            (
                '(dimension 3)\n'
                '(tensor F (a b))\n'
                '(antisym F)\n'
                '(print (contract (F b a)))\n',
                '-F(a,b)\n',
            ),
            (
                emit_stensor('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(unknown_tensor_op 1 2)\n',
            '(prin1 "unclosed")\n('.replace(')', '') if False else '(prin1 "ok"\n',
        ],
    ),
    'ucode63020': (
        'U-Code',
        'Stanford Portable Pascal U-Code stack intermediate machine (MST/CUP, LOD/STR, LDC, jumps, CSP I/O) / CPython WASI',
        'foldoc.org/U-code',
        [
            (
                '  ujp MAIN\n'
                'P1:\n'
                '  ent P1\n'
                '  lod 1, 1\n'
                '  ldc I, 10\n'
                '  mult\n'
                '  ldc I, 2\n'
                '  add\n'
                '  csp WRI\n'
                '  csp WLN\n'
                '  ret\n'
                'MAIN:\n'
                '  mst 1\n'
                '  ldc I, 4\n'
                '  cup 1, P1\n'
                '  stp\n',
                '42\n',
            ),
            (
                '  ldc I, 1\n'
                '  str 0, 1\n'
                '  ldc I, 0\n'
                '  str 0, 2\n'
                'L1:\n'
                '  lod 0, 1\n'
                '  ldc I, 5\n'
                '  leq\n'
                '  fjp L2\n'
                '  lod 0, 2\n'
                '  lod 0, 1\n'
                '  add\n'
                '  str 0, 2\n'
                '  lod 0, 1\n'
                '  ldc I, 1\n'
                '  add\n'
                '  str 0, 1\n'
                '  ujp L1\n'
                'L2:\n'
                '  lod 0, 2\n'
                '  csp WRI\n'
                '  csp WLN\n'
                '  stp\n',
                '15\n',
            ),
            (
                '  ldc S, "U-CODE="\n'
                '  csp WRS\n'
                '  ldc I, 6\n'
                '  ldc I, 7\n'
                '  mult\n'
                '  csp WRI\n'
                '  csp WLN\n'
                '  stp\n',
                'U-CODE=42\n',
            ),
            (
                emit_ucode('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  ldc I, 10\n  ldc I, 0\n  div\n  stp\n',
            '  bogusop 1, 2\n  stp\n',
        ],
    ),
    'whirlwind63020': (
        'Whirlwind',
        'MIT Whirlwind I 16-bit single-accumulator order code (ca/ad/su/mr/ts/ao/sp/cp/si/rc/hlt) / CPython WASI',
        'pldb.io/concepts/whirlwind.html',
        [
            (
                'loop:  ca sum\n'
                '       ad cnt\n'
                '       ts sum\n'
                '       ca cnt\n'
                '       su one\n'
                '       ts cnt\n'
                '       cs cnt\n'
                '       cp loop\n'
                '       si 1\n'
                '       rc sum\n'
                '       hlt\n'
                'sum:   dec 0\n'
                'cnt:   dec 5\n'
                'one:   dec 1\n',
                '15\n',
            ),
            (
                '  si 2\n'
                '  rc msg\n'
                '  ca a\n'
                '  mr b\n'
                '  ts res\n'
                '  si 1\n'
                '  rc res\n'
                '  hlt\n'
                'msg: txt "WW1="\n'
                'a:   dec 6\n'
                'b:   dec 7\n'
                'res: dec 0\n',
                'WW1=42\n',
            ),
            (
                '  ao ctr\n'
                '  ao ctr\n'
                '  ao ctr\n'
                '  si 1\n'
                '  rc ctr\n'
                '  hlt\n'
                'ctr: dec 10\n',
                '13\n',
            ),
            (
                emit_whirlwind('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  ca missing_lbl\n  hlt\n',
            '  badop 10\n  hlt\n',
        ],
    ),
    'yalll63020': (
        'YALLL',
        'Patterson/Lew/Tuck 1979 Yet Another Low Level Language microprogramming assembly (MOV/ADD/CMP/IF GOTO/CALL) / CPython WASI',
        'foldoc.org/YALLL',
        [
            (
                '  MOV R1, 1\n'
                '  MOV R2, 0\n'
                'LOOP:\n'
                '  CMP R1, 5\n'
                '  IF GT GOTO DONE\n'
                '  ADD R2, R1\n'
                '  ADD R1, 1\n'
                '  GOTO LOOP\n'
                'DONE:\n'
                '  OUT R2\n'
                '  HALT\n',
                '15\n',
            ),
            (
                '  MOV R0, 6\n'
                '  CALL DOUBLE\n'
                '  OUTS "VAL="\n'
                '  OUT R0\n'
                '  HALT\n'
                'DOUBLE:\n'
                '  SHL R0, 1\n'
                '  ADD R0, 30\n'
                '  RET\n',
                'VAL=42\n',
            ),
            (
                '  MOV R1, 10\n'
                '  MOV R2, 3\n'
                '  XOR R1, R2\n'
                '  OUT R1\n'
                '  HALT\n',
                '9\n',
            ),
            (
                emit_yalll('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  GOTO MISSING\n  HALT\n',
            '  NOOP 1\n  HALT\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63020a.py', k], tests, ref)

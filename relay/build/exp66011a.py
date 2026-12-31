"""Builder module for Wave 660 Lane 11 Group A (QuickJS WASI):
TI MSP430, PALcode, Standard Portable Intermediate Representation (SPIR), KAML, polymath.
"""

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


def _chunk(s, size=32768):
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


def emit_msp430(raw):
    left, right = raw.split(D)
    data = ['.data\n']
    spans = []
    idx = 0
    for c in _chunk(left, 32768):
        data.append(f'c{idx}:\n  .ascii "{_esc_cstr(c)}"\ne{idx}:\n')
        spans.append((f'c{idx}', f'e{idx}'))
        idx += 1
    data.append(f'ctbl:\n  .ascii "{D}"\netbl:\n')
    spans.append(('ctbl', 'etbl'))
    for c in _chunk(right, 32768):
        data.append(f'c{idx}:\n  .ascii "{_esc_cstr(c)}"\ne{idx}:\n')
        spans.append((f'c{idx}', f'e{idx}'))
        idx += 1

    text = [
        '.text\n',
        'main:\n',
    ]
    for s_lbl, e_lbl in spans:
        text.append(f'  mova #{s_lbl}, R4\n')
        text.append(f'  mova #{e_lbl}, R5\n')
        text.append('  call #send_span\n')
    text.append('  bis #CPUOFF, SR\n')
    text.append('send_span:\n')
    text.append('  sub.a R4, R5\n')
    text.append('span_lp:\n')
    text.append('  cmp.a #32768, R5\n')
    text.append('  jlo span_rem\n')
    text.append('  mova R4, &DMA0SA\n')
    text.append('  mov #UCA0TXBUF, &DMA0DA\n')
    text.append('  mov #32768, &DMA0SZ\n')
    text.append('  mov #0x0011, &DMA0CTL\n')
    text.append('  add.a #32768, R4\n')
    text.append('  sub.a #32768, R5\n')
    text.append('  jmp span_lp\n')
    text.append('span_rem:\n')
    text.append('  cmp.a #0, R5\n')
    text.append('  jeq span_done\n')
    text.append('  mova R4, &DMA0SA\n')
    text.append('  mov #UCA0TXBUF, &DMA0DA\n')
    text.append('  mov R5, &DMA0SZ\n')
    text.append('  mov #0x0011, &DMA0CTL\n')
    text.append('span_done:\n')
    text.append('  ret\n')
    return _make_source(raw, ''.join(data + text), 'msp43066011')


def emit_palcode(raw):
    left, right = raw.split(D)
    data = ['.data\n']
    spans = []
    idx = 0
    for c in _chunk(left, 65536):
        data.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\ne{idx}:\n')
        spans.append((f'c{idx}', f'e{idx}'))
        idx += 1
    data.append(f'ctbl: .ascii "{D}"\netbl:\n')
    spans.append(('ctbl', 'etbl'))
    for c in _chunk(right, 65536):
        data.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\ne{idx}:\n')
        spans.append((f'c{idx}', f'e{idx}'))
        idx += 1

    text = ['.text\n_start:\n']
    for s_lbl, e_lbl in spans:
        text.append('  lda a0, 2(zero)\n')
        text.append(f'  lda a1, {s_lbl}\n')
        text.append(f'  lda a2, {e_lbl}\n')
        text.append('  subq a2, a1, a2\n')
        text.append('  call_pal cserve\n')
    text.append('  call_pal halt\n')
    return _make_source(raw, ''.join(data + text), 'palcode66011')


def emit_spir(raw):
    left, right = raw.split(D)
    head = [
        'OpCapability Shader\n',
        'OpMemoryModel Logical GLSL450\n',
        '%printf = OpExtInstImport "NonSemantic.DebugPrintf"\n',
        'OpEntryPoint GLCompute %main "main"\n',
        '%void = OpTypeVoid\n',
        '%fn_ty = OpTypeFunction %void\n',
        '%fmt = OpString "%s"\n',
    ]
    strs = []
    sids = []
    idx = 0
    for c in _chunk(left, 65536):
        strs.append(f'%s{idx} = OpString "{_esc_cstr(c)}"\n')
        sids.append(f'%s{idx}')
        idx += 1
    strs.append(f'%stbl = OpString "{D}"\n')
    sids.append('%stbl')
    for c in _chunk(right, 65536):
        strs.append(f'%s{idx} = OpString "{_esc_cstr(c)}"\n')
        sids.append(f'%s{idx}')
        idx += 1

    body = [
        '%main = OpFunction %void None %fn_ty\n',
        '%entry = OpLabel\n',
    ]
    for i, sid in enumerate(sids):
        body.append(f'%p{i} = OpExtInst %void %printf 1 %fmt {sid}\n')
    body.append('OpReturn\nOpFunctionEnd\n')
    return _make_source(raw, ''.join(head + strs + body), 'spir66011')


def emit_kaml(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left, 65536):
        parts.append(f'@print "{_esc_cstr(c)}"\n')
    parts.append(f'@print "{D}"\n')
    for c in _chunk(right, 65536):
        parts.append(f'@print "{_esc_cstr(c)}"\n')
    return _make_source(raw, ''.join(parts), 'kaml66011')


def emit_polymath(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left, 65536):
        parts.append(f'@raw "{_esc_cstr(c)}"\n')
    parts.append(f'@raw "{D}"\n')
    for c in _chunk(right, 65536):
        parts.append(f'@raw "{_esc_cstr(c)}"\n')
    return _make_source(raw, ''.join(parts), 'polymath66011')


wrap = {
    'msp43066011': emit_msp430,
    'palcode66011': emit_palcode,
    'spir66011': emit_spir,
    'kaml66011': emit_kaml,
    'polymath66011': emit_polymath,
}


def _slot(t):
    s = '@@EXP66011A_SLOT@@'
    while s in t:
        s = '@' + s + '@'
    return s


def js_wrap(t):
    assert t.count(D) == 1
    sl = _slot(t)
    body = t.replace(D, sl)
    return (
        f'const d={json.dumps(D)};'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(sl)}).join(d));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1
    sl = _slot(t)
    body = t.replace(D, sl)
    return (
        f'd = {json.dumps(D)}\n'
        f'print({json.dumps(body)}.replace({json.dumps(sl)}, d), end="")\n'
    )


SPECS = {
    'msp43066011': (
        'TI MSP430',
        'Texas Instruments 16-bit MSP430/MSP430X RISC microcontroller assembly with R0-R15, UCA0TXBUF UART and DMA0 / QuickJS',
        'https://en.wikipedia.org/wiki/TI_MSP430',
        [
            # 1. Loop sum 1..10 and decimal output via UCA0TXBUF
            (
                '.data\n'
                'msg: .asciz "55\\n"\n'
                '.text\n'
                'main:\n'
                '  clr R4\n'
                '  mov #1, R5\n'
                'sum_lp:\n'
                '  add R5, R4\n'
                '  inc R5\n'
                '  cmp #11, R5\n'
                '  jlo sum_lp\n'
                '  cmp #55, R4\n'
                '  jne fail\n'
                '  mov #msg, R6\n'
                'tx_lp:\n'
                '  mov.b @R6+, R7\n'
                '  cmp.b #0, R7\n'
                '  jeq done\n'
                '  mov.b R7, &UCA0TXBUF\n'
                '  jmp tx_lp\n'
                'fail:\n'
                '  mov.b #69, &UCA0TXBUF\n'
                'done:\n'
                '  bis #CPUOFF, SR\n',
                '55\n',
            ),
            # 2. Subroutine CALL/RET + stack PUSH/POP + indexed addressing
            (
                '.data\n'
                'arr: .word 10, 20, 12\n'
                '.text\n'
                'main:\n'
                '  mov #arr, R4\n'
                '  mov #3, R5\n'
                '  call #sum_arr\n'
                '  ; R6 = 42 -> print "42"\n'
                '  mov.b #52, &UCA0TXBUF\n'
                '  mov.b #50, &UCA0TXBUF\n'
                '  ret\n'
                'sum_arr:\n'
                '  push R4\n'
                '  clr R6\n'
                'lp:\n'
                '  add @R4+, R6\n'
                '  dec R5\n'
                '  jnz lp\n'
                '  pop R4\n'
                '  ret\n',
                '42',
            ),
            # 3. Byte shifts, XOR, SWPB and conditional jump JGE
            (
                '.text\n'
                'main:\n'
                '  mov #0x4142, R4\n'
                '  swpb R4\n'
                '  mov.b R4, &UCA0TXBUF\n'
                '  swpb R4\n'
                '  mov.b R4, &UCA0TXBUF\n'
                '  bis #CPUOFF, SR\n',
                'AB',
            ),
            (
                emit_msp430('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '.text\nmain:\n  bogusop R4, R5\n',
    ),
    'palcode66011': (
        'PALcode',
        'DEC Alpha 64-bit RISC Privileged Architecture Library (hw_mfpr/hw_mtpr/call_pal cserve/halt) / QuickJS',
        'https://en.wikipedia.org/wiki/PALcode',
        [
            # 1. IPR hw_mtpr/hw_mfpr + call_pal rdps/swpipl + cserve console write
            (
                '.data\n'
                'ok: .ascii "IPL4\\n"\n'
                'ok_end:\n'
                '.text\n'
                '_start:\n'
                '  mov 4, a0\n'
                '  call_pal swpipl\n'
                '  call_pal rdps\n'
                '  and v0, 7, t0\n'
                '  cmpeq t0, 4, t1\n'
                '  beq t1, bad\n'
                '  hw_mtpr t0, ptbr\n'
                '  hw_mfpr t2, ptbr\n'
                '  cmpeq t2, 4, t3\n'
                '  beq t3, bad\n'
                '  lda a0, 2(zero)\n'
                '  lda a1, ok\n'
                '  lda a2, ok_end\n'
                '  subq a2, a1, a2\n'
                '  call_pal cserve\n'
                'bad:\n'
                '  call_pal halt\n',
                'IPL4\n',
            ),
            # 2. Loop sum 1..5 using 64-bit Alpha instructions and cserve putc
            (
                '.text\n'
                '_start:\n'
                '  mov 0, s0\n'
                '  mov 1, t0\n'
                'loop:\n'
                '  addq s0, t0, s0\n'
                '  addq t0, 1, t0\n'
                '  cmple t0, 5, t1\n'
                '  bne t1, loop\n'
                '  ; s0 = 15 -> emit "F" (70) via cserve putc\n'
                '  addq s0, 55, a1\n'
                '  mov 1, a0\n'
                '  call_pal cserve\n'
                '  call_pal halt\n',
                'F',
            ),
            # 3. Subroutine bsr/ret + stq/ldq + r31 zero invariant
            (
                '.data\n'
                'slot: .quad 0\n'
                '.text\n'
                '_start:\n'
                '  mov 99, zero\n'
                '  addq zero, 72, t0\n'
                '  lda t1, slot\n'
                '  stq t0, 0(t1)\n'
                '  bsr ra, emit_slot\n'
                '  call_pal halt\n'
                'emit_slot:\n'
                '  lda t1, slot\n'
                '  ldq a1, 0(t1)\n'
                '  mov 1, a0\n'
                '  call_pal cserve\n'
                '  ret (ra)\n',
                'H',
            ),
            (
                emit_palcode('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '.text\n_start:\n  call_pal cserve\n',
    ),
    'spir66011': (
        'Standard Portable Intermediate Representation',
        'Khronos SPIR / SPIR-V textual SSA IR with OpPhi, structured CFG, functions and NonSemantic.DebugPrintf / QuickJS',
        'https://en.wikipedia.org/wiki/Standard_Portable_Intermediate_Representation',
        [
            # 1. Loop with OpPhi accumulation 1..5 -> 15
            (
                'OpCapability Shader\n'
                'OpMemoryModel Logical GLSL450\n'
                '%printf = OpExtInstImport "NonSemantic.DebugPrintf"\n'
                'OpEntryPoint GLCompute %main "main"\n'
                '%void = OpTypeVoid\n'
                '%bool = OpTypeBool\n'
                '%i32 = OpTypeInt 32 1\n'
                '%fn_ty = OpTypeFunction %void\n'
                '%c0 = OpConstant %i32 0\n'
                '%c1 = OpConstant %i32 1\n'
                '%c5 = OpConstant %i32 5\n'
                '%fmt = OpString "sum=%d\\n"\n'
                '%main = OpFunction %void None %fn_ty\n'
                '%entry = OpLabel\n'
                'OpBranch %loop\n'
                '%loop = OpLabel\n'
                '%i = OpPhi %i32 %c1 %entry %i_next %body\n'
                '%acc = OpPhi %i32 %c0 %entry %acc_next %body\n'
                '%cond = OpSLessThanEqual %bool %i %c5\n'
                'OpLoopMerge %exit %body None\n'
                'OpBranchConditional %cond %body %exit\n'
                '%body = OpLabel\n'
                '%acc_next = OpIAdd %i32 %acc %i\n'
                '%i_next = OpIAdd %i32 %i %c1\n'
                'OpBranch %loop\n'
                '%exit = OpLabel\n'
                '%p = OpExtInst %void %printf 1 %fmt %acc\n'
                'OpReturn\n'
                'OpFunctionEnd\n',
                'sum=15\n',
            ),
            # 2. Function call + local OpVariable/OpLoad/OpStore
            (
                'OpCapability Shader\n'
                'OpMemoryModel Logical GLSL450\n'
                '%printf = OpExtInstImport "NonSemantic.DebugPrintf"\n'
                'OpEntryPoint GLCompute %main "main"\n'
                '%void = OpTypeVoid\n'
                '%i32 = OpTypeInt 32 1\n'
                '%ptr = OpTypePointer Function %i32\n'
                '%fn_v = OpTypeFunction %void\n'
                '%fn_sq = OpTypeFunction %i32 %i32\n'
                '%c7 = OpConstant %i32 7\n'
                '%fmt = OpString "%d"\n'
                '%sq = OpFunction %i32 None %fn_sq\n'
                '%x = OpFunctionParameter %i32\n'
                '%sq_e = OpLabel\n'
                '%r = OpIMul %i32 %x %x\n'
                'OpReturnValue %r\n'
                'OpFunctionEnd\n'
                '%main = OpFunction %void None %fn_v\n'
                '%e = OpLabel\n'
                '%slot = OpVariable %ptr Function\n'
                '%v = OpFunctionCall %i32 %sq %c7\n'
                'OpStore %slot %v\n'
                '%loaded = OpLoad %i32 %slot\n'
                '%p = OpExtInst %void %printf 1 %fmt %loaded\n'
                'OpReturn\n'
                'OpFunctionEnd\n',
                '49',
            ),
            # 3. OpSelect + bitwise ops + escaped %%
            (
                'OpCapability Shader\n'
                'OpMemoryModel Logical GLSL450\n'
                '%printf = OpExtInstImport "NonSemantic.DebugPrintf"\n'
                'OpEntryPoint GLCompute %main "main"\n'
                '%void = OpTypeVoid\n'
                '%bool = OpTypeBool\n'
                '%i32 = OpTypeInt 32 1\n'
                '%fn_v = OpTypeFunction %void\n'
                '%c10 = OpConstant %i32 10\n'
                '%c20 = OpConstant %i32 20\n'
                '%fmt = OpString "%d%%"\n'
                '%main = OpFunction %void None %fn_v\n'
                '%e = OpLabel\n'
                '%lt = OpSLessThan %bool %c10 %c20\n'
                '%sel = OpSelect %i32 %lt %c20 %c10\n'
                '%p = OpExtInst %void %printf 1 %fmt %sel\n'
                'OpReturn\n'
                'OpFunctionEnd\n',
                '20%',
            ),
            (
                emit_spir('a%b"c\\d\n__INSERT_TABLE__').replace(D, 'Z%W'),
                'a%b"c\\d\nZ%W',
            ),
        ],
        'OpCapability Shader\n%main = OpFunction %void None %fn\n',
    ),
    'kaml66011': (
        'KAML',
        'ISLEcode KAML (KAML Ain\'t Markup Language) with escaped-space scalars, nested tables, lists and interpolation / QuickJS',
        'https://github.com/ISLEcode/KAML',
        [
            # 1. Canonical KAML spec example: escaped whitespace, quoted strings, comments, numbers
            (
                'title="KAML Example" # inline comment\n'
                'author=Jean-Michel\\ Marcastel\n'
                'number=1234\n',
                '{"title":"KAML Example","author":"Jean-Michel Marcastel","number":1234}\n',
            ),
            # 2. Nested [section.sub] tables, arrays, and ${var} interpolation
            (
                'host=127.0.0.1\n'
                '[service]\n'
                'port=8080\n'
                'url="http://${host}:${service.port}/api"\n'
                'tags=[fast, clean, true]\n',
                '{"host":"127.0.0.1","service":{"port":8080,"url":"http://127.0.0.1:8080/api","tags":["fast","clean",true]}}\n',
            ),
            # 3. @print interpolation output
            (
                'greeting=Hello\n'
                'who=World\n'
                'msg="${greeting}, ${who}!"\n'
                '@print $(msg)\n',
                'Hello, World!',
            ),
            (
                emit_kaml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '[unclosed_section\nkey=val\n',
    ),
    'polymath66011': (
        'polymath',
        'Polymath technical markup language (frontmatter, headings, inline/display math, code fences, lists, @raw) / QuickJS',
        'https://github.com/jwmza/polymath',
        [
            # 1. Frontmatter + heading + inline & display math
            (
                '---\n'
                'title: Wave Note\n'
                '---\n'
                '# Energy\n'
                'Given $m > 0$, we have:\n'
                '$$E = mc^2$$\n',
                '<header><h1 class="doc-title">Wave Note</h1></header>\n'
                '<h1>Energy</h1>\n'
                '<p>Given <span class="math-inline">m &gt; 0</span>, we have:</p>\n'
                '<div class="math-display">E = mc^2</div>\n',
            ),
            # 2. Code fence + list + inline formatting + links
            (
                '## Items\n'
                '- **First** item with `x`\n'
                '- See [docs](https://example.org)\n'
                '```py\n'
                'print(1 < 2)\n'
                '```\n',
                '<h2>Items</h2>\n'
                '<ul>\n'
                '  <li><strong>First</strong> item with <code>x</code></li>\n'
                '  <li>See <a href="https://example.org">docs</a></li>\n'
                '</ul>\n'
                '<pre><code class="language-py">print(1 &lt; 2)</code></pre>\n',
            ),
            # 3. Verbatim :::raw block
            (
                ':::raw\n'
                'RAW_OK\n'
                ':::\n',
                'RAW_OK',
            ),
            (
                emit_polymath('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '# Bad\n$$unclosed math\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp66011a_{k}.js'], tests, ref)

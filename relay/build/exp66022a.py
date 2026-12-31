"""Builder module for Wave 660 Lane 22 (exp66022): 8 distinct languages."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "'":
            out.append("\\'")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _esc_llvm(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\5C")
        elif ch == '"':
            out.append("\\22")
        elif o < 32 or o >= 127:
            out.append(f"\\{o:02X}")
        else:
            out.append(ch)
    return "".join(out)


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


def emit_sparc(raw):
    left, right = raw.split(D)
    data_lines = [".data\n"]
    syms = []
    idx = 0
    for c in _chunk(left):
        data_lines.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\n')
        data_lines.append(f".equ l{idx}, . - c{idx}\n")
        syms.append((f"c{idx}", f"l{idx}"))
        idx += 1
    data_lines.append(f'ctbl: .ascii "{D}"\n')
    data_lines.append(".equ ltbl, . - ctbl\n")
    syms.append(("ctbl", "ltbl"))
    for c in _chunk(right):
        data_lines.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\n')
        data_lines.append(f".equ l{idx}, . - c{idx}\n")
        syms.append((f"c{idx}", f"l{idx}"))
        idx += 1

    text_lines = [".text\n", ".global _start\n", "_start:\n"]
    for cs, ls in syms:
        text_lines.append("  mov 4, %g1\n")
        text_lines.append("  mov 1, %o0\n")
        text_lines.append(f"  set {cs}, %o1\n")
        text_lines.append(f"  set {ls}, %o2\n")
        text_lines.append("  ta 0x10\n")
    text_lines.append("  mov 1, %g1\n")
    text_lines.append("  mov 0, %o0\n")
    text_lines.append("  ta 0x10\n")
    return _make_source(raw, "".join(data_lines + text_lines), "sparc66022")


def _mask_emit_half(s, parts):
    # Split on '~[' so '~[' never triggers template interpolation in string literals
    segs = s.split("~[")
    for idx, seg in enumerate(segs):
        if idx > 0:
            parts.append("'~'\n'['\n")
        for c in _chunk(seg):
            parts.append("'" + _esc_sq(c) + "'\n")


def emit_mask(raw):
    left, right = raw.split(D)
    parts = []
    _mask_emit_half(left, parts)
    parts.append(f"'{D}'\n")
    _mask_emit_half(right, parts)
    return _make_source(raw, "".join(parts), "mask66022")


def _esc_xml(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def emit_shml(raw):
    left, right = raw.split(D)
    return _make_source(raw, _esc_xml(left) + D + _esc_xml(right), "shml66022")


def emit_visdown(raw):
    left, right = raw.split(D)
    l_esc = json.dumps(left, ensure_ascii=True)[1:-1]
    r_esc = json.dumps(right, ensure_ascii=True)[1:-1]
    prog = (
        "```vis\n"
        "mark: text\n"
        "encoding:\n"
        "  text:\n"
        f'    value: "{l_esc}{D}{r_esc}"\n'
        "```\n"
    )
    return _make_source(raw, prog, "visdown66022")


def emit_particles(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append("print " + json.dumps(c, ensure_ascii=True) + "\n")
    parts.append(f'print "{D}"\n')
    for c in _chunk(right):
        parts.append("print " + json.dumps(c, ensure_ascii=True) + "\n")
    return _make_source(raw, "".join(parts), "particles66022")


def emit_unifieddiff(raw):
    no_nl = not raw.endswith("\n")
    body = raw if no_nl else raw[:-1]
    lines = body.split("\n")
    parts = [f"--- /dev/null\n+++ out\n@@ -0,0 +1,{len(lines)} @@\n"]
    for ln in lines:
        parts.append("+" + ln + "\n")
    if no_nl:
        parts.append("\\ No newline at end of file\n")
    return _make_source(raw, "".join(parts), "unifieddiff66022")


def emit_mir(raw):
    left, right = raw.split(D)
    ir = ["--- |\n"]
    ins = ["...\n---\nname: main\nbody: |\n  bb.0.entry:\n"]
    idx = 0
    for c in _chunk(left):
        ir.append(
            f'@c{idx} = private unnamed_addr constant [{len(c) + 1} x i8] c"{_esc_llvm(c)}\\00"\n'
        )
        ins.append(f"    $rdi = MOV64ri @c{idx}\n    CALL64pcrel32 @write_raw\n")
        idx += 1
    ir.append(f'@ctbl = private unnamed_addr constant [0 x i8] c"{D}\\00"\n')
    ins.append("    $rdi = MOV64ri @ctbl\n    CALL64pcrel32 @write_raw\n")
    for c in _chunk(right):
        ir.append(
            f'@c{idx} = private unnamed_addr constant [{len(c) + 1} x i8] c"{_esc_llvm(c)}\\00"\n'
        )
        ins.append(f"    $rdi = MOV64ri @c{idx}\n    CALL64pcrel32 @write_raw\n")
        idx += 1
    ins.append("    RET 0\n...\n")
    return _make_source(raw, "".join(ir + ins), "mir66022")


def emit_jsonschema(raw):
    left, right = raw.split(D)
    l_esc = json.dumps(left, ensure_ascii=True)[1:-1]
    r_esc = json.dumps(right, ensure_ascii=True)[1:-1]
    prog = (
        '{"$schema":"https://json-schema.org/draft/2020-12/schema",'
        '"$id":"urn:jsonschema:emit",'
        '"type":"string",'
        f'"const":"{l_esc}{D}{r_esc}"}}\n'
    )
    return _make_source(raw, prog, "jsonschema66022")


wrap = {
    "sparc66022": emit_sparc,
    "mask66022": emit_mask,
    "shml66022": emit_shml,
    "visdown66022": emit_visdown,
    "particles66022": emit_particles,
    "unifieddiff66022": emit_unifieddiff,
    "mir66022": emit_mir,
    "jsonschema66022": emit_jsonschema,
}


def _marker(s):
    m = "@@TBL66022@@"
    while m in s:
        m = "@" + m + "@"
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"const d={json.dumps(D)};std.out.puts({body}.split({json.dumps(mk)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"d={json.dumps(D)}\nprint({body}.replace({json.dumps(mk)},d),end='')\n"


SPECS = {
    "sparc66022": (
        "SPARC",
        "32-bit SPARC V8 RISC assembly (%g0-%g7/%o/%l/%i, save/restore windows, sethi/or, delay slots, ta 0x10) / CPython WASI",
        "https://pldb.io/concepts/sparc.html",
        [
            # 1. Register window call/save/restore factorial & delay slot execution
            (
                ".data\n"
                'out: .ascii "000\\n"\n'
                ".equ olen, . - out\n"
                ".text\n"
                ".global _start\n"
                "fact:\n"
                "  save %sp, -96, %sp\n"
                "  cmp %i0, 1\n"
                "  ble base\n"
                "  nop\n"
                "  sub %i0, 1, %o0\n"
                "  call fact\n"
                "  nop\n"
                "  smul %i0, %o0, %i0\n"
                "  ret\n"
                "  restore\n"
                "base:\n"
                "  mov 1, %i0\n"
                "  ret\n"
                "  restore\n"
                "_start:\n"
                "  mov 5, %o0\n"
                "  call fact\n"
                "  nop\n"
                "  ! %o0 = 120; convert to 3 ASCII digits\n"
                "  mov 100, %l0\n"
                "  udiv %o0, %l0, %l1\n"
                "  add %l1, 48, %l2\n"
                "  set out, %l3\n"
                "  stb %l2, [%l3]\n"
                "  smul %l1, 100, %l4\n"
                "  sub %o0, %l4, %o0\n"
                "  mov 10, %l0\n"
                "  udiv %o0, %l0, %l1\n"
                "  add %l1, 48, %l2\n"
                "  stb %l2, [%l3 + 1]\n"
                "  smul %l1, 10, %l4\n"
                "  sub %o0, %l4, %l1\n"
                "  add %l1, 48, %l2\n"
                "  stb %l2, [%l3 + 2]\n"
                "  mov 4, %g1\n"
                "  mov 1, %o0\n"
                "  set out, %o1\n"
                "  set olen, %o2\n"
                "  ta 0x10\n"
                "  mov 1, %g1\n"
                "  mov 0, %o0\n"
                "  ta 0x10\n",
                "120\n",
            ),
            # 2. %g0 hardwired zero, sethi/or, loop with byte uppercase transform
            (
                ".data\n"
                'msg: .ascii "sparc"\n'
                ".equ mlen, . - msg\n"
                ".text\n"
                ".global _start\n"
                "_start:\n"
                "  add %g0, 99, %g0\n"
                "  sethi %hi(msg), %l0\n"
                "  or %l0, %lo(msg), %l0\n"
                "  mov %g0, %l1\n"
                "loop:\n"
                "  ldub [%l0 + %l1], %l2\n"
                "  sub %l2, 32, %l2\n"
                "  stb %l2, [%l0 + %l1]\n"
                "  inc %l1\n"
                "  cmp %l1, mlen\n"
                "  bl loop\n"
                "  nop\n"
                "  mov 4, %g1\n"
                "  mov 1, %o0\n"
                "  mov %l0, %o1\n"
                "  mov mlen, %o2\n"
                "  ta 0x10\n"
                "  mov 1, %g1\n"
                "  mov 0, %o0\n"
                "  ta 0x10\n",
                "SPARC",
            ),
            # 3. Annulled branch (be,a) and delay slot arithmetic
            (
                ".data\n"
                'ok: .ascii "OK"\n'
                'no: .ascii "NO"\n'
                ".text\n"
                ".global _start\n"
                "_start:\n"
                "  mov 7, %l0\n"
                "  subcc %l0, 7, %g0\n"
                "  be,a good\n"
                "  mov 2, %o2\n"
                "  set no, %o1\n"
                "  ba emit\n"
                "  mov 2, %o2\n"
                "good:\n"
                "  set ok, %o1\n"
                "emit:\n"
                "  mov 4, %g1\n"
                "  mov 1, %o0\n"
                "  ta 0x10\n"
                "  mov 1, %g1\n"
                "  mov 0, %o0\n"
                "  ta 0x10\n",
                "OK",
            ),
            (
                emit_sparc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        ".text\n.global _start\n_start:\n  bogusop %g1, %g2\n",
    ),
    "mask66022": (
        "Mask",
        "AtmaJS Mask template & DOM DSL (CSS selector nodes, ~[] interpolation, if/each/switch/define) / CPython WASI",
        "https://pldb.io/concepts/maskjs.html",
        [
            # 1. Selector nodes, custom component `define`, interpolation
            (
                "define Badge(label, count) {\n"
                "  span.badge data-count='~[count]' > '~[label]: ~[count]'\n"
                "}\n"
                "div#app.main {\n"
                "  Badge('items', 3 + 4);\n"
                "}\n",
                '<div id="app" class="main"><span class="badge" data-count="7">items: 7</span></div>',
            ),
            # 2. var, each loop, if/else branching
            (
                "var nums = [2, 5, 8];\n"
                "ul {\n"
                "  each (nums) {\n"
                "    if ($item >= 5) {\n"
                "      li.hi > '~[$index]:~[$item]'\n"
                "    } else {\n"
                "      li.lo > '~[$index]:~[$item]'\n"
                "    }\n"
                "  }\n"
                "}\n",
                '<ul><li class="lo">0:2</li><li class="hi">1:5</li><li class="hi">2:8</li></ul>',
            ),
            # 3. switch/case + for..of
            (
                "var xs = ['a', 'b', 'c'];\n"
                "for (x of xs) {\n"
                "  switch (x) {\n"
                "    case 'a' { '1' }\n"
                "    case 'b' { '2' }\n"
                "    default { '9' }\n"
                "  }\n"
                "}\n",
                "129",
            ),
            (
                emit_mask("a'b\"c\\d~[x]\n__INSERT_TABLE__").replace(D, "Z"),
                "a'b\"c\\d~[x]\nZ",
            ),
        ],
        "div.broken { span > 'unclosed'\n",
    ),
    "shml66022": (
        "shml",
        "Shell Markup Language (color, fgcolor, bgcolor, attribute, bar, hr, br, indent, XML entities) / CPython WASI",
        "https://pldb.io/concepts/shml.html",
        [
            # 1. Color & attribute ANSI styling
            (
                '<color fg="green" bg="black"><attribute bold="true">PASS</attribute></color><br/>',
                "\x1b[32;40m\x1b[1mPASS\x1b[0m\x1b[0m\n",
            ),
            # 2. Progress bar, hr, indent
            (
                '<indent spaces="2"><bar value="3" max="4" width="8" char="#"/>\n<hr width="5" char="="/></indent>',
                "  [######  ] 75%\n  =====",
            ),
            # 3. Entity decoding + CDATA + comment
            (
                '<!-- ignore -->x &lt; y &amp;&amp; <![CDATA[<raw>]]><tab/>done',
                "x < y && <raw>\tdone",
            ),
            (
                emit_shml("a<b&c>d\n__INSERT_TABLE__").replace(D, "Z"),
                "a<b&c>d\nZ",
            ),
        ],
        "<color fg=\"red\">unclosed tag",
    ),
    "visdown66022": (
        "visdown",
        "Amit Kapoor Visdown declarative Markdown + Vega-Lite YAML visualization DSL / CPython WASI",
        "https://pldb.io/concepts/visdown.html",
        [
            # 1. Bar chart with sum aggregation
            (
                "# Sales\n"
                "```vis\n"
                "title: Q1\n"
                "data:\n"
                "  values:\n"
                "    - cat: A\n"
                "      val: 10\n"
                "    - cat: A\n"
                "      val: 15\n"
                "    - cat: B\n"
                "      val: 50\n"
                "mark: bar\n"
                "encoding:\n"
                "  x:\n"
                "    field: cat\n"
                "    type: nominal\n"
                "  y:\n"
                "    field: val\n"
                "    type: quantitative\n"
                "    aggregate: sum\n"
                "```\n",
                "<h1>Sales</h1>\n[vis:bar title=Q1]\nA: 25 | #####\nB: 50 | ##########\n",
            ),
            # 2. Inline CSV + mean aggregation + point mark
            (
                "```vis\n"
                "data:\n"
                '  values: "grp,score\\nX,10\\nX,20\\nY,30"\n'
                "mark: point\n"
                "encoding:\n"
                "  x:\n"
                "    field: grp\n"
                "  y:\n"
                "    field: score\n"
                "    aggregate: mean\n"
                "```\n",
                "[vis:point]\nX: 15\nY: 30\n",
            ),
            # 3. Markdown list + count aggregation
            (
                "- Summary\n"
                "```vis\n"
                "data:\n"
                "  values: [{\"k\": \"p\"}, {\"k\": \"p\"}, {\"k\": \"q\"}]\n"
                "mark: line\n"
                "encoding:\n"
                "  x:\n"
                "    field: k\n"
                "  y:\n"
                "    aggregate: count\n"
                "```\n",
                "<li>Summary</li>\n[vis:line]\np: 2\nq: 1\n",
            ),
            (
                emit_visdown('a"b: c\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b: c\nZ',
            ),
        ],
        "```vis\nmark: unknown_mark\n```\n",
    ),
    "particles66022": (
        "Particles",
        "ScrollSDK Particles / Tree Notation (2D off-side tree grammar, queries, toJson, text/print) / CPython WASI",
        "https://pldb.io/concepts/particles.html",
        [
            # 1. Nested particle tree + select + count
            (
                "service api\n"
                " endpoint /health\n"
                "  method GET\n"
                " endpoint /users\n"
                "  method POST\n"
                "count service.endpoint\n"
                "select service.endpoint.method\n",
                "2\nGET\nPOST\n",
            ),
            # 2. toJson serialization
            (
                "node alpha\n"
                " port 8080\n"
                " tls true\n"
                "toJson\n",
                '{"node": {"_value": "alpha", "port": 8080, "tls": "true"}}\n',
            ),
            # 3. Variable let + eval + text block
            (
                "let x 6\n"
                "let y 7\n"
                "eval * $x $y\n"
                "text\n"
                " line one\n"
                " line two\n",
                "42\nline one\nline two\n",
            ),
            (
                emit_particles('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        "root\n   child\n bad_dedent\n",
    ),
    "unifieddiff66022": (
        "Unified Diff",
        "GNU/POSIX Unified Diff patch language (---/+++ headers, @@ hunks, context/add/delete, no-newline) / CPython WASI",
        "https://pldb.io/concepts/unified-diff.html",
        [
            # 1. Create file then apply multi-hunk patch
            (
                "--- /dev/null\n"
                "+++ doc.txt\n"
                "@@ -0,0 +1,4 @@\n"
                "+alpha\n"
                "+beta\n"
                "+gamma\n"
                "+delta\n"
                "--- doc.txt\n"
                "+++ doc.txt\n"
                "@@ -1,3 +1,3 @@\n"
                " alpha\n"
                "-beta\n"
                "+BETA\n"
                " gamma\n"
                "@@ -4,1 +4,2 @@\n"
                " delta\n"
                "+epsilon\n",
                "alpha\nBETA\ngamma\ndelta\nepsilon\n",
            ),
            # 2. Deletion and no-newline at end of file
            (
                "--- /dev/null\n"
                "+++ raw.txt\n"
                "@@ -0,0 +1,2 @@\n"
                "+first\n"
                "+second\n"
                "\\ No newline at end of file\n",
                "first\nsecond",
            ),
            # 3. Pure insertion into existing lines
            (
                "--- /dev/null\n"
                "+++ x\n"
                "@@ -0,0 +1,2 @@\n"
                "+top\n"
                "+bot\n"
                "--- x\n"
                "+++ x\n"
                "@@ -1,2 +1,3 @@\n"
                " top\n"
                "+mid\n"
                " bot\n",
                "top\nmid\nbot\n",
            ),
            (
                emit_unifieddiff("a+b-c\n__INSERT_TABLE__\ntail").replace(D, "Z"),
                "a+b-c\nZ\ntail",
            ),
        ],
        "--- a.txt\n+++ b.txt\n@@ -1,2 +1,2 @@\n wrong_context\n+new\n",
    ),
    "mir66022": (
        "mir",
        "LLVM Machine IR serialization format (YAML functions, @constants, bb.N blocks, virtual/physical regs) / CPython WASI",
        "https://pldb.io/concepts/mir.html",
        [
            # 1. Loop with PHI node, CMP32ri, JCC_1, @print_i32
            (
                "---\n"
                "name: main\n"
                "body: |\n"
                "  bb.0.entry:\n"
                "    %0:gr32 = MOV32ri 1\n"
                "    %1:gr32 = MOV32ri 0\n"
                "    JMP_1 %bb.1\n"
                "  bb.1.loop:\n"
                "    %2:gr32 = PHI %0, %bb.0, %4, %bb.1\n"
                "    %3:gr32 = PHI %1, %bb.0, %5, %bb.1\n"
                "    %5:gr32 = ADD32rr %3, %2\n"
                "    %4:gr32 = ADD32ri %2, 1\n"
                "    CMP32ri %4, 6\n"
                "    JCC_1 %bb.1, 12\n"
                "  bb.2.exit:\n"
                "    $edi = MOV32rr %5\n"
                "    CALL64pcrel32 @print_i32\n"
                "    RET 0\n"
                "...\n",
                "15",
            ),
            # 2. Multi-function MIR call + LLVM IR global @puts
            (
                "--- |\n"
                '@ok = private unnamed_addr constant [3 x i8] c"OK\\00"\n'
                "...\n"
                "---\n"
                "name: square\n"
                "body: |\n"
                "  bb.0:\n"
                "    $eax = IMUL32rr $edi, $edi\n"
                "    RET 0\n"
                "...\n"
                "---\n"
                "name: main\n"
                "body: |\n"
                "  bb.0:\n"
                "    $edi = MOV32ri 7\n"
                "    CALL64pcrel32 @square\n"
                "    $edi = MOV32rr $eax\n"
                "    CALL64pcrel32 @print_i32\n"
                "    $edi = MOV32ri 32\n"
                "    CALL64pcrel32 @putchar\n"
                "    $rdi = MOV64ri @ok\n"
                "    CALL64pcrel32 @puts\n"
                "    RET 0\n"
                "...\n",
                "49 OK\n",
            ),
            # 3. Bitwise & conditional JCC_1 je/jne
            (
                "---\n"
                "name: main\n"
                "body: |\n"
                "  bb.0:\n"
                "    %0:gr32 = MOV32ri 3\n"
                "    %1:gr32 = SHL32ri %0, 3\n"
                "    CMP32ri %1, 24\n"
                "    JCC_1 %bb.2, je\n"
                "  bb.1:\n"
                "    $edi = MOV32ri 78\n"
                "    CALL64pcrel32 @putchar\n"
                "    RET 0\n"
                "  bb.2:\n"
                "    $edi = MOV32ri 89\n"
                "    CALL64pcrel32 @putchar\n"
                "    RET 0\n"
                "...\n",
                "Y",
            ),
            (
                emit_mir('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        "---\nname: main\nbody: |\n  bb.0:\n    BAD_OP %0\n    RET 0\n...\n",
    ),
    "jsonschema66022": (
        "JSON Schema",
        "IETF JSON Schema Draft 2020-12/07 validator ($defs/$ref, type, properties, items, allOf/oneOf/if-then-else) / CPython WASI",
        "https://pldb.io/concepts/json-schema.html",
        [
            # 1. Recursive $defs/$ref + required + additionalProperties
            (
                json.dumps(
                    {
                        "schema": {
                            "$defs": {
                                "node": {
                                    "type": "object",
                                    "required": ["id"],
                                    "additionalProperties": False,
                                    "properties": {
                                        "id": {"type": "integer", "minimum": 1},
                                        "next": {"$ref": "#/$defs/node"},
                                    },
                                }
                            },
                            "$ref": "#/$defs/node",
                        },
                        "instances": [
                            {"id": 1, "next": {"id": 2}},
                            {"id": 0},
                            {"id": 3, "extra": True},
                        ],
                    }
                ),
                "VALID\nINVALID /id: 0 < minimum 1\nINVALID /extra: additional property not allowed\n",
            ),
            # 2. oneOf, if/then/else, pattern, uniqueItems
            (
                json.dumps(
                    {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "kind": {"enum": ["num", "str"]},
                                "tags": {"type": "array", "uniqueItems": True, "items": {"type": "string", "pattern": "^[a-z]+$"}},
                            },
                            "if": {"properties": {"kind": {"const": "num"}}},
                            "then": {"properties": {"val": {"type": "number", "multipleOf": 5}}},
                            "else": {"properties": {"val": {"type": "string", "minLength": 2}}},
                        },
                        "instances": [
                            {"kind": "num", "val": 15, "tags": ["ab", "cd"]},
                            {"kind": "str", "val": "x", "tags": ["ab", "ab"]},
                        ],
                    }
                ),
                "VALID\nINVALID /tags: duplicate items with uniqueItems=true\n",
            ),
            # 3. Standalone schema self-validating examples
            (
                json.dumps(
                    {
                        "$schema": "https://json-schema.org/draft/2020-12/schema",
                        "type": "array",
                        "prefixItems": [{"type": "string"}, {"type": "integer"}],
                        "minItems": 2,
                        "examples": [["ok", 42], ["bad", True]],
                    }
                ),
                "VALID\nINVALID /1: expected type integer\n",
            ),
            (
                emit_jsonschema('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        '{"schema": {"type": "not_a_type"}, "instance": 1}',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
wrap = {k: wrap[k] for k in SPECS}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp66022a.py", k], tests, ref)

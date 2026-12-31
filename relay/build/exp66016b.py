import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _basic_print_items(s):
    items = []
    buf = []

    def flush():
        if buf:
            items.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            flush()
            items.append(f'CHR$({o})')
        else:
            buf.append(ch)
    flush()
    return items


def emit_mallardbasic(raw):
    a, b = raw.split(D)
    lines = []
    lno = 10
    if a:
        lines.append(f'{lno} PRINT {";".join(_basic_print_items(a))};')
        lno += 10
    lines.append(f'{lno} PRINT "{D}";')
    lno += 10
    if b:
        lines.append(f'{lno} PRINT {";".join(_basic_print_items(b))};')
        lno += 10
    lines.append(f'{lno} END')
    return _make_source(raw, '\n'.join(lines) + '\n', 'mallardbasic66016')


def emit_vaxbasic(raw):
    a, b = raw.split(D)
    lines = []
    if a:
        lines.append(f'PRINT {";".join(_basic_print_items(a))};')
    lines.append(f'PRINT "{D}";')
    if b:
        lines.append(f'PRINT {";".join(_basic_print_items(b))};')
    lines.append('END')
    return _make_source(raw, '\n'.join(lines) + '\n', 'vaxbasic66016')


def _m2_stmts(s):
    stmts = []
    buf = []

    def flush():
        if buf:
            stmts.append('  WriteString("' + ''.join(buf) + '");')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            flush()
            stmts.append(f'  Write(CHR({o}));')
        else:
            buf.append(ch)
    flush()
    return stmts


def emit_modula2star(raw):
    a, b = raw.split(D)
    lines = ['MODULE Emit;', 'IMPORT InOut;', 'BEGIN']
    lines.extend(_m2_stmts(a))
    lines.append(f'  WriteString("{D}");')
    lines.extend(_m2_stmts(b))
    lines.append('END Emit.')
    return _make_source(raw, '\n'.join(lines) + '\n', 'modula2star66016')


def _esc_js(s):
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


def emit_glimmerjs(raw):
    a, b = raw.split(D)
    src = (
        f'const _a = "{_esc_js(a)}";\n'
        f'const _b = "{_esc_js(b)}";\n'
        f'export default <template>{{{{{{_a}}}}}}{{{{{{ "{D}" }}}}}}{{{{{{_b}}}}}}</template>\n'
    )
    return _make_source(raw, src, 'glimmerjs66016')


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


SPECS = {
    'mallardbasic66016': (
        'Mallard BASIC',
        'Locomotive Software CP/M BASIC (PRINT USING, DEF FN, WHILE/WEND, ON ERROR GOTO/RESUME, DATA/READ, ISAM OPEN/FIELD/PUT/FIND) / QuickJS WASI',
        'pldb.io/concepts/mallard-basic.html',
        emit_mallardbasic,
        [
            (
                '10 DEF FNDBL(X) = X * 2 + 1\n'
                '20 S = 0\n'
                '30 FOR I = 1 TO 4\n'
                '40 S = S + FNDBL(I)\n'
                '50 NEXT I\n'
                '60 PRINT USING "SUM=###"; S;\n'
                '70 END\n',
                'SUM= 24',
            ),
            (
                '10 OPEN "R", #1, "ADDR.DAT", 16\n'
                '20 FIELD #1, 6 AS K$, 6 AS V$\n'
                '30 LSET K$ = "A1": LSET V$ = "42"\n'
                '40 PUT #1, 1\n'
                '50 LSET K$ = "B2": LSET V$ = "99"\n'
                '60 PUT #1, 2\n'
                '70 FIND #1, "A1"\n'
                '80 PRINT MID$(V$, 1, 2)\n'
                '90 CLOSE #1\n',
                '42\n',
            ),
            (
                '10 ON ERROR GOTO 50\n'
                '20 READ A, B\n'
                '30 PRINT A / B\n'
                '40 END\n'
                '50 PRINT "ERR"; ERR\n'
                '60 RESUME 70\n'
                '70 DATA 10, 0\n',
                'ERR11\n',
            ),
            (
                emit_mallardbasic('a"b\\c\nd\t__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\tZ',
            ),
        ],
        [
            '10 GOTO 999\n20 END\n',
            '10 PRINT 10 / 0\n20 END\n',
        ],
    ),
    'vaxbasic66016': (
        'VAX BASIC',
        'DEC VAX/VMS structured BASIC (DECLARE/RECORD, SUB/FUNCTION, SELECT/CASE, WHEN ERROR IN/USE, UNLESS, SEG$, & continuation) / QuickJS WASI',
        'en.wikipedia.org/wiki/List_of_BASIC_dialects#V',
        emit_vaxbasic,
        [
            (
                'OPTION TYPE = EXPLICIT\n'
                'RECORD Item\n'
                '  STRING tag\n'
                '  INTEGER qty\n'
                'END RECORD Item\n'
                'DECLARE Item it\n'
                'it::tag = "VAX"\n'
                'it::qty = 21 * 2\n'
                'PRINT SEG$(it::tag, 1, 2); ":"; it::qty\n',
                'VA:42\n',
            ),
            (
                'FUNCTION INTEGER Fact(INTEGER n)\n'
                '  IF n <= 1 THEN\n'
                '    Fact = 1\n'
                '  ELSE\n'
                '    Fact = n * Fact(n - 1)\n'
                '  END IF\n'
                'END FUNCTION\n'
                'DECLARE INTEGER x\n'
                'x = 5\n'
                'SELECT x\n'
                '  CASE 1 TO 4\n'
                '    PRINT "LOW"\n'
                '  CASE 5, 6\n'
                '    PRINT Fact(x);\n'
                '  CASE ELSE\n'
                '    PRINT "OTHER"\n'
                'END SELECT\n',
                '120',
            ),
            (
                'DECLARE INTEGER k\n'
                'WHEN ERROR IN\n'
                '  k = 10 / 0\n'
                'USE\n'
                '  PRINT "CAUGHT";\n'
                'END WHEN\n'
                'PRINT "!" UNLESS 1 = 2\n',
                'CAUGHT!\n',
            ),
            (
                emit_vaxbasic('a"b\'c\nd\t__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\nd\tZ',
            ),
        ],
        [
            'OPTION TYPE = EXPLICIT\nPRINT undeclared_vax_var\n',
            'SELECT 1\n  CASE 1\n    PRINT "NO END"\n',
        ],
    ),
    'modula2star66016': (
        'Modula-2*',
        'Univ. of Karlsruhe data-parallel Modula-2* (MODULE, PROCEDURE, ARRAY, FORALL..IN SYNC/PARALLEL..END, WriteString/WriteInt) / QuickJS WASI',
        'github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L6314',
        emit_modula2star,
        [
            (
                'MODULE SyncShift;\n'
                'IMPORT InOut;\n'
                'VAR A : ARRAY [0..3] OF INTEGER;\n'
                '    i : INTEGER;\n'
                'BEGIN\n'
                '  A[0] := 10; A[1] := 20; A[2] := 30; A[3] := 40;\n'
                '  (* Lock-step synchronous shift: reads see snapshot before writes *)\n'
                '  FORALL i : [0..3] IN SYNC\n'
                '    A[i] := A[(i + 1) MOD 4];\n'
                '  END;\n'
                '  FOR i := 0 TO 3 DO\n'
                '    WriteInt(A[i], 0);\n'
                '    IF i < 3 THEN WriteString(",") END;\n'
                '  END;\n'
                '  WriteLn;\n'
                'END SyncShift.\n',
                '20,30,40,10\n',
            ),
            (
                'MODULE RecFact;\n'
                'IMPORT InOut;\n'
                'PROCEDURE Fact(n : INTEGER) : INTEGER;\n'
                'BEGIN\n'
                '  IF n <= 1 THEN RETURN 1 ELSE RETURN n * Fact(n - 1) END;\n'
                'END Fact;\n'
                'BEGIN\n'
                '  WriteInt(Fact(5), 0);\n'
                'END RecFact.\n',
                '120',
            ),
            (
                'MODULE ParSum;\n'
                'IMPORT InOut;\n'
                'VAR B : ARRAY [1..4] OF INTEGER;\n'
                '    i, s : INTEGER;\n'
                'BEGIN\n'
                '  FORALL i : [1..4] IN PARALLEL\n'
                '    B[i] := i * i;\n'
                '  END;\n'
                '  s := 0;\n'
                '  FOR i := 1 TO 4 DO s := s + B[i] END;\n'
                '  WriteString("sum="); WriteInt(s, 0);\n'
                'END ParSum.\n',
                'sum=30',
            ),
            (
                emit_modula2star('a"b(*c*)\nd\t__INSERT_TABLE__').replace(D, 'Z'),
                'a"b(*c*)\nd\tZ',
            ),
        ],
        [
            'MODULE Mismatch;\nBEGIN\n  WriteString("bad");\nEND OtherName.\n',
            'MODULE BadBounds;\nVAR A : ARRAY [1..2] OF INTEGER;\nBEGIN\n  A[3] := 1;\nEND BadBounds.\n',
        ],
    ),
    'glimmerjs66016': (
        'Glimmer JS',
        'Ember/Glimmer .gjs single-file component language (JS bindings/Component classes + <template> Handlebars blocks) / QuickJS WASI',
        'guides.emberjs.com/release/components/',
        emit_glimmerjs,
        [
            (
                'import Component from "@glimmer/component";\n'
                'const Badge = <template><span class="b">{{@label}}</span></template>;\n'
                'export default class App extends Component {\n'
                '  items = ["A", "B"];\n'
                '  <template><ul>{{#each this.items as |it idx|}}<li>{{idx}}:<Badge @label={{it}} /></li>{{/each}}</ul></template>\n'
                '}\n',
                '<ul><li>0:<span class="b">A</span></li><li>1:<span class="b">B</span></li></ul>',
            ),
            (
                'const score = 42;\n'
                'const doubled = (x) => x * 2;\n'
                'export default <template>{{#if (gt score 40)}}PASS:{{doubled score}}{{else}}FAIL{{/if}}</template>\n',
                'PASS:84',
            ),
            (
                'const Card = <template><div title="{{@t}}">{{yield}}</div></template>;\n'
                'const msg = "1 < 2";\n'
                'export default <template>{{#let "ok" as |tag|}}<Card @t={{tag}}>{{msg}}</Card>{{/let}}</template>\n',
                '<div title="ok">1 &lt; 2</div>',
            ),
            (
                emit_glimmerjs('a<b&c"{{d}}"\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c"{{d}}"\nZ',
            ),
        ],
        [
            'export default <template>{{#if true}}unclosed</template>\n',
            'const x = 10;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
refs = {k: ref for k, (_, _, ref, _, _, _) in SPECS.items()}
tests = {k: tlist for k, (_, _, _, _, tlist, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tlist, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp66016b_{k}.js'], tlist, ref)

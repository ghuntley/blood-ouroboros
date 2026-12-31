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


def _esc_xml_nodes(s, text_tag, char_tag):
    out = []
    buf = []

    def flush():
        if buf:
            out.append(f'<{text_tag}>' + ''.join(buf) + f'</{text_tag}>')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '&':
            buf.append('&amp;')
        elif ch == '<':
            buf.append('&lt;')
        elif ch == '>':
            buf.append('&gt;')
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


def emit_linoleum(raw):
    left, right = raw.split(D)
    parts = ['"programme"\n[Console Command]=PRINT_STR;\n']
    for ch in _chunk(left):
        parts.append('[Console Data]="' + _esc_dq(ch) + '";isocall;\n')
    parts.append('[Console Data]="' + D + '";isocall;\n')
    for ch in _chunk(right):
        parts.append('[Console Data]="' + _esc_dq(ch) + '";isocall;\n')
    parts.append('end;\n')
    return _make_source(raw, ''.join(parts), 'linoleum62000')


def emit_mgs(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'mgs62000')


def emit_modsim(raw):
    left, right = raw.split(D)
    parts = ['MAIN MODULE Emit;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  OUTPUT("' + _esc_dq(ch) + '");\n')
    parts.append('  OUTPUT("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  OUTPUT("' + _esc_dq(ch) + '");\n')
    parts.append('END MODULE.\n')
    return _make_source(raw, ''.join(parts), 'modsim62000')


def emit_musicxml(raw):
    left, right = raw.split(D)
    parts = ['<score-partwise mode="emit"><part id="P1"><measure number="1"><direction><direction-type>']
    for ch in _chunk(left):
        parts.append(_esc_xml_nodes(ch, 'words', 'sym'))
    parts.append(f'<words>{D}</words>')
    for ch in _chunk(right):
        parts.append(_esc_xml_nodes(ch, 'words', 'sym'))
    parts.append('</direction-type></direction></measure></part></score-partwise>\n')
    return _make_source(raw, ''.join(parts), 'musicxml62000')


def emit_ops3(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('TYPE "' + _esc_dq(ch) + '"\n')
    parts.append('TYPE "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('TYPE "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'ops362000')


def emit_paralation(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n']
    for ch in _chunk(left):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'paralation62000')


def emit_psi(raw):
    left, right = raw.split(D)
    parts = ['def main() {\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'psi62000')


def emit_ruleml(raw):
    left, right = raw.split(D)
    parts = ['<RuleML mode="emit">']
    for ch in _chunk(left):
        parts.append(_esc_xml_nodes(ch, 'Output', 'Char'))
    parts.append(f'<Output>{D}</Output>')
    for ch in _chunk(right):
        parts.append(_esc_xml_nodes(ch, 'Output', 'Char'))
    parts.append('</RuleML>\n')
    return _make_source(raw, ''.join(parts), 'ruleml62000')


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
    'linoleum62000': emit_linoleum,
    'mgs62000': emit_mgs,
    'modsim62000': emit_modsim,
    'musicxml62000': emit_musicxml,
    'ops362000': emit_ops3,
    'paralation62000': emit_paralation,
    'psi62000': emit_psi,
    'ruleml62000': emit_ruleml,
}

SPECS = {
    'linoleum62000': (
        'L.in.oleum',
        'Ghignola low-level procedural language with section headers, (...) comments, ? -> jumps, => subroutines and isocall / CPython WASI',
        'rosettacode.org/wiki/Category:L.in.oleum',
        [
            (
                '"directors"\n'
                'unit = 32;\n'
                '"workspace"\n'
                'A = 1;\n'
                'SUM = 0;\n'
                '"programme"\n'
                '"loop"\n'
                'SUM = SUM + A;\n'
                'A + 1;\n'
                '? A <= 5 -> loop;\n'
                '[Console Command] = PRINT_INT;\n'
                '[Console Data] = SUM;\n'
                'isocall;\n'
                'end;\n',
                '15',
            ),
            (
                '"directors"\n'
                'unit = 32;\n'
                '"workspace"\n'
                'X = 6;\n'
                '"programme"\n'
                '=> double;\n'
                '[Console Command] = PRINT_INT;\n'
                '[Console Data] = X;\n'
                'isocall;\n'
                '-> done;\n'
                '"double"\n'
                'X = X * 2;\n'
                'end;\n'
                '"done"\n'
                'end;\n',
                '12',
            ),
            (
                '"directors"\n'
                'unit = 32;\n'
                '"constants"\n'
                'TAG = "LINO:";\n'
                '"workspace"\n'
                'V = 42;\n'
                '"programme"\n'
                '[Console Command] = PRINT_STR;\n'
                '[Console Data] = TAG;\n'
                'isocall;\n'
                '[Console Command] = PRINT_INT;\n'
                '[Console Data] = V;\n'
                'isocall;\n'
                'end;\n',
                'LINO:42',
            ),
            (
                emit_linoleum('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '"directors"\nunit = 32;\n"programme"\n-> missing_label;\nend;\n',
    ),
    'mgs62000': (
        'MGS',
        'Giavitto & Michel spatial computing with seq/bag/set topological collections and pattern transformation rules / CPython WASI',
        'rosettacode.org/wiki/Category:MGS',
        [
            (
                'transformation Sort = {\n'
                '  x, y / x > y => y, x;\n'
                '}\n'
                'print(Sort(seq(4, 1, 3, 2)));\n',
                'seq(1, 2, 3, 4)\n',
            ),
            (
                'transformation PairSum = {\n'
                '  a, b => a + b;\n'
                '}\n'
                'print(PairSum(bag(10, 20, 30, 40)));\n',
                'bag(100)\n',
            ),
            (
                'transformation Step = {\n'
                '  x / x < 5 => x * 2;\n'
                '}\n'
                'print(Step(seq(2, 6, 3)):1);\n',
                'seq(4, 6, 6)\n',
            ),
            (
                emit_mgs('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'print(UnknownTrans(seq(1, 2)));\n',
    ),
    'modsim62000': (
        'MODSIM II',
        'CACI Modula-2 discrete-event OO simulation with OBJECT, ASK, TELL, WAIT DURATION and StartSimulation / CPython WASI',
        'en.wikipedia.org/wiki/MODSIM',
        [
            (
                'MAIN MODULE Flight;\n'
                'OBJECT Plane;\n'
                '  speed : REAL;\n'
                '  ASK METHOD SetSpeed(IN s : REAL);\n'
                '  TELL METHOD Fly(IN dist : REAL);\n'
                'END OBJECT;\n'
                'OBJECT Plane;\n'
                '  ASK METHOD SetSpeed(IN s : REAL);\n'
                '  BEGIN\n'
                '    speed := s;\n'
                '  END METHOD;\n'
                '  TELL METHOD Fly(IN dist : REAL);\n'
                '  VAR dt : REAL;\n'
                '  BEGIN\n'
                '    dt := dist / speed;\n'
                '    WAIT DURATION dt;\n'
                '    OUTPUT("Arrived@", SimTime(), "\\n");\n'
                '  END METHOD;\n'
                'END OBJECT;\n'
                'VAR p : Plane;\n'
                'BEGIN\n'
                '  NEW(p);\n'
                '  ASK p TO SetSpeed(50.0);\n'
                '  TELL p TO Fly(150.0);\n'
                '  StartSimulation;\n'
                'END MODULE.\n',
                'Arrived@3\n',
            ),
            (
                'MAIN MODULE Sched;\n'
                'OBJECT Worker;\n'
                '  TELL METHOD Task(IN id : INTEGER; IN delay : REAL);\n'
                'END OBJECT;\n'
                'OBJECT Worker;\n'
                '  TELL METHOD Task(IN id : INTEGER; IN delay : REAL);\n'
                '  BEGIN\n'
                '    WAIT DURATION delay;\n'
                '    OUTPUT("T", id, "=", SimTime(), " ");\n'
                '  END METHOD;\n'
                'END OBJECT;\n'
                'VAR w : Worker;\n'
                'BEGIN\n'
                '  NEW(w);\n'
                '  TELL w TO Task(1, 5.0);\n'
                '  TELL w TO Task(2, 2.0);\n'
                '  StartSimulation;\n'
                'END MODULE.\n',
                'T2=2 T1=5 ',
            ),
            (
                'MAIN MODULE AskVal;\n'
                'OBJECT Counter;\n'
                '  val : INTEGER;\n'
                '  ASK METHOD Add(IN d : INTEGER) : INTEGER;\n'
                'END OBJECT;\n'
                'OBJECT Counter;\n'
                '  ASK METHOD Add(IN d : INTEGER) : INTEGER;\n'
                '  BEGIN\n'
                '    val := val + d;\n'
                '    RETURN val;\n'
                '  END METHOD;\n'
                'END OBJECT;\n'
                'VAR c : Counter; x : INTEGER;\n'
                'BEGIN\n'
                '  NEW(c);\n'
                '  x := ASK c Add(7);\n'
                '  x := ASK c Add(5);\n'
                '  OUTPUT("C=", x, "\\n");\n'
                'END MODULE.\n',
                'C=12\n',
            ),
            (
                emit_modsim('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'MAIN MODULE BadWait;\nOBJECT O;\n  ASK METHOD M();\nEND OBJECT;\nOBJECT O;\n  ASK METHOD M();\n  BEGIN\n    WAIT DURATION 1.0;\n  END METHOD;\nEND OBJECT;\nVAR o : O;\nBEGIN\n  NEW(o);\n  ASK o TO M();\nEND MODULE.\n',
    ),
    'musicxml62000': (
        'MusicXML',
        'W3C MusicXML score-partwise parser computing MIDI pitches, alter, divisions, beat timing, chords and lyrics / CPython WASI',
        'en.wikipedia.org/wiki/MusicXML',
        [
            (
                '<score-partwise version="4.0">'
                '<part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list>'
                '<part id="P1"><measure number="1">'
                '<attributes><divisions>4</divisions></attributes>'
                '<note><pitch><step>C</step><octave>4</octave></pitch><duration>4</duration></note>'
                '<note><pitch><step>F</step><alter>1</alter><octave>4</octave></pitch><duration>2</duration></note>'
                '<note><rest/><duration>2</duration></note>'
                '</measure></part></score-partwise>\n',
                'Piano M1 @0 C4(60) dur=1\nPiano M1 @1 F#4(66) dur=0.5\nPiano M1 @1.5 REST dur=0.5\n',
            ),
            (
                '<score-partwise version="4.0">'
                '<part-list><score-part id="V1"><part-name>Voice</part-name></score-part></part-list>'
                '<part id="V1"><measure number="1">'
                '<attributes><divisions>2</divisions></attributes>'
                '<note><pitch><step>G</step><octave>4</octave></pitch><duration>2</duration><lyric><text>la</text></lyric></note>'
                '<note><chord/><pitch><step>B</step><octave>4</octave></pitch><duration>2</duration></note>'
                '</measure></part></score-partwise>\n',
                'Voice M1 @0 G4(67) dur=1 "la"\nVoice M1 @0 B4(71) dur=1\n',
            ),
            (
                '<score-partwise version="4.0">'
                '<part-list><score-part id="P1"><part-name>Flute</part-name></score-part>'
                '<score-part id="P2"><part-name>Bass</part-name></score-part></part-list>'
                '<part id="P1"><measure number="1"><attributes><divisions>1</divisions></attributes>'
                '<note><pitch><step>A</step><octave>5</octave></pitch><duration>2</duration></note></measure></part>'
                '<part id="P2"><measure number="1"><attributes><divisions>2</divisions></attributes>'
                '<note><pitch><step>E</step><alter>-1</alter><octave>2</octave></pitch><duration>4</duration></note></measure></part>'
                '</score-partwise>\n',
                'Flute M1 @0 A5(81) dur=2\nBass M1 @0 D#2(39) dur=2\n',
            ),
            (
                emit_musicxml('a<b&c>d\n\t__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>d\n\tZ',
            ),
        ],
        '<score-partwise><part id="P1"><measure number="1"><note><pitch><step>H</step><octave>4</octave></pitch><duration>1</duration></note></measure></part></score-partwise>',
    ),
    'ops362000': (
        'OPS-3',
        'MIT Project MAC 1965 CTSS interactive system with 1-based VECTOR/DOT, EVENT agenda, SCHEDULE AT/AFTER and RUN UNTIL / CPython WASI',
        'pldb.io/concepts/ops-3.html',
        [
            (
                'VECTOR A = [2, 3, 5]\n'
                'VECTOR B = [4, 1, 2]\n'
                'SET D = DOT(A, B) + A[2]\n'
                'TYPE "DOT=", D, "\\n"\n',
                'DOT=24\n',
            ),
            (
                'SET COUNT = 0\n'
                'EVENT PING\n'
                '  SET COUNT = COUNT + 1\n'
                '  TYPE "T=", TIME, " "\n'
                '  IF COUNT < 3 THEN SCHEDULE PING AFTER 2\n'
                'END EVENT\n'
                'SCHEDULE PING AT 1\n'
                'RUN UNTIL 6\n',
                'T=1 T=3 T=5 ',
            ),
            (
                'SET ACC = 1\n'
                'SET I = 1\n'
                'REPEAT 4 TIMES\n'
                '  SET ACC = ACC * I\n'
                '  SET I = I + 1\n'
                'END REPEAT\n'
                'TYPE "FAC=", ACC, "\\n"\n',
                'FAC=24\n',
            ),
            (
                emit_ops3('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'SCHEDULE MISSING AT 5\n',
    ),
    'paralation62000': (
        'Paralation C',
        'Sabot 1988 Paralation Model in C with paralation sites, field, elwise, match mapping, move combiner and reduce / CPython WASI',
        'foldoc.org/Paralation+C',
        [
            (
                'int main() {\n'
                '  paralation P(4);\n'
                '  field int a(P) = {2, 4, 6, 8};\n'
                '  field int b(P) = elwise(P) { a + index };\n'
                '  printf("SUM=%d\\n", reduce(+, b));\n'
                '  return 0;\n'
                '}\n',
                'SUM=26\n',
            ),
            (
                'int main() {\n'
                '  paralation Src(4);\n'
                '  paralation Dst(3);\n'
                '  field int k_src(Src) = {1, 2, 1, 3};\n'
                '  field int v_src(Src) = {10, 20, 30, 40};\n'
                '  field int k_dst(Dst) = {1, 3, 9};\n'
                '  map m = match(k_src, k_dst);\n'
                '  field int res(Dst) = move(v_src, m, +, 0);\n'
                '  printf("%d,%d,%d\\n", res[0], res[1], res[2]);\n'
                '  return 0;\n'
                '}\n',
                '40,40,0\n',
            ),
            (
                'int main() {\n'
                '  paralation P(3);\n'
                '  field int x(P) = elwise(P) { (index + 1) * 2 };\n'
                '  printf("PROD=%d\\n", reduce(*, x));\n'
                '  return 0;\n'
                '}\n',
                'PROD=48\n',
            ),
            (
                emit_paralation('a"b\\c\nd%e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd%e\nZ',
            ),
        ],
        'int main() {\n  paralation P(2);\n  field int a(P) = {1, 2, 3};\n  return 0;\n}\n',
    ),
    'psi62000': (
        'PSI',
        'ETH Zurich exact symbolic probabilistic inference with bernoulli/uniformInt/categorical, observe conditioning and rational posteriors / CPython WASI',
        'psisolver.org',
        [
            (
                'def main() {\n'
                '  a := bernoulli(1/2);\n'
                '  b := bernoulli(1/2);\n'
                '  observe(a + b >= 1);\n'
                '  return a;\n'
                '}\n',
                'Pr[0]=1/3\nPr[1]=2/3\nE=2/3\n',
            ),
            (
                'def main() {\n'
                '  x := uniformInt(1, 3);\n'
                '  y := bernoulli(1/3);\n'
                '  if (y == 1) { return x + 10; } else { return x; }\n'
                '}\n',
                'Pr[1]=2/9\nPr[2]=2/9\nPr[3]=2/9\nPr[11]=1/9\nPr[12]=1/9\nPr[13]=1/9\nE=16/3\n',
            ),
            (
                'def main() {\n'
                '  c := categorical([1/4, 3/4]);\n'
                '  return c;\n'
                '}\n',
                'Pr[0]=1/4\nPr[1]=3/4\nE=3/4\n',
            ),
            (
                emit_psi('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'def main() {\n  x := bernoulli(1/2);\n  observe(x == 2);\n  return x;\n}\n',
    ),
    'ruleml62000': (
        'RuleML',
        'Rule Markup Language XML Horn-clause Datalog knowledge base with <Assert>, <Implies>, <And> and bottom-up <Query> evaluation / CPython WASI',
        'en.wikipedia.org/wiki/RuleML',
        [
            (
                '<RuleML><Assert>'
                '<Atom><Rel>edge</Rel><Ind>a</Ind><Ind>b</Ind></Atom>'
                '<Atom><Rel>edge</Rel><Ind>b</Ind><Ind>c</Ind></Atom>'
                '<Implies><head><Atom><Rel>path</Rel><Var>X</Var><Var>Y</Var></Atom></head>'
                '<body><Atom><Rel>edge</Rel><Var>X</Var><Var>Y</Var></Atom></body></Implies>'
                '<Implies><head><Atom><Rel>path</Rel><Var>X</Var><Var>Z</Var></Atom></head>'
                '<body><And><Atom><Rel>edge</Rel><Var>X</Var><Var>Y</Var></Atom>'
                '<Atom><Rel>path</Rel><Var>Y</Var><Var>Z</Var></Atom></And></body></Implies>'
                '</Assert>'
                '<Query><Atom><Rel>path</Rel><Ind>a</Ind><Var>T</Var></Atom></Query></RuleML>\n',
                'path(a, b)\npath(a, c)\n',
            ),
            (
                '<RuleML><Assert>'
                '<Atom><Rel>son</Rel><Ind>john</Ind><Ind>mary</Ind></Atom>'
                '<Implies><head><Atom><Rel>parent</Rel><Var>X</Var><Ind>john</Ind></Atom></head>'
                '<body><Atom><Rel>son</Rel><Ind>john</Ind><Var>X</Var></Atom></body></Implies>'
                '</Assert>'
                '<Query><Atom><Rel>parent</Rel><Var>P</Var><Var>C</Var></Atom></Query></RuleML>\n',
                'parent(mary, john)\n',
            ),
            (
                '<RuleML><Assert>'
                '<Atom><Rel>color</Rel><Ind>red</Ind></Atom>'
                '</Assert>'
                '<Query><Atom><Rel>color</Rel><Ind>blue</Ind></Atom></Query></RuleML>\n',
                'NONE\n',
            ),
            (
                emit_ruleml('a<b&c>d\n\t__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>d\n\tZ',
            ),
        ],
        '<RuleML><Assert><Implies><head><Atom><Rel>p</Rel><Var>X</Var><Var>Y</Var></Atom></head><body><Atom><Rel>q</Rel><Var>X</Var></Atom></body></Implies></Assert><Query><Atom><Rel>p</Rel><Var>A</Var><Var>B</Var></Atom></Query></RuleML>',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62000a.py', k], tests, ref)

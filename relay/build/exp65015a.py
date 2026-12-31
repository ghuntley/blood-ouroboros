"""Wave 650 Lane 15 (`exp65015`): 8 publicly specified languages."""

import json

MARKER = '__INSERT_TABLE__'


class Source(str):
    def __new__(cls, src, raw, k):
        obj = super().__new__(cls, src)
        obj.raw = raw
        obj.k = k
        return obj


def _src(s, raw, k):
    assert isinstance(s, str) and s.isascii()
    assert s.count(MARKER) == 1
    return Source(s, raw, k)


def _split_raw(raw):
    assert raw.count(MARKER) == 1, f'Expected 1 {MARKER}, found {raw.count(MARKER)}'
    return raw.split(MARKER, 1)


def _chunk(raw, n=16000):
    return [raw[i:i + n] for i in range(0, len(raw), n)] or ['']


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
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_latex(s):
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
        elif ch == '{':
            out.append('\\x7b')
        elif ch == '}':
            out.append('\\x7d')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_html(s):
    return (
        s.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('\r', '&#13;')
    )


def _esc_xml(s):
    return (
        s.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('\r', '&#13;')
    )


# ---------------------------------------------------------------------------
# Emitters (wrap)
# ---------------------------------------------------------------------------

def emit_prql(raw):
    pre, post = _split_raw(raw)
    rows = [f'  {{ t = "{_esc_dq(c)}" }}' for c in _chunk(pre)]
    rows.append(f'  {{ t = "{MARKER}" }}')
    rows.extend(f'  {{ t = "{_esc_dq(c)}" }}' for c in _chunk(post))
    src = 'from [\n' + ',\n'.join(rows) + '\n]\n| select { t }\n| output raw\n'
    return _src(src, raw, 'prql65015')


def emit_latex(raw):
    pre, post = _split_raw(raw)
    parts = ['\\documentclass{minimal}\n\\begin{document}\n']
    for c in _chunk(pre):
        parts.append(f'\\raw{{"{_esc_latex(c)}"}}\n')
    parts.append(f'\\raw{{"{MARKER}"}}\n')
    for c in _chunk(post):
        parts.append(f'\\raw{{"{_esc_latex(c)}"}}\n')
    parts.append('\\end{document}\n')
    return _src(''.join(parts), raw, 'latex65015')


def emit_dino(raw):
    pre, post = _split_raw(raw)
    parts = ['int main() {\n']
    for c in _chunk(pre):
        parts.append(f'  write("{_esc_dq(c)}");\n')
    parts.append(f'  write("{MARKER}");\n')
    for c in _chunk(post):
        parts.append(f'  write("{_esc_dq(c)}");\n')
    parts.append('  return 0;\n}\n')
    return _src(''.join(parts), raw, 'dino65015')


def emit_rql(raw):
    pre, post = _split_raw(raw)
    parts = []
    for c in _chunk(pre):
        parts.append(f'EMIT "{_esc_dq(c)}";\n')
    parts.append(f'EMIT "{MARKER}";\n')
    for c in _chunk(post):
        parts.append(f'EMIT "{_esc_dq(c)}";\n')
    return _src(''.join(parts), raw, 'rql65015')


def emit_flyde(raw):
    pre, post = _split_raw(raw)
    chunks = _chunk(pre) + [MARKER] + _chunk(post)
    instances = {}
    connections = []
    for idx, ch in enumerate(chunks):
        vid = f'v{idx}'
        wid = f'w{idx}'
        instances[vid] = {'node': 'stdlib/value/InlineValue', 'config': {'value': ch}}
        instances[wid] = {'node': 'stdlib/io/Write'}
        connections.append({'from': {'id': vid, 'pin': 'value'}, 'to': {'id': wid, 'pin': 'value'}})
    doc = {'id': 'Emit', 'instances': instances, 'connections': connections}
    src = json.dumps(doc, ensure_ascii=True, separators=(',', ':')) + '\n'
    return _src(src, raw, 'flyde65015')


def emit_sizzle(raw):
    pre, post = _split_raw(raw)
    src = f'<pre id="emit">{_esc_html(pre)}{MARKER}{_esc_html(post)}</pre><!-- @raw #emit -->\n'
    return _src(src, raw, 'sizzle65015')


def emit_treesheets(raw):
    pre, post = _split_raw(raw)
    parts = []
    for c in _chunk(pre):
        parts.append(f'=EMIT("{_esc_dq(c)}")\n')
    parts.append(f'=EMIT("{MARKER}")\n')
    for c in _chunk(post):
        parts.append(f'=EMIT("{_esc_dq(c)}")\n')
    return _src(''.join(parts), raw, 'treesheets65015')


def emit_xs(raw):
    pre, post = _split_raw(raw)
    src = f'<xs><print>{_esc_xml(pre)}{MARKER}{_esc_xml(post)}</print></xs>\n'
    return _src(src, raw, 'xs65015')


wrap = {
    'prql65015': emit_prql,
    'latex65015': emit_latex,
    'dino65015': emit_dino,
    'rql65015': emit_rql,
    'flyde65015': emit_flyde,
    'sizzle65015': emit_sizzle,
    'treesheets65015': emit_treesheets,
    'xs65015': emit_xs,
}

labels = {
    'prql65015': ['PRQL', 'PRQL pipelined relational query language (prql-lang.org)'],
    'latex65015': ['LaTeX', 'LaTeX document typesetting and macro expansion language'],
    'dino65015': ['DINO', 'DINO dynamic scripting language (vectors, maps, functions)'],
    'rql65015': ['RQL', 'CubicWeb RQL (Relational Query Language) over entity/relation triples'],
    'flyde65015': ['Flyde', 'Flyde visual flow-based programming (.flyde dataflow graphs)'],
    'sizzle65015': ['sizzle', 'Sizzle CSS selector engine over HTML DOM trees'],
    'treesheets65015': ['TreeSheets', 'TreeSheets hierarchical grid & formula language'],
    'xs65015': ['XS', 'XS XML-syntax imperative programming language (<xs> trees)'],
}

bad = {
    'prql65015': 'from [{ a = 1 }] | nonexistent_step 99\n',
    'latex65015': '\\documentclass{minimal}\n\\begin{document}\nUnclosed \\unknowncmd{abc}\n',
    'dino65015': 'int main() { write(undeclared_symbol); }\n',
    'rql65015': 'SELECT * FROM bogus_sql;\n',
    'flyde65015': 'id: Broken\ninstances:\n  n1:\n    node: stdlib/unknown/BogusNode\nconnections: []\n',
    'sizzle65015': '<div>hi</div><!-- @select div[[ -->\n',
    'treesheets65015': '=UNKNOWN_FN(42)\n',
    'xs65015': '<xs><var name="x" val="1"><unclosed></xs>\n',
}


# ---------------------------------------------------------------------------
# Positive control test suites (>= 3 distinct tests + wrap roundtrip per lang)
# ---------------------------------------------------------------------------

def _tests_prql():
    t1 = (
        'from [\n'
        '  { name = "Ada", age = 36, role = "eng" },\n'
        '  { name = "Bob", age = 19, role = "intern" },\n'
        '  { name = "Cleo", age = 28, role = "eng" }\n'
        ']\n'
        '| filter age >= 21\n'
        '| derive { next_age = age + 1 }\n'
        '| sort { -age }\n'
        '| select { name, next_age }\n'
    )
    e1 = 'Ada 37\nCleo 29\n'

    t2 = (
        'from [\n'
        '  { dept = "ops", sal = 100 },\n'
        '  { dept = "eng", sal = 200 },\n'
        '  { dept = "eng", sal = 300 }\n'
        ']\n'
        '| group dept (aggregate { total = sum sal, n = count sal })\n'
        '| sort dept\n'
    )
    e2 = 'eng 500 2\nops 100 1\n'

    t3 = (
        'let base = [\n'
        '  { id = 3, tag = "c" },\n'
        '  { id = 1, tag = "a" },\n'
        '  { id = 2, tag = "b" }\n'
        ']\n'
        'from base\n'
        '| sort id\n'
        '| take 2\n'
        '| select { id, tag }\n'
    )
    e3 = '1 a\n2 b\n'

    raw4 = f'hi\t"1"\n{MARKER}\ntail'
    t4 = emit_prql(raw4).replace(MARKER, '<TBL>')
    e4 = 'hi\t"1"\n<TBL>\ntail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_latex():
    t1 = (
        '\\documentclass{article}\n'
        '\\begin{document}\n'
        '\\section{Intro}\n'
        'Hello \\textbf{world}!\n'
        '\\end{document}\n'
    )
    e1 = '1 Intro\nHello\nworld!\n'

    t2 = (
        '\\documentclass{article}\n'
        '\\newcommand{\\greet}[1]{Hi #1!}\n'
        '\\begin{document}\n'
        '\\greet{Ada}\n'
        '\\greet{Bob}\n'
        '\\end{document}\n'
    )
    e2 = 'Hi Ada!\nHi Bob!\n'

    t3 = (
        '\\documentclass{article}\n'
        '\\newcounter{k}\n'
        '\\stepcounter{k}\\stepcounter{k}\n'
        '\\begin{document}\n'
        '\\ifnum\\value{k}=2 ok\\else bad\\fi\n'
        '\\end{document}\n'
    )
    e3 = 'ok\n'

    raw4 = f'a{{b}}c\\d\n{MARKER}\nend'
    t4 = emit_latex(raw4).replace(MARKER, '<TBL>')
    e4 = 'a{b}c\\d\n<TBL>\nend'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_dino():
    t1 = (
        'int main() {\n'
        '  int a = 0;\n'
        '  int b = 1;\n'
        '  for (int i = 0; i < 6; i++) {\n'
        '    printf("%d ", a);\n'
        '    int nxt = a + b;\n'
        '    a = b;\n'
        '    b = nxt;\n'
        '  }\n'
        '  return 0;\n'
        '}\n'
    )
    e1 = '0 1 1 2 3 5 '

    t2 = (
        'environment Grid[4];\n'
        'distributed int A[Grid] mapped Grid;\n'
        'composite fill(int base) {\n'
        '  A[#] = base + id * 2;\n'
        '}\n'
        'int main() {\n'
        '  int total = 0;\n'
        '  fill(1);\n'
        '  for (int i = 0; i < 4; i++) {\n'
        '    total #+= A[i];\n'
        '  }\n'
        '  printf("sum=%d", total);\n'
        '  return 0;\n'
        '}\n'
    )
    e2 = 'sum=16'

    t3 = (
        'environment Row[5];\n'
        'distributed int R[Row] mapped Row;\n'
        'composite mark(int k) {\n'
        '  if (id % 2 == 0) R[#] = id * k;\n'
        '  else R[#] = id;\n'
        '}\n'
        'int main() {\n'
        '  mark(10);\n'
        '  for (int i = 0; i < 5; i++) {\n'
        '    printf("%d,", R[i]);\n'
        '  }\n'
        '  return 0;\n'
        '}\n'
    )
    e3 = '0,1,20,3,40,'

    raw4 = f'dino\n"ok"{MARKER}end'
    t4 = emit_dino(raw4).replace(MARKER, '<TBL>')
    e4 = 'dino\n"ok"<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_rql():
    t1 = (
        'FACT p1 is Person, p1 name "Ada", p1 age 36;\n'
        'FACT p2 is Person, p2 name "Bob", p2 age 19;\n'
        'FACT p3 is Person, p3 name "Cleo", p3 age 28;\n'
        'Any N, A WHERE P is Person, P name N, P age A, A >= 25 ORDERBY N;\n'
    )
    e1 = 'Ada 36\nCleo 28\n'

    t2 = (
        'FACT e1 is Item, e1 cat "x", e1 qty 4;\n'
        'FACT e2 is Item, e2 cat "y", e2 qty 7;\n'
        'FACT e3 is Item, e3 cat "x", e3 qty 6;\n'
        'Any C, SUM(Q) WHERE E is Item, E cat C, E qty Q GROUPBY C ORDERBY C;\n'
    )
    e2 = 'x 10\ny 7\n'

    t3 = (
        'FACT u1 is User, u1 login "u1", u1 role "admin";\n'
        'FACT u2 is User, u2 login "u2", u2 role "guest";\n'
        'FACT u3 is User, u3 login "u3", u3 role "admin";\n'
        'Any L WHERE U is User, U role "admin", U login L ORDERBY L LIMIT 1;\n'
    )
    e3 = 'u1\n'

    raw4 = f'row1;row2\n{MARKER}tail'
    t4 = emit_rql(raw4).replace(MARKER, '<TBL>')
    e4 = 'row1;row2\n<TBL>tail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_flyde():
    t1 = (
        'id: MathFlow\n'
        'instances:\n'
        '  a:\n'
        '    node: stdlib/value/InlineValue\n'
        '    config:\n'
        '      value: 6\n'
        '  b:\n'
        '    node: stdlib/value/InlineValue\n'
        '    config:\n'
        '      value: 7\n'
        '  mul:\n'
        '    node: stdlib/math/Multiply\n'
        '  out:\n'
        '    node: stdlib/io/WriteLine\n'
        'connections:\n'
        '  - from:\n'
        '      id: a\n'
        '      pin: value\n'
        '    to:\n'
        '      id: mul\n'
        '      pin: a\n'
        '  - from:\n'
        '      id: b\n'
        '      pin: value\n'
        '    to:\n'
        '      id: mul\n'
        '      pin: b\n'
        '  - from:\n'
        '      id: mul\n'
        '      pin: product\n'
        '    to:\n'
        '      id: out\n'
        '      pin: value\n'
    )
    e1 = '42\n'

    t2 = (
        'id: StrFlow\n'
        'instances:\n'
        '  p:\n'
        '    node: stdlib/value/InlineValue\n'
        '    config:\n'
        '      value: "Hello, "\n'
        '  q:\n'
        '    node: stdlib/value/InlineValue\n'
        '    config:\n'
        '      value: "Flyde!"\n'
        '  cat:\n'
        '    node: stdlib/string/Concat\n'
        '  out:\n'
        '    node: stdlib/io/Write\n'
        'connections:\n'
        '  - from:\n'
        '      id: p\n'
        '      pin: value\n'
        '    to:\n'
        '      id: cat\n'
        '      pin: a\n'
        '  - from:\n'
        '      id: q\n'
        '      pin: value\n'
        '    to:\n'
        '      id: cat\n'
        '      pin: b\n'
        '  - from:\n'
        '      id: cat\n'
        '      pin: result\n'
        '    to:\n'
        '      id: out\n'
        '      pin: value\n'
    )
    e2 = 'Hello, Flyde!'

    t3 = json.dumps({
        'id': 'CondFlow',
        'instances': {
            'c': {'node': 'stdlib/value/InlineValue', 'config': {'value': True}},
            't': {'node': 'stdlib/value/InlineValue', 'config': {'value': 'YES'}},
            'f': {'node': 'stdlib/value/InlineValue', 'config': {'value': 'NO'}},
            'br': {'node': 'stdlib/control/Conditional'},
            'out': {'node': 'stdlib/io/WriteLine'},
        },
        'connections': [
            {'from': {'id': 'c', 'pin': 'value'}, 'to': {'id': 'br', 'pin': 'cond'}},
            {'from': {'id': 't', 'pin': 'value'}, 'to': {'id': 'br', 'pin': 'then'}},
            {'from': {'id': 'f', 'pin': 'value'}, 'to': {'id': 'br', 'pin': 'else'}},
            {'from': {'id': 'br', 'pin': 'result'}, 'to': {'id': 'out', 'pin': 'value'}},
        ],
    }) + '\n'
    e3 = 'YES\n'

    raw4 = f'flow\t"1"\n{MARKER}end'
    t4 = emit_flyde(raw4).replace(MARKER, '<TBL>')
    e4 = 'flow\t"1"\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_sizzle():
    t1 = (
        '<div id="main"><p class="hi">one</p><p class="lo">two</p><p class="hi">three</p></div>'
        '<!-- @select #main > p.hi -->\n'
    )
    e1 = 'one, three\n'

    t2 = (
        '<ul><li data-k="ab1">A</li><li data-k="cd2">B</li><li data-k="ab3">C</li></ul>'
        '<!-- @select li[data-k^="ab"]:eq(1) -->\n'
    )
    e2 = 'C\n'

    t3 = (
        '<section><span class="a b">X</span><span class="b">Y</span></section>'
        '<!-- @select section span.a.b -->\n'
    )
    e3 = 'X\n'

    raw4 = f'<tag>&"ok"\n{MARKER}tail'
    t4 = emit_sizzle(raw4).replace(MARKER, 'TBL_OK')
    e4 = '<tag>&"ok"\nTBL_OKtail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_treesheets():
    t1 = (
        'GRID Sales:\n'
        '  10 | 20\n'
        '  15 | 25\n'
        'ENDGRID\n'
        'Total | =SUM(SUBSET(Sales, 0, -)) | =AVG(SUBSET(Sales, 1, -))\n'
    )
    e1 = 'Total | 25 | 22.5\n'

    t2 = (
        'GRID Items:\n'
        '  a | 3\n'
        '  b | 5\n'
        '  c | 7\n'
        'ENDGRID\n'
        'Rows | =COUNT(SUBSET(Items, 0, -)) | Mid | =SUM(SUBSET(Items, 1, 1)) * 2\n'
    )
    e2 = 'Rows | 3 | Mid | 10\n'

    t3 = (
        'GRID Calc:\n'
        '  12 | 4\n'
        'ENDGRID\n'
        'Ans | =(SUM(SUBSET(Calc, 0, -)) + SUM(SUBSET(Calc, 1, -))) / 2\n'
    )
    e3 = 'Ans | 8\n'

    raw4 = f'a|b\nc\n{MARKER}end'
    t4 = emit_treesheets(raw4).replace(MARKER, '<TBL>')
    e4 = 'a|b\nc\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_xs():
    t1 = (
        '<xs>'
        '<var name="x" val="6"/>'
        '<var name="y" val="7"/>'
        '<mul a="x" b="y" into="z"/>'
        '<println var="z"/>'
        '</xs>\n'
    )
    e1 = '42\n'

    t2 = (
        '<xs>'
        '<var name="s" val="0"/>'
        '<for var="i" from="1" to="5">'
        '<add a="s" b="i" into="s"/>'
        '</for>'
        '<println var="s"/>'
        '</xs>\n'
    )
    e2 = '15\n'

    t3 = (
        '<xs>'
        '<var name="n" val="10"/>'
        '<if op="gt" a="n" b="5">'
        '<then><println text="BIG"/></then>'
        '<else><println text="SMALL"/></else>'
        '</if>'
        '</xs>\n'
    )
    e3 = 'BIG\n'

    raw4 = f'<tag>&"ok"\r\n{MARKER}end'
    t4 = emit_xs(raw4).replace(MARKER, 'TBL_OK')
    e4 = '<tag>&"ok"\r\nTBL_OKend'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


_SPECS = [
    ('prql65015', _tests_prql, 'https://prql-lang.org/'),
    ('latex65015', _tests_latex, 'https://en.wikipedia.org/wiki/LaTeX'),
    ('dino65015', _tests_dino, 'http://hopl.info/showlanguage.prx?exp=1162'),
    ('rql65015', _tests_rql, 'https://cubicweb.org/'),
    ('flyde65015', _tests_flyde, 'https://github.com/flydelabs/flyde'),
    ('sizzle65015', _tests_sizzle, 'https://github.com/jquery/sizzle'),
    ('treesheets65015', _tests_treesheets, 'https://github.com/aardappel/treesheets'),
    ('xs65015', _tests_xs, 'https://esolangs.org/wiki/XS'),
]


def register(reg):
    for k, mk_tests, ref in _SPECS:
        reg(k, 'python', ['-B', '/tools/exp65015a.py', k], mk_tests(), ref)


def js_wrap(t):
    pre, post = _split_raw(t)
    out = (
        f'const a = {json.dumps(pre, ensure_ascii=True)};\n'
        f'const m = "{MARKER}";\n'
        f'const b = {json.dumps(post, ensure_ascii=True)};\n'
        'std.out.puts(a + m + b);\n'
    )
    return _src(out, t, 'js')


def py_wrap(t):
    pre, post = _split_raw(t)
    out = (
        'import sys\n'
        f'a = {json.dumps(pre, ensure_ascii=True)}\n'
        f'm = "{MARKER}"\n'
        f'b = {json.dumps(post, ensure_ascii=True)}\n'
        'sys.stdout.write(a + m + b)\n'
    )
    return _src(out, t, 'py')

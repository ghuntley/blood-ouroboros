"""Builder module for Wave 660 Lane 13 (exp66013): 9 distinct languages."""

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


def _esc_dq(s):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and s.isprintable()
    ):
        return s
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
            out.append(f'\\u{o:04x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_sq(s):
    if (
        '\\' not in s
        and "'" not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and s.isprintable()
    ):
        return s
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\u{o:04x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_xml(s):
    if (
        '&' not in s
        and '<' not in s
        and '>' not in s
        and '\r' not in s
        and all(ord(c) >= 32 and ord(c) < 127 or c in '\n\t' for c in s)
    ):
        return s
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '&':
            out.append('&amp;')
        elif ch == '<':
            out.append('&lt;')
        elif ch == '>':
            out.append('&gt;')
        elif ch == '\r':
            out.append('&#13;')
        elif o < 32 and ch not in ('\n', '\t') or o >= 127:
            out.append(f'&#{o};')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_podlite(s):
    # Escape E -> E<69>, \r -> E<13>, control chars, and '=' at line start -> E<61>
    s = s.replace('E', 'E<69>')
    if s.startswith('='):
        s = 'E<61>' + s[1:]
    s = s.replace('\n=', '\nE<61>')
    s = s.replace('\r', 'E<13>')
    if any((ord(c) < 32 and c not in ('\n', '\t')) or ord(c) >= 127 for c in s):
        out = []
        for c in s:
            o = ord(c)
            if (o < 32 and c not in ('\n', '\t')) or o >= 127:
                out.append(f'E<{o}>')
            else:
                out.append(c)
        s = ''.join(out)
    return s


def emit_hjson(raw):
    a, b = raw.split(D)
    return _make_source(raw, '"' + _esc_dq(a) + D + _esc_dq(b) + '"\n', 'hjson66013')


def emit_cson(raw):
    a, b = raw.split(D)
    return _make_source(raw, '"' + _esc_dq(a) + D + _esc_dq(b) + '"\n', 'cson66013')


def emit_podlite(raw):
    a, b = raw.split(D)
    body = _esc_podlite(a) + D + _esc_podlite(b)
    return _make_source(raw, '=begin code :allow<E>\n' + body + '\n=end code\n', 'podlite66013')


def emit_sugarss(raw):
    a, b = raw.split(D)
    return _make_source(raw, '@emit "' + _esc_dq(a) + D + _esc_dq(b) + '"\n', 'sugarss66013')


def emit_xtext(raw):
    a, b = raw.split(D)
    return _make_source(raw, "grammar Relay\nMain: '" + _esc_sq(a) + D + _esc_sq(b) + "';\nexpand Main\n", 'xtext66013')


def emit_sox(raw):
    a, b = raw.split(D)
    code = (
        '<schema uri="urn:relay"><elementtype name="out"><string/></elementtype></schema>'
        '<out>' + _esc_xml(a) + D + _esc_xml(b) + '</out>\n'
    )
    return _make_source(raw, code, 'sox66013')


def emit_owldl(raw):
    a, b = raw.split(D)
    code = (
        'Ontology(<urn:relay>\n'
        'Declaration(NamedIndividual(:out))\n'
        'Declaration(DataProperty(:val))\n'
        'DataPropertyAssertion(:val :out "' + _esc_dq(a) + D + _esc_dq(b) + '")\n'
        ')\n'
        'DataValue(:out :val)\n'
    )
    return _make_source(raw, code, 'owldl66013')


def emit_ntriples(raw):
    a, b = raw.split(D)
    code = '<urn:r> <urn:v> "' + _esc_dq(a) + D + _esc_dq(b) + '" .\nQUERY <urn:r> <urn:v>\n'
    return _make_source(raw, code, 'ntriples66013')


def emit_sbol(raw):
    a, b = raw.split(D)
    code = (
        '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
        'xmlns:sbol="http://sbols.org/v2#">'
        '<sbol:Sequence rdf:about="urn:r">'
        '<sbol:encoding rdf:resource="http://sbols.org/v2#raw"/>'
        '<sbol:elements>' + _esc_xml(a) + D + _esc_xml(b) + '</sbol:elements>'
        '</sbol:Sequence></rdf:RDF>\n'
    )
    return _make_source(raw, code, 'sbol66013')


wrap = {
    'hjson66013': emit_hjson,
    'cson66013': emit_cson,
    'podlite66013': emit_podlite,
    'sugarss66013': emit_sugarss,
    'xtext66013': emit_xtext,
    'sox66013': emit_sox,
    'owldl66013': emit_owldl,
    'ntriples66013': emit_ntriples,
    'sbol66013': emit_sbol,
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

    return encode_half(left) + D + encode_half(right), marker, ctrl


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
    'hjson66013': (
        'Hjson',
        '2014 Human JSON data format with comments, unquoted keys, optional commas, quoteless & multiline strings / CPython WASI',
        'https://pldb.io/concepts/hjson.html',
        [
            (
                '# Hjson configuration\n'
                'host: localhost\n'
                'port: 8080\n'
                'tls: true\n',
                '{"host":"localhost","port":8080,"tls":true}\n',
            ),
            (
                '{\n'
                '  // Array without commas\n'
                '  tags: [\n'
                '    alpha\n'
                '    beta\n'
                '  ]\n'
                '  /* Block comment */\n'
                '  note: \'\'\'\n'
                '    line 1\n'
                '    line 2\n'
                '  \'\'\'\n'
                '}\n',
                '{"tags":["alpha","beta"],"note":"line 1\\nline 2"}\n',
            ),
            (
                '[1, 2, null, false, "ok"]\n',
                '[1,2,null,false,"ok"]\n',
            ),
            (
                emit_hjson('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '{\n  a: "1" b: 2\n}\n',
    ),
    'cson66013': (
        'CSON',
        '2011 CoffeeScript Object Notation with indentation-based objects, #/### comments and triple-quoted strings / CPython WASI',
        'https://pldb.io/concepts/cson.html',
        [
            (
                '###\n'
                '  App settings\n'
                '###\n'
                'service:\n'
                '  name: "worker"\n'
                '  enabled: yes\n'
                '  retries: 0x10\n',
                '{"service":{"name":"worker","enabled":true,"retries":16}}\n',
            ),
            (
                'items: [\n'
                '  id: 1\n'
                '  flag: off\n'
                ']\n'
                'banner: """\n'
                '  hello\n'
                '  world\n'
                '"""\n',
                '{"items":[{"id":1,"flag":false}],"banner":"hello\\nworld"}\n',
            ),
            (
                '[0b101, 0o17, -2.5, null]\n',
                '[5,15,-2.5,null]\n',
            ),
            (
                emit_cson('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'fn: (x) -> x + 1\n',
    ),
    'podlite66013': (
        'Podlite',
        '2020 Podlite lightweight markup language (=begin/=end, =head, =para, =item, =table, :allow<E>, B/I/C/L/E codes) / CPython WASI',
        'https://pldb.io/concepts/podlite.html',
        [
            (
                '=begin pod\n'
                '=head1 Overview\n\n'
                '=para Use B<Podlite> for C<markup> and L<docs|https://podlite.org>.\n'
                '=end pod\n',
                '# Overview\nUse **Podlite** for `markup` and docs (https://podlite.org).\n',
            ),
            (
                '=item1 First E<amp> foremost\n'
                '=item2 Nested I<detail>\n'
                '=begin comment\n'
                'ignored text\n'
                '=end comment\n',
                '* First & foremost\n  * Nested *detail*\n',
            ),
            (
                '=begin table\n'
                'Key   | Val\n'
                '------+----\n'
                'alpha | E<65>\n'
                '=end table\n',
                'Key | Val\nalpha | A\n',
            ),
            (
                emit_podlite('aE<b\n=end code\n__INSERT_TABLE__').replace(D, 'Z'),
                'aE<b\n=end code\nZ',
            ),
        ],
        '=begin pod\n=para B<unclosed\n=end pod\n',
    ),
    'sugarss66013': (
        'SugarSS',
        '2016 PostCSS SugarSS indent-based CSS syntax (// comments, multiline \\ and , continuations, strict no-{}/; rules) / CPython WASI',
        'https://pldb.io/concepts/sugarss.html',
        [
            (
                '// Base button\n'
                '.btn,\n'
                '.btn-primary\n'
                '  color: #fff\n'
                '  padding: 4px 8px\n',
                '.btn, .btn-primary {\n  color: #fff;\n  padding: 4px 8px;\n}\n',
            ),
            (
                '@media (min-width: 600px)\n'
                '  .grid\n'
                '    display: grid\n'
                '    background: linear-gradient(\\\n'
                '      to right, red, blue)\n',
                '@media (min-width: 600px) {\n  .grid {\n    display: grid;\n    background: linear-gradient( to right, red, blue);\n  }\n}\n',
            ),
            (
                '@import "base.css"\n'
                'body\n'
                '  margin: 0\n',
                '@import "base.css";\nbody {\n  margin: 0;\n}\n',
            ),
            (
                emit_sugarss('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '.bad {\n  color: red;\n}\n',
    ),
    'xtext66013': (
        'Xtext',
        '2006 Eclipse Xtext grammar definition language (grammar/terminal/enum/parser rules, AST assignments, parse & expand) / CPython WASI',
        'https://pldb.io/concepts/xtext.html',
        [
            (
                'grammar org.example.Hello with org.eclipse.xtext.common.Terminals\n'
                'Model: greetings+=Greeting*;\n'
                'Greeting: \'Hello\' name=ID \'!\';\n'
                'parse Model "Hello Ada! Hello Grace!"\n',
                'Model(greetings=[Greeting(name="Ada"), Greeting(name="Grace")])\n',
            ),
            (
                'grammar org.example.Types with org.eclipse.xtext.common.Terminals\n'
                'enum Vis: PUBLIC=\'public\' | PRIVATE=\'private\';\n'
                'Decl: vis=Vis name=ID \':\' count=INT;\n'
                'parse Decl "public items : 42"\n',
                'Decl(vis="PUBLIC", name="items", count=42)\n',
            ),
            (
                'grammar org.example.Cfg with org.eclipse.xtext.common.Terminals\n'
                'Root: items+=Entry+;\n'
                'Entry: key=ID \'=\' val=STRING;\n',
                'grammar org.example.Cfg rules=[Root, Entry]\n',
            ),
            (
                emit_xtext("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        'grammar org.example.Broken\nStart: MissingRule;\n',
    ),
    'sox66013': (
        'Schema for Object-Oriented XML',
        '1998 W3C NOTE-SOX object-oriented XML schema language (extends inheritance, sequence/choice, attdef, datatype validation) / CPython WASI',
        'https://pldb.io/concepts/sox.html',
        [
            (
                '<schema uri="urn:org">\n'
                '  <datatype name="role"><enumeration><option value="admin"/><option value="user"/></enumeration></datatype>\n'
                '  <elementtype name="person">\n'
                '    <attdef name="id" datatype="int"><required/></attdef>\n'
                '    <model><sequence><element name="name"/></sequence></model>\n'
                '  </elementtype>\n'
                '  <elementtype name="employee">\n'
                '    <extends type="person"/>\n'
                '    <attdef name="role" datatype="role"><default value="user"/></attdef>\n'
                '    <model><sequence><element name="dept"/></sequence></model>\n'
                '  </elementtype>\n'
                '  <elementtype name="name"><string/></elementtype>\n'
                '  <elementtype name="dept"><string/></elementtype>\n'
                '</schema>\n'
                '<employee id="7"><name>Ada</name><dept>Math</dept></employee>\n',
                '<employee id="7" role="user">\n  <name>Ada</name>\n  <dept>Math</dept>\n</employee>\n',
            ),
            (
                '<schema uri="urn:cfg">\n'
                '  <elementtype name="flag"><empty/><attdef name="on" datatype="string"><fixed value="yes"/></attdef></elementtype>\n'
                '  <elementtype name="note"><string/></elementtype>\n'
                '  <elementtype name="cfg"><model><choice occurs="+"><element name="flag"/><element name="note"/></choice></model></elementtype>\n'
                '</schema>\n'
                '<cfg><flag on="yes"/><note>ready</note></cfg>\n',
                '<cfg>\n  <flag on="yes"/>\n  <note>ready</note>\n</cfg>\n',
            ),
            (
                '<schema uri="urn:s">\n'
                '  <datatype name="pct"><scalar datatype="int" minvalue="0" maxvalue="100"/></datatype>\n'
                '  <elementtype name="gauge"><empty/><attdef name="v" datatype="pct"><required/></attdef></elementtype>\n'
                '</schema>\n'
                '<gauge v="85"/>\n',
                '<gauge v="85"/>\n',
            ),
            (
                emit_sox('a<b&c>d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>d\nZ',
            ),
        ],
        '<schema uri="urn:s"><elementtype name="a"><empty/></elementtype></schema><a>unexpected text</a>\n',
    ),
    'owldl66013': (
        'OWL DL',
        '2007 W3C OWL Description Logic (Functional-Style syntax, strict DL vocabulary, subsumption & consistency reasoning) / CPython WASI',
        'https://pldb.io/concepts/owl-dl.html',
        [
            (
                'Prefix(:=<urn:ex:>)\n'
                'Ontology(<urn:ex>\n'
                '  Declaration(Class(:Animal))\n'
                '  Declaration(Class(:Dog))\n'
                '  Declaration(Class(:Pet))\n'
                '  Declaration(NamedIndividual(:fido))\n'
                '  SubClassOf(:Dog :Animal)\n'
                '  EquivalentClasses(:Pet ObjectIntersectionOf(:Animal :Dog))\n'
                '  ClassAssertion(:Dog :fido)\n'
                ')\n'
                'Entails(SubClassOf(:Dog :Pet))\n'
                'Types(:fido)\n',
                'true\n:Animal,:Dog,:Pet\n',
            ),
            (
                'Prefix(:=<urn:ex:>)\n'
                'Ontology(<urn:ex>\n'
                '  Declaration(Class(:Parent))\n'
                '  Declaration(Class(:Person))\n'
                '  Declaration(ObjectProperty(:hasChild))\n'
                '  Declaration(ObjectProperty(:ancestorOf))\n'
                '  Declaration(NamedIndividual(:alice))\n'
                '  Declaration(NamedIndividual(:bob))\n'
                '  Declaration(NamedIndividual(:carol))\n'
                '  SubObjectPropertyOf(:hasChild :ancestorOf)\n'
                '  TransitiveObjectProperty(:ancestorOf)\n'
                '  ObjectPropertyRange(:hasChild :Person)\n'
                '  EquivalentClasses(:Parent ObjectSomeValuesFrom(:hasChild :Person))\n'
                '  ClassAssertion(:Person :bob)\n'
                '  ObjectPropertyAssertion(:hasChild :alice :bob)\n'
                '  ObjectPropertyAssertion(:hasChild :bob :carol)\n'
                ')\n'
                'Instances(:Parent)\n'
                'Entails(ClassAssertion(ObjectSomeValuesFrom(:ancestorOf :Person) :alice))\n',
                ':alice,:bob\ntrue\n',
            ),
            (
                'Prefix(:=<urn:ex:>)\n'
                'Ontology(<urn:ex>\n'
                '  Declaration(Class(:Red))\n'
                '  Declaration(Class(:Blue))\n'
                '  DisjointClasses(:Red :Blue)\n'
                '  Declaration(NamedIndividual(:x))\n'
                '  ClassAssertion(:Red :x)\n'
                ')\n',
                'consistent: classes=2 individuals=1\n',
            ),
            (
                emit_owldl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Prefix(:=<urn:ex:>)\n'
        'Ontology(<urn:ex>\n'
        '  Declaration(Class(:A))\n'
        '  Declaration(Class(:B))\n'
        '  DisjointClasses(:A :B)\n'
        '  Declaration(NamedIndividual(:x))\n'
        '  ClassAssertion(:A :x)\n'
        '  ClassAssertion(:B :x)\n'
        ')\n',
    ),
    'ntriples66013': (
        'N-Triples',
        '2014 W3C RDF 1.1 N-Triples strict triple parser, blank-node canonicalizer & graph query engine / CPython WASI',
        'https://pldb.io/concepts/n-triples.html',
        [
            (
                '# Canonicalization and deduplication\n'
                '<http://ex.org/s> <http://ex.org/p> _:b1 .\n'
                '_:b1 <http://ex.org/name> "Ada\\u0020Lovelace"@EN .\n'
                '<http://ex.org/s> <http://ex.org/p> _:b1 .\n',
                '<http://ex.org/s> <http://ex.org/p> _:c0 .\n'
                '_:c0 <http://ex.org/name> "Ada Lovelace"@en .\n',
            ),
            (
                '<http://ex.org/a> <http://ex.org/n> "42"^^<http://www.w3.org/2001/XMLSchema#integer> .\n'
                '<http://ex.org/a> <http://ex.org/tag> "ok" .\n'
                'QUERY <http://ex.org/a> <http://ex.org/tag>\n',
                'ok',
            ),
            (
                '_:x <urn:p> "two" .\n'
                '_:y <urn:p> "one" .\n',
                '_:c0 <urn:p> "two" .\n'
                '_:c1 <urn:p> "one" .\n',
            ),
            (
                emit_ntriples('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '<http://ex.org/s> <http://ex.org/p> "missing dot"\n',
    ),
    'sbol66013': (
        'The Synthetic Biology Open Language',
        '2010 SBOL 2.x RDF/XML genetic design specification validator, Range/orientation DNA assembler & interaction summary / CPython WASI',
        'https://pldb.io/concepts/sbol.html',
        [
            (
                '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:sbol="http://sbols.org/v2#">\n'
                '  <sbol:Sequence rdf:about="urn:seq1">\n'
                '    <sbol:encoding rdf:resource="http://www.chem.qmul.ac.uk/iubmb/misc/naseq.html"/>\n'
                '    <sbol:elements>atgccc</sbol:elements>\n'
                '  </sbol:Sequence>\n'
                '  <sbol:ComponentDefinition rdf:about="urn:prom">\n'
                '    <sbol:displayId>prom</sbol:displayId>\n'
                '    <sbol:type rdf:resource="http://www.biopax.org/release/biopax-level3.owl#DnaRegion"/>\n'
                '    <sbol:sequence rdf:resource="urn:seq1"/>\n'
                '  </sbol:ComponentDefinition>\n'
                '</rdf:RDF>\n',
                '>prom len=6 gc=66.7%\natgccc\n',
            ),
            (
                '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:sbol="http://sbols.org/v2#">\n'
                '  <sbol:Sequence rdf:about="urn:sA"><sbol:encoding rdf:resource="http://www.chem.qmul.ac.uk/iubmb/misc/naseq.html"/><sbol:elements>aaat</sbol:elements></sbol:Sequence>\n'
                '  <sbol:Sequence rdf:about="urn:sB"><sbol:encoding rdf:resource="http://www.chem.qmul.ac.uk/iubmb/misc/naseq.html"/><sbol:elements>ccga</sbol:elements></sbol:Sequence>\n'
                '  <sbol:ComponentDefinition rdf:about="urn:pA"><sbol:displayId>pA</sbol:displayId><sbol:type rdf:resource="urn:dna"/><sbol:sequence rdf:resource="urn:sA"/></sbol:ComponentDefinition>\n'
                '  <sbol:ComponentDefinition rdf:about="urn:pB"><sbol:displayId>pB</sbol:displayId><sbol:type rdf:resource="urn:dna"/><sbol:sequence rdf:resource="urn:sB"/></sbol:ComponentDefinition>\n'
                '  <sbol:ComponentDefinition rdf:about="urn:dev">\n'
                '    <sbol:displayId>dev</sbol:displayId>\n'
                '    <sbol:type rdf:resource="urn:dna"/>\n'
                '    <sbol:component><sbol:Component rdf:about="urn:c1"><sbol:definition rdf:resource="urn:pA"/></sbol:Component></sbol:component>\n'
                '    <sbol:component><sbol:Component rdf:about="urn:c2"><sbol:definition rdf:resource="urn:pB"/></sbol:Component></sbol:component>\n'
                '    <sbol:sequenceAnnotation><sbol:SequenceAnnotation><sbol:component rdf:resource="urn:c1"/><sbol:location><sbol:Range><sbol:start>1</sbol:start><sbol:end>4</sbol:end></sbol:Range></sbol:location></sbol:SequenceAnnotation></sbol:sequenceAnnotation>\n'
                '    <sbol:sequenceAnnotation><sbol:SequenceAnnotation><sbol:component rdf:resource="urn:c2"/><sbol:location><sbol:Range><sbol:start>5</sbol:start><sbol:end>8</sbol:end><sbol:orientation rdf:resource="http://sbols.org/v2#reverseComplement"/></sbol:Range></sbol:location></sbol:SequenceAnnotation></sbol:sequenceAnnotation>\n'
                '  </sbol:ComponentDefinition>\n'
                '</rdf:RDF>\n',
                '>pA len=4 gc=0.0%\naaat\n>pB len=4 gc=75.0%\nccga\n>dev len=8 gc=37.5%\naaattcgg\n',
            ),
            (
                '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:sbol="http://sbols.org/v2#">\n'
                '  <sbol:ModuleDefinition rdf:about="urn:mod">\n'
                '    <sbol:displayId>toggle</sbol:displayId>\n'
                '    <sbol:interaction>\n'
                '      <sbol:Interaction>\n'
                '        <sbol:displayId>rep</sbol:displayId>\n'
                '        <sbol:participation><sbol:Participation><sbol:role rdf:resource="urn:inhibitor"/><sbol:participant rdf:resource="urn:lacI"/></sbol:Participation></sbol:participation>\n'
                '        <sbol:participation><sbol:Participation><sbol:role rdf:resource="urn:inhibited"/><sbol:participant rdf:resource="urn:pLac"/></sbol:Participation></sbol:participation>\n'
                '      </sbol:Interaction>\n'
                '    </sbol:interaction>\n'
                '  </sbol:ModuleDefinition>\n'
                '</rdf:RDF>\n',
                'Module toggle Interaction rep [inhibitor:urn:lacI, inhibited:urn:pLac]\n',
            ),
            (
                emit_sbol('a<b&c>d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>d\nZ',
            ),
        ],
        '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:sbol="http://sbols.org/v2#">'
        '<sbol:Sequence rdf:about="urn:bad"><sbol:encoding rdf:resource="http://www.chem.qmul.ac.uk/iubmb/misc/naseq.html"/><sbol:elements>NOTDNA123</sbol:elements></sbol:Sequence>'
        '</rdf:RDF>\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66013a.py', k], tests, ref)

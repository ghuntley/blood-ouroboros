"""Wave 660 Lane 15 (`exp66015a`): 10 distinct, publicly specified languages."""

import json

MARKER = '__INSERT_TABLE__'
_OPML_TRANS = str.maketrans({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    '\r': '&#13;',
    '\n': '&#10;',
    '\t': '&#9;',
})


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


def _chunk(raw, n=65536):
    return [raw[i:i + n] for i in range(0, len(raw), n)] or ['']


# ---------------------------------------------------------------------------
# Emitters (wrap)
# ---------------------------------------------------------------------------

def emit_mermaid(raw):
    pre, post = _split_raw(raw)
    lines = ['flowchart LR']
    for c in _chunk(pre):
        lines.append(f'%%{{emit: {json.dumps(c, ensure_ascii=True)}}}%%')
    lines.append(f'%%{{emit: "{MARKER}"}}%%')
    for c in _chunk(post):
        lines.append(f'%%{{emit: {json.dumps(c, ensure_ascii=True)}}}%%')
    return _src('\n'.join(lines) + '\n', raw, 'mermaid66015')


def emit_hera(raw):
    pre, post = _split_raw(raw)
    chunks = _chunk(pre) + [MARKER] + _chunk(post)
    names = [f'C{i}' for i in range(len(chunks))]
    lines = ['Start', f'  {" ".join(names)} -> join']
    for nm, ch in zip(names, chunks):
        lit = f'"{MARKER}"' if ch == MARKER else json.dumps(ch, ensure_ascii=True)
        lines.append(nm)
        lines.append(f'  "" -> {lit}')
    return _src('\n'.join(lines) + '\n', raw, 'hera66015')


def emit_concise_encoding(raw):
    pre, post = _split_raw(raw)
    items = [f'  |emit {json.dumps(c, ensure_ascii=True)}|' for c in _chunk(pre)]
    items.append(f'  |emit "{MARKER}"|')
    items.extend(f'  |emit {json.dumps(c, ensure_ascii=True)}|' for c in _chunk(post))
    return _src('c1 [\n' + '\n'.join(items) + '\n]\n', raw, 'conciseencoding66015')


def emit_zish(raw):
    pre, post = _split_raw(raw)
    items = [f'  {json.dumps(c, ensure_ascii=True)}' for c in _chunk(pre)]
    items.append(f'  "{MARKER}"')
    items.extend(f'  {json.dumps(c, ensure_ascii=True)}' for c in _chunk(post))
    return _src('#!emit\n[\n' + ',\n'.join(items) + '\n]\n', raw, 'zish66015')


def emit_xml_algebra(raw):
    pre, post = _split_raw(raw)
    args = [f'  {json.dumps(c, ensure_ascii=True)}' for c in _chunk(pre)]
    args.append(f'  "{MARKER}"')
    args.extend(f'  {json.dumps(c, ensure_ascii=True)}' for c in _chunk(post))
    return _src('raw(\n' + ',\n'.join(args) + '\n)\n', raw, 'xmlqa66015')


def emit_ssi(raw):
    pre, post = _split_raw(raw)
    esc = '<!--#set var="_lt" value="<" --><!--#echo var="_lt" encoding="none" -->!--#'
    safe_pre = pre.replace('<!--#', esc)
    safe_post = post.replace('<!--#', esc)
    return _src(safe_pre + MARKER + safe_post, raw, 'ssi66015')


def emit_sam_format(raw):
    pre, post = _split_raw(raw)
    lines = ['@HD\tVN:1.6']
    for c in _chunk(pre):
        lines.append(f'@CO\tEMIT\t{json.dumps(c, ensure_ascii=True)}')
    lines.append(f'@CO\tEMIT\t"{MARKER}"')
    for c in _chunk(post):
        lines.append(f'@CO\tEMIT\t{json.dumps(c, ensure_ascii=True)}')
    return _src('\n'.join(lines) + '\n', raw, 'samformat66015')


def emit_protobuf(raw):
    pre, post = _split_raw(raw)
    lines = ['syntax = "proto3";']
    for c in _chunk(pre):
        lines.append(f'option (emit) = {json.dumps(c, ensure_ascii=True)};')
    lines.append(f'option (emit) = "{MARKER}";')
    for c in _chunk(post):
        lines.append(f'option (emit) = {json.dumps(c, ensure_ascii=True)};')
    return _src('\n'.join(lines) + '\n', raw, 'protobuf66015')


def emit_opml(raw):
    pre, post = _split_raw(raw)
    outlines = [f'<outline type="raw" text="{c.translate(_OPML_TRANS)}"/>' for c in _chunk(pre)]
    outlines.append(f'<outline type="raw" text="{MARKER}"/>')
    outlines.extend(f'<outline type="raw" text="{c.translate(_OPML_TRANS)}"/>' for c in _chunk(post))
    src = '<opml version="2.0"><head><title>emit</title></head><body>' + ''.join(outlines) + '</body></opml>\n'
    return _src(src, raw, 'opml66015')


def emit_mscgen(raw):
    pre, post = _split_raw(raw)
    lines = ['msc {']
    for c in _chunk(pre):
        lines.append(f'  _emit = {json.dumps(c, ensure_ascii=True)};')
    lines.append(f'  _emit = "{MARKER}";')
    for c in _chunk(post):
        lines.append(f'  _emit = {json.dumps(c, ensure_ascii=True)};')
    lines.append('}')
    return _src('\n'.join(lines) + '\n', raw, 'mscgen66015')


wrap = {
    'mermaid66015': emit_mermaid,
    'hera66015': emit_hera,
    'conciseencoding66015': emit_concise_encoding,
    'zish66015': emit_zish,
    'xmlqa66015': emit_xml_algebra,
    'ssi66015': emit_ssi,
    'samformat66015': emit_sam_format,
    'protobuf66015': emit_protobuf,
    'opml66015': emit_opml,
    'mscgen66015': emit_mscgen,
}

labels = {
    'mermaid66015': ['mermaid', 'Knut Sveidqvist 2014 diagramming language (flowchart, sequenceDiagram, stateDiagram-v2, pie, gitGraph) / CPython WASI'],
    'hera66015': ['Hera', 'Daniel X Moore 2021 indentation-sensitive PEG grammar & semantic-action parser language / CPython WASI'],
    'conciseencoding66015': ['Concise Encoding', 'Karl Stenerud 2018 CTE typed text serialization (c1, maps, lists, @anchor/$ref, |tag ...| custom literals) / CPython WASI'],
    'zish66015': ['zish', 'Tony Locke 2017 Zish typed data serialization (Decimal, timestamps, base64 bytes, multiline strings, path query) / CPython WASI'],
    'xmlqa66015': ['The Algebra', 'W3C 2001 XML Query Algebra typed functional XML query language (type, let, for, where, match, element, attribute) / CPython WASI'],
    'ssi66015': ['SSI', 'NCSA/Apache Server Side Includes template directive language (#set, #echo, #if/#elif/#else/#endif, #config, #printenv) / CPython WASI'],
    'samformat66015': ['SAM file format', 'SAMtools Sequence Alignment/Map v1.6 format (@HD/@SQ/@RG/@PG/@CO headers, 11-column alignments, CIGAR/FLAG validation) / CPython WASI'],
    'protobuf66015': ['Protocol Buffers', 'Google Protocol Buffers .proto IDL & message validator/wire encoder (proto2/proto3, message, enum, oneof, map, service) / CPython WASI'],
    'opml66015': ['OPML', 'Dave Winer Outline Processor Markup Language (<opml>, <head>, <body>, nested <outline> hierarchy & RSS feeds) / CPython WASI'],
    'mscgen66015': ['Mscgen', 'Michael McTernan Message Sequence Chart language (msc { ... }, options, entities, arcs, boxes, dividers) / CPython WASI'],
}

bad = {
    'mermaid66015': [
        'flowchart TD\n  subgraph Core\n  A --> B\n',
        'sequenceDiagram\n  Alice ->> Bob: hi\n  end\n',
        'unknownChart\n  A --> B\n',
    ],
    'hera66015': [
        'Start\n  MissingRule "x"\n',
        'LeftRec\n  LeftRec "a"\n',
        'Start\n  "hello"\n#!input "world"\n',
    ],
    'conciseencoding66015': [
        '{ a = 1 }\n',
        'c1 { a = $missing_anchor }\n',
        'c1 [ 1 2 \n',
    ],
    'zish66015': [
        '{ "a": 1, "a": 2 }\n',
        "'not-valid-base64!'\n",
        '2025-19-99T00:00:00Z\n',
    ],
    'xmlqa66015': [
        'let x = 10 in x + missing_var\n',
        'match element a { 1 } case b => 2\n',
        '10 div 0\n',
    ],
    'ssi66015': [
        '<!--#if expr="$x = 1" -->open without endif\n',
        '<!--#echo encoding="none" -->\n',
        '<!--#unknown_cmd foo="1" -->\n',
    ],
    'samformat66015': [
        '@SQ\tSN:chr1\tLN:100\nr1\t0\tchr1\t10\t60\t4M\t*\t0\t0\tACGTACGT\tIIIIIIII\n',
        '@SQ\tSN:chr1\tLN:100\nr1\t0\tchr2\t10\t60\t4M\t*\t0\t0\tACGT\tIIII\n',
        '@ZZ\tBAD:1\n',
    ],
    'protobuf66015': [
        'syntax = "proto3";\nmessage M { int32 a = 1; string b = 1; }\n',
        'syntax = "proto3";\nenum Status { OK = 1; }\n',
        'syntax = "proto2";\nmessage Req { required string id = 1; }\n// @validate Req\n{}\n',
    ],
    'opml66015': [
        '<opml version="2.0"><head><title>NoBody</title></head></opml>\n',
        '<opml version="2.0"><body><outline url="http://example.com"/></body></opml>\n',
        '<notopml version="2.0"><body/></notopml>\n',
    ],
    'mscgen66015': [
        'msc {\n  a, b;\n  a->c [label="undeclared"];\n}\n',
        'msc {\n  a->b\n}\n',
        'notmsc { a->b; }\n',
    ],
}


# ---------------------------------------------------------------------------
# Positive control test suites (>= 3 distinct tests + wrap roundtrip per lang)
# ---------------------------------------------------------------------------

def _tests_mermaid():
    t1 = (
        'flowchart LR\n'
        '  %% Pipeline graph\n'
        '  subgraph Core\n'
        '    A[Ingest] -->|valid| B(Parse)\n'
        '  end\n'
        '  B ==> C{Emit}\n'
    )
    e1 = (
        'FLOWCHART LR nodes=3 edges=2 subgraphs=1\n'
        'Ingest (A) --> Parse (B) [valid]\n'
        'Parse (B) ==> Emit (C)\n'
        'BFS A -> B -> C\n'
    )

    t2 = (
        'sequenceDiagram\n'
        '  participant U as User\n'
        '  participant S as Server\n'
        '  U->>S: GET /status\n'
        '  S-->>U: 200 OK\n'
    )
    e2 = (
        'SEQUENCE participants=2 messages=2\n'
        'ACTORS User, Server\n'
        'User ->> Server: GET /status\n'
        'Server -->> User: 200 OK\n'
    )

    t3 = (
        'pie title Storage\n'
        '  "Code" : 30\n'
        '  "Data" : 70\n'
    )
    e3 = (
        "PIE title='Storage' slices=2 total=100\n"
        'Code: 30 (30.0%)\n'
        'Data: 70 (70.0%)\n'
    )

    raw4 = f'graph\t"ok"\n{MARKER}\ntail'
    t4 = emit_mermaid(raw4).replace(MARKER, '<TBL>')
    e4 = 'graph\t"ok"\n<TBL>\ntail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_hera():
    t1 = (
        'Expr\n'
        '  Term "+" Expr -> int($1) + int($3)\n'
        '  Term\n'
        'Term\n'
        '  /[0-9]+/ -> Number($0)\n'
        '#!input "12+30"\n'
    )
    e1 = '42\n'

    t2 = (
        'Greeting\n'
        '  "hi " Name "!" -> $2\n'
        'Name\n'
        '  /[A-Za-z]+/\n'
        '#!input "hi Ada!"\n'
    )
    e2 = 'Ada'

    t3 = (
        'Pair\n'
        '  Word ":" !":" Word -> $1 + "=" + $4\n'
        'Word\n'
        '  /[a-z]+/\n'
        '#!input "key:val"\n'
    )
    e3 = 'key=val'

    raw4 = f'peg\n"a\\"b"\r\n{MARKER}end'
    t4 = emit_hera(raw4).replace(MARKER, '<TBL>')
    e4 = 'peg\n"a\\"b"\r\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_concise_encoding():
    t1 = (
        'c1 {\n'
        '  // anchor and ref\n'
        '  base = @cfg { host = "localhost", port = 8080 }\n'
        '  mirror = $cfg\n'
        '}\n'
    )
    e1 = '{"base":{"host":"localhost","port":8080},"mirror":{"host":"localhost","port":8080}}\n'

    t2 = (
        'c1 {\n'
        '  hex = 0x10_ff\n'
        '  bin = 0b1010\n'
        '  tag = |c "cplx(2+3i)"|\n'
        '  when = 2026-01-15T10:00:00Z\n'
        '}\n'
    )
    e2 = '{"hex":4351,"bin":10,"tag":{"$custom":"c","value":"cplx(2+3i)"},"when":{"$time":"2026-01-15T10:00:00Z"}}\n'

    t3 = (
        '//@query items.1.name\n'
        'c1 {\n'
        '  items = [ { name = "alpha" }, { name = "beta" } ]\n'
        '}\n'
    )
    e3 = '"beta"\n'

    raw4 = f'c1|pipe|"q"\r\n{MARKER}tail'
    t4 = emit_concise_encoding(raw4).replace(MARKER, '<TBL>')
    e4 = 'c1|pipe|"q"\r\n<TBL>tail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_zish():
    t1 = (
        '# Zish record\n'
        '{\n'
        '  name: "zish",\n'
        '  created: 2025-05-01T12:30:00Z,\n'
        '  raw: \'AQID\',\n'
        '  ratio: 1.250,\n'
        '}\n'
    )
    e1 = '{"name":"zish","created":{"$timestamp":"2025-05-01T12:30:00Z"},"raw":{"$bytes_len":3,"$bytes_hex":"010203"},"ratio":"1.25"}\n'

    t2 = (
        '#!get meta.tags.1\n'
        '// path query\n'
        '{ meta: { tags: ["fast", "typed"] } }\n'
    )
    e2 = '"typed"\n'

    t3 = (
        '[\n'
        '  """line1\n'
        'line2""",\n'
        '  true,\n'
        '  null,\n'
        ']\n'
    )
    e3 = '["line1\\nline2",true,null]\n'

    raw4 = f'zish\t"ok"\r\n{MARKER}end'
    t4 = emit_zish(raw4).replace(MARKER, '<TBL>')
    e4 = 'zish\t"ok"\r\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_xml_algebra():
    t1 = (
        'type Item = element item { integer };\n'
        'let xs = (element item { 10 }, element item { 25 }, element item { 5 }) in\n'
        'element total { sum(for x in xs where data(x) >= 10 do x) }\n'
    )
    e1 = '<total>35</total>\n'

    t2 = (
        'let doc = element book { attribute id { "b1" }, element title { "Algebra" } } in\n'
        'match doc\n'
        '  case book children => count(children)\n'
        '  case empty => 0\n'
    )
    e2 = '1\n'

    t3 = (
        'for n in (3, 1, 2) where n > 1 do\n'
        '  element v { n * 2 }\n'
    )
    e3 = '<v>6</v> <v>4</v>\n'

    raw4 = f'xqa\t"1"\r\n{MARKER}end'
    t4 = emit_xml_algebra(raw4).replace(MARKER, '<TBL>')
    e4 = 'xqa\t"1"\r\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_ssi():
    t1 = (
        '<!--#set var="user" value="Ada & Co" -->'
        '<!--#echo var="user" encoding="entity" -->:'
        '<!--#echo var="user" encoding="none" -->'
    )
    e1 = 'Ada &amp; Co:Ada & Co'

    t2 = (
        '<!--#set var="env" value="prod" -->'
        '<!--#if expr="$env = \'dev\'" -->DEV'
        '<!--#elif expr="$env = \'prod\'" -->PROD'
        '<!--#else -->OTHER<!--#endif -->'
    )
    e2 = 'PROD'

    t3 = (
        '<!--#set var="a" value="hello" -->'
        '<!--#set var="b" value="${a}_world" -->'
        '<!--#echo var="b" encoding="url" -->'
    )
    e3 = 'hello_world'

    raw4 = f'pre<!--#echo var="z"-->\r\n{MARKER}post'
    t4 = emit_ssi(raw4).replace(MARKER, '<TBL>')
    e4 = 'pre<!--#echo var="z"-->\r\n<TBL>post'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_sam_format():
    t1 = (
        '@HD\tVN:1.6\tSO:coordinate\n'
        '@SQ\tSN:chr1\tLN:1000\n'
        'r001\t99\tchr1\t7\t30\t4M2I2M\t=\t37\t39\tTTAGATAA\tIIIIIIII\tNM:i:1\n'
        'r002\t4\t*\t0\t0\t*\t*\t0\t0\tACGT\tIIII\n'
    )
    e1 = (
        'SAM VN=1.6 SQ=1 ALIGNMENTS=2 MAPPED=1 UNMAPPED=1\n'
        'r001 chr1:7-12 FLAG=99 MAPQ=30 CIGAR=4M2I2M NM=1\n'
        'r002 *:0-0 FLAG=4 MAPQ=0 CIGAR=*\n'
    )

    t2 = (
        '@HD\tVN:1.6\n'
        '@SQ\tSN:ctg1\tLN:500\n'
        '@CO\t#query filter mapped\n'
        'a1\t0\tctg1\t10\t60\t5M\t*\t0\t0\tACGTA\tHHHHH\n'
        'a2\t4\t*\t0\t0\t*\t*\t0\t0\tTTTT\tHHHH\n'
    )
    e2 = (
        'SAM VN=1.6 SQ=1 ALIGNMENTS=1 MAPPED=1 UNMAPPED=0\n'
        'a1 ctg1:10-14 FLAG=0 MAPQ=60 CIGAR=5M\n'
    )

    t3 = (
        '@SQ\tSN:chrM\tLN:16569\n'
        '@RG\tID:rg1\tSM:sampleA\n'
        '@CO\t#query filter min_mapq=20\n'
        'x1\t16\tchrM\t100\t10\t4M\t*\t0\t0\tAAAA\tFFFF\n'
        'x2\t0\tchrM\t200\t45\t4M\t*\t0\t0\tCCCC\tFFFF\tRG:Z:rg1\n'
    )
    e3 = (
        'SAM VN=- SQ=1 ALIGNMENTS=1 MAPPED=1 UNMAPPED=0\n'
        'x2 chrM:200-203 FLAG=0 MAPQ=45 CIGAR=5M'.replace('5M', '4M') + ' RG=rg1\n'
    )

    raw4 = f'@HD\tVN:1.6\r\n{MARKER}end'
    t4 = emit_sam_format(raw4).replace(MARKER, '<TBL>')
    e4 = '@HD\tVN:1.6\r\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_protobuf():
    t1 = (
        'syntax = "proto3";\n'
        'package demo;\n'
        'enum Role { GUEST = 0; ADMIN = 1; }\n'
        'message User {\n'
        '  int32 id = 1;\n'
        '  string name = 2;\n'
        '  Role role = 3;\n'
        '}\n'
        'service Users { rpc GetUser(User) returns (User); }\n'
    )
    e1 = (
        'PROTO syntax=proto3 package=demo messages=1 enums=1 services=1\n'
        'message User { id:int32=1, name:string=2, role:Role=3 }\n'
        'enum Role { GUEST=0, ADMIN=1 }\n'
        'service Users { GetUser(User)->User }\n'
    )

    t2 = (
        'syntax = "proto3";\n'
        'message Point { int32 x = 1; string label = 2; }\n'
        '// @encode Point\n'
        '{"x": 150, "label": "hi"}\n'
    )
    e2 = '08960112026869\n'

    t3 = (
        'syntax = "proto3";\n'
        'message Job {\n'
        '  oneof target { string url = 1; int32 job_id = 2; }\n'
        '  bool active = 3;\n'
        '}\n'
        '// @validate Job\n'
        '{"url": "ok", "active": true}\n'
    )
    e3 = 'VALID Job fields=2 wire_hex=0a026f6b1801\n'

    raw4 = f'syntax="proto3";\r\n{MARKER}end'
    t4 = emit_protobuf(raw4).replace(MARKER, '<TBL>')
    e4 = 'syntax="proto3";\r\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_opml():
    t1 = (
        '<opml version="2.0">\n'
        '  <head><title>Feeds</title></head>\n'
        '  <body>\n'
        '    <outline text="Tech">\n'
        '      <outline text="News" type="rss" xmlUrl="https://ex.org/rss"/>\n'
        '    </outline>\n'
        '  </body>\n'
        '</opml>\n'
    )
    e1 = (
        "OPML v2.0 title='Feeds' outlines=2 feeds=1 depth=2\n"
        '- Tech\n'
        '  - News [type=rss, xmlUrl=https://ex.org/rss]\n'
    )

    t2 = (
        '<opml version="1.0">\n'
        '  <head><title>Notes</title></head>\n'
        '  <body>\n'
        '    <outline text="Alpha"/>\n'
        '    <outline text="Beta"/>\n'
        '  </body>\n'
        '</opml>\n'
    )
    e2 = (
        "OPML v1.0 title='Notes' outlines=2 feeds=0 depth=1\n"
        '- Alpha\n'
        '- Beta\n'
    )

    t3 = (
        '<opml version="2.0">\n'
        '  <body>\n'
        '    <outline text="Root">\n'
        '      <outline text="Branch">\n'
        '        <outline text="Leaf" type="link" url="https://ex.org"/>\n'
        '      </outline>\n'
        '    </outline>\n'
        '  </body>\n'
        '</opml>\n'
    )
    e3 = (
        "OPML v2.0 title='' outlines=3 feeds=0 depth=3\n"
        '- Root\n'
        '  - Branch\n'
        '    - Leaf [type=link, url=https://ex.org]\n'
    )

    raw4 = f'<tag>&"ok"\r\n\t{MARKER}end'
    t4 = emit_opml(raw4).replace(MARKER, 'TBL_OK')
    e4 = '<tag>&"ok"\r\n\tTBL_OKend'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_mscgen():
    t1 = (
        'msc {\n'
        '  hscale = "2";\n'
        '  a, b, c;\n'
        '  a->b [label="req()"];\n'
        '  b=>c [label="work()"];\n'
        '  a<<=c [label="done()"];\n'
        '}\n'
    )
    e1 = (
        'MSC entities=[a, b, c] arcs=3 hscale=2\n'
        '[1] a -> b : req()\n'
        '[2] b => c : work()\n'
        '[3] a <<= c : done()\n'
    )

    t2 = (
        'msc {\n'
        '  c [label="Client"], s [label="Server"];\n'
        '  c->>s [label="SYN"];\n'
        '  --- [label="Established"];\n'
        '  s rbox s [label="ready"];\n'
        '}\n'
    )
    e2 = (
        'MSC entities=[Client, Server] arcs=3\n'
        '[1] c ->> s : SYN\n'
        '[2] --- : Established\n'
        '[3] s rbox s : ready\n'
    )

    t3 = (
        '# Parallel arcs & broadcast\n'
        'msc {\n'
        '  x, y;\n'
        '  x->* [label="ping"];\n'
        '  y->x [label="pong"], x note x [label="ok"];\n'
        '}\n'
    )
    e3 = (
        'MSC entities=[x, y] arcs=3\n'
        '[1] x -> * : ping\n'
        '[2] y -> x : pong\n'
        '[3] x note x : ok\n'
    )

    raw4 = f'msc\t"ok"\r\n{MARKER}end'
    t4 = emit_mscgen(raw4).replace(MARKER, '<TBL>')
    e4 = 'msc\t"ok"\r\n<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


_SPECS = [
    ('mermaid66015', _tests_mermaid, 'https://mermaid.js.org/'),
    ('hera66015', _tests_hera, 'https://github.com/DanielXMoore/Hera'),
    ('conciseencoding66015', _tests_concise_encoding, 'https://concise-encoding.org'),
    ('zish66015', _tests_zish, 'https://pldb.io/concepts/zish.html'),
    ('xmlqa66015', _tests_xml_algebra, 'https://www.w3.org/TR/query-algebra/'),
    ('ssi66015', _tests_ssi, 'https://en.wikipedia.org/wiki/Server_Side_Includes'),
    ('samformat66015', _tests_sam_format, 'https://samtools.github.io/hts-specs/SAMv1.pdf'),
    ('protobuf66015', _tests_protobuf, 'https://protobuf.dev/'),
    ('opml66015', _tests_opml, 'https://opml.org/spec2.opml'),
    ('mscgen66015', _tests_mscgen, 'http://www.mcternan.me.uk/mscgen/'),
]


def register(reg):
    for k, mk_tests, ref in _SPECS:
        reg(k, 'python', ['-B', '/tools/exp66015a.py', k], mk_tests(), ref)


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

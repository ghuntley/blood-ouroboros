"""Builder module for Wave 660 Lane 25 (exp66025): 8 distinct languages."""

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _esc_xml(s):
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
            out.append('&#x0d;')
        elif o < 32 and ch not in ('\n', '\t'):
            out.append(f'&#x{o:02x};')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_pod_text(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == 'E':
            out.append('E<69>')
        elif ch == '<':
            out.append('E<60>')
        elif ch == '>':
            out.append('E<62>')
        elif ch == '\n':
            out.append('E<10>')
        elif ch == '\r':
            out.append('E<13>')
        elif ch == '\t':
            out.append('E<9>')
        elif o < 32 or o >= 127:
            out.append(f'E<{o}>')
        else:
            out.append(ch)
    return ''.join(out)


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


def emit_ometa(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('"' + _esc_js(c) + '"')
    parts.append('"' + D + '"')
    for c in _chunk(right):
        parts.append('"' + _esc_js(c) + '"')
    expr = ' + '.join(parts)
    prog = (
        'ometa Relay {\n'
        f'  run = -> ({expr})\n'
        '}\n'
        'write(Relay.matchAll("", "run"))\n'
    )
    return _make_source(raw, prog, 'ometa66025')


def emit_marko(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('"' + _esc_js(c) + '"')
    parts.append('"' + D + '"')
    for c in _chunk(right):
        parts.append('"' + _esc_js(c) + '"')
    return _make_source(raw, '$!{' + ' + '.join(parts) + '}', 'marko66025')


def emit_flowchartfun(raw):
    left, right = raw.split(D)
    lines = ['===\n', 'format: text\n', '===\n']
    for c in _chunk(left):
        lines.append('"' + _esc_js(c) + '"\n')
    lines.append('"' + D + '"\n')
    for c in _chunk(right):
        lines.append('"' + _esc_js(c) + '"\n')
    return _make_source(raw, ''.join(lines), 'flowchartfun66025')


def emit_jsoncanvas(raw):
    left, right = raw.split(D)
    nodes = []
    idx = 0
    for c in _chunk(left):
        nodes.append(f'{{"id":"n{idx}","type":"text","x":0,"y":0,"width":0,"height":0,"text":{json.dumps(c)}}}')
        idx += 1
    nodes.append(f'{{"id":"nt","type":"text","x":0,"y":0,"width":0,"height":0,"text":"{D}"}}')
    for c in _chunk(right):
        nodes.append(f'{{"id":"n{idx}","type":"text","x":0,"y":0,"width":0,"height":0,"text":{json.dumps(c)}}}')
        idx += 1
    return _make_source(raw, '{"nodes":[' + ','.join(nodes) + ']}', 'jsoncanvas66025')


def emit_pod(raw):
    left, right = raw.split(D)
    return _make_source(
        raw,
        '=pod\n\n=for text ' + _esc_pod_text(left) + D + _esc_pod_text(right) + '\n\n=cut\n',
        'pod66025',
    )


def emit_recfiles(raw):
    left, right = raw.split(D)
    enc_left = left.replace('\n', '\n+ ')
    enc_right = right.replace('\n', '\n+ ')
    return _make_source(
        raw,
        '%rec: Wrap\n%mandatory: data\n%format: {{data}}\n\ndata: ' + enc_left + D + enc_right + '\n',
        'recfiles66025',
    )


def emit_xcard(raw):
    left, right = raw.split(D)
    return _make_source(
        raw,
        '<vcards xmlns="urn:ietf:params:xml:ns:vcard-4.0"><vcard><note><text>'
        + _esc_xml(left)
        + D
        + _esc_xml(right)
        + '</text></note></vcard></vcards>',
        'xcard66025',
    )


def emit_mime(raw):
    left, right = raw.split(D)
    return _make_source(
        raw,
        'MIME-Version: 1.0\n'
        'Content-Type: text/plain; charset=us-ascii\n'
        'Content-Transfer-Encoding: binary\n\n'
        + left + D + right,
        'mime66025',
    )


wrap = {
    'ometa66025': emit_ometa,
    'marko66025': emit_marko,
    'flowchartfun66025': emit_flowchartfun,
    'jsoncanvas66025': emit_jsoncanvas,
    'pod66025': emit_pod,
    'recfiles66025': emit_recfiles,
    'xcard66025': emit_xcard,
    'mime66025': emit_mime,
}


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


SPECS = {
    'ometa66025': (
        'OMeta',
        'Warth & Piumarta 2007 object-oriented PEG pattern-matching language with inheritance, left recursion and actions / QuickJS WASI',
        'https://en.wikipedia.org/wiki/OMeta',
        'qjs',
        [
            # 1. Left-recursive arithmetic evaluator with precedence & bindings
            (
                'ometa Calc {\n'
                '  num  = spaces digit+:ds -> parseInt(ds.join(""), 10),\n'
                '  prim = "(" expr:e ")" -> e | num,\n'
                '  mul  = mul:a spaces "*" spaces prim:b -> (a * b)\n'
                '       | prim,\n'
                '  expr = expr:a spaces "+" spaces mul:b -> (a + b)\n'
                '       | expr:a spaces "-" spaces mul:b -> (a - b)\n'
                '       | mul\n'
                '}\n'
                'print(Calc.matchAll("10 + 3 * 4 - 2", "expr"))\n',
                '20\n',
            ),
            # 2. Grammar inheritance (<:) with super() & semantic predicate ?()
            (
                'ometa LexBase {\n'
                '  ident = letter:c (letter | digit)*:cs -> (c + cs.join(""))\n'
                '}\n'
                'ometa LexKw <: LexBase {\n'
                '  kw    = super("ident"):w ?(w === "let" || w === "in") -> ("KW:" + w),\n'
                '  tok   = spaces (kw | ident:id -> ("ID:" + id)),\n'
                '  all   = tok*:ts spaces -> ts.join(",")\n'
                '}\n'
                'write(LexKw.matchAll("let x1 in y", "all"))\n',
                'KW:let,ID:x1,KW:in,ID:y',
            ),
            # 3. Array/AST list-pattern matching & parameterized rule
            (
                'ometa EvalAST {\n'
                '  tag(t) = :x ?(x === t),\n'
                '  eval   = [tag("add") eval:a eval:b] -> (a + b)\n'
                '         | [tag("mul") eval:a eval:b] -> (a * b)\n'
                '         | :n ?(typeof n === "number") -> n\n'
                '}\n'
                'write(EvalAST.matchAll([["mul", ["add", 2, 3], 7]], "eval"))\n',
                '35',
            ),
            (
                emit_ometa('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'ometa Broken { a = }\n',
            'ometa M { digitOnly = digit+ }\nwrite(M.matchAll("abc", "digitOnly"))\n',
        ],
    ),
    'marko66025': (
        'Marko',
        'Declarative HTML/UI templating language with scriptlets ($), ${} / $!{}, <if>/<else>/<for> and <macro> / QuickJS WASI',
        'https://markojs.com/',
        'qjs',
        [
            # 1. Scriptlets, <for|item, idx| of=...>, <if>/<else-if>/<else>, HTML escaping
            (
                '$ const items = ["a&b", "c", "d"];\n'
                '<ul>\n'
                '  <for|item, idx| of=items>\n'
                '    <if(idx === 0)><li>${idx}:${item}</li></if>\n'
                '    <else-if(idx === 1)><li>mid:${item}</li></else-if>\n'
                '    <else><li>last:${item}</li></else>\n'
                '  </for>\n'
                '</ul>',
                '<ul>\n<li>0:a&amp;b</li>\n<li>mid:c</li>\n<li>last:d</li>\n</ul>',
            ),
            # 2. <macro|{...}| name="..."> and dynamic attributes
            (
                '<macro|{ label, cls }| name="badge">\n'
                '  <span class=cls>${label}</span>\n'
                '</macro>\n'
                '<badge label="OK" cls="ok"/>\n'
                '<badge label="NO" cls="bad"/>',
                '  <span class="ok">OK</span>\n  <span class="bad">NO</span>\n',
            ),
            # 3. <for|i| from=1 to=4> numeric range + $!{} raw interpolation
            (
                '$ let sum = 0;\n'
                '<for|i| from=1 to=4>\n'
                '  $ sum += i * i;\n'
                '</for>\n'
                '$!{"SUM=" + sum}',
                'SUM=30',
            ),
            (
                emit_marko('a"b\'c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\nd\nZ',
            ),
        ],
        [
            '<if(true)><span>unclosed\n',
            'just plain text without any marko syntax\n',
        ],
    ),
    'flowchartfun66025': (
        'FlowchartFun',
        'flowchart.fun indented diagram DSL with === frontmatter, edge labels, [id] nodes, (ref) links and {shapes} / QuickJS WASI',
        'https://flowchart.fun/',
        'qjs',
        [
            # 1. Frontmatter, indentation edges, labeled edges, back-reference (id)
            (
                '===\n'
                'layout: dagre\n'
                'direction: LR\n'
                '===\n'
                '[start] Check Input\n'
                '  valid: Process {diamond}\n'
                '    done: Emit Output\n'
                '  invalid: (start)\n',
                '{"options":{"layout":"dagre","direction":"LR"},'
                '"nodes":['
                '{"id":"start","label":"Check Input","shape":null,"classes":[]},'
                '{"id":"N1","label":"Process","shape":"diamond","classes":[]},'
                '{"id":"N2","label":"Emit Output","shape":null,"classes":[]}],'
                '"edges":['
                '{"from":"start","to":"N1","label":"valid"},'
                '{"from":"N1","to":"N2","label":"done"},'
                '{"from":"start","to":"start","label":"invalid"}]}\n',
            ),
            # 2. Quoted labels with colons, classes, and comments
            (
                '// pipeline diagram\n'
                '[a] "Stage 1: Parse" .primary\n'
                '  next: [b] "Stage 2: Eval" {circle} .accent\n',
                '{"options":{},'
                '"nodes":['
                '{"id":"a","label":"Stage 1: Parse","shape":null,"classes":["primary"]},'
                '{"id":"b","label":"Stage 2: Eval","shape":"circle","classes":["accent"]}],'
                '"edges":[{"from":"a","to":"b","label":"next"}]}\n',
            ),
            # 3. Multi-branch tree with label-based back-reference
            (
                'Root\n'
                '  left: Leaf A\n'
                '  right: Leaf B\n'
                '    loop: (Root)\n',
                '{"options":{},'
                '"nodes":['
                '{"id":"N1","label":"Root","shape":null,"classes":[]},'
                '{"id":"N2","label":"Leaf A","shape":null,"classes":[]},'
                '{"id":"N3","label":"Leaf B","shape":null,"classes":[]}],'
                '"edges":['
                '{"from":"N1","to":"N2","label":"left"},'
                '{"from":"N1","to":"N3","label":"right"},'
                '{"from":"N3","to":"N1","label":"loop"}]}\n',
            ),
            (
                emit_flowchartfun('a"b:c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b:c\nd\nZ',
            ),
        ],
        [
            'Root\n  go: (missing_node)\n',
            '===\nlayout: dagre\n',
        ],
    ),
    'jsoncanvas66025': (
        'JSON Canvas',
        'Obsidian JSON Canvas 1.0 open graph specification with typed nodes, edges, colors and group containment / QuickJS WASI',
        'https://jsoncanvas.org/spec/1.0/',
        'qjs',
        [
            # 1. Group containment + text/file/link nodes + labeled edge
            (
                '{\n'
                '  "nodes": [\n'
                '    {"id":"g1","type":"group","x":0,"y":0,"width":500,"height":300,"label":"Core"},\n'
                '    {"id":"t1","type":"text","x":20,"y":20,"width":200,"height":80,"text":"Spec","color":"1"},\n'
                '    {"id":"f1","type":"file","x":250,"y":20,"width":200,"height":80,"file":"README.md","subpath":"#intro"},\n'
                '    {"id":"l1","type":"link","x":600,"y":20,"width":180,"height":60,"url":"https://jsoncanvas.org"}\n'
                '  ],\n'
                '  "edges": [\n'
                '    {"id":"e1","fromNode":"t1","fromSide":"right","toNode":"f1","toSide":"left","toEnd":"arrow","label":"docs"},\n'
                '    {"id":"e2","fromNode":"f1","toNode":"l1","color":"#336699"}\n'
                '  ]\n'
                '}\n',
                '{"nodes":4,"edges":2,"types":{"text":1,"file":1,"link":1,"group":1},'
                '"bounds":{"minX":0,"minY":0,"maxX":780,"maxY":300},'
                '"groups":{"Core":["t1","f1"]},"roots":["g1","t1"]}\n',
            ),
            # 2. Pure spatial text-node DAG
            (
                '{"nodes":['
                '{"id":"a","type":"text","x":10,"y":10,"width":100,"height":50,"text":"A"},'
                '{"id":"b","type":"text","x":200,"y":10,"width":100,"height":50,"text":"B"}'
                '],"edges":[{"id":"ab","fromNode":"a","toNode":"b"}]}',
                '{"nodes":2,"edges":1,"types":{"text":2,"file":0,"link":0,"group":0},'
                '"bounds":{"minX":10,"minY":10,"maxX":300,"maxY":60},'
                '"groups":{},"roots":["a"]}\n',
            ),
            # 3. Link-only canvas with empty edges
            (
                '{"nodes":[{"id":"u1","type":"link","x":-50,"y":-20,"width":120,"height":40,"url":"https://example.org"}],"edges":[]}',
                '{"nodes":1,"edges":0,"types":{"text":0,"file":0,"link":1,"group":0},'
                '"bounds":{"minX":-50,"minY":-20,"maxX":70,"maxY":20},'
                '"groups":{},"roots":["u1"]}\n',
            ),
            (
                emit_jsoncanvas('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '{"nodes":[{"id":"e1","type":"text","x":0,"y":0,"width":10,"height":10,"text":"hi"}],"edges":[{"id":"bad","fromNode":"e1","toNode":"missing"}]}',
            '{"hello": "not a canvas"}',
        ],
    ),
    'pod66025': (
        'Pod',
        'Perl Plain Old Documentation (perlpod) markup with =head1..4, =over/=item/=back, =for/=begin and B/I/C/L/E formatting / CPython WASI',
        'https://perldoc.perl.org/perlpod',
        'python',
        [
            # 1. Standard POD headers, inline formatting codes, multi-angle C<< >>, E<>, =cut
            (
                '=pod\n\n'
                '=head1 NAME\n\n'
                'Demo - B<bold>, I<italic>, C<< a < b >> and E<amp>.\n\n'
                '=cut\n'
                '# ignored perl comment\n',
                '<h1>NAME</h1>\n'
                '<p>Demo - <b>bold</b>, <i>italic</i>, <code>a &lt; b</code> and &amp;.</p>\n',
            ),
            # 2. =over / =item / =back list + verbatim paragraph + L<...>
            (
                '=head2 ITEMS\n\n'
                '=over 4\n\n'
                '=item * First L<Home|https://example.com>\n\n'
                '=item * Second\n\n'
                '  x = 1 + 2;\n\n'
                '=back\n',
                '<h2>ITEMS</h2>\n'
                '<ul>\n'
                '<li>First <a href="https://example.com">Home</a></li>\n'
                '<li>Second</li>\n'
                '<pre> x = 1 + 2;</pre>\n'
                '</ul>\n',
            ),
            # 3. =begin html ... =end html block + Z<> zero-width + E<0x41>
            (
                '=pod\n\n'
                '=begin html\n\n'
                '<hr/>\n\n'
                '=end html\n\n'
                'Code Z<>E<0x41>E<66>\n\n'
                '=cut\n',
                '<hr/>\n'
                '<p>Code AB</p>\n',
            ),
            (
                emit_pod('E<10>a<b>c\t\r\n__INSERT_TABLE__').replace(D, 'Z'),
                'E<10>a<b>c\t\r\nZ',
            ),
        ],
        [
            '=pod\n\n=back\n',
            'plain text without any pod directives\n',
        ],
    ),
    'recfiles66025': (
        'Recfiles',
        'GNU Recutils plain-text record database with %rec, %mandatory, %key, %unique, %type, %sort, %query and %format / CPython WASI',
        'https://www.gnu.org/software/recutils/',
        'python',
        [
            # 1. Typed schema + %mandatory + %key + %sort + %query + %format
            (
                '%rec: Task\n'
                '%key: Id\n'
                '%mandatory: Title Status\n'
                '%type: Id int\n'
                '%type: Status enum open done\n'
                '%sort: Id\n'
                '%query: Status = open\n'
                '%format: {{Id}}:{{Title}}\\n\n\n'
                'Id: 20\n'
                'Title: Write tests\n'
                'Status: open\n\n'
                'Id: 5\n'
                'Title: Old item\n'
                'Status: done\n\n'
                'Id: 10\n'
                'Title: Build parser\n'
                'Status: open\n',
                '10:Build parser\n20:Write tests\n',
            ),
            # 2. Multi-line + continuation and \ line continuation -> canonical JSON
            (
                '%rec: Note\n'
                '%unique: Slug\n\n'
                'Slug: alpha\n'
                'Body: line one\n'
                '+ line two\n'
                'Tag: fast \\\n'
                'safe\n',
                '{"type": "Note", "count": 1, "records": [{"Slug": "alpha", "Body": "line one\\nline two", "Tag": "fast safe"}]}\n',
            ),
            # 3. %type range + enum + repeated fields
            (
                '%rec: Score\n'
                '%type: Points range 0 100\n\n'
                'User: Ada\n'
                'Points: 95\n'
                'Role: admin\n'
                'Role: dev\n',
                '{"type": "Score", "count": 1, "records": [{"User": "Ada", "Points": "95", "Role": ["admin", "dev"]}]}\n',
            ),
            (
                emit_recfiles('a\\b\nc\n__INSERT_TABLE__').replace(D, 'Z'),
                'a\\b\nc\nZ',
            ),
        ],
        [
            '%rec: Item\n%mandatory: Name\n\nPrice: 10\n',
            '%rec: Num\n%type: V int\n\nV: not_an_int\n',
        ],
    ),
    'xcard66025': (
        'xCard',
        'RFC 6351 XML representation of vCard 4.0 (<vcards>, <vcard>, <fn>, <n>, <tel>, <email>, <adr>, <categories>, <note>) / CPython WASI',
        'https://datatracker.ietf.org/doc/html/rfc6351',
        'python',
        [
            # 1. Full RFC 6351 contact card -> canonical RFC 6350 vCard 4.0
            (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<vcards xmlns="urn:ietf:params:xml:ns:vcard-4.0">\n'
                '  <vcard>\n'
                '    <fn><text>Ada Lovelace</text></fn>\n'
                '    <n><surname>Lovelace</surname><given>Ada</given><additional/><prefix>Countess</prefix><suffix/></n>\n'
                '    <email><parameters><type><text>work</text></type></parameters><text>ada@example.org</text></email>\n'
                '  </vcard>\n'
                '</vcards>\n',
                'BEGIN:VCARD\n'
                'VERSION:4.0\n'
                'FN:Ada Lovelace\n'
                'N:Lovelace;Ada;;Countess;\n'
                'EMAIL;TYPE=work:ada@example.org\n'
                'END:VCARD\n',
            ),
            # 2. <adr>, <tel> with <uri>, <categories>, <group>
            (
                '<vcards xmlns="urn:ietf:params:xml:ns:vcard-4.0">\n'
                '  <vcard>\n'
                '    <fn><text>Bob</text></fn>\n'
                '    <tel><parameters><type><text>cell</text></type><pref><integer>1</integer></pref></parameters><uri>tel:+1-555-0100</uri></tel>\n'
                '    <adr><street>1 Main</street><locality>Austin</locality><region>TX</region><code>78701</code><country>US</country></adr>\n'
                '    <categories><text>eng</text><text>ops</text></categories>\n'
                '  </vcard>\n'
                '</vcards>\n',
                'BEGIN:VCARD\n'
                'VERSION:4.0\n'
                'FN:Bob\n'
                'TEL;TYPE=cell;PREF=1:tel:+1-555-0100\n'
                'ADR:;;1 Main;Austin;TX;78701;US\n'
                'CATEGORIES:eng,ops\n'
                'END:VCARD\n',
            ),
            # 3. Multiple <vcard> entries + escaping commas/semicolons
            (
                '<vcards xmlns="urn:ietf:params:xml:ns:vcard-4.0">\n'
                '  <vcard><fn><text>A, B</text></fn></vcard>\n'
                '  <vcard><fn><text>C; D</text></fn></vcard>\n'
                '</vcards>\n',
                'BEGIN:VCARD\nVERSION:4.0\nFN:A\\, B\nEND:VCARD\n'
                'BEGIN:VCARD\nVERSION:4.0\nFN:C\\; D\nEND:VCARD\n',
            ),
            (
                emit_xcard('a&b<c>\r\n__INSERT_TABLE__').replace(D, 'Z'),
                'a&b<c>\r\nZ',
            ),
        ],
        [
            '<notvcards xmlns="urn:ietf:params:xml:ns:vcard-4.0"><vcard/></notvcards>',
            '<vcards xmlns="urn:ietf:params:xml:ns:vcard-4.0"><vcard><bogus><text>x</text></bogus></vcard></vcards>',
        ],
    ),
    'mime66025': (
        'MIME',
        'RFC 2045-2049 Multipurpose Internet Mail Extensions parser with headers, multipart boundaries and base64/quoted-printable / CPython WASI',
        'https://datatracker.ietf.org/doc/html/rfc2045',
        'python',
        [
            # 1. Multipart/mixed with base64 and quoted-printable parts
            (
                'MIME-Version: 1.0\n'
                'Content-Type: multipart/mixed; boundary="sep1"\n\n'
                '--sep1\n'
                'Content-Type: text/plain\n'
                'Content-Transfer-Encoding: quoted-printable\n\n'
                'Hi=20=\nWorld=21\n'
                '--sep1\n'
                'Content-Type: application/octet-stream\n'
                'Content-Transfer-Encoding: base64\n\n'
                'T0sK\n'
                '--sep1--\n',
                '{"headers": {"mime-version": "1.0", "content-type": "multipart/mixed; boundary=\\"sep1\\""}, '
                '"content_type": "multipart/mixed", "params": {"boundary": "sep1"}, "transfer_encoding": "7bit", '
                '"parts": ['
                '{"headers": {"content-type": "text/plain", "content-transfer-encoding": "quoted-printable"}, '
                '"content_type": "text/plain", "params": {}, "transfer_encoding": "quoted-printable", "body": "Hi World!"}, '
                '{"headers": {"content-type": "application/octet-stream", "content-transfer-encoding": "base64"}, '
                '"content_type": "application/octet-stream", "params": {}, "transfer_encoding": "base64", "body": "OK\\n"}'
                ']}\n',
            ),
            # 2. Single-part base64 + folded Subject header
            (
                'MIME-Version: 1.0\n'
                'Subject: Hello\n'
                ' World\n'
                'Content-Type: text/plain; charset=utf-8\n'
                'Content-Transfer-Encoding: base64\n\n'
                'SGVsbG8gTUlNRQ==\n',
                '{"headers": {"mime-version": "1.0", "subject": "Hello World", "content-type": "text/plain; charset=utf-8", "content-transfer-encoding": "base64"}, '
                '"content_type": "text/plain", "params": {"charset": "utf-8"}, "transfer_encoding": "base64", "body": "Hello MIME"}\n',
            ),
            # 3. Single-part quoted-printable 7bit
            (
                'Content-Type: text/plain\n'
                'Content-Transfer-Encoding: quoted-printable\n\n'
                'A=3DB\n',
                '{"headers": {"content-type": "text/plain", "content-transfer-encoding": "quoted-printable"}, '
                '"content_type": "text/plain", "params": {}, "transfer_encoding": "quoted-printable", "body": "A=B\\n"}\n',
            ),
            (
                emit_mime('a"b\\c\r\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\r\nd\nZ',
            ),
        ],
        [
            'Plain text without MIME headers or blank separator',
            'MIME-Version: 1.0\nContent-Type: multipart/mixed; boundary="x"\n\n--x\nContent-Type: text/plain\n\nhi\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, tests, _) in SPECS.items():
        if vm == 'qjs':
            args = ['--std', '--script', f'/tools/exp66025a_{k}.js']
        else:
            args = ['-B', '/tools/exp66025a.py', k]
        reg(k, vm, args, tests, ref)

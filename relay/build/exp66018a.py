"""Builder module for Wave 660 Lane 18 (exp66018): 8 distinct languages."""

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


def emit_penrose(raw):
    left, right = raw.split(D)
    parts = ['style {\n']
    for c in _chunk(left):
        parts.append('  emit "' + _esc_cstr(c) + '"\n')
    parts.append('  emit "' + D + '"\n')
    for c in _chunk(right):
        parts.append('  emit "' + _esc_cstr(c) + '"\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'penrose66018')


def emit_jsonld(raw):
    left, right = raw.split(D)
    chunks = [json.dumps(c) for c in _chunk(left)] + [f'"{D}"'] + [json.dumps(c) for c in _chunk(right)]
    body = '{"@emit":[' + ','.join(chunks) + ']}\n'
    return _make_source(raw, body, 'jsonld66018')


def emit_coffeekup(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('text "' + _esc_cstr(c) + '"\n')
    parts.append('text "' + D + '"\n')
    for c in _chunk(right):
        parts.append('text "' + _esc_cstr(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'coffeekup66018')


def emit_hamdown(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('!= "' + _esc_cstr(c) + '"\n')
    parts.append('!= "' + D + '"\n')
    for c in _chunk(right):
        parts.append('!= "' + _esc_cstr(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'hamdown66018')


def emit_moinmoin(raw):
    return _make_source(raw, '#format plain\n' + raw, 'moinmoin66018')


def emit_mlisp(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for c in _chunk(left):
        parts.append('  PRINC("' + _esc_cstr(c) + '");\n')
    parts.append('  PRINC("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  PRINC("' + _esc_cstr(c) + '");\n')
    parts.append('END;\n')
    return _make_source(raw, ''.join(parts), 'mlisp66018')


def emit_rdformat(raw):
    assert '\n=end' not in raw and not raw.startswith('=end')
    if raw.endswith('\n'):
        text = '=begin raw\n' + raw + '=end\n'
    else:
        text = '=begin raw-\n' + raw + '\n=end\n'
    return _make_source(raw, text, 'rdformat66018')


def emit_slideshow(raw):
    left, right = raw.split(D)
    parts = ['#lang slideshow\n']
    for c in _chunk(left):
        parts.append('(display "' + _esc_cstr(c) + '")\n')
    parts.append('(display "' + D + '")\n')
    for c in _chunk(right):
        parts.append('(display "' + _esc_cstr(c) + '")\n')
    return _make_source(raw, ''.join(parts), 'slideshow66018')


wrap = {
    'penrose66018': emit_penrose,
    'jsonld66018': emit_jsonld,
    'coffeekup66018': emit_coffeekup,
    'hamdown66018': emit_hamdown,
    'moinmoin66018': emit_moinmoin,
    'mlisp66018': emit_mlisp,
    'rdformat66018': emit_rdformat,
    'slideshow66018': emit_slideshow,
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

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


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
    'penrose66018': (
        'Penrose',
        'CMU Penrose mathematical diagramming language (Domain types/predicates, Substance objects, Style forall/where/ensure -> SVG) / CPython WASI',
        'https://penrose.ink',
        [
            (
                'domain {\n'
                '  type Set\n'
                '  predicate Subset(Set, Set)\n'
                '}\n'
                'substance {\n'
                '  Set A, B\n'
                '  Subset(B, A)\n'
                '  AutoLabel All\n'
                '}\n'
                'style {\n'
                '  canvas { width = 400; height = 300 }\n'
                '  forall Set x { shape x.icon = Circle { r: 60 } }\n'
                '  forall Set x; Set y where Subset(x, y) { ensure contains(y.icon, x.icon) }\n'
                '}\n',
                '<svg width="400" height="300" xmlns="http://www.w3.org/2000/svg">\n'
                '<circle cx="133.3" cy="150.0" r="60.0" fill="none" stroke="black"/>\n'
                '<circle cx="133.3" cy="150.0" r="33.0" fill="none" stroke="black"/>\n'
                '<text x="133.3" y="150.0">A</text>\n'
                '<text x="133.3" y="150.0">B</text>\n'
                '</svg>\n',
            ),
            (
                'domain {\n'
                '  type Node\n'
                '  type Special <: Node\n'
                '  predicate Edge(Node, Node)\n'
                '}\n'
                'substance {\n'
                '  Node u\n'
                '  Special v\n'
                '  Edge(u, v)\n'
                '  Label u "Start"\n'
                '  Label v "End"\n'
                '}\n'
                'style {\n'
                '  canvas { width = 200; height = 100 }\n'
                '  forall Special s { shape s.box = Rectangle { w: 40; h: 20 } }\n'
                '}\n',
                '<svg width="200" height="100" xmlns="http://www.w3.org/2000/svg">\n'
                '<rect x="113.3" y="40.0" width="40.0" height="20.0" stroke="black"/>\n'
                '<text x="66.7" y="50.0">Start</text>\n'
                '<text x="133.3" y="50.0">End</text>\n'
                '</svg>\n',
            ),
            (
                'domain {\n'
                '  type Vector\n'
                '  function Add(Vector, Vector) -> Vector\n'
                '}\n'
                'substance {\n'
                '  Vector u, v\n'
                '  Vector w := Add(u, v)\n'
                '  Label w $u+v$\n'
                '}\n'
                'style {\n'
                '  canvas { width = 300; height = 100 }\n'
                '  forall Vector x { shape x.lbl = Text { x: 50; y: 50 } }\n'
                '}\n',
                '<svg width="300" height="100" xmlns="http://www.w3.org/2000/svg">\n'
                '<text x="50.0" y="50.0">u</text>\n'
                '<text x="50.0" y="50.0">v</text>\n'
                '<text x="50.0" y="50.0">u+v</text>\n'
                '</svg>\n',
            ),
            (
                emit_penrose('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'domain { type Set }\nsubstance { Unknown X }\nstyle {}\n',
            'domain { type Set; predicate Sub(Set, Set) }\nsubstance { Set A; Sub(A) }\nstyle {}\n',
            'domain { type Set\n',
        ],
    ),
    'jsonld66018': (
        'JSON-LD',
        'W3C JSON-LD 1.1 Linked Data processor (@context prefix/term expansion, @vocab/@base/@graph/@list, Compaction, N-Quads) / CPython WASI',
        'https://www.w3.org/TR/json-ld11/',
        [
            (
                '{"@context":{"foaf":"http://xmlns.com/foaf/0.1/","name":"foaf:name","homepage":{"@id":"foaf:homepage","@type":"@id"},"@language":"en"},"@id":"http://example.org/alice","name":"Alice","homepage":"http://example.org/"}',
                '[{"@id":"http://example.org/alice","http://xmlns.com/foaf/0.1/homepage":[{"@id":"http://example.org/"}],"http://xmlns.com/foaf/0.1/name":[{"@language":"en","@value":"Alice"}]}]\n',
            ),
            (
                '{"@toRdf":true,"@context":{"ex":"http://ex.org/","knows":{"@id":"ex:knows","@type":"@id"}},"@id":"ex:alice","knows":"ex:bob","ex:age":30}',
                '<http://ex.org/alice> <http://ex.org/age> "30"^^<http://www.w3.org/2001/XMLSchema#integer> .\n'
                '<http://ex.org/alice> <http://ex.org/knows> <http://ex.org/bob> .\n',
            ),
            (
                '{"@compact":{"ex":"http://ex.org/","label":"ex:label"},"@input":{"http://ex.org/label":[{"@value":"Node"}]}}',
                '{"@context":{"ex":"http://ex.org/","label":"ex:label"},"label":"Node"}\n',
            ),
            (
                emit_jsonld('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '{bad json',
            '{"@context":{"a":"b","b":"a"},"a":1}',
            '{"@context":123,"a":1}',
        ],
    ),
    'coffeekup66018': (
        'CoffeeKup',
        '2010 Maurice Machado CoffeeScript HTML template DSL (doctype, tags, #id.class, attrs, @context, text/h/comment, if/for) / CPython WASI',
        'https://coffeekup.org',
        [
            (
                "@site = 'Ouroboros'\n"
                'doctype 5\n'
                'html ->\n'
                '  head ->\n'
                '    title "#{@site} Page"\n'
                '  body ->\n'
                "    div '#main.box', ->\n"
                "      p '.lead', 'Ready'\n",
                '<!DOCTYPE html><html><head><title>Ouroboros Page</title></head><body><div id="main" class="box"><p class="lead">Ready</p></div></body></html>',
            ),
            (
                '@items = [1, 2, 3]\n'
                'ul ->\n'
                '  for x, i in @items\n'
                '    if x > 1\n'
                '      li data-idx: i, "v#{x}"\n',
                '<ul><li data-idx="1">v2</li><li data-idx="2">v3</li></ul>',
            ),
            (
                'form action: "/go", ->\n'
                '  input type: "text", name: "q"\n'
                '  br\n'
                '  h "<ok&>"\n'
                '  comment "end"\n',
                '<form action="/go"><input type="text" name="q"><br>&lt;ok&amp;&gt;<!--end--></form>',
            ),
            (
                emit_coffeekup('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'div ->\n  p "unclosed\n',
            'unknown_tag "bad"\n',
            'p "hi #{missing"\n',
        ],
    ),
    'hamdown66018': (
        'hamdown',
        '2018 Haml + Markdown hybrid markup language (%tag#id.class, {attrs}, indented blocks, # headings, **bold**, *italic*, [links]) / CPython WASI',
        'https://github.com/inem/hamdown',
        [
            (
                '# Main Title\n'
                '%h2.f2.helvetica.strike\n'
                '  Fancy title\n'
                '  **with some bold**\n'
                'Some content\n',
                '<h1>Main Title</h1>\n'
                '<h2 class="f2 helvetica strike">Fancy title <strong>with some bold</strong></h2>\n'
                '<p>Some content</p>\n',
            ),
            (
                '%nav#top\n'
                '  %a{href: "/home"} Home\n'
                '- item one\n'
                '- item *two*\n',
                '<nav id="top"><a href="/home">Home</a></nav>\n'
                '<ul><li>item one</li><li>item <em>two</em></li></ul>\n',
            ),
            (
                '-# ignored comment\n'
                '> Quoted `code`\n'
                '```\n'
                'x = 1 < 2\n'
                '```\n',
                '<blockquote><p>Quoted <code>code</code></p></blockquote>\n'
                '<pre><code>x = 1 &lt; 2</code></pre>\n',
            ),
            (
                emit_hamdown('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  unexpected indent\n',
            '%div{unclosed: "x"\n',
            '```\nunclosed fence\n',
        ],
    ),
    'moinmoin66018': (
        'moinmoin',
        '2000 MoinMoin Wiki markup language (= headings =, \'\'\'bold\'\'\', [[links]], ||tables||, lists, {{{code}}}, <<Macros>>) / CPython WASI',
        'http://moinmo.in/HelpOnMoinWikiSyntax',
        [
            (
                '<<TableOfContents>>\n'
                '= Top =\n'
                '== Sub ==\n'
                "Hello '''bold''' and ''em'' and __u__.\n",
                '<ol class="toc"><li>h1:Top</li><li>h2:Sub</li></ol>\n'
                '<h1>Top</h1>\n'
                '<h2>Sub</h2>\n'
                '<p>Hello <strong>bold</strong> and <em>em</em> and <u>u</u>.</p>\n',
            ),
            (
                ' * one\n'
                '  * nested\n'
                ' 1. first\n'
                '----\n'
                '[[WikiPage|Go]]\n',
                '<ul><li>one<ul><li>nested</li></ul></li></ul>\n'
                '<ol><li>first</li></ol>\n'
                '<hr>\n'
                '<p><a href="WikiPage">Go</a></p>\n',
            ),
            (
                '## comment\n'
                "||'''Key'''||'''Val'''||\n"
                '||A||42||\n'
                '{{{\n'
                'raw <x>\n'
                '}}}\n',
                '<table><tr><td><strong>Key</strong></td><td><strong>Val</strong></td></tr><tr><td>A</td><td>42</td></tr></table>\n'
                '<pre>raw &lt;x&gt;</pre>\n',
            ),
            (
                emit_moinmoin('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '= Mismatched ==\n',
            '{{{\nunclosed code\n',
            '[[unclosed link\n',
        ],
    ),
    'mlisp66018': (
        'MLISP',
        'Stanford AI Lab 1970 Algol-syntax M-expression Lisp (Enea & Smith AIM-135: EXPR, BEGIN/DECL/RETURN, IF/THEN/ELSE, FOR/COLLECT) / CPython WASI',
        'https://apps.dtic.mil/sti/citations/AD0715129',
        [
            (
                '% Recursive factorial in MLISP ;\n'
                'EXPR FACT(N);\n'
                '  IF N LE 1 THEN 1 ELSE N * FACT(N - 1);\n'
                'PRINT(FACT(6));\n',
                '720\n',
            ),
            (
                "PRINT(FOR I IN '(1 2 3 4) COLLECT I * I);\n"
                'PRINT(BEGIN\n'
                '  DECL S;\n'
                '  S <- 0;\n'
                '  FOR X <- 1 TO 4 DO S <- S + X;\n'
                '  RETURN(S)\n'
                'END);\n',
                '(1 4 9 16)\n10\n',
            ),
            (
                "LET XS = '(A B C) IN\n"
                'BEGIN\n'
                "  PRINT(CONS('Z, CDR(XS)));\n"
                '  PRINT(LENGTH(XS));\n'
                'END;\n',
                '(Z B C)\n3\n',
            ),
            (
                emit_mlisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'BEGIN DECL X; X <- 1;\n',
            'EXPR BAD(; 1;\n',
            'NO_SUCH_FN(1);\n',
        ],
    ),
    'rdformat66018': (
        'Ruby Document format',
        '1995 Masayoshi Takahashi RD (Ruby Document) markup language (=begin/=end, = headings, * lists, (1) enum, : desc, ((<links>))) / CPython WASI',
        'https://en.wikipedia.org/wiki/Ruby_Document_format',
        [
            (
                '=begin\n'
                '= Title\n'
                '== Sub\n'
                '+ H5\n'
                'See ((*em*)) and ((**strong**)) and (({code})) at ((<Ruby|https://ruby-lang.org>)).\n'
                '=end\n',
                '<h1>Title</h1>\n'
                '<h2>Sub</h2>\n'
                '<h5>H5</h5>\n'
                '<p>See <em>em</em> and <strong>strong</strong> and <code>code</code> at <a href="https://ruby-lang.org">Ruby</a>.</p>\n',
            ),
            (
                '=begin\n'
                '* alpha\n'
                '(1) first\n'
                '(2) second\n'
                ': key\n'
                '  value\n'
                '\n'
                '  verbatim\n'
                '=end\n',
                '<ul><li>alpha</li></ul>\n'
                '<ol><li>first</li><li>second</li></ol>\n'
                '<dl><dt>key</dt><dd>value</dd></dl>\n'
                '<pre>verbatim</pre>\n',
            ),
            (
                'puts "ignored ruby"\n'
                '=begin rd\n'
                'Pass ((|arg|)) and press ((%RET%)).\n'
                '=end\n',
                '<p>Pass <var>arg</var> and press <kbd>RET</kbd>.</p>\n',
            ),
            (
                emit_rdformat('a"b*c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b*c\nd\nZ',
            ),
        ],
        [
            '=begin\n= Unclosed\n',
            'puts "no rd block here"\n',
            '=begin\n((*unclosed\n=end\n',
        ],
    ),
    'slideshow66018': (
        'Slideshow',
        'Racket #lang slideshow presentation DSL (slide, #:title, t, para, item, subitem, hc-append, vc-append, pict combinators) / CPython WASI',
        'https://docs.racket-lang.org/slideshow/',
        [
            (
                '#lang slideshow\n'
                '(slide #:title "Intro"\n'
                '  (t "Hello")\n'
                '  (item "Point A")\n'
                '  (subitem "Detail"))\n',
                '[Slide 1: Intro | 80x64]\n'
                '  t(Hello)\n'
                '  item(Point A)\n'
                '  subitem(Detail)\n',
            ),
            (
                '#lang slideshow\n'
                '(define box (frame (colorize (rectangle 20 10) "blue")))\n'
                '(define row (hc-append 5 box (circle 14)))\n'
                '(displayln (list (pict-width row) (pict-height row)))\n',
                '(41 14)\n',
            ),
            (
                '#lang slideshow\n'
                '(let ([xs (for/list ([i (list 1 2)]) (string-append "S" (number->string i)))])\n'
                '  (apply slide (append (list #:title "Loop") (map t xs))))\n',
                '[Slide 1: Loop | 16x40]\n'
                '  t(S1)\n'
                '  t(S2)\n',
            ),
            (
                emit_slideshow('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(display "missing lang header")\n',
            '#lang slideshow\n(slide (t "unclosed")\n',
            '#lang slideshow\n(slide (unknown-pict "x"))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66018a.py', k], tests, ref)

import json
import re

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


def _esc_xidoc(s):
    return (
        s.replace('\\', '\\\\')
        .replace('[', '\\[')
        .replace(']', '\\]')
        .replace(';', '\\;')
    )


def emit_xidoc(raw):
    a, b = raw.split(D)
    return _make_source(raw, f'[raw {_esc_xidoc(a)}{D}{_esc_xidoc(b)}]', 'xidoc66016')


def emit_commonmark(raw):
    a, b = raw.split(D)
    runs = re.findall(r'~+', raw)
    flen = max([3] + [len(r) for r in runs]) + 1
    fence = '~' * flen
    return _make_source(raw, f'{fence}raw\n{a}{D}{b}\n{fence}\n', 'commonmark66016')


def emit_texy(raw):
    a, b = raw.split(D)
    if '\\--' in raw:
        idx = 0
        tag = f'END{idx}'
        while f'\\--:{tag}' in raw:
            idx += 1
            tag = f'END{idx}'
        return _make_source(raw, f'/--raw:{tag}\n{a}{D}{b}\n\\--:{tag}\n', 'texy66016')
    return _make_source(raw, f'/--raw\n{a}{D}{b}\n\\--\n', 'texy66016')


def _sb_expr(s):
    if not s:
        return ''
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('"' + ''.join(buf).replace('"', '""') + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            parts.append(f'Text.GetCharacter({o})')
        else:
            buf.append(ch)
    flush()
    return ' + '.join(parts)


def emit_smallbasic(raw):
    a, b = raw.split(D)
    lines = []
    if a:
        lines.append(f'TextWindow.Write({_sb_expr(a)})')
    lines.append(f'TextWindow.Write("{D}")')
    if b:
        lines.append(f'TextWindow.Write({_sb_expr(b)})')
    return _make_source(raw, '\n'.join(lines) + '\n', 'smallbasic66016')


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
    'xidoc66016': (
        'Xidoc',
        'Adam Blazek consistent bracketed markup and macro language ([tag arg; ...], [def], [var], [if], [repeat], [raw]) / CPython WASI',
        'pldb.io/concepts/xidoc.html',
        emit_xidoc,
        [
            (
                '[section HTML; [p HTML is such an [it ugly] language! Each [code html; <tag>] has to be repeated twice.]]\n',
                '<section><h1>HTML</h1><p>HTML is such an <i>ugly</i> language! Each <code class="html">&lt;tag&gt;</code> has to be repeated twice.</p></section>\n',
            ),
            (
                '[def card; [b [arg 1]]: [arg 2]]'
                '[var n; 3]'
                '[if [eq [get n]; 3]; [card OK; [add [get n]; 39]]; [card NO; 0]]',
                '<b>OK</b>: 42',
            ),
            (
                '[list [repeat 3; [mul [index]; 10],]; [link https://xidoc.nim.town; Xidoc]]',
                '<ul><li>10,20,30,</li><li><a href="https://xidoc.nim.town">Xidoc</a></li></ul>',
            ),
            (
                emit_xidoc('a[b]c;d\\e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a[b]c;d\\e\nZ',
            ),
        ],
        [
            '[unknown_cmd hello]',
            '[p unclosed bracket',
        ],
    ),
    'commonmark66016': (
        'commonmark',
        'John MacFarlane CommonMark 0.31.2 Markdown specification (ATX/Setext headings, fences, lists, quotes, inline spans) / CPython WASI',
        'commonmark.org/',
        emit_commonmark,
        [
            (
                '# Title\n\nHello *em* and **strong** and `x < 1`.\n',
                '<h1>Title</h1>\n<p>Hello <em>em</em> and <strong>strong</strong> and <code>x &lt; 1</code>.</p>\n',
            ),
            (
                'Subheading\n----------\n\n> Quoted [link](https://commonmark.org/)\n\n- one\n- two\n',
                '<h2>Subheading</h2>\n<blockquote>\n<p>Quoted <a href="https://commonmark.org/">link</a></p>\n</blockquote>\n<ul>\n<li>one</li>\n<li>two</li>\n</ul>\n',
            ),
            (
                '```python\nprint(42)\n```\n\n---\n\n3. third\n4. fourth\n',
                '<pre><code class="language-python">print(42)\n</code></pre>\n<hr />\n<ol start="3">\n<li>third</li>\n<li>fourth</li>\n</ol>\n',
            ),
            (
                emit_commonmark('a*b`c~d\\e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a*b`c~d\\e\nZ',
            ),
        ],
        [
            '```python\nunclosed code fence\n',
            '   \n',
        ],
    ),
    'texy66016': (
        'Texy!',
        'David Grudl Texy! lightweight markup-to-XHTML language (underlined headings, "label":url, \'\'verbatim\'\', /--code, /--raw) / CPython WASI',
        'texy.info/',
        emit_texy,
        [
            (
                'Main Title\n==========\n\nText with **bold**, *italic* and "Texy":https://texy.info/.\n',
                '<h1>Main Title</h1>\n<p>Text with <strong>bold</strong>, <em>italic</em> and <a href="https://texy.info/">Texy</a>.</p>\n',
            ),
            (
                '### Level One\n\n* alpha\n* \'\'**literal**\'\'\n\n1) first\n2) second\n',
                '<h1>Level One</h1>\n<ul>\n<li>alpha</li>\n<li>**literal**</li>\n</ul>\n<ol>\n<li>first</li>\n<li>second</li>\n</ol>\n',
            ),
            (
                '/--code js\nlet x = 1 < 2;\n\\--\n> quote with ^^2^^ and --old--\n',
                '<pre><code class="language-js">let x = 1 &lt; 2;</code></pre>\n<blockquote><p>quote with <sup>2</sup> and <del>old</del></p></blockquote>\n',
            ),
            (
                emit_texy('a**b"c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a**b"c\\d\nZ',
            ),
        ],
        [
            '/--code\nunclosed texy block\n',
            '/--bogus\nhi\n\\--\n',
        ],
    ),
    'smallbasic66016': (
        'Microsoft Small Basic',
        'Microsoft structured educational BASIC (TextWindow.Write/WriteLine, For..EndFor, While..EndWhile, Sub..EndSub, Array/Math/Text) / CPython WASI',
        'pldb.io/concepts/microsoft-small-basic.html',
        emit_smallbasic,
        [
            (
                'sum = 0\n'
                'For i = 1 To 5 Step 1\n'
                '  sum = sum + i * 2\n'
                'EndFor\n'
                'TextWindow.WriteLine("sum=" + sum)\n',
                'sum=30\n',
            ),
            (
                'n = 5\n'
                'res = 1\n'
                'Fact()\n'
                'TextWindow.Write(res)\n'
                'Sub Fact\n'
                '  If n > 1 Then\n'
                '    res = res * n\n'
                '    n = n - 1\n'
                '    Fact()\n'
                '  EndIf\n'
                'EndSub\n',
                '120',
            ),
            (
                'Array.SetValue("arr", "k", "hi")\n'
                'v = Text.ConvertToUpperCase(Array.GetValue("arr", "k"))\n'
                'TextWindow.Write(Text.Append(v, Math.Power(2, 3)))\n',
                'HI8',
            ),
            (
                emit_smallbasic('a"b\\c\nd\t__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\tZ',
            ),
        ],
        [
            'If 1 = 1 Then\n  TextWindow.Write(1)\n',
            'x = 1 / 0\n',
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
        reg(k, 'python', ['-B', '/tools/exp66016a.py', k], tlist, ref)

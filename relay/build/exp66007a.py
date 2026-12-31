D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, rendered, key):
    s = Source(rendered)
    s.raw = raw
    s.k = key
    return s


def _split_marker(raw):
    if raw.count(D) != 1:
        raise ValueError(f'Template must contain {D!r} exactly once')
    return raw.split(D, 1)


def _c_esc(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _chunks(s, size=65536):
    return [s[i:i + size] for i in range(0, len(s), size)] if s else []


def emit_gambas(raw):
    left, right = _split_marker(raw)
    parts = []
    lc = _chunks(left)
    rc = _chunks(right)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'Print "{_c_esc(ch)}";\n')
        mid = f'Print "{_c_esc(lc[-1])}'
    else:
        mid = 'Print "'
    mid += D
    if rc:
        mid += f'{_c_esc(rc[0])}";\n'
        parts.append(mid)
        for ch in rc[1:]:
            parts.append(f'Print "{_c_esc(ch)}";\n')
    else:
        mid += '";\n'
        parts.append(mid)
    return _make_source(raw, ''.join(parts), 'gambas66007')


def emit_mustache(raw):
    left, right = _split_marker(raw)
    for o, c in (('@$', '$@'), ('<%', '%>'), ('<<', '>>'), ('[~', '~]')):
        if o not in raw and c not in raw:
            rendered = f'{{{{={o} {c}=}}}}' + left + D + right
            return _make_source(raw, rendered, 'mustache66007')
    raise ValueError('No safe Mustache delimiter found')


def emit_djot(raw):
    left, right = _split_marker(raw)
    fence = '`' * 6
    while fence in raw:
        fence += '`'
    if raw.endswith('\n'):
        rendered = f'{fence}=html\n{left}{D}{right}{fence}\n'
    else:
        rendered = f'{fence} {left}{D}{right} {fence}{{=html}}'
    return _make_source(raw, rendered, 'djot66007')


wrap = {
    'gambas66007': emit_gambas,
    'mustache66007': emit_mustache,
    'djot66007': emit_djot,
}

labels = {
    'gambas66007': ['Gambas', 'Benoit Minisini Linux OOP BASIC-family language & gbs3 runtime (Class/Sub/Function/Dim As/For Each/Select Case/Print) / CPython WASI'],
    'mustache66007': ['mustache', 'Logic-less template expansion language ({{tag}}, {{{raw}}}, {{#section}}, {{^inv}}, {{>partial}}, {{=O C=}}) / CPython WASI'],
    'djot66007': ['Djot', 'John MacFarlane light markup language (headings, _emph_, *strong*, links, lists, `=html` raw blocks) / CPython WASI'],
}

bad = {
    'gambas66007': [
        'Sub Broken()\n  Print "unterminated\nEnd Sub\n',
        'Print undeclared_gambas_var\n',
    ],
    'mustache66007': [
        '{{#open}}hello world',
        '{{#a}}hello{{/b}}',
    ],
    'djot66007': [
        '```=html\nunclosed raw block',
        '{#unclosed_attr\n',
    ],
}


def dyn(d, k=None):
    return d


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D, 1)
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
    res = f"import sys;sys.stdout.buffer.write(({expr}).encode('ascii'))\n"
    assert res.count(D) == 1
    return res


def register(reg):
    py = ['-B', '/tools/exp66007a.py']

    reg('gambas66007', 'python', py + ['gambas66007'], [
        (
            'Function Fact(n As Integer) As Integer\n'
            '  If n <= 1 Then Return 1\n'
            '  Return n * Fact(n - 1)\n'
            'End Function\n'
            'Public Sub Main()\n'
            '  Print "6!=" & CStr(Fact(6))\n'
            'End Sub\n',
            '6!=720\n',
        ),
        (
            'Dim xs As Integer[] = [2, 4, 6, 8]\n'
            'Dim s As Integer = 0\n'
            'Dim x As Integer\n'
            'For Each x In xs\n'
            '  s += x\n'
            'Next\n'
            'Select Case s\n'
            '  Case 10\n'
            '    Print "ten"\n'
            '  Case 20\n'
            '    Print "twenty"\n'
            '  Case Else\n'
            '    Print "other"\n'
            'End Select\n',
            'twenty\n',
        ),
        (
            'Class Counter\n'
            '  Public val As Integer = 0\n'
            '  Public Sub _new(start As Integer)\n'
            '    val = start\n'
            '  End Sub\n'
            '  Public Sub Inc(d As Integer)\n'
            '    val += d\n'
            '  End Sub\n'
            'End Class\n'
            'Dim c As Object = New Counter(10)\n'
            'c.Inc(5)\n'
            'Print c.val\n',
            '15\n',
        ),
    ], 'https://en.wikipedia.org/wiki/Gambas')

    reg('mustache66007', 'python', py + ['mustache66007'], [
        (
            '---\n'
            '{"name": "<World>", "items": ["a", "b"]}\n'
            '---\n'
            'Hi {{name}} {{{name}}}: {{#items}}[{{.}}]{{/items}}{{^empty}}!{{/empty}}\n',
            'Hi &lt;World&gt; <World>: [a][b]!\n',
        ),
        (
            '---\n'
            '{"user": {"id": 7}, "__partials__": {"row": "id={{id}}"}}\n'
            '---\n'
            '{{#user}}{{>row}}{{/user}}{{! comment }}\n',
            'id=7\n',
        ),
        (
            '---\n'
            '{"x": "ok"}\n'
            '---\n'
            '{{=<% %>=}}<%x%> {{literal}}\n',
            'ok {{literal}}\n',
        ),
    ], 'https://mustache.github.io/mustache.5.html')

    reg('djot66007', 'python', py + ['djot66007'], [
        (
            '# Title\n\n'
            'Hello _world_ and *bold* with `code`.\n',
            '<h1>Title</h1>\n<p>Hello <em>world</em> and <strong>bold</strong> with <code>code</code>.</p>\n',
        ),
        (
            '- one\n'
            '- two [site](https://example.com)\n',
            '<ul><li>one</li><li>two <a href="https://example.com">site</a></li></ul>\n',
        ),
        (
            '> quoted line\n\n'
            '---\n'
            '`<b>raw</b>`{=html}\n',
            '<blockquote><p>quoted line</p></blockquote>\n<hr>\n<p><b>raw</b></p>\n',
        ),
    ], 'https://djot.net/')

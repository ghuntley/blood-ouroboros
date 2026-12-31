"""Builder module for Wave 660 Lane 14a (exp66014a): 5 QuickJS-hosted languages."""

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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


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


def _esc_minilang(s):
    return _esc_cstr(s).replace('{', '\\{')


def emit_minilang(raw):
    left, right = raw.split(D)
    parts = [f'write("{_esc_minilang(c)}")\n' for c in _chunk(left)]
    parts.append(f'write("{D}")\n')
    parts.extend(f'write("{_esc_minilang(c)}")\n' for c in _chunk(right))
    return _make_source(raw, ''.join(parts), 'minilang66014')


def emit_scaml(raw):
    left, right = raw.split(D)
    parts = [f'!= "{_esc_cstr(c)}"\n' for c in _chunk(left)]
    parts.append(f'!= "{D}"\n')
    parts.extend(f'!= "{_esc_cstr(c)}"\n' for c in _chunk(right))
    return _make_source(raw, ''.join(parts), 'scaml66014')


def emit_zon(raw):
    left, right = raw.split(D)
    text = f'"{_esc_cstr(left)}{D}{_esc_cstr(right)}"\n'
    return _make_source(raw, text, 'zon66014')


def emit_ogdl(raw):
    left, right = raw.split(D)
    text = f'"{_esc_cstr(left)}{D}{_esc_cstr(right)}"\n'
    return _make_source(raw, text, 'ogdl66014')


def emit_strictyaml(raw):
    left, right = raw.split(D)
    text = f'"{_esc_cstr(left)}{D}{_esc_cstr(right)}"\n'
    return _make_source(raw, text, 'strictyaml66014')


wrap = {
    'minilang66014': emit_minilang,
    'scaml66014': emit_scaml,
    'zon66014': emit_zon,
    'ogdl66014': emit_ogdl,
    'strictyaml66014': emit_strictyaml,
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
    'minilang66014': (
        'Minilang',
        'Raja Mukherji dynamic functional/OO scripting language (fun/let/var/for..in/ranges/closures/string interpolation) / QuickJS',
        'https://minilang.readthedocs.io',
        [
            (
                ':> Recursive factorial and conditional\n'
                'fun fact(n)\n'
                '  if n <= 1 then ret 1 else ret n * fact(n - 1) end\n'
                'end\n'
                'println("fact(5)={fact(5)}")\n',
                'fact(5)=120\n',
            ),
            (
                ':< Range iteration and 1-based list methods >:\n'
                'var total := 0\n'
                'for i in 1..5 do\n'
                '  total := total + i * i\n'
                'next\n'
                'let xs := [10, 20, 30]\n'
                'println("sum={total},item={xs[2]},len={xs:length}")\n',
                'sum=55,item=20,len=3\n',
            ),
            (
                'fun make_adder(k)\n'
                '  ret fun(x) ret x + k end\n'
                'end\n'
                'let add7 := make_adder(7)\n'
                'let nums := [1, 2, 3, 4]\n'
                'let res := nums:filter(x => x > 1):map(add7)\n'
                'stdout:write(str(res), "\\n")\n',
                '[9, 10, 11]\n',
            ),
            (
                emit_minilang('a"b\\c{d}\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c{d}\ne\nZ',
            ),
        ],
        [
            'fun broken(x)\n  if x > 0 then print(x)\n',
            'let x := 10 / 0\n',
        ],
    ),
    'scaml66014': (
        'Scala Markup Language',
        'Scalate Scaml indentation-based HTML template language (%tag, #id, .class, - val/- for/- if, = / !=, #{expr}) / QuickJS',
        'https://scalate.github.io/scalate/documentation/scaml-reference.html',
        [
            (
                '!!! 5\n'
                '-# Silent Scaml comment\n'
                '- val title = "Hello & <Scaml>"\n'
                '%html\n'
                '  %body\n'
                '    #main.card\n'
                '      %h1= title\n',
                '<!DOCTYPE html>\n<html>\n<body>\n<div id="main" class="card">\n<h1>Hello &amp; &lt;Scaml&gt;</h1>\n</div>\n</body>\n</html>\n',
            ),
            (
                '- for (i <- 1 to 3)\n'
                '  - if (i % 2 == 1)\n'
                '    %li(data-idx=i) Item #{i * 10}\n'
                '  - else\n'
                '    %li(data-idx=i) Even\n',
                '<li data-idx="1">Item 10</li>\n<li data-idx="2">Even</li>\n<li data-idx="3">Item 30</li>\n',
            ),
            (
                '%p!= "<b>raw</b>"\n'
                '%br/\n',
                '<p><b>raw</b></p>\n<br />\n',
            ),
            (
                emit_scaml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '%div\n  %span= "unclosed\n',
            '- for (x <- 123)\n  %p= x\n',
        ],
    ),
    'zon66014': (
        'Zon',
        'Zig Object Notation (.zon): .{ .field = val } structs, .{ ... } tuples, .enum literals, \\\\ multiline strings, hex/bin/octal / QuickJS',
        'https://zon.dev',
        [
            (
                '// Package manifest\n'
                '.{\n'
                '  .name = .my_pkg,\n'
                '  .version = "0.1.0",\n'
                '  .dependencies = .{\n'
                '    .foo = .{ .hash = "1220abcd" },\n'
                '  },\n'
                '  .paths = .{ "build.zig", "src" },\n'
                '}\n',
                '{"name":".my_pkg","version":"0.1.0","dependencies":{"foo":{"hash":"1220abcd"}},"paths":["build.zig","src"]}\n',
            ),
            (
                '.{ 0xff, 0b1010, 0o755, 1_000, true, false, null }\n',
                '[255,10,493,1000,true,false,null]\n',
            ),
            (
                '.{\n'
                '  .note =\n'
                '    \\\\line one\n'
                '    \\\\line two\n'
                '  ,\n'
                '  .ch = \'A\',\n'
                '}\n',
                '{"note":"line one\\nline two","ch":65}\n',
            ),
            (
                emit_zon('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '.{ .a = 1, 2 }\n',
            '.{ .a = 1, .a = 2 }\n',
        ],
    ),
    'ogdl66014': (
        'Ordered graph data language',
        'OGDL indentation-based hierarchical/graph notation with inline chains, (...) grouping, comma reset and \\ block scalars / QuickJS',
        'http://ogdl.org/',
        [
            (
                '# Server configuration\n'
                'server\n'
                '  host localhost\n'
                '  port 8080\n',
                '["server",["host",["localhost"]],["port",["8080"]]]\n',
            ),
            (
                'routes (get /a, post /b)\n',
                '["routes",["get",["/a"]],["post",["/b"]]]\n',
            ),
            (
                'doc \\\n'
                '  alpha\n'
                '  beta\n',
                '["doc",["alpha\\nbeta"]]\n',
            ),
            (
                emit_ogdl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'routes (get /a, post /b\n',
            '   \n',
        ],
    ),
    'strictyaml66014': (
        'StrictYAML',
        'Type-safe restricted YAML subset preserving string scalars without implicit typing and rejecting anchors/tags/flow syntax / QuickJS',
        'https://hitchdev.com/strictyaml/',
        [
            (
                '# StrictYAML preserves numeric/bool-like scalars as strings\n'
                'service: api\n'
                'port: 8080\n'
                'enabled: yes\n'
                'hosts:\n'
                '  - alpha\n'
                '  - beta\n',
                '{"service":"api","port":"8080","enabled":"yes","hosts":["alpha","beta"]}\n',
            ),
            (
                'items:\n'
                '  - name: one\n'
                '    count: 1\n'
                '  - name: two\n'
                '    count: 2\n',
                '{"items":[{"name":"one","count":"1"},{"name":"two","count":"2"}]}\n',
            ),
            (
                'note: |\n'
                '  hello\n'
                '  world\n',
                '{"note":"hello\\nworld\\n"}\n',
            ),
            (
                emit_strictyaml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'a: &ref hello\nb: *ref\n',
            'flow: {a: 1}\n',
            'k: 1\nk: 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp66014a_{k}.js'], tests, ref)

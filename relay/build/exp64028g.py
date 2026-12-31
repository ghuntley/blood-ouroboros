D = '__INSERT_TABLE__'


class Source(str):
    pass


_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = dict(_JS_TRANS)


def emit(raw):
    escaped = raw.replace("'", "'\\''")
    t = Source(
        "version 1.0\n"
        "task emit_tbl {\n"
        "  command <<<\n"
        "    printf '%s' '" + escaped + "'\n"
        "  >>>\n"
        "  output {\n"
        "    File out = stdout()\n"
        "  }\n"
        "}\n"
        "workflow main {\n"
        "  call emit_tbl\n"
        "  output {\n"
        "    File out = emit_tbl.out\n"
        "  }\n"
        "}\n"
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "const d='"
        + D
        + "';std.out.puts('"
        + a.translate(_JS_TRANS)
        + mark
        + b.translate(_JS_TRANS)
        + "'.split('"
        + mark
        + "').join(d));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "d='"
        + D
        + "';print('"
        + a.translate(_PY_TRANS)
        + mark
        + b.translate(_PY_TRANS)
        + "'.replace('"
        + mark
        + "',d),end='')\n"
    )


labels = {
    'wdl64028': ['WDL', 'OpenWDL Workflow Description Language (version 1.0): workflow, task, command <<<...>>>, ~{...}, scatter, if, stdout(), read_string() / CPython WASI'],
}

wrap = {'wdl64028': emit}

bad = [
    'workflow no_version { }',
    'version 1.0\nworkflow w { call missing_task }',
    'version 1.0\ntask t { command <<< echo hi }',
]

_TESTS = [
    (
        'version 1.0\n'
        'task greet {\n'
        '  input { String who }\n'
        '  command <<<\n'
        '    echo "Hello, ~{who}!"\n'
        '  >>>\n'
        '  output { String msg = read_string(stdout()) }\n'
        '}\n'
        'workflow main {\n'
        '  call greet { input: who = "WDL" }\n'
        '  output { String res = greet.msg }\n'
        '}\n',
        'Hello, WDL!',
    ),
    (
        'version 1.0\n'
        'task sq {\n'
        '  input { Int x }\n'
        '  command <<<\n'
        '    printf \'%d\' ~{x * x}\n'
        '  >>>\n'
        '  output { String s = read_string(stdout()) }\n'
        '}\n'
        'workflow main {\n'
        '  Array[Int] nums = [2, 3, 4]\n'
        '  scatter (n in nums) {\n'
        '    call sq { input: x = n }\n'
        '  }\n'
        '  output { String joined = sep("-", sq.s) }\n'
        '}\n',
        '4-9-16',
    ),
    (
        'version 1.0\n'
        'task tag {\n'
        '  input { String label }\n'
        '  command <<<\n'
        '    echo -n "item:~{label}"\n'
        '  >>>\n'
        '  output { File f = stdout() }\n'
        '}\n'
        'workflow main {\n'
        '  Boolean flag = true\n'
        '  if (flag) {\n'
        '    call tag { input: label = "ok" }\n'
        '  }\n'
        '  output { File res = tag.f }\n'
        '}\n',
        'item:ok',
    ),
    (
        'version 1.0\n'
        'struct Info { String name Int count }\n'
        'workflow main {\n'
        '  Info item = Info { name: "cells", count: 7 }\n'
        '  output { String out = item.name + "=" + item.count }\n'
        '}\n',
        'cells=7',
    ),
]


def register(reg):
    reg(
        'wdl64028',
        'python',
        ['-B', '/tools/exp64028g.py', 'wdl64028'],
        _TESTS,
        'github.com/openwdl/wdl',
    )

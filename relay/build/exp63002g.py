# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_sh(s):
    return s.replace("'", "'\\''")


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        'Bootstrap: docker\n'
        'From: alpine:3.19\n\n'
        '%runscript\n'
        "    printf %s '" + _esc_sh(a) + D + _esc_sh(b) + "'\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'singularity63002': ['Singularity', 'Singularity / Apptainer container definition (.def) DSL / QuickJS'],
}

wrap = {
    'singularity63002': emit,
}

tests = [
    (
        'Bootstrap: docker\n'
        'From: ubuntu:22.04\n\n'
        '%environment\n'
        '    export APP_MODE=prod\n\n'
        '%runscript\n'
        '    echo "mode=$APP_MODE"\n',
        'mode=prod\n',
    ),
    (
        'Bootstrap: localimage\n'
        'From: base.sif\n\n'
        '%post\n'
        '    echo "v1" > /ver\n\n'
        '%test\n'
        '    test -f /ver\n\n'
        '%runscript\n'
        '    cat /ver\n',
        'v1\n',
    ),
    (
        'Bootstrap: docker\n'
        'From: python:3.12\n\n'
        '%runscript\n'
        '    expr 6 * 7\n',
        '42\n',
    ),
    (
        emit("sg'\t\n__INSERT_TABLE__\nok").replace(D, 'SIF'),
        "sg'\t\nSIF\nok",
    ),
]

bad = [
    'From: alpine:latest\n%runscript\n  echo hi\n',
    'Bootstrap: docker\nFrom: alpine:latest\n%test\n  test -f /missing\n%runscript\n  echo ok\n',
    'Bootstrap: docker\nFrom: alpine:latest\n%runscript\n  unknowncmd arg\n',
]


def register(reg):
    reg(
        'singularity63002',
        'qjs',
        ['--std', '--script', '/tools/exp63002a_singularity.js'],
        tests,
        'https://apptainer.org/docs/user/main/definition_files.html',
    )

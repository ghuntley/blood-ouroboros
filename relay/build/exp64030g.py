import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'namespace Emit;\n'
        f'class Main {{\n'
        f'  public function main() -> void {{\n'
        f'    echo {_qstr(pre)}, "{D}", {_qstr(post)};\n'
        f'  }}\n'
        f'}}\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'zephir64030': emit}
labels = {
    'zephir64030': [
        'Zephir',
        'Zephir typed PHP-extension language (namespace/class/let/->/echo) / Python WASM',
    ]
}
tests = [
    (
        'namespace Demo;\n'
        'class Calc {\n'
        '  public function sumRange(int n) -> int {\n'
        '    var i, s;\n'
        '    let s = 0;\n'
        '    for i in range(1, n) {\n'
        '      let s += i;\n'
        '    }\n'
        '    return s;\n'
        '  }\n'
        '}\n'
        'class Main {\n'
        '  public function main() -> void {\n'
        '    var c;\n'
        '    let c = new Calc();\n'
        '    echo "SUM=" . c->sumRange(6);\n'
        '  }\n'
        '}\n',
        'SUM=21',
    ),
    (
        'namespace Test;\n'
        'class Hello {\n'
        '  public function say() -> void {\n'
        '    echo "Hello Zephir!";\n'
        '  }\n'
        '}\n',
        'Hello Zephir!',
    ),
    (
        'namespace App;\n'
        'class Main {\n'
        '  public function main() -> void {\n'
        '    var xs;\n'
        '    let xs = [10, 20, 30];\n'
        '    if count(xs) == 3 {\n'
        '      echo xs[1] + xs[2];\n'
        '    } else {\n'
        '      echo 0;\n'
        '    }\n'
        '  }\n'
        '}\n',
        '50',
    ),
    (emit('zephir:' + D).replace(D, 'ok'), 'zephir:ok'),
]
bad = {
    'zephir64030': [
        'class MissingNamespace {}\n',
        'namespace B; class Main { public function main() -> void { let x += 1; } }\n',
        'namespace B; class Main { public function main() -> void { echo 1 / 0; } }\n',
    ]
}


def register(reg):
    reg(
        'zephir64030',
        'python',
        ['-B', '/tools/exp64030g.py', 'zephir64030'],
        tests,
        'zephir-lang.com',
    )

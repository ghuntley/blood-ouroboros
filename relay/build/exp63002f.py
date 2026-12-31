# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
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
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = 'CREATE (:Out { v: "' + _esc(a) + '" + "' + D + '" + "' + _esc(b) + '" }) RETURN v;\n'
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
    'snql63002': [
        'SNQL: A Social Network Query and Transformation Language',
        'SNQL graph query and transformation language / Python',
    ],
}

wrap = {
    'snql63002': emit,
}

tests = [
    (
        'NODE (u1:User {name: "Ada", age: 30});\n'
        'NODE (u2:User {name: "Lin", age: 25});\n'
        'NODE (u3:User {name: "Zoe", age: 19});\n'
        'EDGE u1-[:FOLLOWS]->u2;\n'
        'EDGE u1-[:MENTIONS]->u3;\n'
        'MATCH (a:User)-[:FOLLOWS]->(b:User) WHERE a.age >= 20 RETURN a.name, b.name;\n',
        'Ada Lin\n',
    ),
    (
        'NODE (p1:Post {score: 7});\n'
        'NODE (p2:Post {score: 12});\n'
        'MATCH (p:Post) WHERE p.score > 10 RETURN p.score * 2;\n',
        '24\n',
    ),
    (
        'CREATE (:Msg { text: "snql:" + "ok" }) RETURN text;\n',
        'snql:ok',
    ),
    (
        emit('sn\t"\n__INSERT_TABLE__\nok').replace(D, 'SNQ'),
        'sn\t"\nSNQ\nok',
    ),
]

bad = [
    'NODE (a:User);\n',
    'EDGE nope-[:KNOWS]->u2;\n',
    'MATCH (a:User) RETURN;\n',
]


def register(reg):
    reg(
        'snql63002',
        'python',
        ['-B', '/tools/exp63002a.py', 'snql63002'],
        tests,
        'https://pldb.io/concepts/snql.html',
    )

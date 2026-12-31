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
    code = (
        '@prefix ex: <http://example.org/> .\n'
        '@prefix sh: <http://www.w3.org/ns/shacl#> .\n'
        'ex:S a sh:NodeShape ;\n'
        '  sh:targetNode ex:n ;\n'
        '  sh:property [ sh:path ex:p ; sh:minCount 1 ; sh:message "' + _esc(a) + '", "' + D + '", "' + _esc(b) + '" ] .\n'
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
    'shacl63002': ['SHACL', 'W3C Shapes Constraint Language Turtle validator / Python'],
}

wrap = {
    'shacl63002': emit,
}

tests = [
    (
        '@prefix ex: <http://example.org/> .\n'
        '@prefix sh: <http://www.w3.org/ns/shacl#> .\n'
        '@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n'
        'ex:PersonShape a sh:NodeShape ;\n'
        '  sh:targetClass ex:Person ;\n'
        '  sh:property [ sh:path ex:name ; sh:minCount 1 ; sh:datatype xsd:string ] ;\n'
        '  sh:property [ sh:path ex:age ; sh:minInclusive 0 ; sh:maxInclusive 150 ] .\n'
        'ex:alice a ex:Person ; ex:name "Alice" ; ex:age 30 .\n',
        'sh:conforms true\n',
    ),
    (
        '@prefix ex: <http://example.org/> .\n'
        '@prefix sh: <http://www.w3.org/ns/shacl#> .\n'
        'ex:ItemShape a sh:NodeShape ;\n'
        '  sh:targetClass ex:Item ;\n'
        '  sh:property [ sh:path ex:code ; sh:pattern "^[A-Z]{3}$" ; sh:message "BAD_CODE\\n" ] .\n'
        'ex:x1 a ex:Item ; ex:code "12" .\n',
        'BAD_CODE\n',
    ),
    (
        '@prefix ex: <http://example.org/> .\n'
        '@prefix sh: <http://www.w3.org/ns/shacl#> .\n'
        'ex:CapShape a sh:NodeShape ;\n'
        '  sh:targetNode ex:box ;\n'
        '  sh:property [ sh:path ex:tag ; sh:maxCount 1 ; sh:message "TOO_MANY\\n" ] .\n'
        'ex:box ex:tag "a", "b" .\n',
        'TOO_MANY\n',
    ),
    (
        emit('sh\t"\n__INSERT_TABLE__\nok').replace(D, 'RDF'),
        'sh\t"\nRDF\nok',
    ),
]

bad = [
    '@prefix ex: <http://example.org/> .\nex:a ex:b ex:c .\n',
    'ex:S a <unclosed .\n',
    '@prefix ex: <http://example.org/> .\nex:S a sh:NodeShape ; sh:property [ sh:minCount 1 ] .\n',
]


def register(reg):
    reg('shacl63002', 'python', ['-B', '/tools/exp63002a.py', 'shacl63002'], tests, 'https://www.w3.org/TR/shacl/')

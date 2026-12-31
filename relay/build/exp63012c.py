import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('"')] = r'\"'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source(
        'TRANSFORMATION Relay : src -> tgt;\n'
        'RULE Emit\n  MAKE m : Out\n  SET m.text = "' + body + '";\n'
        'EMIT Out.text;\n'
    )
    t.raw = raw
    return t

def py_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"

def js_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"

labels = {
    'tefkat63012': ['Tefkat', 'DSTC declarative model transformation with tracking extents / CPython WASI']
}

wrap = {'tefkat63012': emit}

bad = {
    'tefkat63012': 'TRANSFORMATION Bad : s -> t;\nRULE R MAKE x : T SET x.v = missing;\nEMIT T;\n'
}

_tests = [
    (
        'TRANSFORMATION Class2Rel : cls -> rel, trk;\nCLASS ClassToTable { sourceClass : Class; targetTable : Table; }\nSOURCE c1 : Class { name = "User" };\nSOURCE a1 : Attribute { name = "id", owner = c1 };\nRULE MapClass FORALL Class c MAKE t : Table SET t.name = c.name LINKING ClassToTable { sourceClass = c, targetTable = t };\nRULE MapAttr FORALL Class c, Attribute a, a.owner = c, ClassToTable { sourceClass = c, targetTable = t } MAKE col : Column SET col.name = a.name, col.table = t;\nEMIT Column;\n',
        'Column(name=id, table=Table(User))\n',
    ),
    (
        'TRANSFORMATION Filter : s -> t;\nSOURCE p1 : Person { name = "Ada", age = 36 };\nSOURCE p2 : Person { name = "Bob", age = 15 };\nRULE Adult FORALL Person p WHERE p.age >= 18 MAKE a : Out SET a.name = p.name;\nEMIT Out;\n',
        'Out(name=Ada)\n',
    ),
    (
        'TRANSFORMATION Rename : s -> t;\nSOURCE n1 : Node { label = "core" };\nRULE Tag FORALL Node n MAKE o : Label SET o.text = "tag:" + n.label;\nEMIT Label.text;\n',
        'tag:core',
    ),
    (
        'TRANSFORMATION Chain : s -> t, tr;\nCLASS Link { src : A; mid : B; }\nSOURCE x : A { v = 10 };\nRULE Step1 FORALL A a MAKE b : B SET b.v = a.v * 2 LINKING Link { src = a, mid = b };\nRULE Step2 FORALL Link { src = a, mid = b } MAKE c : C SET c.v = b.v + 5;\nEMIT C;\n',
        'C(v=25)\n',
    ),
]

def register(reg):
    reg('tefkat63012', 'python', ['-B', '/tools/exp63012c.py', 'tefkat63012'], _tests, 'en.wikipedia.org/wiki/Tefkat')

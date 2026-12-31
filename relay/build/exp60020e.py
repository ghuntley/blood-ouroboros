import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('<')] = r'\<'
_ESC_MAP[ord('>')] = r'\>'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '<' not in s and '>' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source(
        'module Relay\nexports\n  sorts Main\n  context-free start-symbols Main\n'
        '  context-free syntax\n    Main.Emit = <' + body + '>\nrender Emit()\n'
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
    'sdf60020': ['SDF', 'Syntax Definition Formalism SDF2/SDF3 grammar parser and template renderer / CPython WASI']
}

wrap = {'sdf60020': emit}

bad = {
    'sdf60020': 'module Bad\nexports\n  sorts B\n  lexical syntax\n    [\\ ]+ -> LAYOUT\n  context-free start-symbols B\n  context-free syntax\n    "true" -> B {cons("T")}\nparse "false"\n'
}

_tests = [
    (
        'module Expr\nexports\n  sorts Exp\n  lexical syntax\n    [0-9]+ -> INT\n    [\\ \\t\\n]+ -> LAYOUT\n  context-free start-symbols Exp\n  context-free syntax\n    INT -> Exp {cons("Num")}\n    Exp "+" Exp -> Exp {left, cons("Add")}\n    "(" Exp ")" -> Exp {bracket}\nparse "1 + 2 + 3"\n',
        'Add(Add(Num(1),Num(2)),Num(3))\n',
    ),
    (
        'module Pow\nexports\n  sorts Exp\n  lexical syntax\n    [a-z]+ -> ID\n    [\\ \\t\\n]+ -> LAYOUT\n  context-free start-symbols Exp\n  context-free syntax\n    ID -> Exp {cons("Var")}\n    Exp "^" Exp -> Exp {right, cons("Pow")}\n    "(" Exp ")" -> Exp {bracket}\nparse "a ^ b ^ (c)"\n',
        'Pow(Var(a),Pow(Var(b),Var(c)))\n',
    ),
    (
        'module Lists\nexports\n  sorts ArgList\n  lexical syntax\n    [a-z]+ -> ID\n    [\\ \\t\\n]+ -> LAYOUT\n  context-free start-symbols ArgList\n  context-free syntax\n    {ID ","}+ -> ArgList {cons("Args")}\nparse "x, y, z"\n',
        'Args([x,y,z])\n',
    ),
    (
        'module MiniC\nexports\n  sorts Stmt Exp\n  context-free syntax\n    Stmt.If = <\n      if (<Exp>) {\n        <Stmt>\n      }\n    >\n    Stmt.Ret = <return <Exp>;>\n    Exp.Id = <<ID>>\nrender If(Id("ok"), Ret(Id("x")))\n',
        'if (ok) {\n  return x;\n}',
    ),
]

def register(reg):
    reg('sdf60020', 'python', ['-B', '/tools/exp60020e.py', 'sdf60020'], _tests, 'en.wikipedia.org/wiki/Syntax_Definition_Formalism')

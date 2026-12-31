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
    t = Source('transaction Main() =\n  write("' + body + '")\nend;\n')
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
    'progres60020': ['PROGRES', 'Andy Schurr RWTH Aachen programmed graph rewriting systems / CPython WASI']
}

wrap = {'progres60020': emit}

bad = {
    'progres60020': 'graph schema S is\n  node type A end;\nend;\nproduction NeedA() lhs node x: A; end;\ntransaction Main() = NeedA() end;\n'
}

_tests = [
    (
        'graph schema S is\n  node class Item attributes label: string := ""; end;\n  node type Task : Item attributes done: integer := 0; end;\n  edge type next : Task -> Task;\nend;\nproduction MakeTask(lbl: string, out t: Task)\n  rhs node t: Task [label := lbl, done := 0]; end;\nproduction MarkDone()\n  lhs node t: Task [t.done == 0];\n  rhs node t: Task [done := 1]; end;\ntransaction Main() =\n  use a: Task, b: Task do\n    MakeTask("T1", out a) & MakeTask("T2", out b) & loop MarkDone() end & writeln(a.label, ":", a.done, ",", b.label, ":", b.done)\n  end\nend;\n',
        'T1:1,T2:1\n',
    ),
    (
        'graph schema G is\n  node type N attributes v: integer := 0; end;\n  edge type link : N -> N;\nend;\nproduction Spawn(x: integer, out n: N)\n  rhs node n: N [v := x]; end;\nproduction MustFail()\n  lhs node n: N [n.v == 99];\n  rhs end;\ntransaction Main() =\n  use x: N do\n    ((Spawn(10, out x) & MustFail()) or (Spawn(42, out x))) & writeln(x.v)\n  end\nend;\n',
        '42\n',
    ),
    (
        'graph schema G is\n  node type N attributes name: string := ""; end;\n  edge type to : N -> N;\nend;\nproduction NewNode(s: string, out n: N) rhs node n: N [name := s]; end;\nproduction Link(a: N, b: N) lhs node a: N; node b: N; not edge a -> to -> b; rhs edge a -> to -> b; end;\nproduction Step(a: N, out b: N) lhs node a: N; node b: N; edge a -> to -> b; rhs b := b; end;\ntransaction Main() =\n  use a: N, b: N, c: N, cur: N do\n    NewNode("A", out a) & NewNode("B", out b) & NewNode("C", out c) & Link(a, b) & Link(b, c) & Step(a, out cur) & Step(cur, out cur) & write(cur.name)\n  end\nend;\n',
        'C',
    ),
    (
        'graph schema W is\n  node type Cell attributes val: integer := 1; end;\nend;\nproduction Add(out c: Cell) rhs node c: Cell [val := 7]; end;\ntransaction Main() =\n  use x: Cell do\n    choose Add(out x) & fail else write("fallback") end\n  end\nend;\n',
        'fallback',
    ),
]

def register(reg):
    reg('progres60020', 'python', ['-B', '/tools/exp60020d.py', 'progres60020'], _tests, 'pldb.io/concepts/progres.html')

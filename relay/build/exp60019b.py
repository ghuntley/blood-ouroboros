import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_procol(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'Obj Main();\nActions.\n  Init = {{\n    write("{_c_esc(a)}{D}{_c_esc(b)}");\n  }}\nEndobj Main;\n'
    s = Source(code)
    s.raw = raw
    s.k = 'procol60019'
    return s


def emit_scriptx(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'write("{_c_esc(a)}{D}{_c_esc(b)}");\n'
    s = Source(code)
    s.raw = raw
    s.k = 'scriptx60019'
    return s


def emit_durra(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'task Main\n  behavior\n    timing\n      print("{_c_esc(a)}{D}{_c_esc(b)}");\nend Main;\n'
    s = Source(code)
    s.raw = raw
    s.k = 'durra60019'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'procol60019': ['PROCOL', 'Protocol-constrained concurrent object language with NFA protocol enforcement / QuickJS'],
    'scriptx60019': ['ScriptX', 'Kaleida Labs multimedia OOP language with multimethod dispatch / QuickJS'],
    'durra60019': ['Durra', 'CMU SEI task-level description language with MasterTask queue execution / QuickJS'],
}

wrap = {
    'procol60019': emit_procol,
    'scriptx60019': emit_scriptx,
    'durra60019': emit_durra,
}

tests = {
    'procol60019': [
        (
            'Obj Buffer();\n'
            '  Declare int slot = 0, full = 0;\n'
            '  Protocol ( creator -> Put { full == 0 } ; creator -> Get { full == 1 } )* ;\n'
            '  Actions.\n'
            '    Put(int x) = { slot = x; full = 1; }\n'
            '    Get() = { full = 0; return slot; }\n'
            'Endobj Buffer;\n'
            'Obj Main();\n'
            '  Declare object Buffer b, int v;\n'
            '  Actions.\n'
            '    Init = {\n'
            '      b = New Buffer();\n'
            '      send b.Put(21);\n'
            '      v = b.Get();\n'
            '      send b.Put(v * 2);\n'
            '      printf("%d\\n", b.Get());\n'
            '    }\n'
            'Endobj Main;\n',
            '42\n',
        ),
        (
            'Obj Accum(int init);\n'
            '  Declare int total;\n'
            '  Protocol Init ; ( Add )* ; Read ;\n'
            '  Actions.\n'
            '    Init() = { total = init; }\n'
            '    Add(int n) = { total = total + n; }\n'
            '    Read() = { return total; }\n'
            'Endobj Accum;\n'
            'Obj Main();\n'
            '  Declare object Accum a, int i;\n'
            '  Actions.\n'
            '    Init = {\n'
            '      a = New Accum(10);\n'
            '      send a.Init();\n'
            '      i = 1;\n'
            '      while (i <= 4) {\n'
            '        send a.Add(i * i);\n'
            '        i = i + 1;\n'
            '      }\n'
            '      write(a.Read());\n'
            '    }\n'
            'Endobj Main;\n',
            '40',
        ),
        (
            'Obj Printer();\n'
            '  Protocol ( Emit )* ;\n'
            '  Actions.\n'
            '    Emit(string s) = { printf("[%s]", s); }\n'
            'Endobj Printer;\n'
            'Obj Main();\n'
            '  Declare object Printer p;\n'
            '  Actions.\n'
            '    Init = {\n'
            '      p = New Printer();\n'
            '      send p.Emit("A");\n'
            '      send p.Emit("B");\n'
            '    }\n'
            'Endobj Main;\n',
            '[A][B]',
        ),
        (
            emit_procol('P1\n"__INSERT_TABLE__"\\P2\n').replace(D, '7cX'),
            'P1\n"7cX"\\P2\n',
        ),
    ],
    'scriptx60019': [
        (
            'class Shape (\n'
            '  property scale := 1;\n'
            ')\n'
            'class Rect inherits Shape (\n'
            '  property w := 0;\n'
            '  property h := 0;\n'
            ')\n'
            'method area self {class Shape} -> ( return (self.scale) )\n'
            'method area self {class Rect} -> ( return (self.w * self.h * self.scale) )\n'
            'local r := new Rect;\n'
            'r.w := 6;\n'
            'r.h := 7;\n'
            'writeln(area(r));\n',
            '42\n',
        ),
        (
            'class Point ( property x := 0; property y := 0; )\n'
            'method move self {class Point} dx dy -> (\n'
            '  local nx := self.x + dx;\n'
            '  local ny := self.y + dy;\n'
            '  self.x := nx;\n'
            '  self.y := ny;\n'
            '  return (nx + ny)\n'
            ')\n'
            'local p := new Point;\n'
            'local i := 0;\n'
            'repeat while (i < 3) do (\n'
            '  (move p 2 3);\n'
            '  i := i + 1;\n'
            ')\n'
            'if (p.x == 6) then ( write(p.x + ":" + p.y) ) else ( write("err") )\n',
            '6:9',
        ),
        (
            'method fib n -> (\n'
            '  if (n <= 1) then ( return (n) )\n'
            '  else ( return (fib(n - 1) + fib(n - 2)) )\n'
            ')\n'
            'write("f8=" + fib(8));\n',
            'f8=21',
        ),
        (
            emit_scriptx('S1\n"__INSERT_TABLE__"\tS2\n').replace(D, 'e1X'),
            'S1\n"e1X"\tS2\n',
        ),
    ],
    'durra60019': [
        (
            'task Producer\n'
            '  ports\n'
            '    out1: out integer;\n'
            '  attributes\n'
            '    limit = 4;\n'
            '  behavior\n'
            '    requires limit > 0;\n'
            '    timing\n'
            '      i := 1;\n'
            '      while (i <= limit) (\n'
            '        send(out1, i * 10);\n'
            '        i := i + 1;\n'
            '      )\n'
            'end Producer;\n'
            'task Consumer\n'
            '  ports\n'
            '    in1: in integer;\n'
            '  behavior\n'
            '    timing\n'
            '      sum := 0;\n'
            '      loop 4 (\n'
            '        receive(in1, v);\n'
            '        sum := sum + v;\n'
            '      )\n'
            '      println(sum);\n'
            'end Consumer;\n'
            'task Main\n'
            '  structure\n'
            '    process-declarations\n'
            '      p: task Producer;\n'
            '      c: task Consumer;\n'
            '    queue-declarations\n'
            '      q: queue(2) of integer;\n'
            '    bind-declarations\n'
            '      p.out1 -> q -> c.in1;\n'
            'end Main;\n',
            '100\n',
        ),
        (
            'task Src\n'
            '  ports out1: out integer;\n'
            '  behavior timing\n'
            '    send(out1, 3); send(out1, 5); send(out1, 7);\n'
            'end Src;\n'
            'task Doubler\n'
            '  ports in1: in integer; out1: out integer;\n'
            '  behavior timing\n'
            '    loop 3 ( receive(in1, x); send(out1, x * 2); )\n'
            'end Doubler;\n'
            'task Sink\n'
            '  ports in1: in integer;\n'
            '  behavior timing\n'
            '    loop 3 ( receive(in1, y); print("[", y, "]"); )\n'
            'end Sink;\n'
            'task Main\n'
            '  structure\n'
            '    process-declarations\n'
            '      s: task Src; d: task Doubler; k: task Sink;\n'
            '    queue-declarations\n'
            '      q1: queue(4) of integer; q2: queue(4) of integer;\n'
            '    bind-declarations\n'
            '      s.out1 -> q1 -> d.in1;\n'
            '      d.out1 -> q2 -> k.in1;\n'
            'end Main;\n',
            '[6][10][14]',
        ),
        (
            'task Main\n'
            '  attributes\n'
            '    n = 5;\n'
            '  behavior\n'
            '    requires n >= 1;\n'
            '    timing\n'
            '      acc := 1; k := 1;\n'
            '      while (k <= n) ( acc := acc * k; k := k + 1; )\n'
            '      print("fact=", acc);\n'
            '    ensures acc = 120;\n'
            'end Main;\n',
            'fact=120',
        ),
        (
            emit_durra('D1\n"__INSERT_TABLE__"\\D2\n').replace(D, '9aX'),
            'D1\n"9aX"\\D2\n',
        ),
    ],
}

bad = {
    'procol60019': (
        'Obj Buf(); Protocol Put ; Get ; Actions. Put() = {} Get() = {} Endobj Buf;\n'
        'Obj Main(); Declare object Buf b; Actions. Init = { b = New Buf(); send b.Get(); } Endobj Main;\n'
    ),  # protocol violation
    'scriptx60019': 'local x := ;',  # syntax error
    'durra60019': 'task Main attributes n = 0; behavior requires n > 0; timing print(n); end Main;\n',  # requires contract failure
}

refs = {
    'procol60019': 'dl.acm.org/doi/10.1145/74877.74888',
    'scriptx60019': 'en.wikipedia.org/wiki/ScriptX',
    'durra60019': 'pldb.io/concepts/durra.html',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp60019b_{k}.js'], tests[k], refs[k])

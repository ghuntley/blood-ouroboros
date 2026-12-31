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


def emit_simpp(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'int main() {{\n  write("{_c_esc(a)}{D}{_c_esc(b)}");\n}}\n')
    s.raw = raw; s.k = 'simpp63019'
    return s


def emit_valid(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'write("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'valid63019'
    return s


def emit_wesl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'wesl63019'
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
    'simpp63019': ['Sim++', 'Jade Simulations discrete-event simulation C++ language / QuickJS'],
    'valid63019': ['Valid', 'Amamiya et al. NTT dataflow functional language with where-blocks / QuickJS'],
    'wesl63019': ['WESL', 'WebGPU Extended Shading Language with modules, imports and @if / QuickJS'],
}

wrap = {
    'simpp63019': emit_simpp,
    'valid63019': emit_valid,
    'wesl63019': emit_wesl,
}

tests = {
    'simpp63019': [
        (
            'class Server : public Entity {\n'
            'public:\n'
            '  virtual void body() {\n'
            '    Message* m = wait();\n'
            '    hold(2.5);\n'
            '    printf("t=%.1f val=%d\\n", sim_time(), m->value());\n'
            '  }\n'
            '};\n'
            'class Sender : public Entity {\n'
            '  Entity* srv;\n'
            'public:\n'
            '  Sender(Entity* s) { srv = s; }\n'
            '  virtual void body() {\n'
            '    hold(1.5);\n'
            '    send(new Message(42), srv);\n'
            '  }\n'
            '};\n'
            'int main() {\n'
            '  SimInit();\n'
            '  Server* s = new Server();\n'
            '  Sender* c = new Sender(s);\n'
            '  SimRun();\n'
            '  SimEnd();\n'
            '}\n',
            't=4.0 val=42\n',
        ),
        (
            'class Ticker : public Entity {\n'
            '  int n;\n'
            'public:\n'
            '  Ticker(int k) { n = k; }\n'
            '  virtual void body() {\n'
            '    for (int i = 1; i <= n; i++) {\n'
            '      hold(1.0);\n'
            '      cout << i << "@" << sim_time() << ";";\n'
            '    }\n'
            '  }\n'
            '};\n'
            'int main() {\n'
            '  SimInit();\n'
            '  Ticker* t = new Ticker(3);\n'
            '  SimRun();\n'
            '}\n',
            '1@1;2@2;3@3;',
        ),
        (
            'int main() { write("SIM-OK"); }\n',
            'SIM-OK',
        ),
        (
            emit_simpp('SM1\n"__INSERT_TABLE__"\tSM2\n').replace(D, 'e5X'),
            'SM1\n"e5X"\tSM2\n',
        ),
    ],
    'valid63019': [
        (
            'function quad_solve(a, b)\n'
            'where\n'
            '  total = sq_sum + prod;\n'
            '  sq_sum = a2 + b2;\n'
            '  prod = a * b;\n'
            '  a2 = a * a;\n'
            '  b2 = b * b;\n'
            'return total;\n'
            'writeln(quad_solve(3, 4));\n',
            '37\n',
        ),
        (
            'function fib(n)\n'
            'where\n'
            '  res = if n <= 1 then n else fib(n - 1) + fib(n - 2);\n'
            'return res;\n'
            'write("f8=", fib(8));\n',
            'f8=21',
        ),
        (
            'function pipe(xs)\n'
            'where\n'
            '  ys = cons(10, xs);\n'
            '  s = sum(ys);\n'
            'return s;\n'
            'write(pipe([1, 2, 3]));\n',
            '16',
        ),
        (
            emit_valid('VL1\n"__INSERT_TABLE__"\\VL2\n').replace(D, 'f4X'),
            'VL1\n"f4X"\\VL2\n',
        ),
    ],
    'wesl63019': [
        (
            'const SCALE_TWO = true;\n'
            'module geom::sphere {\n'
            '  fn radius() -> f32 { return 3.0; }\n'
            '  fn area(r: f32) -> f32 { return r * r; }\n'
            '}\n'
            'import geom::sphere::{ radius, area };\n'
            '@if(SCALE_TWO) fn scale() -> f32 { return 2.0; }\n'
            '@compute @workgroup_size(64)\n'
            'fn main(@builtin(global_invocation_id) id: vec3u) {\n'
            '  let r = radius();\n'
            '  let v = vec2f(area(r), scale());\n'
            '  println(dot(v, vec2f(1.0, 5.0)));\n'
            '}\n',
            '19\n',
        ),
        (
            'module math::vec {\n'
            '  fn mix2(a: vec2f, b: vec2f) -> vec2f { return a + b * 2.0; }\n'
            '}\n'
            'import math::vec::mix2;\n'
            'let out = mix2(vec2f(1.0, 2.0), vec2f(3.0, 4.0));\n'
            'print(out);\n',
            'vec2(7.00,10.00)',
        ),
        (
            'var acc: i32 = 0;\n'
            'for (var i: i32 = 1; i <= 4; i++) { acc += i * i; }\n'
            'print("acc=", acc);\n',
            'acc=30',
        ),
        (
            emit_wesl('WS1\n"__INSERT_TABLE__"\tWS2\n').replace(D, 'g3X'),
            'WS1\n"g3X"\tWS2\n',
        ),
    ],
}

bad = {
    'simpp63019': 'int main() { hold(1.0); }',  # hold() outside Entity
    'valid63019': 'function cyc() where a = b + 1; b = a + 1; return a; writeln(cyc());',  # cyclic dataflow dependency
    'wesl63019': 'import missing::pkg::fn_name; print(1);',  # missing module import
}

refs = {
    'simpp63019': 'pldb.io/concepts/simpp.html',
    'valid63019': 'dl.acm.org/doi/10.1145/800046.801655',
    'wesl63019': 'wesl-lang.dev/spec/',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp63019b_{k}.js'], tests[k], refs[k])

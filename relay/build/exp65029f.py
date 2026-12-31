import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_rebeca_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'      putchar({ord(part)});')
        else:
            out.append(f'      print("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_rebeca_prints(a) + [f'      print("{D}");'] + _encode_rebeca_prints(b)
    t = Source(
        'reactiveclass Emitter(1) {\n'
        '  Emitter() {\n' + '\n'.join(body) + '\n  }\n}\n'
        'main {\n  Emitter e():();\n}\n'
    )
    t.raw = raw
    return t


def _split_for_wrap(t):
    assert t.count(D) == 1
    a, b = t.split(D)
    i = 0
    while f'@@T{i}@@' in a or f'@@T{i}@@' in b:
        i += 1
    tag = f'@@T{i}@@'
    return tag, json.dumps(a + tag + b, ensure_ascii=True)


def js_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'std.out.puts({lit}.split({json.dumps(tag)}).join("{D}"));\n'


def py_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'print({lit}.replace({json.dumps(tag)}, "{D}"), end="")\n'


labels = {
    'rebeca65029': ['Rebeca Modeling Language', 'Actor-based reactive object modeling language with reactiveclass, knownrebecs and msgsrv queues / Python'],
}

wrap = {'rebeca65029': emit}

bad = [
    b'reactiveclass NoMain(1) { NoMain() {} }\n',
    b'reactiveclass A(1) { A() { println(missing_var); } }\nmain { A a():(); }\n',
    b'main { MissingClass x():(); }\n',
]

_TESTS = [
    (
        b'reactiveclass Ping(2) {\n'
        b'  knownrebecs { Pong p; }\n'
        b'  statevars { int count; }\n'
        b'  Ping() { count = 0; self.go(); }\n'
        b'  msgsrv go() {\n'
        b'    if (count < 2) {\n'
        b'      count = count + 1;\n'
        b'      println("ping:" + count);\n'
        b'      p.reply(count);\n'
        b'    }\n'
        b'  }\n'
        b'  msgsrv ack(int n) { self.go(); }\n'
        b'}\n'
        b'reactiveclass Pong(2) {\n'
        b'  knownrebecs { Ping q; }\n'
        b'  msgsrv reply(int n) {\n'
        b'    println("pong:" + n);\n'
        b'    q.ack(n);\n'
        b'  }\n'
        b'}\n'
        b'main {\n'
        b'  Ping ping(pong):();\n'
        b'  Pong pong(ping):();\n'
        b'}\n',
        b'ping:1\npong:1\nping:2\npong:2\n',
    ),
    (
        b'reactiveclass Worker(3) {\n'
        b'  statevars { int total; }\n'
        b'  Worker(int init) {\n'
        b'    total = init;\n'
        b'    for (int i = 1; i <= 4; i++) { total = total + i; }\n'
        b'    println(total);\n'
        b'  }\n'
        b'}\n'
        b'main { Worker w():(10); }\n',
        b'20\n',
    ),
    (
        b'reactiveclass Gate(2) {\n'
        b'  knownrebecs { Gate next; }\n'
        b'  statevars { int v; }\n'
        b'  Gate(int x) { v = x; }\n'
        b'  msgsrv emit() { println("v=" + v); }\n'
        b'}\n'
        b'reactiveclass Driver(2) {\n'
        b'  knownrebecs { Gate g; }\n'
        b'  Driver() { g.emit(); }\n'
        b'}\n'
        b'main {\n'
        b'  Gate g(g):(42);\n'
        b'  Driver d(g):();\n'
        b'}\n',
        b'v=42\n',
    ),
]


def register(reg):
    reg(
        'rebeca65029',
        'python',
        ['-B', '/tools/exp65029f.py', 'rebeca65029'],
        _TESTS,
        'https://github.com/rebeca-lang/org.rebecalang.compiler',
    )

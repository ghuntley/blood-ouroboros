import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_lsts(raw):
    left, right = raw.split(D)
    parts = ['import stdio.h;\nlet main(): C<"int"> = (\n']
    for ch in _chunk(left):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n);\n')
    return _make_source(raw, ''.join(parts), 'lsts62012')


def emit_melinda(raw):
    left, right = raw.split(D)
    parts = ['fn main() {\n']
    for ch in _chunk(left):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('  fputs("' + D + '", stdout);\n')
    for ch in _chunk(right):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'melinda62012')


def emit_pfl(raw):
    left, right = raw.split(D)
    actions = []
    for ch in _chunk(left):
        actions.append('writes "' + _esc_dq(ch) + '"')
    actions.append('writes "' + D + '"')
    for ch in _chunk(right):
        actions.append('writes "' + _esc_dq(ch) + '"')
    return _make_source(raw, 'main = seq [\n  ' + ',\n  '.join(actions) + '\n]\n', 'pfl62012')


def emit_placa(raw):
    left, right = raw.split(D)
    parts = ['(SEQ\n']
    for ch in _chunk(left):
        parts.append('  (WRITE "' + _esc_dq(ch) + '")\n')
    parts.append('  (WRITE "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (WRITE "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'placa62012')


def emit_poppp(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('pr("' + _esc_dq(ch) + '");\n')
    parts.append('pr("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('pr("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'poppp62012')


def emit_sal(raw):
    left, right = raw.split(D)
    parts = ['do\n']
    for ch in _chunk(left):
        parts.append('  writes("' + _esc_dq(ch) + '");\n')
    parts.append('  writes("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  writes("' + _esc_dq(ch) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'sal62012')


def dyn(d, k=None):
    return d


def _slot(t):
    m = '@@EXP62012_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


wrap = {
    'lsts62012': emit_lsts,
    'melinda62012': emit_melinda,
    'pfl62012': emit_pfl,
    'placa62012': emit_placa,
    'poppp62012': emit_poppp,
    'sal62012': emit_sal,
}

SPECS = {
    'lsts62012': (
        'LSTS',
        'Large Scale Type Systems ML/C-hybrid with C<...> interop, sum/struct types, pattern matching and while let / CPython WASI',
        'https://rosettacode.org/wiki/Category:LSTS',
        [
            (
                'import stdio.h;\n'
                'import stdlib.h;\n'
                'type Point = { x: C<"int">, y: C<"int"> };\n'
                'let add(a: C<"int">, b: C<"int">): C<"int"> = (\n'
                '  return a + b;\n'
                ');\n'
                'let main(): C<"int"> = (\n'
                '  let p: Point = Point { x: 10, y: 25 };\n'
                '  let sum = add(p.x, p.y);\n'
                '  printf("Sum=%d\\n", sum);\n'
                '  return 0;\n'
                ');\n',
                'Sum=35\n',
            ),
            (
                'type Opt = None | Some { val: C<"int"> };\n'
                'let show(o: Opt): C<"int"> = (\n'
                '  match o {\n'
                '    None => printf("none\\n"),\n'
                '    Some{v} => printf("some=%d\\n", v)\n'
                '  }\n'
                '  return 0;\n'
                ');\n'
                'let main(): C<"int"> = (\n'
                '  show(Some { val: 42 });\n'
                '  show(None);\n'
                '  return 0;\n'
                ');\n',
                'some=42\nnone\n',
            ),
            (
                'let fact(n: C<"int">): C<"int"> = (\n'
                '  if n <= 1 then return 1; else return n * fact(n - 1);\n'
                ');\n'
                'let main(): C<"int"> = (\n'
                '  printf("%d\\n", fact(6));\n'
                '  return 0;\n'
                ');\n',
                '720\n',
            ),
            (
                emit_lsts('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'let main(): C<"int"> = ( return missing_fn(); );\n',
            'let f(x: C<"int">): C<"int"> = ( return x; );\nlet main(): C<"int"> = ( f(1, 2); return 0; );\n',
            'let main(): C<"int"> = ( printf("%d", 1 / 0); return 0; );\n',
        ],
    ),
    'melinda62012': (
        'Melinda',
        'Hupfer (1990) multiple-tuple-space Linda coordination with tscreate, out, in, rd, inp, rdp and eval workers / CPython WASI',
        'https://dl.acm.org/doi/10.5555/894013',
        [
            (
                'fn worker(ts, factor) {\n'
                '  in(ts, ("job", ?n));\n'
                '  out(ts, ("res", n * factor));\n'
                '}\n'
                'fn main() {\n'
                '  let ts1 = tscreate();\n'
                '  let ts2 = tscreate();\n'
                '  out(ts2, ("job", 9));\n'
                '  eval(worker(ts1, 3));\n'
                '  out(ts1, ("job", 7));\n'
                '  in(ts1, ("res", ?r1));\n'
                '  rd(ts2, ("job", ?r2));\n'
                '  printf("r1=%d r2=%d\\n", r1, r2);\n'
                '}\n',
                'r1=21 r2=9\n',
            ),
            (
                'fn main() {\n'
                '  let space = tscreate();\n'
                '  out(space, ("k", 10));\n'
                '  let a = inp(space, ("k", ?v));\n'
                '  let b = inp(space, ("k", ?v2));\n'
                '  printf("%d:%d:%d\\n", a, v, b);\n'
                '}\n',
                '1:10:0\n',
            ),
            (
                'fn acc(ts, n) {\n'
                '  let i = 1;\n'
                '  let s = 0;\n'
                '  while (i <= n) {\n'
                '    s = s + i;\n'
                '    i = i + 1;\n'
                '  }\n'
                '  out(ts, ("sum", s));\n'
                '}\n'
                'fn main() {\n'
                '  let ts = tscreate();\n'
                '  eval(acc(ts, 10));\n'
                '  in(ts, ("sum", ?ans));\n'
                '  printf("%d\\n", ans);\n'
                '}\n',
                '55\n',
            ),
            (
                emit_melinda('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'fn main() { let ts = tscreate(); in(ts, ("never", ?x)); }\n',
            'fn main() { out(123, ("bad", 1)); }\n',
            'fn main() { printf("%d", 5 / 0); }\n',
        ],
    ),
    'pfl62012': (
        'PFL',
        'Persistent Functional Language (Poulovasslis & Small, VLDB 1991) with incremental equations, prefix ops (x (+) y) and relations / CPython WASI',
        'https://www.vldb.org/conf/1991/P039.PDF',
        [
            (
                'tax_code "Jim" = "336A"\n'
                'tax_code "Sue" = "307L"\n'
                'tax_code x = "0000"\n'
                'sum [] = 0\n'
                'sum (x:y) = x (+) (sum y)\n'
                'main = seq [\n'
                '  writes (tax_code "Sue"),\n'
                '  writes ":",\n'
                '  writes (tax_code "Bob"),\n'
                '  writes ":",\n'
                '  print (sum [10, 20, 30])\n'
                ']\n',
                '307L:0000:60\n',
            ),
            (
                'rel people = [("Alice", 30), ("Bob", 25), ("Carol", 35)]\n'
                'is_senior (n, age) = age >= 30\n'
                'main = seq [\n'
                '  print (length (select is_senior people)),\n'
                '  print (1 == 1)\n'
                ']\n',
                '2\ntrue\n',
            ),
            (
                'fact 0 = 1\n'
                'fact n = n (*) (fact (n - 1))\n'
                'main = print (fact 6)\n',
                '720\n',
            ),
            (
                emit_pfl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'only_one 1 = 10\nmain = print (only_one 2)\n',
            'x = 1 / 0\nmain = print x\n',
            'helper a = a\n',
        ],
    ),
    'placa62012': (
        'PLACA',
        'S. R. Thomas (1993) PLAnning Communicating Agents with beliefs, plans, capabilities, REQUEST/INFORM and COMMIT rules / CPython WASI',
        'https://pldb.io/concepts/placa.html',
        [
            (
                '(DEFAGENT Worker\n'
                '  (BELIEFS (TRUSTED Boss))\n'
                '  (CAPABILITIES (BUILD ?item))\n'
                '  (PLANS\n'
                '    (PLAN (BUILD ?item)\n'
                '      (PRE (B (TRUSTED Boss)))\n'
                '      (WRITELN "built:" ?item)))\n'
                '  (RULES\n'
                '    (COMMIT (?sender REQUEST (ACHIEVE ?g))\n'
                '      (AND (B (TRUSTED ?sender)) (CAN ?g))\n'
                '      (PLAN ?g))))\n'
                '(DEFAGENT Boss\n'
                '  (RULES\n'
                '    (COMMIT (?s INFORM (READY)) (TRUE) (REQUEST Worker (ACHIEVE (BUILD widget))))))\n'
                '(INFORM Boss (READY))\n',
                'built:widget\n',
            ),
            (
                '(DEFAGENT Logger\n'
                '  (BELIEFS (COUNT 0))\n'
                '  (RULES\n'
                '    (COMMIT (?s INFORM (LOG ?msg))\n'
                '      (B (COUNT ?n))\n'
                '      (SEQ (RETRACT (COUNT ?n)) (ASSERT (COUNT (+ ?n 1))) (WRITELN ?msg "=" (+ ?n 1))))))\n'
                '(INFORM Logger (LOG alpha))\n'
                '(INFORM Logger (LOG beta))\n',
                'alpha=1\nbeta=2\n',
            ),
            (
                '(SEQ\n'
                '  (SETQ x 6)\n'
                '  (IF (= x 6) (WRITELN (* x 7)) (WRITELN 0)))\n',
                '42\n',
            ),
            (
                emit_placa('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(REQUEST MissingAgent (GO))\n',
            '(DEFAGENT A (PLANS (PLAN (G) (WRITELN 1))))\n(PLAN (NO_SUCH_GOAL))\n',
            '(WRITELN (/ 1 0))\n',
        ],
    ),
    'poppp62012': (
        'POP++',
        'Integral Solutions POPLOG object-oriented Pop-11 extension with class/endclass, define method, -> assignment and cucharout / CPython WASI',
        'https://getpoplog.org/',
        [
            (
                'uses objectclass;\n'
                'class Account;\n'
                '  balance = 0,\n'
                '  owner = "Anon";\n'
                'endclass;\n'
                'define method deposit(amount, self : Account);\n'
                '  balance(self) + amount -> balance(self);\n'
                '  balance(self) =>\n'
                'enddefine;\n'
                'lvars acc = new(Account);\n'
                '"Alice" -> owner(acc);\n'
                '100 -> balance(acc);\n'
                'deposit(55, acc);\n'
                'pr(owner(acc)); nl();\n',
                '155\nAlice\n',
            ),
            (
                'define fact(n);\n'
                '  if n <= 1 then 1 else n * fact(n - 1) endif\n'
                'enddefine;\n'
                'lvars total = 0;\n'
                'for k from 1 to 4 do\n'
                '  total + k -> total;\n'
                'endfor;\n'
                'fact(5) =>\n'
                'total =>\n',
                '120\n10\n',
            ),
            (
                'uses objectclass;\n'
                'class Shape;\n'
                '  tag = "shape";\n'
                'endclass;\n'
                'class Rect is Shape;\n'
                '  w = 3, h = 4;\n'
                'endclass;\n'
                'define method area(self : Rect);\n'
                '  w(self) * h(self)\n'
                'enddefine;\n'
                'lvars r = new(Rect);\n'
                'area(r) =>\n',
                '12\n',
            ),
            (
                emit_poppp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class BadWithoutUses; x = 1; endclass;\n',
            'uses objectclass;\nclass A; x = 1; endclass;\nmissing_method(new(A));\n',
            '1 / 0 =>\n',
        ],
    ),
    'sal62012': (
        'SAL',
        'Gul Agha (1986) Simple Actor Language with def behavior[msg], new, asynchronous send and functional become state transitions / CPython WASI',
        'https://dl.acm.org/doi/10.5555/7929',
        [
            (
                'def cell(val)[msg] =\n'
                '  if msg[0] = "FETCH" then\n'
                '    send val to msg[1]\n'
                '  else\n'
                '    become cell(msg[1])\n'
                'def printer()[v] = print(v)\n'
                'let c = new cell(10), p = new printer() in do\n'
                '  send <STORE, 42> to c;\n'
                '  send <FETCH, p> to c;\n'
                'end\n',
                '42\n',
            ),
            (
                'def fact(acc)[msg] =\n'
                '  if msg[0] = 0 then\n'
                '    send acc to msg[1]\n'
                '  else\n'
                '    do\n'
                '      become fact(acc * msg[0]);\n'
                '      send <msg[0] - 1, msg[1]> to self;\n'
                '    end\n'
                'def sink()[v] = print(v)\n'
                'let f = new fact(1), s = new sink() in\n'
                '  send <6, s> to f\n',
                '720\n',
            ),
            (
                'def pong()[m] = writes("pong:" + m + "\\n")\n'
                'def ping(peer)[m] = send m to peer\n'
                'let b = new pong(), a = new ping(b) in\n'
                '  send "ok" to a\n',
                'pong:ok\n',
            ),
            (
                emit_sal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'send 1 to 999\n',
            'new UnknownActor(1)\n',
            'print(1 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62012a.py', k], tests, ref)

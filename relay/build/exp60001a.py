"""Module contract for exp600 lane 01: Modula, AED, CSSA, Pandora, Real-Time Mentat."""
import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'modula60001': ['Modula', 'Modular multiprogramming: modules, processes, signals and procedures / CPython WASI'],
    'aed60001': ['AED', 'Algol Extended for Design: plex records, pointers, ALGOL loops and procedures / CPython WASI'],
    'cssa60001': ['CSSA', 'Actor societies: agenttypes, facets, asynchronous send/mailbox and create / CPython WASI'],
    'pandora60001': ['Pandora', 'Concurrent logic: committed-choice guards, don\'t-know clauses and unification / CPython WASI'],
    'rtmentat60001': ['Real-Time Mentat', 'Macro-dataflow C++ extension: mentat classes, rtf() futures and continuations / CPython WASI'],
}

refs = {
    'modula60001': 'en.wikipedia.org/wiki/Modula',
    'aed60001': 'pldb.io/concepts/aed.html',
    'cssa60001': 'pldb.io/concepts/cssa.html',
    'pandora60001': 'pldb.io/concepts/pandora.html',
    'rtmentat60001': 'pldb.io/concepts/real-time-mentat.html',
}

tests = {
    'modula60001': [
        (
            "module Fact;\n"
            "  procedure f(n: integer): integer;\n"
            "  begin\n"
            "    if n <= 1 then return 1 else return n * f(n - 1) end\n"
            "  end f;\n"
            "begin\n"
            "  writeint(f(6)); writeln\n"
            "end Fact.\n",
            "720\n",
        ),
        (
            "module Sync;\n"
            "  interface module Gate;\n"
            "    define ready, signalReady;\n"
            "    signal ready;\n"
            "    process Consumer;\n"
            "    begin\n"
            "      wait(ready);\n"
            "      writestring('B')\n"
            "    end Consumer;\n"
            "    process Producer;\n"
            "    begin\n"
            "      writestring('A');\n"
            "      send(ready)\n"
            "    end Producer;\n"
            "  begin\n"
            "    Consumer;\n"
            "    Producer\n"
            "  end Gate;\n"
            "begin\n"
            "end Sync.\n",
            "AB",
        ),
        (
            "module LoopTest;\n"
            "  var i, s: integer;\n"
            "begin\n"
            "  i := 1; s := 0;\n"
            "  loop\n"
            "    when i > 5 do writestring('=') exit;\n"
            "    s := s + i;\n"
            "    i := i + 1\n"
            "  end;\n"
            "  writeint(s)\n"
            "end LoopTest.\n",
            "=15",
        ),
    ],
    'aed60001': [
        (
            "begin\n"
            "  plex Node (val, next);\n"
            "  pointer a, b, cur;\n"
            "  integer sum;\n"
            "  a := allocate(Node); b := allocate(Node);\n"
            "  a.val := 17; b.val := 25;\n"
            "  a.next := b; b.next := null;\n"
            "  sum := 0; cur := a;\n"
            "  while cur <> null do begin sum := sum + cur.val; cur := cur.next end;\n"
            "  outinteger(1, sum)\n"
            "end.\n",
            "42",
        ),
        (
            "begin\n"
            "  integer i;\n"
            "  for i := 65 step 2 until 69 do outchar(1, i);\n"
            "  newline\n"
            "end.\n",
            "ACE\n",
        ),
        (
            "begin\n"
            "  integer procedure gcd(a, b);\n"
            "  value a, b; integer a, b;\n"
            "  begin\n"
            "    if b = 0 then gcd := a else gcd := gcd(b, a mod b)\n"
            "  end;\n"
            "  outstring(1, \"gcd=\"); outinteger(1, gcd(84, 30))\n"
            "end.\n",
            "gcd=6",
        ),
    ],
    'cssa60001': [
        (
            "agenttype Worker;\n"
            "  var acc : integer;\n"
            "  facet active;\n"
            "    operation add(v : integer);\n"
            "    begin\n"
            "      acc := acc + v\n"
            "    end;\n"
            "    operation report;\n"
            "    begin\n"
            "      write(acc); become done\n"
            "    end;\n"
            "  facet done;\n"
            "begin\n"
            "  acc := 10\n"
            "end;\n"
            "agenttype Main;\n"
            "  var w : agent;\n"
            "begin\n"
            "  w := create Worker;\n"
            "  send add(15) to w;\n"
            "  send add(17) to w;\n"
            "  send report to w\n"
            "end;\n",
            "42",
        ),
        (
            "agenttype Greeter(tag : string);\n"
            "  operation ping(n : integer);\n"
            "  var i : integer;\n"
            "  begin\n"
            "    i := 0;\n"
            "    while i < n do write(tag); i := i + 1 end\n"
            "  end;\n"
            "end;\n"
            "agenttype Main;\n"
            "  var g : agent;\n"
            "begin\n"
            "  g := create Greeter('hi');\n"
            "  send ping(3) to g\n"
            "end;\n",
            "hihihi",
        ),
        (
            "agenttype Main;\n"
            "  var k : integer;\n"
            "begin\n"
            "  k := 6;\n"
            "  if k > 5 then write('OK'); writechar(33) end\n"
            "end;\n",
            "OK!",
        ),
    ],
    'pandora60001': [
        (
            "classify(X, pos) :- X > 0 | true.\n"
            "classify(X, zero) :- X =:= 0 | true.\n"
            "classify(_, neg).\n"
            "?- classify(5, A), classify(0, B), write(A), write('-'), write(B), nl.\n",
            "pos-zero\n",
        ),
        (
            "append([], Ys, Ys).\n"
            "append([H|T], Ys, [H|Zs]) :- append(T, Ys, Zs).\n"
            "print_list([]).\n"
            "print_list([H|T]) :- write(H), print_list(T).\n"
            "?- append([a, b], [c, d], R), print_list(R).\n",
            "abcd",
        ),
        (
            "pick(1, one) :- true : true.\n"
            "pick(2, two) :- true : true.\n"
            "fact(0, 1) :- true | true.\n"
            "fact(N, F) :- N > 0 | N1 is N - 1, fact(N1, F1), F is N * F1.\n"
            "?- pick(2, W), fact(5, V), write(W), write('='), write(V).\n",
            "two=120",
        ),
    ],
    'rtmentat60001': [
        (
            "mentat class Acc {\n"
            "public:\n"
            "  int total;\n"
            "  int step(int x);\n"
            "  int get();\n"
            "};\n"
            "int Acc::step(int x) {\n"
            "  rtf(x * 6);\n"
            "  total += x;\n"
            "  return 0;\n"
            "}\n"
            "int Acc::get() {\n"
            "  rtf(total);\n"
            "  return 0;\n"
            "}\n"
            "int main() {\n"
            "  Acc a;\n"
            "  int r = a.step(7);\n"
            "  printf(\"%d:%d\", r, a.get());\n"
            "  return 0;\n"
            "}\n",
            "42:7",
        ),
        (
            "int main() {\n"
            "  int s = 0;\n"
            "  for (int i = 1; i <= 5; i++) {\n"
            "    s += i * i;\n"
            "  }\n"
            "  printf(\"sum=%d\\n\", s);\n"
            "  return 0;\n"
            "}\n",
            "sum=55\n",
        ),
        (
            "int fib(int n) {\n"
            "  if (n <= 1) return n;\n"
            "  return fib(n - 1) + fib(n - 2);\n"
            "}\n"
            "int main() {\n"
            "  printf(\"fib8=%d\", fib(8));\n"
            "  return 0;\n"
            "}\n",
            "fib8=21",
        ),
    ],
}

bad = {
    'modula60001': [
        'module Bad; begin writeint(missing) end Bad.',
        'module M; begin writestring("unclosed) end Wrong.',
    ],
    'aed60001': [
        'begin integer x; x := 1 / 0 end.',
        'begin pointer p; p := null; outinteger(1, p.val) end.',
    ],
    'cssa60001': [
        'agenttype Main; begin send ping to null end;',
        'agenttype Main; var x : integer; begin x := missing end;',
    ],
    'pandora60001': [
        '?- 1 = 2.',
        '?- X is Y + 1.',
    ],
    'rtmentat60001': [
        'int main() { return missing; }',
        'int helper() { rtf(1); return 0; } int main() { return helper(); }',
    ],
}


def _emit_single_quote_calls(text: str, str_fn: str, chr_fn: str, sep: str) -> str:
    # Split into printable ASCII runs vs control bytes
    out = []
    for part in re.findall(r'[\x20-\x7e]+|[^\x20-\x7e]', text):
        if 32 <= ord(part[0]) <= 126:
            out.append(f"{str_fn}('{part.replace(chr(39), chr(39)*2)}')")
        else:
            out.append(f"{chr_fn}({ord(part)})")
    return sep.join(out)


def _wrap_modula(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append(_emit_single_quote_calls(a, 'writestring', 'writechar', '; '))
    parts.append(f"writestring('{D}')")
    if b:
        parts.append(_emit_single_quote_calls(b, 'writestring', 'writechar', '; '))
    code = f"module Wrap;\nbegin\n  {'; '.join(parts)}\nend Wrap.\n"
    res = Source(code)
    res.raw = raw
    return res


def _wrap_aed(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    def enc(s):
        out = []
        for part in re.findall(r'[\x20\x21\x23-\x7e]+|[^\x20\x21\x23-\x7e]', s):
            if 32 <= ord(part[0]) <= 126 and part[0] != '"':
                out.append(f'outstring(1, "{part}")')
            else:
                out.append(f'outchar(1, {ord(part)})')
        return '; '.join(out)
    parts = []
    if a:
        parts.append(enc(a))
    parts.append(f'outstring(1, "{D}")')
    if b:
        parts.append(enc(b))
    code = f"begin\n  {'; '.join(parts)}\nend.\n"
    res = Source(code)
    res.raw = raw
    return res


def _wrap_cssa(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append(_emit_single_quote_calls(a, 'write', 'writechar', '; '))
    parts.append(f"write('{D}')")
    if b:
        parts.append(_emit_single_quote_calls(b, 'write', 'writechar', '; '))
    code = f"agenttype Main;\nbegin\n  {'; '.join(parts)}\nend;\n"
    res = Source(code)
    res.raw = raw
    return res


def _wrap_pandora(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', "'": "\\'"}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f"write('{body}')")
            else:
                out.append(f"put({ord(part)})")
        return ', '.join(out)
    parts = []
    if a:
        parts.append(enc(a))
    parts.append(f"write('{D}')")
    if b:
        parts.append(enc(b))
    code = f"?- {', '.join(parts)}.\n"
    res = Source(code)
    res.raw = raw
    return res


def _wrap_rtmentat(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', '"': '\\"'}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f'fputs("{body}", stdout);')
            else:
                out.append(f'putchar({ord(part)});')
        return ' '.join(out)
    parts = []
    if a:
        parts.append(enc(a))
    parts.append(f'fputs("{D}", stdout);')
    if b:
        parts.append(enc(b))
    code = f"int main() {{\n  {' '.join(parts)}\n  return 0;\n}}\n"
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    'modula60001': _wrap_modula,
    'aed60001': _wrap_aed,
    'cssa60001': _wrap_cssa,
    'pandora60001': _wrap_pandora,
    'rtmentat60001': _wrap_rtmentat,
}


def dyn(d: str, k: str = '') -> str:
    return d


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP60001@@'
    while tag in t:
        tag += '@'
    return f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join('{D}'));\n"


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP60001@@'
    while tag in t:
        tag += '@'
    return f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, '{D}'), end='')\n"


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp60001a.py', k], tests[k], refs[k])

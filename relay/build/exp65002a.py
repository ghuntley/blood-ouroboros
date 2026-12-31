import json
import re

D = '__INSERT_TABLE__'

_ESC_TRANS = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
})
_CTRL_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')


class Source(str):
    pass


def _esc_dq(s):
    s = s.translate(_ESC_TRANS)
    if _CTRL_RE.search(s):
        s = _CTRL_RE.sub(lambda m: f'\\x{ord(m.group(0)):02x}', s)
    return s


def _esc_u4(s):
    s = s.translate(_ESC_TRANS)
    if _CTRL_RE.search(s):
        s = _CTRL_RE.sub(lambda m: f'\\u00{ord(m.group(0)):02x}', s)
    return s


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


def emit_eyg(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('let _ = perform StandardOut("' + _esc_u4(ch) + '")\n')
    parts.append('let _ = perform StandardOut("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('let _ = perform StandardOut("' + _esc_u4(ch) + '")\n')
    parts.append('{}\n')
    return _make_source(raw, ''.join(parts), 'eyg65002')


def emit_kamilalisp(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(:io:write "' + _esc_dq(ch) + '")\n')
    parts.append('(:io:write "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(:io:write "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'kamilalisp65002')


def emit_setlx(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('nPrint("' + _esc_dq(ch) + '");\n')
    parts.append('nPrint("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('nPrint("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'setlx65002')


def emit_clipper(raw):
    left, right = raw.split(D)
    parts = ['FUNCTION Main()\n']
    for ch in _chunk(left):
        parts.append('  QQOUT("' + _esc_dq(ch) + '")\n')
    parts.append('  QQOUT("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  QQOUT("' + _esc_dq(ch) + '")\n')
    parts.append('RETURN NIL\n')
    return _make_source(raw, ''.join(parts), 'clipper65002')


def emit_rescript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Process.stdout.write("' + _esc_dq(ch) + '")\n')
    parts.append('Process.stdout.write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('Process.stdout.write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'rescript65002')


def emit_minid(raw):
    left, right = raw.split(D)
    parts = ['module emit\n']
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    parts.append('write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'minid65002')


def emit_prologpp(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(':- write("' + _esc_dq(ch) + '").\n')
    parts.append(':- write("' + D + '").\n')
    for ch in _chunk(right):
        parts.append(':- write("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'prologpp65002')


def dyn(d, k=None):
    return _esc_u4(d)


def _slot(t):
    m = '@SLOT@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "let enc = '';\n"
        "for (let i = 0; i < d.length; i++) {\n"
        "  const c = d.charCodeAt(i);\n"
        "  if (c === 92) enc += '\\\\\\\\';\n"
        "  else if (c === 34) enc += '\\\\\"';\n"
        "  else if (c === 10) enc += '\\\\n';\n"
        "  else if (c === 13) enc += '\\\\r';\n"
        "  else if (c === 9) enc += '\\\\t';\n"
        "  else if (c < 32 || c >= 127) enc += '\\\\u00' + c.toString(16).padStart(2, '0');\n"
        "  else enc += d[i];\n"
        "}\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "out = []\n"
        "for ch in d:\n"
        "    o = ord(ch)\n"
        "    if ch == '\\\\': out.append('\\\\\\\\')\n"
        "    elif ch == '\"': out.append('\\\\\"')\n"
        "    elif ch == '\\n': out.append('\\\\n')\n"
        "    elif ch == '\\r': out.append('\\\\r')\n"
        "    elif ch == '\\t': out.append('\\\\t')\n"
        "    elif o < 32 or o >= 127: out.append(f'\\\\u00{o:02x}')\n"
        "    else: out.append(ch)\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, ''.join(out)), end='')\n"
    )


SPECS = {
    'eyg65002': (
        'EYG',
        'Algebraic-effect functional language with records, tagged sums, pattern match, !builtins and StandardOut / CPython WASI',
        'https://github.com/crowdhailer/eyg-lang',
        emit_eyg,
        [
            (
                'let add = (a, b) -> { !int_add(a, b) }\n'
                'let r = {x: 19, y: 23}\n'
                'let _ = perform StandardOut(!int_to_string(add(r.x, r.y)))\n'
                'let _ = perform StandardOut("\\n")\n',
                '42\n',
            ),
            (
                'let check = (n) -> {\n'
                '  match !int_divide(100, n) {\n'
                '    Ok(q) -> { !string_append("ok:", !int_to_string(q)) }\n'
                '    Error(_) -> { "err" }\n'
                '  }\n'
                '}\n'
                'let _ = perform StandardOut(!string_append(check(4), !string_append(",", check(0))))\n'
                'let _ = perform StandardOut("\\n")\n',
                'ok:25,err\n',
            ),
            (
                'let sum = !list_fold([1, 2, 3, 4, 5], 0, (x, acc) -> { !int_add(x, acc) })\n'
                'let fact = !fix((self) -> { (n) -> {\n'
                '  match !equal(n, 0) {\n'
                '    True(_) -> { 1 }\n'
                '    False(_) -> { !int_multiply(n, self(!int_subtract(n, 1))) }\n'
                '  }\n'
                '}})\n'
                'let _ = perform StandardOut(!string_append(!int_to_string(sum), !string_append(":", !int_to_string(fact(5)))))\n'
                'let _ = perform StandardOut("\\n")\n',
                '15:120\n',
            ),
            (
                emit_eyg('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            'let x = unknown_var\n',
            'match Ok(1) { Error(e) -> { e } }\n',
            'let _ = perform StandardOut("unterminated\n',
        ],
    ),
    'kamilalisp65002': (
        'KamilaLisp',
        'Lisp+APL array functional language with defun, @ composition, iota/each/foldl and :io:write / CPython WASI',
        'https://github.com/kspalaiologos/kamilalisp',
        emit_kamilalisp,
        [
            (
                '(defun sq (x) (* x x))\n'
                '(def xs (each sq (iota 5)))\n'
                '(:io:writeln (foldl + 0 xs))\n',
                '30\n',
            ),
            (
                '(def a [1 2 3])\n'
                '(def b [10 20 30])\n'
                '(:io:writeln (+ a b))\n',
                '[11 22 33]\n',
            ),
            (
                '(defun inc (x) (+ x 1))\n'
                '(defun dbl (x) (* x 2))\n'
                '(def f dbl@inc)\n'
                '(let ((r (f 9)))\n'
                '  (:io:write "v=" r)\n'
                '  (:io:writeln ""))\n',
                'v=20\n',
            ),
            (
                emit_kamilalisp('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            '(:io:writeln unbound_sym)\n',
            '(:io:writeln (/ 10 0))\n',
            '(defun broken (x) (+ x 1)\n',
        ],
    ),
    'setlx65002': (
        'setlx',
        'Set-theoretic mathematical scripting language with sets, quantifiers, comprehensions and nPrint / CPython WASI',
        'https://github.com/herrmanntom/setlX',
        emit_setlx,
        [
            (
                'a := {1, 2, 3, 2};\n'
                'b := {2, 3, 4};\n'
                'u := a + b;\n'
                'i := a * b;\n'
                'print(str(#u) + ":" + str(i));\n',
                '4:{2, 3}\n',
            ),
            (
                'evens := {2 * x : x in {1 .. 5} | x > 1};\n'
                'ok1 := forall (e in evens | e % 2 == 0);\n'
                'ok2 := exists (e in evens | e == 12);\n'
                'print(str(ok1) + "," + str(ok2) + "," + str(evens[2]));\n',
                'true,false,6\n',
            ),
            (
                'fact := procedure(n) {\n'
                '  if (n <= 1) { return 1; }\n'
                '  return n * fact(n - 1);\n'
                '};\n'
                'nPrint("f6=");\n'
                'print(fact(6));\n',
                'f6=720\n',
            ),
            (
                emit_setlx('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            'x := 1\n',
            'if (123) { print("bad"); }\n',
            'print(10 / 0);\n',
        ],
    ),
    'clipper65002': (
        'Clipper',
        'CA-Clipper xBase procedural language with FUNCTION/LOCAL, code blocks, AEVAL, arrays and QQOUT / CPython WASI',
        'https://en.wikipedia.org/wiki/Clipper_(programming_language)',
        emit_clipper,
        [
            (
                'FUNCTION Main()\n'
                '  LOCAL aNums := { 1, 2, 3, 4 }\n'
                '  LOCAL nSum := 0\n'
                '  AEVAL(aNums, { |x| nSum := nSum + x * 10 })\n'
                '  QQOUT("sum=", ALLTRIM(STR(nSum)))\n'
                '  QOUT()\n'
                'RETURN NIL\n',
                'sum= 100\n',
            ),
            (
                'FUNCTION Main()\n'
                '  LOCAL i, acc := 1\n'
                '  FOR i := 1 TO 5\n'
                '    acc := acc * i\n'
                '  NEXT\n'
                '  IF acc == 120 .AND. .NOT. .F.\n'
                '    QQOUT(ALLTRIM(STR(acc)))\n'
                '  ELSE\n'
                '    QQOUT("bad")\n'
                '  ENDIF\n'
                '  ?? CHR(10)\n'
                'RETURN NIL\n',
                '120\n',
            ),
            (
                'FUNCTION Fib(n)\n'
                '  IF n <= 1\n'
                '    RETURN n\n'
                '  ENDIF\n'
                'RETURN Fib(n - 1) + Fib(n - 2)\n'
                'FUNCTION Main()\n'
                '  QQOUT(ALLTRIM(STR(Fib(8))))\n'
                '  QOUT()\n'
                'RETURN NIL\n',
                '21\n',
            ),
            (
                emit_clipper('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            'FUNCTION Main()\n  IF .T.\n    QQOUT("no endif")\nRETURN NIL\n',
            'FUNCTION Main()\n  QQOUT(missing_var)\nRETURN NIL\n',
            'FUNCTION Main()\n  QQOUT(1 / 0)\nRETURN NIL\n',
        ],
    ),
    'rescript65002': (
        'ReScript',
        'OCaml-typed ML-to-JS language with -> pipe-first, variant switch, records and Process.stdout.write / CPython WASI',
        'https://en.wikipedia.org/wiki/ReScript',
        emit_rescript,
        [
            (
                'let add1 = x => x + 1\n'
                'let mul3 = (a, b) => a * b\n'
                'let res = 5->add1->mul3(7)->Belt.Int.toString\n'
                'Process.stdout.write("r=" ++ res ++ "\\n")\n',
                'r=42\n',
            ),
            (
                'let describe = opt => switch opt {\n'
                '  | Some(v) => "some:" ++ Belt.Int.toString(v)\n'
                '  | None => "none"\n'
                '}\n'
                'Console.log(describe(Some(9)) ++ "," ++ describe(None))\n',
                'some:9,none\n',
            ),
            (
                'let rec fact = n => if n <= 1 { 1 } else { n * fact(n - 1) }\n'
                'let recObj = { label: "f5", val: fact(5) }\n'
                'Process.stdout.write(recObj.label ++ "=" ++ Belt.Int.toString(recObj.val) ++ "\\n")\n',
                'f5=120\n',
            ),
            (
                emit_rescript('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            'let x = switch Some(1) { | None => 0 }\n',
            'let x = 1 ++ "bad"\n',
            'Console.log(missing_name)\n',
        ],
    ),
    'minid65002': (
        'MiniD',
        'D-embedded module/OOP scripting language with mandatory module header, classes, tables and write / CPython WASI',
        'https://pldb.io/concepts/minid.html',
        emit_minid,
        [
            (
                'module demo\n'
                'class Counter {\n'
                '  function constructor(v) { :n = v }\n'
                '  function inc(d) { :n += d }\n'
                '  function value() { return :n }\n'
                '}\n'
                'local c = Counter(10)\n'
                'c.inc(32)\n'
                'writeln("n=" .. c.value())\n',
                'n=42\n',
            ),
            (
                'module loops\n'
                'local arr = [2, 4, 6, 8]\n'
                'local sum = 0\n'
                'foreach(x; arr) { sum += x }\n'
                'for(local i = 0; i < 3; i++) { write(i) }\n'
                'writeln(":" .. sum)\n',
                '012:20\n',
            ),
            (
                'module tables\n'
                'local cfg = {"lang": "MiniD", "ver": 2}\n'
                'write(cfg["lang"] .. "-" .. cfg.ver)\n'
                'writeln("")\n',
                'MiniD-2\n',
            ),
            (
                emit_minid('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            'writeln("missing module header")\n',
            'module bad\nwriteln(undef_var)\n',
            'module bad\nwriteln(10 / 0)\n',
        ],
    ),
    'prologpp65002': (
        'Prolog++',
        'LPA object-oriented Prolog with class/isa inheritance, slots, unification, arithmetic is and write / CPython WASI',
        'https://pldb.io/concepts/prologpp.html',
        emit_prologpp,
        [
            (
                'parent(alice, bob).\n'
                'parent(bob, carol).\n'
                'grandparent(X, Z) :- parent(X, Y), parent(Y, Z).\n'
                ':- grandparent(alice, Who), write(Who), nl.\n',
                'carol\n',
            ),
            (
                'class animal.\n'
                '  attribute sound = "silent".\n'
                '  speak :- fetch_slot(sound, S), write(S).\n'
                'end.\n'
                'class dog isa animal.\n'
                '  attribute sound = "woof".\n'
                'end.\n'
                ':- instance(rex, dog), rex <- speak, nl.\n',
                'woof\n',
            ),
            (
                'fact(0, 1) :- !.\n'
                'fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                ':- fact(6, R), write("6!="), write(R), nl.\n',
                '6!=720\n',
            ),
            (
                emit_prologpp('a"b\\c\nd\n\x00\x7f__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n\x00\x7fZ',
            ),
        ],
        [
            'parent(a, b)\n',
            ':- parent(a, c).\n',
            ':- X is 5 // 0.\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: fn for k, (_, _, _, fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65002a.py', k], tests, ref)

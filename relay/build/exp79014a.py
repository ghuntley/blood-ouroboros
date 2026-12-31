D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_nucleoid(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'out = "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nout\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_abra(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = "println('" + _escape_py_str(left) + D + _escape_py_str(right[:-1]) + "')\n"
    else:
        prog = "print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    res = Source(prog)
    res.raw = raw
    return res


def emit_musi(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_mojito(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" .\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_apollo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right[:-1]) + '");\n'
    else:
        prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def _emit_clearbf_text(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('retrieve "' + ''.join(buf) + '";\nprint;\n')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != '"':
            buf.append(ch)
        else:
            flush()
            parts.append('retrieve %d;\nput;\n' % o)
    flush()
    return ''.join(parts)


def emit_clearbf(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'start\n'
        'mvto out;\n'
        + _emit_clearbf_text(left)
        + 'retrieve "' + D + '";\nprint;\n'
        + _emit_clearbf_text(right)
        + 'finish\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'nucleoid79014': ['Nucleoid', 'NucleoidAI reactive declarative logic-graph language (every, class, all/any, why, suppose, :=, @previous, assert) / QuickJS WASI'],
    'abra79014': ['abra', 'Abra embeddable scripting language (fn, closures, for..in, while, if/else expressions, println) / QuickJS WASI'],
    'musi79014': ['musi', 'Musi expression-first statically-annotated language (let :=, typed fn, @std/maybe, musi:io) / QuickJS WASI'],
    'mojito79014': ['mojito', 'Mojito concatenative stack & quotation language (: word ;, [ ... ] apply/if/dip, .) / QuickJS WASI'],
    'apollo79014': ['apollo', 'Apollo dynamically-typed C-style language (def lambdas/closures, objects, for/while, +=, print) / QuickJS WASI'],
    'clearbf79014': ['ClearBF', 'ClearBF high-level structured Brainfuck compiler language (start/finish, mvto, store/retrieve, declared as, while do) / QuickJS WASI'],
}

wrap = {
    'nucleoid79014': emit_nucleoid,
    'abra79014': emit_abra,
    'musi79014': emit_musi,
    'mojito79014': emit_mojito,
    'apollo79014': emit_apollo,
    'clearbf79014': emit_clearbf,
}

tests = {
    'nucleoid79014': [
        (
            'class Room(this.name, this.temp, this.target = 21)\n'
            'every Room.heating = .temp < .target\n'
            'hall = Room("hall", 18)\n'
            'lab = Room("lab", 23)\n'
            'assert: Room.filter(.heating), [hall]\n'
            'lab.temp = 19\n'
            'assert: Room.filter(.heating), [hall, lab]\n'
            'Room.filter(.heating).map(.name)\n',
            '["hall", "lab"]\n',
        ),
        (
            'class Person(this.name)\n'
            'every Person.ancestors = .parents+\n'
            'ada = Person("Ada")\n'
            'bo = Person(name="Bo", parents=[ada])\n'
            'cy = Person(name="Cy", parents=[bo])\n'
            'eve = Person("Eve")\n'
            'ada.parents = [eve]\n'
            'assert: cy.ancestors, [bo, ada, eve]\n'
            'class Account(this.owner, this.balance)\n'
            'if any Account.balance < 0: throw "overdrawn"\n'
            'acct = Account("Ada", 100)\n'
            'try:\n'
            '    acct.balance -= 500\n'
            'catch reason:\n'
            '    assert: reason, "overdrawn"\n'
            'assert: acct.balance, 100\n'
            'acct.balance\n',
            '100\n',
        ),
        (
            'outside = 4\n'
            'target = 21\n'
            'loss = target - outside\n'
            'heater = loss * 2\n'
            'fuel = 100\n'
            'low = fuel < 20\n'
            'repeat 3: fuel := fuel - 30\n'
            'assert: fuel, 10\n'
            'assert: fuel@previous, 40\n'
            'assert: low, true\n'
            'suppose outside = 15: model |> diff |> entries\n',
            '[["outside", 15], ["loss", 6], ["heater", 12]]\n',
        ),
    ],
    'abra79014': [
        (
            'fn fib(n) {\n'
            '  if n < 2 {\n'
            '    return n\n'
            '  }\n'
            '  fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'for i in 8 {\n'
            '  println(fib(i))\n'
            '}\n',
            '0\n1\n1\n2\n3\n5\n8\n13\n',
        ),
        (
            'fn make_adder(k) {\n'
            '  fn(x) => x + k\n'
            '}\n'
            'let add5 = make_adder(5)\n'
            'let xs = [1, 2, 3, 4]\n'
            'let acc = 0\n'
            'for x in xs {\n'
            '  acc += add5(x)\n'
            '}\n'
            'println(acc)\n',
            '30\n',
        ),
        (
            'let i = 1\n'
            'let prod = 1\n'
            'while i <= 5 {\n'
            '  prod = prod * i\n'
            '  i += 1\n'
            '}\n'
            'let tag = if prod > 100 { "big" } else { "small" }\n'
            'println(tag, prod)\n',
            'big 120\n',
        ),
    ],
    'musi79014': [
        (
            'let base := 21;\n'
            'let twice (x : Int) : Int := x + x;\n'
            'let total := twice(base);\n'
            'total;\n',
            '42\n',
        ),
        (
            'let maybe := import "@std/maybe";\n'
            'let fact (n : Int) : Int := if n <= 1 then 1 else n * fact(n - 1);\n'
            'let m := maybe.Some(fact(5));\n'
            'maybe.unwrapOr(m, 0);\n',
            '120\n',
        ),
        (
            'let Io := import "musi:io";\n'
            'let applyTwice := fn (f : Any) => fn (x : Int) => f(f(x));\n'
            'let inc (n : Int) : Int := n + 3;\n'
            'let res := {\n'
            '  let g := applyTwice(inc);\n'
            '  g(10);\n'
            '};\n'
            'Io.println(res);\n',
            '16\n',
        ),
    ],
    'mojito79014': [
        (
            ': fact\n'
            '  dup 1 >\n'
            '  [dup 1 - fact *]\n'
            '  [drop 1]\n'
            '  if\n'
            ';\n'
            '5 fact .\n',
            '120',
        ),
        (
            ': square dup * ;\n'
            '7 square . cr\n'
            '[ 1 2 + ] apply . cr\n',
            '49\n3\n',
        ),
        (
            ': sum2 + ;\n'
            '10 20 [ 3 + ] dip sum2 .\n',
            '33',
        ),
    ],
    'apollo79014': [
        (
            'def counter() {\n'
            '  let count = 0;\n'
            '  return def(n) print(count += n);\n'
            '}\n'
            'let example = counter();\n'
            'for (let i = 0; i < 5; i += 1)\n'
            '  example(i);\n',
            '0\n1\n3\n6\n10\n',
        ),
        (
            'let state = { sum: 0, steps: 0 };\n'
            'let i = 1;\n'
            'while (i <= 4) {\n'
            '  state.sum += i * i;\n'
            '  state.steps += 1;\n'
            '  i += 1;\n'
            '}\n'
            'if (state.sum == 30) print(state.sum, state.steps);\n'
            'else print("wrong");\n',
            '30 4\n',
        ),
        (
            'def fold(arr, init, f) {\n'
            '  let acc = init;\n'
            '  for (let i = 0; i < len(arr); i += 1) acc = f(acc, arr[i]);\n'
            '  return acc;\n'
            '}\n'
            'print(fold([2, 3, 5, 7], 1, def(a, b) a * b));\n',
            '210\n',
        ),
    ],
    'clearbf79014': [
        (
            '% Arithmetic Sequence 1 + 2 + 3 + 4 = 10 -> ASCII 58 (:)\n'
            'start\n'
            '  mvto b;\n'
            '  mvto a;\n'
            '  while 4 do begin\n'
            '    mvto a;\n'
            '    incr;\n'
            '    mvto b;\n'
            '    add a;\n'
            '  end\n'
            '  mvto b;\n'
            '  add 48;\n'
            '  put;\n'
            'finish\n',
            ':',
        ),
        (
            'start\n'
            '  mvto count;\n'
            '  retrieve 5;\n'
            '  declared n as count;\n'
            '  while n do begin\n'
            '    mvto out;\n'
            '    retrieve \'0\';\n'
            '    add n;\n'
            '    put;\n'
            '    mvto n;\n'
            '    decr;\n'
            '  end\n'
            'finish\n',
            '54321',
        ),
        (
            'START\n'
            '  MvTo msg;\n'
            '  RETRIEVE "ClearBF";\n'
            '  PRINT;\n'
            '  mvto ch;\n'
            '  retrieve \'!\';\n'
            '  put;\n'
            'FINISH\n',
            'ClearBF!',
        ),
    ],
}

bad = {
    'nucleoid79014': 'x = 1\nassert: x, 2\n',
    'abra79014': 'fn broken(x) {\n  x + unknown_var\n}\nbroken(1)\n',
    'musi79014': 'let x : Int := "not_an_int";\nx;\n',
    'mojito79014': ': unclosed 1 2 +\n',
    'apollo79014': 'missing_var = 42;\n',
    'clearbf79014': 'start\n  mvto print;\nfinish\n',
}


def register(reg):
    reg('nucleoid79014', 'qjs', ['--std', '--script', '/tools/exp79014a_nucleoid79014.js'], tests['nucleoid79014'], 'https://github.com/NucleoidAI/Nucleoid')
    reg('abra79014', 'qjs', ['--std', '--script', '/tools/exp79014a_abra79014.js'], tests['abra79014'], 'https://github.com/anandrav/abra')
    reg('musi79014', 'qjs', ['--std', '--script', '/tools/exp79014a_musi79014.js'], tests['musi79014'], 'https://github.com/musi-lang/musi')
    reg('mojito79014', 'qjs', ['--std', '--script', '/tools/exp79014a_mojito79014.js'], tests['mojito79014'], 'https://github.com/samedit66/mojito')
    reg('apollo79014', 'qjs', ['--std', '--script', '/tools/exp79014a_apollo79014.js'], tests['apollo79014'], 'https://github.com/05st/apollo')
    reg('clearbf79014', 'qjs', ['--std', '--script', '/tools/exp79014a_clearbf79014.js'], tests['clearbf79014'], 'https://esolangs.org/wiki/ClearBF')

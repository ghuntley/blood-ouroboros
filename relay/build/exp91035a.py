D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_n3v3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'n3v391035')


def emit_piskra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('piskra wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'piskra91035')


def emit_alonso(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Alonso wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'telemetry("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'alonso91035')


def _emit_bfl_chunk(s):
    lines = []
    buf = []
    need_var = False
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            buf.append('\\n')
        elif ch not in ('"', '\\') and 32 <= o <= 126:
            buf.append(ch)
        else:
            if buf:
                lines.append('text "' + ''.join(buf) + '"')
                buf = []
            need_var = True
            lines.append(f'set _c {o}')
            lines.append('putc _c')
    if buf:
        lines.append('text "' + ''.join(buf) + '"')
    return lines, need_var


def emit_bfl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_lines, l_need = _emit_bfl_chunk(left)
    r_lines, r_need = _emit_bfl_chunk(right)
    parts = []
    if l_need or r_need:
        parts.append('var _c')
    parts.extend(l_lines)
    parts.append('text "' + D + '"')
    parts.extend(r_lines)
    prog = '\n'.join(parts) + '\n'
    return _make_source(raw, prog, 'bfl91035')


wrap = {
    'n3v391035': emit_n3v3,
    'piskra91035': emit_piskra,
    'alonso91035': emit_alonso,
    'bfl91035': emit_bfl,
}


_N3V3_CTRL_1 = """\
-- -- ADT, pattern matching, optionals, and interpolation -- --
use std.option = option

type Health = | Alive | Dead(Int, String)

summarize(h: Health) -> String = match h {
    Alive -> "ok",
    Dead(code, stderr) -> `code={code}:{stderr}`,
}

config = { port = Some(8080), host = "localhost" }
port = config.port ?? 3000
server = Some({ port = Some(9090) })
alt_port = (server?.port ?? Some(80)) ?? 80

println(summarize(Alive));
println(summarize(Dead(2, "down")));
println(`port={port},alt={alt_port}`);
assert(port == 8080);
"""

_N3V3_CTRL_2 = """\
& Lazy thunks, trait/impl, and record update/merge
expensive = ~((6 * 7) + 8)
val = force(expensive)

trait HealthCheck { fn check(self) -> String; };
impl HealthCheck for Int {
    fn check(self) -> String = if self == 1 -> "healthy" else "unhealthy";
};

base = { host = "a", port = 80 }
updated = { base | port = 443 }
merged = updated & { tls = true }

println(val);
println(1.check());
println(0.check());
println(`{merged.host}:{merged.port}:{merged.tls}`);
"""

_N3V3_CTRL_3 = """\
use std.io = io
use std.string = str

lines = io.streamList(["alpha", "err:one", "beta", "err:two", "err:three"])
mapped = io.streamMap(lines, |line| str.upper(line))
filtered = io.streamFilter(mapped, |line| str.contains(line, "ERR"))
limited = io.streamTake(filtered, 2)
results = io.streamCollect(limited)

println(len(results));
print(str.upper("n3v3"));
println("-done");
"""

_N3V3_CTRL_4 = """\
use std.option = option

lookupPort(flag: Bool) -> Option<Int> =
    if flag -> option.some(7070) else option.none

readPort(flag: Bool) -> Option<Int> = {
    p = lookupPort(flag)?;
    Some(p + 1)
}

println(readPort(true));
println(readPort(false));
"""

_PISKRA_CTRL_1 = """\
# Variables, arrow functions, comprehensions, 1-based lists
x = 5
x = "hi"
scale = (n) => n * 2
squares = [scale(n) for n in range(8) if n % 2 == 0]
print(x, squares[1], squares[2], squares[3], squares[4])

user = {name: "Ali", city: "Algiers"}
print(user.name, user["city"])
"""

_PISKRA_CTRL_2 = """\
-- Closures, default args, interpolation, and string stdlib
double = n => n * 2
print((function(n) { return n * 2 })(21))
print(join(map([1, 2, 3], double), ", "))
print("Hello, {toUpper(trim('  Ada  '))}!")
print(replace("a-a", "a", "b"))

function greet(who, punct = "!") {
    return "Hi " + who + punct
}
print(greet("Piskra"))
"""

_PISKRA_CTRL_3 = """\
xs = [5, 3, 1]
print(join(sort(xs), ","), sum(xs), indexOf(xs, 3))
doubled = map(xs, (v) => v * 2)
print(join(doubled, "-"))
m = {"b": 2, "a": 1}
print(join(keys(m), ","), get(m, "a", 0), has(m, "z"))
print(toUpper("hi"), join(split("a,b,c", ","), "|"))
print(abs(-2.5), round(2.5), pow(2, 10))
"""

_PISKRA_CTRL_4 = """\
-- Control flow and 1-based mutation
acc = 0
for (i in range(1, 7)) {
    if (i == 4) {
        continue
    }
    acc = acc + i
}
items = [10, 20]
items.insert(0, 5)
print(acc, items[1], len(items), type(items))
"""

_ALONSO_CTRL_1 = """\
// Functions, recursion, and telemetry
pace simulate_race(laps) {
    grid total_time = 0
    grid current_lap = 1
    while_racing (current_lap <= laps) {
        grid lap_time = 88.5 * 1.1
        total_time = total_time + lap_time
        telemetry("Lap", current_lap)
        current_lap = current_lap + 1
    }
    return_pit total_time
}

grid laps = 3
grid res = simulate_race(laps)
telemetry("Done", length("Alonso"))
"""

_ALONSO_CTRL_2 = """\
// Arrays, loop, break_flag, continue_race
grid drivers = ["Alonso", "Hamilton", "Verstappen"]
telemetry("Pole:", drivers[0])
grid updated = push(drivers, "Leclerc")
telemetry("Size:", length(drivers), length(updated))

grid sum = 0
loop (grid i = 0; i < 10; i = i + 1) {
    circuit (i == 2) {
        continue_race
    }
    circuit (i == 6) {
        break_flag
    }
    sum = sum + i
}
telemetry("Sum:", sum)
"""

_ALONSO_CTRL_3 = """\
// Closures and conditionals
pace make_adder(base) {
    pace add(x) {
        return_pit base + x
    }
    return_pit add
}

grid add14 = make_adder(14)
grid speed = 300
circuit (speed >= 300 && !(false)) {
    telemetry("Fast:", add14(8))
} else_circuit {
    telemetry("Slow")
}
"""

_ALONSO_CTRL_4 = """\
grid n = 1
grid fact = 1
while_racing (n <= 5) {
    fact = fact * n
    n = n + 1
}
telemetry("5! =", fact)
"""

_BFL_CTRL_1 = """\
# Basic BFL arithmetic and text
var a
var b
set a 65
set b 1
add a b
putc a
text "FL\\n"
"""

_BFL_CTRL_2 = """\
# Countdown loop printing digits 5 down to 1
var n
var ch
set n 5
while n
  set ch 48
  add ch n
  putc ch
  sub n 1
end
text "\\n"
"""

_BFL_CTRL_3 = """\
# 8-bit wrapping arithmetic preserving operands
var x
var y
set x 250
set y 10
add x y
add x 65
putc x
sub y 3
add y 48
putc y
text "\\n"
"""

_BFL_CTRL_4 = """\
# Nested while loop multiplication: 3 * 4 + 65 = 77 ('M')
var outer
var inner
var acc
set outer 3
while outer
  set inner 4
  while inner
    add acc 1
    sub inner 1
  end
  sub outer 1
end
add acc 65
putc acc
text "ok\\n"
"""


SPECS = {
    'n3v391035': (
        'n3v3',
        'n3v3 pure functional system language (ADTs type/match, if/else, records/update/merge, ?/?. /??, ~lazy/force, trait/impl, lambdas, |> pipes, print/println) / CPython WASI',
        'https://github.com/MCB-SMART-BOY/n3v3',
        [
            (_N3V3_CTRL_1, 'ok\ncode=2:down\nport=8080,alt=9090\n'),
            (_N3V3_CTRL_2, '50\nhealthy\nunhealthy\na:443:true\n'),
            (_N3V3_CTRL_3, '2\nN3V3-done\n'),
            (_N3V3_CTRL_4, 'Some(7071)\nNone\n'),
        ],
        [
            'assert(false);\n',
            'println(missing_ident);\n',
            'x = match 1 { 2 -> "two" };\n',
        ],
    ),
    'piskra91035': (
        'piskra',
        'Piskra dynamically-typed language (bare assignment, function/=> closures, 1-based lists/maps, comprehensions, if/while/for, --/# comments, string interpolation, print/puts) / CPython WASI',
        'https://github.com/ponksebti-cmd/piskra',
        [
            (_PISKRA_CTRL_1, 'hi 0 4 8 12\nAli Algiers\n'),
            (_PISKRA_CTRL_2, '42\n2, 4, 6\nHello, ADA!\nb-b\nHi Piskra!\n'),
            (_PISKRA_CTRL_3, '1,3,5 9 2\n10-6-2\nb,a 1 false\nHI a|b|c\n2.5 3 1024\n'),
            (_PISKRA_CTRL_4, '17 5 3 list\n'),
        ],
        [
            'print(unknown_var)\n',
            'xs = [1, 2]; print(xs[0])\n',
            'print(1 / 0)\n',
        ],
    ),
    'alonso91035': (
        'Alonso',
        'Alonso F1-themed imperative language (grid/pace/circuit/else_circuit/loop/while_racing/return_pit/break_flag/continue_race, arrays, closures, // comments, telemetry) / CPython WASI',
        'https://github.com/KhotSaprem/Alonso',
        [
            (_ALONSO_CTRL_1, 'Lap 1\nLap 2\nLap 3\nDone 6\n'),
            (_ALONSO_CTRL_2, 'Pole: Alonso\nSize: 3 4\nSum: 13\n'),
            (_ALONSO_CTRL_3, 'Fast: 22\n'),
            (_ALONSO_CTRL_4, '5! = 120\n'),
        ],
        [
            'telemetry(undefined_driver)\n',
            'grid a = [1, 2]; telemetry(a[5])\n',
            'telemetry(10 / 0)\n',
        ],
    ),
    'bfl91035': (
        'bfl',
        'BFL structured 8-bit imperative language compiling to Brainfuck (var, set, add, sub, putc, getc, text, while/end, # comments) / CPython WASI',
        'https://github.com/scholardream/bfl',
        [
            (_BFL_CTRL_1, 'BFL\n'),
            (_BFL_CTRL_2, '54321\n'),
            (_BFL_CTRL_3, 'E7\n'),
            (_BFL_CTRL_4, 'Mok\n'),
        ],
        [
            'set undeclared 10\n',
            'var x\nwhile x\n',
            'unknown_opcode x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91035a.py', k], tests, ref)

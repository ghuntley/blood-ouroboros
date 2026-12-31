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


def _escape_helix_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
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


def emit_aledlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lparts = left.split('"')
    rparts = right.split('"')
    segs = []
    for p in lparts[:-1]:
        if p:
            segs.append('"' + p + '" POP')
        segs.append('34')
    segs.append('"' + lparts[-1] + D + rparts[0] + '" POP')
    for p in rparts[1:]:
        segs.append('34')
        if p:
            segs.append('"' + p + '" POP')
    prog = (
        '1 0 SET -1 '
        + ' '.join(segs)
        + ' (1) DUP -1 == 2 JIF 0 GET 1 + DUP 0 SET SET 1 GOTO (2) POP 0 GET (3) DUP 1 == 4 JIF DUP GET CPUT 1 - 3 GOTO (4) POP\n'
    )
    return _make_source(raw, prog, 'aledlang82057')


def emit_novajs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('novajs wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'novajs82057')


def emit_alphang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('alphang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'package entry\n'
        '\tIO.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'end_package\n'
    )
    return _make_source(raw, prog, 'alphang82057')


def emit_helix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('helix wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_helix_double(left) + D + _escape_helix_double(right) + '")\n'
    return _make_source(raw, prog, 'helix82057')


def emit_casmpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('casmpp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'casmpp82057')


def emit_bilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'stdout("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'bilang82057')


wrap = {
    'aledlang82057': emit_aledlang,
    'novajs82057': emit_novajs,
    'alphang82057': emit_alphang,
    'helix82057': emit_helix,
    'casmpp82057': emit_casmpp,
    'bilang82057': emit_bilang,
}


# --- Positive controls & negative checks ---

_ALED_CTRL_1 = """\
123 42 [stack LIFO check] PRINT PRINT // prints 42 then 123
"""

_ALED_CTRL_2 = """\
1 0 SET
(1) 0 GET 5 <= 2 JIF 3 GOTO
(2) 0 GET PRINT 0 GET 1 + 0 SET 1 GOTO
(3) 10 20 + 3 * PRINT
"""

_ALED_CTRL_3 = """\
'A' CPUT 1 2 3 4 SWAP3 PRINT PRINT PRINT PRINT
42 7 SET 7 GET 8 + PRINT
"""

_NOVA_CTRL_1 = """\
let name is "world"
if name == "world" print("Hello, " + name + "!")
else print("Goodbye")

fn double(x: number): number x * 2
fn greet(who = "nova") {
    "Hi " + who
}
print(double(21), greet())
"""

_NOVA_CTRL_2 = """\
print("ha" * 3, "abcde" - 2, ("a-b-c" / "-"): join("|"))
arr = [1, 2]
arr[0.5] = 3
print(arr: map(x => x * 10): join(","))
print(arr[0.5])
"""

_NOVA_CTRL_3 = """\
res = []
for i: *2, 1, 20 {
    res: push(i)
}
for i range(0, 6, 2) {
    res: push(i)
}
print(res: join(":"))
"""

_ALPHA_CTRL_1 = """\
package example
\tfib := fn n -> n : n in [0,1]
\tfib := fn n -> fib(n-2) + fib(n-1)
end_package

package entry
\tfactorial := fn n -> 1 : n in [0,1]
\tfactorial := fn n -> n * factorial(n-1)
\tIO.print(example.fib(10))
\tIO.print(factorial(5))
end_package
"""

_ALPHA_CTRL_2 = """\
package people
\tperson := struct (name, surname, year)
\tage := fn p!person -> 2026 - p.year
end_package

package entry
\tbob := people.person("Bob", "Smith", 1999)
\tIO.print(bob.name)
\tIO.print(people.age(bob))
end_package
"""

_ALPHA_CTRL_3 = """\
package entry
\tlos := for n 1..5 -> n * n
\tlodc := 1..5 >> (fn x -> x * x * x) >> fn ( x -> x * 2) >> toString
\trf := "a,b,c" >> String.split(',') >> reverse
\tIO.print(los)
\tIO.print(lodc)
\tIO.print(String.join(rf, '-'))
end_package
"""

_HELIX_CTRL_1 = """\
scores = [55, 60, 75, 90]
mean_score = scores.where(it >= 60).map(it + 5).mean()
print("adjusted mean: {mean_score}")

fn variance(xs) = let m = xs.mean(), n = xs.count() in xs.map((it - m) ** 2).sum() / n
print(variance([2, 4, 4, 4, 5, 5, 7, 9]))
"""

_HELIX_CTRL_2 = """\
fn render(spec) = let {where, limit} = spec in "{where ?? "true"}:{limit ?? 100}"
print(render({limit: 25}))

fn label(n) = match n {
    0 => "zero",
    1..5 => "small",
    _ => "big"
}
print(label(3))
"""

_HELIX_CTRL_3 = """\
dot = (range(0, 4)).reduce(0, (acc, j) => acc + (j + 1) * 2)
seq = dna("ATGCGTAC")
print("{dot} {seq.reverse_complement()} {seq.gc_content()}")
"""

_CASMPP_CTRL_1 = """\
int cooler = 7;
if cooler == 5:
    out "Nice!";
elif cooler == 7:
    out "Lucky number!";
else:
    out "Nope.";
end
for i = 0-4
    out i * 10;
end
"""

_CASMPP_CTRL_2 = """\
int total = 0;

fn add(int amount)
    int total += amount;
end

fn countdown(int n)
    if n == 0
        out "liftoff";
    else
        out n;
        countdown(n - 1);
    end
end

add(15);
out total;
countdown(3);
"""

_CASMPP_CTRL_3 = """\
fn double(int n)
    return n * 2
end

int x = double(5) + 17 / 5;
sml flag = 1;
out x;
out flag;
"""

_BILANG_CTRL_1 = """\
konst salam = "halo dunia"
var nums = [1, 2, 3, 4, 5]
var reduce = fn(arr, init, f) {
    var iter = fn(arr, hasil) {
        jika (panjang(arr) == 0) { pilih hasil };
        iter(ekor(arr), f(hasil, arr |> awal))
    }
    iter(arr, init)
}
var sum = arr => reduce(arr, 0, fn(init, nilai){ init + nilai })
println(salam)
println(nums |> sum)
"""

_BILANG_CTRL_2 = """\
var map = fn(arr, f) {
    var iter = fn(arr, akum) {
        jika (panjang(arr) == 0) { pilih akum }
        var hasil = push(akum, arr |> awal |> f)
        iter(arr |> ekor, hasil)
    }
    iter(arr, [])
}
var a = [1, 2, 3, 4]
var ganda = x => x * 2
stdout("res=", map(a, ganda), "\n")
"""

_BILANG_CTRL_3 = """\
var nilai = 80
var ket = pilah nilai {
    100 -> "sempurna"
    80 -> "bagus"
    lainnya -> "cukup"
}
var m = jika (nilai > 50) { math.Max(10, 42) } atau { math.Min(10, 42) }
println(ket)
println(m)
"""


SPECS = {
    'aledlang82057': (
        'aledlang',
        'AledLang stack-based esolang (numbers/chars/strings/labels/GOTO/JIF/SET/GET/PRINT/CPUT) / QuickJS WASI',
        'https://github.com/elydre/aledlang',
        'qjs',
        ['--std', '--script', '/tools/exp82057a_aledlang82057.js'],
        [
            (_ALED_CTRL_1, '42\n123\n'),
            (_ALED_CTRL_2, '1\n2\n3\n4\n5\n90\n'),
            (_ALED_CTRL_3, 'A2\n3\n4\n1\n50\n'),
        ],
        [
            'PRINT\n',
            '1 99 GOTO\n',
        ],
    ),
    'novajs82057': (
        'novajs',
        'NOVAjs transpiled JS-based language (let/is/ALLCAPS const/func/fn/operator overloading/for/colon methods/print) / CPython WASI',
        'https://github.com/kazwtto/novajs',
        'python',
        ['-B', '/tools/exp82057a.py', 'novajs82057'],
        [
            (_NOVA_CTRL_1, 'Hello, world!\n42 Hi nova\n'),
            (_NOVA_CTRL_2, 'hahaha abc a|b|c\n10,30,20\nnull\n'),
            (_NOVA_CTRL_3, '1:2:4:8:16:0:2:4\n'),
        ],
        [
            'let age: number = 25\nage = "twenty five"\n',
            'MAX_SPEED = 300\nMAX_SPEED = 10\n',
        ],
    ),
    'alphang82057': (
        'alphang',
        'alphang stream/context functional language (package/end_package/:=/: guard/struct/p!type/for..->/>>/IO.print) / CPython WASI',
        'https://github.com/KiosAntares/alphang',
        'python',
        ['-B', '/tools/exp82057a.py', 'alphang82057'],
        [
            (_ALPHA_CTRL_1, '55\n120\n'),
            (_ALPHA_CTRL_2, 'Bob\n27\n'),
            (_ALPHA_CTRL_3, "[1,4,9,16]\n['2','16','54','128']\nc-b-a\n"),
        ],
        [
            'package entry\n\tperson := struct (name)\n\tcheck := fn p!person -> p.name\n\tIO.print(check(42))\nend_package\n',
            'IO.print(1)\n',
        ],
    ),
    'helix82057': (
        'helix',
        'Helix scientific language (mut/fn/let..in/if-then-else/match/records/missing-??/it/where-map-reduce/dna/print) / CPython WASI',
        'https://github.com/areeb-h/helix',
        'python',
        ['-B', '/tools/exp82057a.py', 'helix82057'],
        [
            (_HELIX_CTRL_1, 'adjusted mean: 80\n4\n'),
            (_HELIX_CTRL_2, 'true:25\nsmall\n'),
            (_HELIX_CTRL_3, '20 dna("GTACGCAT") 0.5\n'),
        ],
        [
            'x = 1\nx = 2\n',
            'print(if 1 then 2 else 3)\n',
        ],
    ),
    'casmpp82057': (
        'casmpp',
        'CASM++ ASM-inspired interpreted language (int/str/sml/out/+=-=*=/=/if-elif-else-end/while/for/break/fn/return) / CPython WASI',
        'https://github.com/Thepuppetqueen57/casmpp',
        'python',
        ['-B', '/tools/exp82057a.py', 'casmpp82057'],
        [
            (_CASMPP_CTRL_1, 'Lucky number!\n0\n10\n20\n30\n'),
            (_CASMPP_CTRL_2, '15\n3\n2\n1\nliftoff\n'),
            (_CASMPP_CTRL_3, '13\n1\n'),
        ],
        [
            'str name = "bob";\nint name += 1;\n',
            'sml bad = 2;\n',
        ],
    ),
    'bilang82057': (
        'bilang',
        'Bilang Indonesian-keyword ASCII scripting language (var/konst/strict typing/fn/=>/jika-atau/pilih/pilah/|>/stdout) / CPython WASI',
        'https://github.com/dedisuryadi/bilang',
        'python',
        ['-B', '/tools/exp82057a.py', 'bilang82057'],
        [
            (_BILANG_CTRL_1, 'halo dunia\n15\n'),
            (_BILANG_CTRL_2, 'res=[2, 4, 6, 8]\n'),
            (_BILANG_CTRL_3, 'bagus\n42\n'),
        ],
        [
            'var a = "string"\na = 10\n',
            'konst k = 1\nk = 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)

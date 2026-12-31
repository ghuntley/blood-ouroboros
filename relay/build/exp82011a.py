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


def emit_pogcode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\r' in raw:
        raise ValueError('PogCode wrapper does not allow CR')
    if raw.endswith('\n'):
        lines = raw[:-1].split('\n')
        prog = ''.join('PogChamp ' + ln + '\n' for ln in lines)
    else:
        lines = raw.split('\n')
        prog = ''.join('PogChamp ' + ln + '\n' for ln in lines[:-1]) + 'Pog ' + lines[-1] + '\n'
    return _make_source(raw, prog, 'pogcode82011')


def emit_codebot(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CodeBot wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'codebot82011')


def emit_rela(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rela wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'rela82011')


def emit_raytask(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Raytask wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import bstd.io;\n\n'
        'void Main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'raytask82011')


def emit_tusk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tusk wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'tusk82011')


def emit_plipi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lipi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'FN main\n'
        '{\n'
        '    OUT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '}\n'
    )
    return _make_source(raw, prog, 'plipi82011')


def emit_calcmlir(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'println "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    else:
        left, right = raw.split(D)
        prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'calcmlir82011')


wrap = {
    'pogcode82011': emit_pogcode,
    'codebot82011': emit_codebot,
    'rela82011': emit_rela,
    'raytask82011': emit_raytask,
    'tusk82011': emit_tusk,
    'plipi82011': emit_plipi,
    'calcmlir82011': emit_calcmlir,
}


# --- Positive controls ---

_POG_CTRL_1 = """\
Kappa Twitch emote variables and math
PogU AYAYA string funny_emote
PogChamp {AYAYA}
PogU math1 int 6
PogU math2 float 8.32
BrainChamp {math1} - {math2}
"""

_POG_CTRL_2 = """\
Kappa inline Pog + PogChamp + expressions
Pog hello
Pog  world!
PogChamp
PogU a int 7
PogU b int 5
PogU c int 9
BrainChamp ({a} + {b}) * 2 - {c} / 3
"""

_POG_CTRL_3 = """\
PauseChamp 10
PogO
PogU tag string PogCode
PogU ver int 1
PogChamp {tag}-v{ver}
"""

_CODEBOT_CTRL_1 = """\
% Recursive factorial in BotScript
function fact(x){
if(x=1){
return x
}
return x * fact(x-1)
}
print(fact(5))
"""

_CODEBOT_CTRL_2 = """\
function sum(a,b){
return a + b
}
arr = [10, 20, 30]
i = 0
tot = 0
While(i<length(arr)){
tot = sum(tot, arr[i])
i = i + 1
}
print("sum=" + castString(tot))
"""

_CODEBOT_CTRL_3 = """\
img = createImage(4, 4)
setPixel(img, 1, 2, 10, 20, 30)
px = getPixel(img, 1, 2)
if((px[1]=20) & !(1>2)){
print(castInteger("12") + px[2])
}else{
print("wrong!")
}
"""

_RELA_CTRL_1 = """\
stuff = [1, 3, 5]
stuff[#stuff] = 7
function test() return 1, 2, 3 end
alpha = [10, 20]
beta = [alpha..., 30]
print(test(), [test()])
print(stuff, beta)
"""

_RELA_CTRL_2 = """\
stuff = [1, 3, 5]
for i in #stuff
    print("$i : $(stuff[i])")
end
m = { apples = 1, oranges = 2 }
for k, v in m
    print("$k=$v")
end
print(if 10 > 5 "yes" else "no" end)
"""

_RELA_CTRL_3 = """\
min = lib.min
print(min(2, 1, 3))
print("abcd" ~ "(ab)(c)")
i = 0
sum = 0
while i < 6
    i = i + 1
    if i == 3 continue end
    if i == 6 break end
    sum = sum + i
end
print(sum)
"""

_RAY_CTRL_1 = """\
import bstd.io;

int Add(int a, int b) {
    return a + b;
}

void Main() {
    var x = Add(38, 4);
    if (x == 42) {
        print($"Answer: {x}");
    } else {
        print("bad");
    }
}
"""

_RAY_CTRL_2 = """\
class Counter {
    int val = 0;
    void Inc(int step) {
        this.val = this.val + step;
    }
}

void Main() {
    var c = new Counter();
    var i = 0;
    while (i < 3) {
        c.Inc(5);
        i += 1;
    }
    print($"count={c.val}");
}
"""

_RAY_CTRL_3 = """\
void Main() {
    var gen = Generator.Range(0, 10, 2);
    var total = 0;
    while (gen.HasNext()) {
        total += gen.Next();
    }
    var fn = (x) => x * 2;
    var g2 = Generator.From([10, 20, 30]);
    print($"total={total} list={g2.ToList()} fn={fn(7)}");
}
"""

_TUSK_CTRL_1 = """\
name: str = "Alice"
age = 30

def add(a: int, b: int) -> int
    return a + b
end

print name
print add(age, 12)
"""

_TUSK_CTRL_2 = """\
double = fn x: int -> x * 2
increment = fn x: int -> x + 1
square = fn (x: int) -> x * x

result = 3 |> double |> increment |> square
nums = [1, 2, 3, 4, 5]
evens = filter(fn x: int -> x % 2 == 0, nums)
doubled = map(double, evens)
print result
print doubled
"""

_TUSK_CTRL_3 = """\
a, b = (7, 8)
score = a * b + 34
if score >= 90
    print "A"
elif score >= 75
    print "B"
else
    print "C"
end

tot = 0
for i in range(5)
    tot = tot + i
end
print tot
"""

_PLIPI_CTRL_1 = """\
FN fib $n
{
    RET ( $n < 2 ) $n
    $a = $n - 1
    $b = $n - 2
    CALL fib $a -> $a
    CALL fib $b -> $b
    $a = $b + $a
    RET $a
}

FN main
{
    $i = 1
    LOOP ( $i <= 5 )
    {
        CALL fib $i -> $b
        OUT $i "->" $b
        $i = $i + 1
    }
}
"""

_PLIPI_CTRL_2 = """\
FN sumArr $a-len
{
    $i = 0
    $s = 0
    LOOP ( $i < $a-len )
    {
        $s = $s + $a[$i]
        $i = $i + 1
        EXIT ( $s > 10 )
    }
    RET $s
}

FN main
{
    ARR $nums 3
    $nums[0] = 4
    $nums[1] = 5
    $nums[2] = 6
    $nums-len = 4
    $nums[3] = 7
    CALL sumArr $nums-len -> $ans
    IS ( $ans <> 15 .. $nums-len >< 3 )
    {
        OUT "ok" $ans
    }
    NONE
    {
        OUT "fail"
    }
}
"""

_PLIPI_CTRL_3 = """\
FN main
{
    $a = "naman"
    $b = "Naman"
    $p = 2 - $a
    $q = $a - 2
    $r = 2 / $a
    $s = $a / 2
    IS ( $a [] $b ++ 0 )
    {
        OUT $p $q $r $s ($p * 2)
    }
}
"""

_CALC_CTRL_1 = """\
let rec fact n = if n <= 1 then 1 else n * fact (n - 1) in
let inc x = x + 1 in
let dbl x = x * 2 in
let s = [1; 2; 3] |> map (inc >> dbl) |> sum in
println (sprintf "%d:%d" (fact 5) s)
"""

_CALC_CTRL_2 = """\
type shape = Circle of int | Rect of int * int

let area s =
    match s with
    | Circle r -> 3 * r * r
    | Rect (w, h) -> w * h

let tag x =
    match x with
    | 1 | 2 | 3 -> "small"
    | n when n > 10 -> "big"
    | _ -> "mid"

println (map area [Circle 2; Rect (3, 4)])
println (tag 2 + ":" + tag 15 + ":" + (defaultValue 99 (tryHead [] |> fun o -> o) |> toString))
"""

_CALC_CTRL_3 = """\
type point = { x: int; y: int }
let p = { x = 1; y = 2 } in
let p2 = { p with x = 10 } in
let r = ref 0 in
for i = 1 to 3 do incr r done;
let msg = try failwith "boom" with Failure m -> m in
println ($"p={p2.x},{p2.y} r={!r} ex={msg}")
"""


SPECS = {
    'pogcode82011': (
        'PogCode',
        'PogCode Twitch-emote esolang (PogChamp/Pog/PogU/BrainChamp/Kappa/{var} interpolation) / CPython WASI',
        'https://github.com/Suprnova/PogCode',
        [
            (_POG_CTRL_1, 'funny_emote\n-2.32\n'),
            (_POG_CTRL_2, 'hello world!\n21\n'),
            (_POG_CTRL_3, 'PogCode-v1\n'),
        ],
        [
            'NotACmd hello\n',
            'BrainChamp {missing} + 1\n',
        ],
    ),
    'codebot82011': (
        'CodeBot',
        'BotScript scripting language (variables/arrays/images/functions/recursion/if-else/while/casts/print) / CPython WASI',
        'https://github.com/JoshBolitho/CodeBot',
        [
            (_CODEBOT_CTRL_1, '120\n'),
            (_CODEBOT_CTRL_2, 'sum=60\n'),
            (_CODEBOT_CTRL_3, '42\n'),
        ],
        [
            'function throwError(){\nprint()\n}\nthrowError()\n',
            'if(1<2){\nprint("unclosed")\n',
        ],
    ),
    'rela82011': (
        'rela',
        'Rela Lua-inspired language (0-indexed vectors/spread/maps/if-expr/for/multiple-returns/$var/~-regex/lib) / CPython WASI',
        'https://github.com/seanpringle/rela',
        [
            (_RELA_CTRL_1, '1\t2\t3\t[1, 2, 3]\n[1, 3, 5, 7]\t[10, 20, 30]\n'),
            (_RELA_CTRL_2, '0 : 1\n1 : 3\n2 : 5\napples=1\noranges=2\nyes\n'),
            (_RELA_CTRL_3, '1\nabc\tab\tc\n12\n'),
        ],
        [
            'if 10 > 5 print("missing end")\n',
            'lib.assert(false, "boom")\n',
        ],
    ),
    'raytask82011': (
        'Raytask',
        'RayTask cross-platform language (import bstd.io/void Main/var/$"..."/class/Generator/lambdas/print) / CPython WASI',
        'https://github.com/MSTendo64/Raytask',
        [
            (_RAY_CTRL_1, 'Answer: 42\n'),
            (_RAY_CTRL_2, 'count=15\n'),
            (_RAY_CTRL_3, 'total=20 list=[10, 20, 30] fn=14\n'),
        ],
        [
            'void helper() { print("no main"); }\n',
            'void Main() { print("unclosed); }\n',
        ],
    ),
    'tusk82011': (
        'tusk',
        'Tusk statically-typed Python-morph language (def...end/fn-lambdas/|>-pipe/map/filter/if-elif-else-end/for) / CPython WASI',
        'https://github.com/dzhonragon/tusk',
        [
            (_TUSK_CTRL_1, 'Alice\n42\n'),
            (_TUSK_CTRL_2, '49\n[4, 8]\n'),
            (_TUSK_CTRL_3, 'A\n10\n'),
        ],
        [
            'x: int = "wrong_type"\nprint x\n',
            'if 1 < 2\n    print "no end"\n',
        ],
    ),
    'plipi82011': (
        'Project_Lipi-Programming-Language',
        'Lipi language (FN main/$var/ARR-$arr-len/IS-NONE/LOOP-EXIT/CALL->/comparators <> >< [] .. ++/OUT) / CPython WASI',
        'https://github.com/NamanAgarwal18/Project_Lipi-Programming-Language',
        [
            (_PLIPI_CTRL_1, '1 -> 1\n2 -> 1\n3 -> 2\n4 -> 3\n5 -> 5\n'),
            (_PLIPI_CTRL_2, 'ok 15\n'),
            (_PLIPI_CTRL_3, 'na an man nam nana\n'),
        ],
        [
            'FN main\n{\n    NONE IS ( 1 <> 1 )\n    {\n        OUT "bad"\n    }\n}\n',
            'FN helper\n{\n    OUT "no main"\n}\n',
        ],
    ),
    'calcmlir82011': (
        'calc-mlir',
        'Calc ML-style expression language (let/let rec/fun/match/ADTs/records/pipes |>/>>/sprintf/$"..."/println) / CPython WASI',
        'https://github.com/ohama/calc-mlir',
        [
            (_CALC_CTRL_1, '120:18\n'),
            (_CALC_CTRL_2, '[12; 12]\nsmall:big:99\n'),
            (_CALC_CTRL_3, 'p=10,2 r=3 ex=boom\n'),
        ],
        [
            'println (match 5 with | 1 -> "one")\n',
            'println (10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82011a.py', k], tests, ref)

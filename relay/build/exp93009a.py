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


def _emit_vo_piece(s, stmts):
    i = 0
    n = len(s)
    while i < n:
        j = i
        while j < n and 32 <= ord(s[j]) <= 126 and s[j] not in ('"', '\\'):
            j += 1
        if j > i:
            stmts.append('p("%s","' + s[i:j] + '")')
            i = j
        else:
            stmts.append(f'c("%c",{ord(s[i])})')
            i += 1


def emit_vo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = ['# "lib/stdio.vo"', 'p=printf_s', 'c=printf_i']
    _emit_vo_piece(left, stmts)
    stmts.append('p("%s","' + D + '")')
    _emit_vo_piece(right, stmts)
    prog = '\n'.join(stmts) + '\n'
    return _make_source(raw, prog, 'vo93009')


def _emit_pyr3_piece(s, stmts):
    i = 0
    n = len(s)
    while i < n:
        buf = []
        j = i
        while j < n:
            ch = s[j]
            o = ord(ch)
            if ch == '\n':
                buf.append('\\n')
                j += 1
            elif 32 <= o <= 126 and ch not in ('"', '\\'):
                buf.append(ch)
                j += 1
            else:
                break
        if buf:
            stmts.append('print("' + ''.join(buf) + '");')
            i = j
        else:
            codes = []
            while i < n:
                ch = s[i]
                o = ord(ch)
                if ch != '\n' and (o < 32 or o > 126 or ch in ('"', '\\')):
                    codes.append(str(o))
                    i += 1
                else:
                    break
            fmt = '%c' * len(codes)
            stmts.append(f'print("{fmt}", {", ".join(codes)});')


def emit_pyr3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    _emit_pyr3_piece(left, stmts)
    stmts.append('print("' + D + '");')
    _emit_pyr3_piece(right, stmts)
    prog = 'main :: () {\n' + '\n'.join(stmts) + '\n}\n'
    return _make_source(raw, prog, 'pyr393009')


wrap = {
    'vo93009': emit_vo,
    'pyr393009': emit_pyr3,
}


_VO_CTRL_1 = """\
# "lib/stdio.vo"

empty = { is_empty : int = 1 }

Node = {
    is_empty : int = 0
    value    : int = 0
    next            = empty
    () = @(v : int, n) { self.value := v  self.next := n }
}

range = @(lo : int, hi : int) {
    ? lo > hi { empty } { Node(lo, range(lo + 1, hi)) }
}

filter = @(list, pred) {
    ? list.is_empty { empty } {
        ? pred(list.value) {
            Node(list.value, filter(list.next, pred))
        } {
            filter(list.next, pred)
        }
    }
}

sieve = @(list) {
    ? list.is_empty { empty } {
        p : int = list.value
        Node(p, sieve(filter(list.next, @(n : int) { n % p != 0 })))
    }
}

print_list = @(list) {
    ? list.is_empty { } {
        printf_i("%d\\n", list.value)
        print_list(list.next)
    }
}

print_list(sieve(range(2, 25)))
"""

_VO_CTRL_2 = """\
# "lib/stdio.vo"
# "lib/stdlib.vo"

Animal = {
    sound : string = "..."
    speak  = @() { printf_s("%s\\n", self.sound) }
    () = @(s : string) { self.sound := s }
}

Dog = subtype(Animal, { sound : string = "Woof" })
Cat = subtype(Animal, {
    sound : string = "Meow"
    speak  = @() { printf_s("Cat says: %s\\n", self.sound) }
})
Poodle = subtype(Dog, { size : string = "small" })

a = Animal("Grunt")   a.speak()
d = Dog("Rex")        d.speak()
c = Cat("Whiskers")   c.speak()
p = Poodle("Fifi")    p.speak()

Counter = {
    _count : int = 0
    inc    = @() { self._count := self._count + 1 }
    value  = @() { self._count }
}

ctr = Counter()
ctr.inc()  ctr.inc()  ctr.inc()
printf_i("count=%d\\n", ctr.value())
printf_i("visible=%d\\n", size(ctr))
ctr >> @(k, v) { printf_s("slot=%s\\n", k) }
"""

_VO_CTRL_3 = """\
# "lib/stdio.vo"
# "lib/logic.vo"
# "lib/loops.vo"

? logic.not(0) { printf_s("%s\\n", "not0") }
? logic.and(@() { 1 }, @() { 1 }) { printf_s("%s\\n", "and11") }

total : int := 0
loops.for(1, 11, @(n : int) { total := total + n })
printf_i("sum=%d\\n", total)

acc : int := 0
loops.for_step(0, 10, 2, @(k : int) { acc := acc + k })
printf_i("even=%d\\n", acc)

i : int := 0
~{
    ? i >= 3 { \\ }
    printf_i("loop=%d\\n", i)
    i := i + 1
}

pt = { x : int = 7  y : int = 9 }
key = "y"
printf_i("dyn=%d\\n", pt.(key))
printf_i("flr=%d\\n", ifloor(3.9))
printf_s("ch=%s\\n", char_at("hello", 1))
"""

_VO_CTRL_4 = """\
# "lib/stdio.vo"

spec_puts = { lib : string = "libc.so.6"  abi : string = "c"
              symbol : string = "puts"
              params = { p1 : string = "cstring" }
              returns : string = "int" }
my_puts = $$ spec_puts

🐺 = "wolf"
café : int = 42
speed🚀 : int := 10
speed🚀 := speed🚀 + café
my_puts(🐺)
printf_i("spd=%d\\n", speed🚀)
"""


_PYR3_CTRL_1 = """\
half :: (x: s64) -> s64 {
    return x / 2;
}

area :: (w: f64, h: f64 = 2.5) -> f64 {
    return w * h;
}

main :: () {
    name := "Pyr3";
    count := 4;
    price := area(3.0);
    println("%-6s|%04d|%.2f|%x|%b", name, half(count), price, 255, 10);
    print("100%");
    print("\\n");
}
"""

_PYR3_CTRL_2 = """\
#import "arrays";

Color :: enum {
    Red;
    Green = 10;
    Blue;
}

Point :: struct {
    x: s64 = 1;
    y: s64 = 2;
}

main :: () {
    nums: Array(s64);
    nums.add(10);
    nums.add(20);
    nums.add(30);
    popped := nums.pop();
    p := Point { x = 5 };
    c := Color.Blue;
    total := p.x + p.y + popped;
    for v, i: nums {
        total += v * (i + 1);
    }
    println("%d|%d|%s", total, nums.count, c);
}
"""

_PYR3_CTRL_3 = """\
#import "maps";
#import "string";

main :: () {
    ages: Map(string, s64);
    ages["Ada"] = 36;
    ages["Grace"] = 85;
    assert(ages.contains("Ada"));

    b: Builder;
    b.add(to_upper("pyr"));
    b.add(":");
    b.add(ages["Ada"] + ages["Grace"]);
    res := b.to_string();
    assert(contains(res, "121"));
    println("%s|%s", res, substring(res, 0, 3));
}
"""

_PYR3_CTRL_4 = """\
#if OS == Linux && ARCH == X64 {
    TAG :: "lnx64";
} else {
    TAG :: "other";
}

#test "skipped during normal execution" {
    assert(false);
}

main :: () {
    mask := 0x0F;
    bits := 0b1010;
    acc := 0;
    i := 0;
    while i < 6 {
        i += 1;
        if i == 3 { continue; }
        if i == 5 { break; }
        acc += i;
    }
    ch := 'Z';
    println("%s|%d|%d|%c", TAG, mask + bits, acc, ch);
}
"""


SPECS = {
    'vo93009': (
        'vo',
        'Vo expression-oriented prototype language (hash {}, () constructors, _ delegation, ~{}/\\ loops, ? conditionals, @() callables, >> iter, $$ FFI, stdio/stdlib) / CPython WASI',
        'https://github.com/seanbutler/vo',
        [
            (_VO_CTRL_1, '2\n3\n5\n7\n11\n13\n17\n19\n23\n'),
            (_VO_CTRL_2, 'Grunt\nRex\nCat says: Whiskers\nFifi\ncount=3\nvisible=2\nslot=inc\nslot=value\n'),
            (_VO_CTRL_3, 'not0\nand11\nsum=55\neven=20\nloop=0\nloop=1\nloop=2\ndyn=9\nflr=3\nch=e\n'),
            (_VO_CTRL_4, 'wolf\nspd=52\n'),
        ],
        [
            '# "lib/stdio.vo"\n\\ \n',
            '# "lib/stdio.vo"\nx = 5\nx := 6\n',
            '# "lib/stdio.vo"\nx : int = "oops"\n',
            '# "lib/stdio.vo"\nprintf_i("%d\\n", 10 / 0)\n',
        ],
    ),
    'pyr393009': (
        'Pyr3',
        'Pyr3 statically-typed compiled language (:: procs/constants, := inference, -> returns, struct/enum, arrays/maps/string modules, #if/#test, print/println/format) / CPython WASI',
        'https://github.com/Natsu13/Pyr3',
        [
            (_PYR3_CTRL_1, 'Pyr3  |0002|7.50|ff|1010\n100%\n'),
            (_PYR3_CTRL_2, '87|2|Blue\n'),
            (_PYR3_CTRL_3, 'PYR:121|PYR\n'),
            (_PYR3_CTRL_4, 'lnx64|25|7|Z\n'),
        ],
        [
            'foo :: () -> s64 { return 1; }\n',
            'main :: () { assert(false); }\n',
            'main :: () { a := [1, 2]; println("%d", a[5]); }\n',
            'main :: () { println("%d", missing_var); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {k: '/tools/exp93009a.py' for k in SPECS}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93009a.py', k], tests, ref)

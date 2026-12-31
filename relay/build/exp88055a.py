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


# --- Wrappers ---

def emit_saytring(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Saytring say() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'saytring88055')


def emit_fei(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fei print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'fei88055')


def emit_bettersub(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn w(s:[]u8){#write(1,s.ptr,s.len);}\n'
        'fn main(){'
        'w("' + _escape_c_double(left) + '");'
        'w("' + D + '");'
        'w("' + _escape_c_double(right) + '");'
        '#exit(0);}\n'
    )
    return _make_source(raw, prog, 'bettersub88055')


wrap = {
    'saytring88055': emit_saytring,
    'fei88055': emit_fei,
    'bettersub88055': emit_bettersub,
}


# --- Positive controls & negative checks ---

_SAYTRING_CTRL_1 = """\
# Variables, string concatenation (+ ;) and suffix removal (- ;)
define base as ("hello")
define tag as ("-world-tmp")
define cleaned as (tag - "-tmp";)
set base as (base + cleaned;)
say(base)
define num as (40)
say(num + 2;)
"""

_SAYTRING_CTRL_2 = """\
# Dynamic properties, do..using..on, and chain calls
define text as ("a1b2c3d")
text has [digits, rev, sub]
text do reverse on rev
    -> do count_digit on text's digits
say(text's rev)
say(text's digits)
text do concate using ["XYZ"] -> do substring using [2, 8] on sub
say(text's sub)
"""

_SAYTRING_CTRL_3 = """\
# Conditionals, comparisons, get_length, get_char, conditional chain
define s as ("level7")
s has [length, ch, pal]
s do get_length on length
if s's length gt 4; then
  s do get_char using [s's length - 1;] on ch
  say("ch=" + s's ch;)
else
  say("short")
endif
"racecar" do reverse -> (if 1 eq 1; then do is_palindrome on s's pal)
say(s's pal)
"""

_FEI_CTRL_1 = """\
// Assigned keyword, is/equals, %, if/then/elf/else
var a assigned 17;
var b = 5;
var rem = a % b;
if rem is 0 then {
  print "divisible";
} elf rem equals 2 then {
  print "rem=2";
} else {
  print "other";
}
print !false;
"""

_FEI_CTRL_2 = """\
// Loops (for, while, do..while, repeat..until), break/continue, switch
var sum = 0;
for (var i = 0; i < 6; i = i + 1) {
  if i == 2 then continue;
  if i == 5 then break;
  sum = sum + i;
}
var k = 0;
do {
  k = k + 1;
} while k < 3;
repeat {
  k = k + 10;
} until k >= 13;
switch sum {
  case 8: { print k + sum; }
  default: { print "wrong"; }
}
"""

_FEI_CTRL_3 = """\
// Functions, recursion, and class inheritance with super
function fib(n) {
  if n <= 1 then return n;
  return fib(n - 1) + fib(n - 2);
}

class ParentClass {
  init(name) {
    this.name = name;
  }
  label() {
    return this.name;
  }
}

class ChildClass from ParentClass {
  init(name, age) {
    super.init(name);
    this.age = age;
  }
  summary() {
    print this.label();
    print this.age + fib(7);
  }
}

var c = ChildClass("Fei", 10);
c.summary();
"""

_BETTERSUB_CTRL_1 = """\
// Variables, explicit casts, while loop, slice mutation, #write/#exit
import "@std.sub";

fn write_digit(d: u8) {
    var buf: [1]u8;
    buf[0] = (48 as u8) + d;
    var s: []u8 = buf;
    #write(1, s.ptr, s.len);
}

fn write_u64(n: u64) {
    var digits: [20]u8;
    var count: u64 = 0;
    var v: u64 = n;
    if v == 0 {
        write_digit(0 as u8);
        return;
    }
    while v > 0 {
        digits[count] = ((v % 10) as u8) + (48 as u8);
        v = v / 10;
        count = count + 1;
    }
    while count > 0 {
        count = count - 1;
        var p: []u8 = @slice(digits, count, count + 1);
        #write(1, p.ptr, p.len);
    }
}

fn main() {
    var a: i32 = -3.7 as i32;
    var b: u64 = (a + 45) as u64;
    var msg: []u8 = "val=";
    #write(1, msg.ptr, msg.len);
    write_u64(b);
    var nl: []u8 = "\\n";
    #write(1, nl.ptr, nl.len);
    #exit(0);
}
"""

_BETTERSUB_CTRL_2 = """\
// Generics, pointers, structs, @size_of
struct Pair<T> {
    first: T,
    second: T,
}

fn swap<T>(a: *T, b: *T) {
    var tmp: T = a.*;
    a.* = b.*;
    b.* = tmp;
}

fn write_u8_dec(v: u8) {
    var buf: [3]u8;
    buf[0] = 48 + (v / 100);
    buf[1] = 48 + ((v / 10) % 10);
    buf[2] = 48 + (v % 10);
    var s: []u8 = buf;
    #write(1, s.ptr, s.len);
}

fn main() {
    var p: Pair<u8> = @Pair<u8>{ .first = 12, .second = 34 };
    swap(&p.first, &p.second);
    var sz: u64 = @size_of(Pair<i32>);
    write_u8_dec(p.first);
    var sep: []u8 = ":";
    #write(1, sep.ptr, sep.len);
    write_u8_dec(p.second);
    #write(1, sep.ptr, sep.len);
    write_u8_dec(sz as u8);
    var nl: []u8 = "\\n";
    #write(1, nl.ptr, nl.len);
}
"""

_BETTERSUB_CTRL_3 = """\
// Fixed arrays, slices, c-strings, control flow with break/continue
fn write_slice(s: []u8) {
    #write(1, s.ptr, s.len);
}

fn main() {
    var buf: [8]u8 = "abcdefgh";
    var sub: []u8 = @slice(buf, 2, 6);
    sub[0] = 88;
    var i: u64 = 0;
    var acc: u64 = 0;
    while i < 10 {
        i = i + 1;
        if i == 3 {
            continue;
        }
        if i == 6 {
            break;
        }
        acc = acc + i;
    }
    if acc == 12 and true {
        write_slice(sub);
    } elseif false {
        write_slice("bad");
    } else {
        write_slice("none");
    }
    var cs: *u8 = c"!";
    #write(1, cs, 1);
    #write(1, c"\\n", 1);
}
"""


SPECS = {
    'saytring88055': (
        'Saytring',
        'Saytring string-processing language (define/set, has/\'s properties, do..using..on & -> chain calls, if/then/else/endif, gt/lt/ge/le/eq/ne and +/- with ;, say(), # comments) / CPython WASI',
        'https://github.com/GowayLee/Saytring',
        [
            (_SAYTRING_CTRL_1, 'hello-world\n42\n'),
            (_SAYTRING_CTRL_2, 'd3c2b1a\n3\nb2c3dX\n'),
            (_SAYTRING_CTRL_3, 'ch=7\ntrue\n'),
        ],
        [
            'say("unterminated\n',
            'say(undefined_var)\n',
            'if 1 eq 1; then say("no endif")\n',
            'say("a" + "b")\n',
            '"abc" do nonexistent_fn\n',
        ],
    ),
    'fei88055': (
        'BytecodeInterpreter',
        'Fei dynamically typed imperative/OOP language (// comments, var with =/assigned, ==/is/equals, %, if..then/elf..then/else, while/for/do..while/repeat..until, switch/case/default, break/continue, function/return, class..from with init/this/super, print) / CPython WASI',
        'https://github.com/fairywreath/BytecodeInterpreter',
        [
            (_FEI_CTRL_1, 'rem=2\ntrue\n'),
            (_FEI_CTRL_2, '21\n'),
            (_FEI_CTRL_3, 'Fei\n23\n'),
        ],
        [
            'print "unterminated\n',
            'print 123\n',
            'print unknown_var;\n',
            'break;\n',
            'class A from missing {} \n',
        ],
    ),
    'bettersub88055': (
        'better_sub_pl',
        'sub2_lang statically typed systems language (// comments, import, i8-u64/f32/f64/bool, range-checked as casts, var, if/elseif/else, while/break/continue, fn const-ref params, struct/@Struct, generics/@size_of, [N]T/[]T/@slice bounds checks, *T pointers, c-strings, #write/#exit) / CPython WASI',
        'https://github.com/Sublime12/better_sub_pl',
        [
            (_BETTERSUB_CTRL_1, 'val=42\n'),
            (_BETTERSUB_CTRL_2, '034:012:008\n'),
            (_BETTERSUB_CTRL_3, 'Xdef!\n'),
        ],
        [
            'fn main() { var s: []u8 = "unterminated\n',
            'fn bad(x: i32) { x = 5; } fn main() { bad(1); }\n',
            'fn main() { var a: i32 = 1; var b: u64 = a; }\n',
            'fn main() { var a: i32 = -1; var b: u8 = a as u8; }\n',
            'fn main() { var a: [2]u8 = "hi"; var x: u8 = a[5]; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88055a.py', k], tests, ref)

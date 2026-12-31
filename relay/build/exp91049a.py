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


def emit_pluma(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pluma wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'def main = fun {\n  print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n}\n'
    return _make_source(raw, prog, 'pluma91049')


def emit_pataru(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Nya.line("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'pataru91049')


def emit_xeno(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xeno wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nhalt\n'
    return _make_source(raw, prog, 'xeno91049')


def emit_minilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MiniLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'minilang91049')


def emit_carbun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['byte _ch', 'sub main']

    def _emit_part(part):
        buf = []

        def _flush():
            if buf:
                lines.append('  echo bytes "' + ''.join(buf) + '"')
                buf.clear()

        for c in part:
            o = ord(c)
            if c == '\n':
                _flush()
                lines.append('  nl')
            elif c == '"' or o < 32 or o == 127:
                _flush()
                lines.append(f'  setchar _ch {o}')
                lines.append('  echo bytes _ch')
            else:
                buf.append(c)
        _flush()

    _emit_part(left)
    lines.append('  echo bytes "' + D + '"')
    _emit_part(right)
    lines.append('end sub')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'carbun91049')


def emit_pinkerton(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pinkerton wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'writeln "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'pinkerton91049')


wrap = {
    'pluma91049': emit_pluma,
    'pataru91049': emit_pataru,
    'xeno91049': emit_xeno,
    'minilang91049': emit_minilang,
    'carbun91049': emit_carbun,
    'pinkerton91049': emit_pinkerton,
}


_PLUMA_CTRL_1 = """\
enum tree {
  empty
  node int tree tree
}

def sum = fun t {
  when t is empty { 0 }
  is node n l r { n + sum l + sum r }
}

def main = fun {
  let t = node 1 (node 2 empty empty) (node 3 empty empty)
  print (sum t)
}
"""

_PLUMA_CTRL_2 = """\
trait showable a {
  show :: a -> string
}

implement showable int {
  def show = fun x { to-string x }
}

implement showable bool {
  def show = fun b { when b is true { "yes" } else { "no" } }
}

def main = fun {
  print (show 42)
  print (show true)
  print (show false)
}
"""

_PLUMA_CTRL_3 = """\
enum option a {
  some a
  none
}

trait ord a {
  compare :: a -> a -> ordering
}

implement ord (option a) where (ord a) {
  def compare = fun x y {
    when x is some xv {
      when y is some yv { compare xv yv } is none { gt }
    }
    is none {
      when y is some _v { lt } is none { eq }
    }
  }
}

def main = fun {
  print (compare (some 3) (some 7))
  print (compare (some 3) none)
  print (compare none none)
}
"""

_PLUMA_CTRL_4 = """\
def add = fun x y { x + y }

def main = fun {
  let inc = add 10
  print (inc 5)
  print "hello, pluma"
}
"""


_PATARU_CTRL_1 = """\
strn nome = "Pedro";
intn versao = 2;

Nya.line("Projeto: ");
Nya.wLine(nome);

ifn (versao >= 2) {
    Nya.wLine("Condicionais funcionando!");
}
nyse {
    Nya.wLine("Versao antiga");
}
"""

_PATARU_CTRL_2 = """\
intn saldo = -15;
floatn taxa = 2.5;
booln ativo = true;

ifn (saldo < 0) {
    ifn (ativo == true) {
        Nya.wLine("negativo-ativo");
    }
    nyse {
        Nya.wLine("negativo-inativo");
    }
}
nyse {
    Nya.wLine("positivo");
}
Nya.wLine(taxa);
"""

_PATARU_CTRL_3 = """\
intn a = 10;
intn b = 20;
booln ok = false;

ifn (a != b) {
    ifn (a <= 10) {
        ifn (b > 15) {
            Nya.line("ok:");
            Nya.wLine(ok);
        }
    }
}
"""

_PATARU_CTRL_4 = """\
strn msg = "Pataru";
intn code = 0;

ifn (code == 1) {
    Nya.wLine("one");
}
nyse {
    Nya.line(msg);
    Nya.wLine("-zero");
}
"""


_XENO_CTRL_1 = """\
// Basic arithmetic and loop
set sum 0
for i = 1 to 5
  set sum (sum + i)
endfor
print "sum="
print $sum
halt
print "unreachable"
"""

_XENO_CTRL_2 = """\
import math
set r (sqrt(16) + abs(-3)) * 2
set p 2 ^ 5
if r > 10 then
  print $r
else
  print "small"
endif
print $p
print max(3, 9)
halt
"""

_XENO_CTRL_3 = """\
set flag true
set name "Xeno"
if flag == true then
  print $name
endif
set rem 17 % 5
print $rem
halt
"""

_XENO_CTRL_4 = """\
set acc 1
for k = 2 to 4
  if k != 3 then
    set acc acc * k
  endif
endfor
print $acc
halt
"""


_MINILANG_CTRL_1 = """\
# Hello and variables
int x := 42;
str who := "Alice";
print "Answer:", x, "User:", who;
"""

_MINILANG_CTRL_2 = """\
float pi := 3.14;
bool ok := true;
bool no := false;
print 'values:', pi, ok, no;
"""

_MINILANG_CTRL_3 = """\
int neg := -7;
int copy := neg;
str tag := 'mini';
print tag, copy;
"""

_MINILANG_CTRL_4 = """\
str a := "alpha";
str b := "beta";
print a;
print b;
"""


_CARBUN_CTRL_1 = """\
#using <ioutils.l>
var x
sub test
  return "hi"
end sub
sub main
  test
  lastret x
  echo bytes x
  nl
  print_uint_w0 0
  nl
end sub
"""

_CARBUN_CTRL_2 = """\
#using <mathutils.l>
var a
var b
sub main
  setint a 5
  sqr a *b
  echo int b
  nl
  cube 3 *b
  echo int b
  nl
end sub
"""

_CARBUN_CTRL_3 = """\
var i
var sum
sub main
  setint i 1
  setint sum 0
  while i <= 4
    setop sum sum + i
    setop i i + 1
  end while
  if sum == 10
    echo bytes "sum10"
    nl
  end if
end sub
"""

_CARBUN_CTRL_4 = """\
#using <ioutils.l>
#using <byteutils.l>
byte buf [3]
sub main
  push_bytes *buf 0 65
  push_bytes *buf 1 66
  push_bytes *buf 2 67
  print_byte_array *buf 3
  nl
end sub
"""


_PINKERTON_CTRL_1 = """\
function isEven(x) := x mod 2 = 0
function powTwo(x) := pow(x, 2)

let result :=
    0..6
    |> filter(isEven)
    |> map(powTwo)
    |> sorted()

writeln join(result, ';')
"""

_PINKERTON_CTRL_2 = """\
function factorial(n)
begin
    if n = 0 then
        return 1
    return n * factorial(n - 1)
end

writeln factorial(5)
let label := select if 10 > 0 then "positive" else "negative"
writeln label
"""

_PINKERTON_CTRL_3 = """\
let letters := 'a'..'c'
if 'b' in letters then
    writeln "Found!"

let stepRange := 0..10 step 3
writeln join(stepRange, ',')
"""

_PINKERTON_CTRL_4 = """\
let arr := [3; 1; 4; 2]
let s := sorted(arr)
writeln s[2]
let n := 3
while n > 0 do
begin
    writeln n
    n := n - 1
end
"""


SPECS = {
    'pluma91049': (
        'pluma',
        'Pluma statically-typed functional language (def/fun curried closures, enum ADTs, when pattern matching, trait/implement typeclasses, print, to-string) / CPython WASI',
        'https://github.com/reidmit/pluma',
        [
            (_PLUMA_CTRL_1, '6\n'),
            (_PLUMA_CTRL_2, '42\nyes\nno\n'),
            (_PLUMA_CTRL_3, 'lt\ngt\neq\n'),
            (_PLUMA_CTRL_4, '15\nhello, pluma\n'),
        ],
        [
            'def x = 1\n',
            'def main = fun {\n  print unknown_ident\n}\n',
            'enum box { box int }\ndef main = fun {\n  when (box 1) is 2 { print "two" }\n}\n',
        ],
    ),
    'pataru91049': (
        'PataruCompiler',
        'Pataru typed imperative language (intn/floatn/strn/booln, negative literals, ifn/nyse nested conditionals, comparisons, Nya.line/Nya.wLine) / CPython WASI',
        'https://github.com/Pedrodev75/PataruCompiler',
        [
            (_PATARU_CTRL_1, 'Projeto: Pedro\nCondicionais funcionando!\n'),
            (_PATARU_CTRL_2, 'negativo-ativo\n2.5\n'),
            (_PATARU_CTRL_3, 'ok:false\n'),
            (_PATARU_CTRL_4, 'Pataru-zero\n'),
        ],
        [
            'intn x = "not-an-int";\n',
            'Nya.wLine(missing_var);\n',
            'intn x = 5\n',
        ],
    ),
    'xeno91049': (
        'Xeno-Language',
        'Xeno Language bytecode compiler and stack VM (set var expr, $var, arithmetic/pow, import math, if/then/else/endif, for/to/endfor, print, halt) / CPython WASI',
        'https://github.com/VLPLAY-Games/Xeno-Language',
        [
            (_XENO_CTRL_1, 'sum=\n15\n'),
            (_XENO_CTRL_2, '14\n32\n9\n'),
            (_XENO_CTRL_3, 'Xeno\n2\n'),
            (_XENO_CTRL_4, '8\n'),
        ],
        [
            'print $missing\n',
            'set x sqrt(9)\n',
            'if 1 < 2 then\nprint "unclosed"\n',
        ],
    ),
    'minilang91049': (
        'MiniLang-a-Toy-Compiler',
        'MiniLang typed educational language (int/float/str/bool := decls, single/double quotes, # comments, multi-arg print, input buffer validation) / CPython WASI',
        'https://github.com/devwithvansh/MiniLang-a-Toy-Compiler',
        [
            (_MINILANG_CTRL_1, 'Answer: 42 User: Alice\n'),
            (_MINILANG_CTRL_2, 'values: 3.14 true false\n'),
            (_MINILANG_CTRL_3, 'mini -7\n'),
            (_MINILANG_CTRL_4, 'alpha\nbeta\n'),
        ],
        [
            'int x := "oops";\n',
            'print undeclared_x;\n',
            'int x := 10\n',
        ],
    ),
    'carbun91049': (
        'Carbun',
        'Carbun low-level structured language (#using ioutils/mathutils/byteutils, var/byte/arrays, sub/return/lastret, setint/setchar/setop, if/while, echo, nl) / CPython WASI',
        'https://github.com/VoidSpace-soft/Carbun',
        [
            (_CARBUN_CTRL_1, 'hi\n0\n'),
            (_CARBUN_CTRL_2, '25\n27\n'),
            (_CARBUN_CTRL_3, 'sum10\n'),
            (_CARBUN_CTRL_4, 'ABC\n'),
        ],
        [
            'sub helper\n  echo bytes "no main"\nend sub\n',
            'var x\nsub main\n  setstr x "more_than_8_bytes"\nend sub\n',
            'sub main\n  print_uint_w0 5\nend sub\n',
        ],
    ),
    'pinkerton91049': (
        'PinkertonLang',
        'Pinkerton functional-imperative language (|> pipelines, .. step ranges, first-class functions, arrays, in, select if, while/do, writeln) / CPython WASI',
        'https://github.com/Vertiigor/PinkertonLang',
        [
            (_PINKERTON_CTRL_1, '0;4;16;36\n'),
            (_PINKERTON_CTRL_2, '120\npositive\n'),
            (_PINKERTON_CTRL_3, 'Found!\n0,3,6,9\n'),
            (_PINKERTON_CTRL_4, '3\n3\n2\n1\n'),
        ],
        [
            'writeln missing_var\n',
            'let x := 10 / 0\n',
            'if 1 = 1 then\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91049a.py', k], tests, ref)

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


def _escape_single(s):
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


def _escape_esoasm(s):
    out = []
    for c in s:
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


def emit_esoasm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'prs "' + _escape_esoasm(left) + D + _escape_esoasm(right) + '"\nend\n'
    return _make_source(raw, prog, 'esoasm82047')


def emit_pruv(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pruv wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println!("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'pruv82047')


def emit_dlq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DLQ wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'declare\n'
        '    out(s string) ext;\n'
        'facts\n'
        "    out('" + _escape_single(left) + D + _escape_single(right) + "');\n"
        'goal ?- out(X);\n'
    )
    return _make_source(raw, prog, 'dlq82047')


def emit_starling(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Starling wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'starling82047')


def emit_jsxl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jsx-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '<App>\n'
        '  <Print value={"' + _escape_c_double(left) + D + _escape_c_double(right) + '"}/>\n'
        '<App/>\n'
    )
    return _make_source(raw, prog, 'jsxl82047')


def emit_ccl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Custom_Coding_Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'ccl82047')


wrap = {
    'esoasm82047': emit_esoasm,
    'pruv82047': emit_pruv,
    'dlq82047': emit_dlq,
    'starling82047': emit_starling,
    'jsxl82047': emit_jsxl,
    'ccl82047': emit_ccl,
}


# --- Positive controls & negative checks ---

_ESOASM_CTRL_1 = """\
# Factorial of 5 using loop and registers
set %a $1
set %b $5
loop:
mul %a %b
sub %b $1
igt %b $1
jit loop
prs "5! = "
prn %a
nwl
end
"""

_ESOASM_CTRL_2 = """\
/* Subroutines, RAM pointer, and char output */
ram $3
set ptr $0
set &ptr $65
add ptr $1
set &ptr $66
set %c $2
call show_pair
end

show_pair:
set ptr $0
prc &ptr
set ptr $1
prc &ptr
prs ":"
prn %c
nwl
ret
"""

_ESOASM_CTRL_3 = """\
#!/usr/bin/asm
"set" %a "$0x0f"
set %b $0x0a
and %a %b
or %a $0x04
xor %a $0x01
ieq %a $15
calt ok
end
ok:
prs "bit="
prn %a
nwl
ret
"""

_PRUV_CTRL_1 = """\
pub fn discount(price: i64, percent: i64) -> i64
  requires 0 <= price && price <= 1_000_000_000
  requires 0 <= percent && percent <= 100
  ensures 0 <= result && result <= price
{
  return price - price * percent / 100;
}

fn main() {
  println!("d={}", discount(250, 20));
}
"""

_PRUV_CTRL_2 = """\
fn sum(a: [i64]) -> i64
  requires len(a) <= 1_000_000
  requires forall k in 0..len(a): a[k] >= -1_000_000_000 && a[k] <= 1_000_000_000
{
  let mut s: i64 = 0;
  let mut i: i64 = 0;
  while i < len(a)
    invariant 0 <= i && i <= len(a)
    invariant s >= -1_000_000_000 * i && s <= 1_000_000_000 * i
    decreases len(a) - i
  {
    s = s + a[i];
    i = i + 1;
  }
  return s;
}

fn main() {
  println!("{}", sum::sum(&[10, 20, 30, 40]));
}
"""

_PRUV_CTRL_3 = """\
fn gcd(a: i64, b: i64) -> i64
  requires a > 0 && b > 0
  ensures result > 0
{
  let mut x: i64 = a;
  let mut y: i64 = b;
  while y > 0
    invariant x > 0 && y >= 0
    decreases y
  {
    let t: i64 = x % y;
    x = y;
    y = t;
  }
  return x;
}

fn main() {
  println!("gcd={}", gcd(84, 30));
}
"""

_DLQ_CTRL_1 = """\
declare
    node(point string[2]) ext;
    arc(beg string[2], end_ string[2], len int) ext;
    path(num counter, old_ int, beg string[2], end_ string[2], len int);
facts
    node('a');
    node('b');
    node('c');
    arc('a', 'b', 4);
    arc('b', 'c', 5);
    arc('a', 'c', 12);
rules
    path(CNT, 0, P, P, 0) :- node(P);
    path(CNT, OLD, A, B, LAX + LXB) :- path(OLD, _, A, X, LAX), arc(X, B, LXB),
        ~{ path(_, _, A, X, L1), lt(L1, LAX) },
        ~{ path(_, _, A, B, L2), lt(L2, LAX + LXB) };
goal ?- path(_, _, 'a', 'c', D);
"""

_DLQ_CTRL_2 = """\
declare
    sale(dept string, amt int) ext;
    blocked(dept string) ext;
    total(dept string, s int);
facts
    sale('eng', 15);
    sale('eng', 27);
    sale('ops', 99);
    blocked('ops');
rules
    total(D, sum(A)) :- sale(D, A), ~blocked(D);
goal ?- total(D, S);
"""

_DLQ_CTRL_3 = """\
declare
    person(name string) ext;
    married(a string, b string) ext;
    seat(p string, tbl string);
facts
    person('ada');
    person('bob');
    married('ada', 'bob');
rules
    seat(P, 't1') :- person(P), ~seat(P, 't2');
    seat(P, 't2') :- person(P), ~seat(P, 't1');
weak
    penalty(1, 2) :- seat(X, T), seat(Y, T), married(X, Y), ne(X, Y);
    penalty(1, 1) :- seat('ada', 't2');
goal ?- seat('ada', T);
"""

_STARLING_CTRL_1 = """\
(type (tree a)
  leaf
  (node (tree a) a (tree a)))

(define (insert less x t)
  (match t
    (leaf (node leaf x leaf))
    ((node l v r)
     (cond ((less x v) (node (insert less x l) v r))
           ((less v x) (node l v (insert less x r)))
           (else t)))))

(define (tree-sum t)
  (match t
    (leaf 0)
    ((node l v r) (+ v (+ (tree-sum l) (tree-sum r))))))

(define t0 (insert < 5 (insert < 2 (insert < 8 leaf))))
(print (tree-sum t0))
"""

_STARLING_CTRL_2 = """\
(define (factorial n)
  (if (= n 0) 1 (* n (factorial (- n 1)))))

(print (factorial 30))
(print (pow 2 40))
"""

_STARLING_CTRL_3 = """\
(define (sum-to n acc)
  (if (= n 0)
      acc
      (sum-to (- n 1) (+ acc n))))

(define (twice f x) (f (f x)))

(print (sum-to 4000 0))
(print (twice (lambda (n) (* n n)) 3))
(print (map show '(1 2 3)))
"""

_JSXL_CTRL_1 = """\
<App>
   <Let id={"name"} value={"JSX"}/>
   <Let id={"num"} value={2 3 + 4 *}/>
   <If condition={num 15 greater}>
      <Print value={name}/>
      <Print value={num}/>
   <If/>
<App/>
"""

_JSXL_CTRL_2 = """\
<App>
   <For var={"i"} from={0} to={8}>
      <If condition={i 2 ==}>
         <Continue/>
      <If/>
      <If condition={i 5 greater}>
         <Break/>
      <If/>
      <Print value={i}/>
   <For/>
<App/>
"""

_JSXL_CTRL_3 = """\
<App>
   <Function id={"Sum"} args={"x","y"}>
      <Print value={x y +}/>
   <Function/>
   <Sum x={19} y={23}/>
   <Let id={"data"} value={[10, 20]}/>
   <Let id={"ignored"} value={30 data array.push()}/>
   <Print value={data array.length()}/>
   <Print value={1 data array.at()}/>
   <Print value={data array.pop()}/>
   <Print value={data}/>
<App/>
"""

_CCL_CTRL_1 = """\
print "Hello, Ahmedabad"
price = 40
qty = 6
mul price qty
mod 17 5
print price
"""

_CCL_CTRL_2 = """\
a = 15
b = a
add a b
div b 3
"""

_CCL_CTRL_3 = """\
x = 100
y = 7
div x y
mod x y
mul x y
"""


SPECS = {
    'esoasm82047': (
        'esoteric-assembly',
        'Esoteric Assembly (%a-%d registers, RAM &ad/ptr, arithmetic/logic/jumps/calls/labels, prs/prn/prc/nwl/end) / CPython WASI',
        'https://github.com/AvirukBasak/esoteric-assembly',
        [
            (_ESOASM_CTRL_1, '5! = 120\n'),
            (_ESOASM_CTRL_2, 'AB:2\n'),
            (_ESOASM_CTRL_3, 'bit=15\n'),
        ],
        [
            'set %a $1\nprn %a\n',
            'set "%a $5"\nend\n',
        ],
    ),
    'pruv82047': (
        'pruv',
        'Pruv contract-verified Rust-like language (requires/ensures/invariant/decreases/forall/checked bounds & math/println!) / CPython WASI',
        'https://github.com/pruv-lang/pruv',
        [
            (_PRUV_CTRL_1, 'd=200\n'),
            (_PRUV_CTRL_2, '100\n'),
            (_PRUV_CTRL_3, 'gcd=6\n'),
        ],
        [
            (
                'pub fn discount(price: i64, percent: i64) -> i64\n'
                '  requires 0 <= price && price <= 1_000_000_000\n'
                '  requires 0 <= percent && percent <= 100\n'
                '  ensures 0 <= result && result <= price\n'
                '{\n  return price - price * percent / 10;\n}\n'
                'fn main() {\n  println!("{}", discount(100, 10));\n}\n'
            ),
            (
                'fn main() {\n'
                '  let mut x: i64 = 3;\n'
                '  while x > 0 decreases x {\n'
                '    x = x + 1;\n'
                '  }\n'
                '}\n'
            ),
        ],
    ),
    'dlq82047': (
        'DLQ',
        'DLQ Quantified Datalog (declare/facts/rules/weak/goal/CNT/attributives [..]/~[..]/{..}/~{..}/aggregates) / CPython WASI',
        'https://github.com/dmytroletuchiy/DLQ',
        [
            (_DLQ_CTRL_1, '12\n9\n'),
            (_DLQ_CTRL_2, 'eng,42\n'),
            (_DLQ_CTRL_3, 't1\n'),
        ],
        [
            (
                'declare\n    x(v int) ext;\n'
                'facts\n    x(1);\n'
                'rules\n    incorr_db(\'bad\') :- x(1);\n'
                'goal ?- x(V);\n'
            ),
            (
                'declare\n    a(v int) ext;\n'
                'facts\n    a(1, 2);\n'
                'goal ?- a(V);\n'
            ),
        ],
    ),
    'starling82047': (
        'starling',
        'Starling Lisp-style typed functional language (type/define/match exhaustiveness/cond/lambda/tail calls/bigints) / CPython WASI',
        'https://github.com/Starscourge/starling',
        [
            (_STARLING_CTRL_1, '15\n'),
            (_STARLING_CTRL_2, '265252859812191058636308480000000\n1099511627776\n'),
            (_STARLING_CTRL_3, '8002000\n81\n(1 2 3)\n'),
        ],
        [
            (
                '(type (opt a) none (some a))\n'
                '(define (unwrap x)\n'
                '  (match x\n'
                '    ((some v) v)))\n'
                '(print (unwrap (some 1)))\n'
            ),
            '(print (+ 1 "two"))\n',
        ],
    ),
    'jsxl82047': (
        'jsx-language',
        'JSX-language stack-oriented JSX-syntax language (<App>/<Let>/<If>/<For>/<Break>/<Continue>/<Function>/<Print>/arrays) / CPython WASI',
        'https://github.com/Mohammad-Al-Refai/jsx-language',
        [
            (_JSXL_CTRL_1, 'JSX\n20\n'),
            (_JSXL_CTRL_2, '0\n1\n3\n4\n5\n'),
            (_JSXL_CTRL_3, '42\n3\n20\n30\n[10, 20]\n'),
        ],
        [
            '<App>\n  <Print value={1 +}/>\n<App/>\n',
            '<App>\n  <If condition={1 1 ==}>\n    <Print value={1}/>\n<App/>\n',
        ],
    ),
    'ccl82047': (
        'Custom_Coding_Language',
        'Custom_Coding_Language prefix-operator imperative language (print/=/add/mul/div/mod) / CPython WASI',
        'https://github.com/YashDhirajOza/Custom_Coding_Language',
        [
            (_CCL_CTRL_1, 'Hello, Ahmedabad\nprice = 40\nqty = 6\n240\n2\n40\n'),
            (_CCL_CTRL_2, 'a = 15\nb = 15\n30\n5\n'),
            (_CCL_CTRL_3, 'x = 100\ny = 7\n14\n2\n700\n'),
        ],
        [
            'x = 10\ndiv x 0\n',
            'add missing 5\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82047a.py', k], tests, ref)

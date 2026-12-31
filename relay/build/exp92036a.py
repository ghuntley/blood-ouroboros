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


def _escape_c_str(s):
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


def emit_lowent(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'module payload .\n'
        'use io .\n'
        'proc main input out cap io . output u8 . effects io .\n'
        'do\n'
        '  let n bool is_ok io.write_all out. 1 "' + _escape_c_str(left) + D + _escape_c_str(right) + '" . . .\n'
        '  return 0 .\n'
        'end .\n'
    )
    return _make_source(raw, prog, 'lowent92036')


def emit_goof3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Goof3 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'poof("' + _escape_c_str(left) + D + _escape_c_str(right) + '"):\n'
    return _make_source(raw, prog, 'goof392036')


def emit_bhlisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_str(left) + D + _escape_c_str(right) + '")\n'
    return _make_source(raw, prog, 'bhlisp92036')


wrap = {
    'lowent92036': emit_lowent,
    'goof392036': emit_goof3,
    'bhlisp92036': emit_bhlisp,
}


_LOWENT_CTRL_1 = """\
module arith .
use io .

rem Pure functions for wrapping, saturating, and checked integer widths
fn bump_wrap input a u8 . output u8 .
do
  return wrap_add a. 3 . .
end .

fn bump_sat input a u8 . output u8 .
do
  return sat_add a. 20 . .
end .

proc main input out cap io . output u8 . effects io .
do
  let w u8 bump_wrap 255 . .
  let s u8 bump_sat 250 . .
  let sum u32 add 0x2a 0b1010 . .
  guard eq w. 2 . else return 1 . .
  guard eq s. 255 . else return 1 . .
  guard eq sum. 52 . else return 1 . .
  let ok bool is_ok io.write_all out. 1 "lowent_arith:2:255:52\\n" . . .
  return 0 .
end .
"""

_LOWENT_CTRL_2 = """\
module shapes .
use io .

enum shape do
  circle r u32 .
  rect w u32 h u32 .
  dot .
end .

fn area input s shape . output u32 .
do
  match s. do
    case circle r do return mul 3 mul r. r. . . . end .
    case rect w h do return mul w. h. . . end .
    case dot do return 0 . end .
  end .
end .

proc main input out cap io . output u8 . effects io .
do
  let a1 u32 area circle 5 . . .
  let a2 u32 area rect 4 5 . . .
  let a3 u32 area dot. . .
  guard eq a1. 75 . else return 1 . .
  guard eq a2. 20 . else return 1 . .
  guard eq a3. 0 . else return 1 . .
  let ok bool is_ok io.write_all out. 1 "shapes:75|20|0\\n" . . .
  return 0 .
end .
"""

_LOWENT_CTRL_3 = """\
module flow .
use io .

struct rect do
  w u32 .
  h u32 .
end .

fn over2 input a u8 . output bool .
do
  return gt a. 2 . .
end .

fn sq input a u8 . output u64 .
do
  return wrap_mul widen u64 a. . widen u64 a. . . .
end .

fn plus input s u64 . input a u64 . output u64 .
do
  return wrap_add s. a. . .
end .

fn by_pipe input xs slice u8 . output u64 .
do
  return pipe xs. do
    filter over2 .
    map sq .
    fold 0 plus .
  end . .
end .

proc main input out cap io . output u8 . effects io .
do
  let p u64 by_pipe [1, 2, 3, 4, 5] . .
  let r rect rect 6 7 . .
  let ra u32 mul field r. w . field r. h . . .
  let sl usize len subslice [10, 20, 30, 40] 1 3 . . .
  guard eq p. 50 . else return 1 . .
  guard eq ra. 42 . else return 1 . .
  guard eq sl. 2 . else return 1 . .
  let ok bool is_ok io.write_all out. 1 "pipe=50|rect=42|sub=2\\n" . . .
  return 0 .
end .
"""

_LOWENT_CTRL_4 = """\
module bounds .
use io .

fn kept input xs slice u8 . input i usize . output u8 .
  requires lt i. len xs. . . .
do
  return idx xs. i. . .
end .

proc main input out cap io . output u8 . effects io .
do
  var total u32 0 .
  for x [3, 4, 8] do
    set total. add total. widen u32 x. . . .
  end .
  let k u8 kept [7, 8, 9] 2 . .
  guard eq total. 15 . else return 1 . .
  guard eq k. 9 . else return 1 . .
  let res result usize u8 io.write_all out. 1 "for=15|kept=9|" . .
  guard is_ok res. . else return 1 . .
  let n usize ok_value res. . .
  guard eq n. 14 . else return 1 . .
  let done bool is_ok io.write_all out. 1 "n=14\\n" . . .
  return 0 .
end .
"""


_GOOF3_CTRL_1 = """\
xD Recursive fibonacci and odd/even equals parity
phoof fib(whole_number @ n) ;}
  gif (n <= 1) ;}
    yeet n:
  ;{
  yeet fib(n - 2) + fib(n - 1):
;{

whole_number @ res ==== fib(7):
gif (res ===== 13) ;}
  poof("fib7=13"):
;{
"""

_GOOF3_CTRL_2 = """\
;) Multiline comment, four loop, wooloop, float, and booleans (;
whole_number @ acc == 0:
four (whole_number @ i ==== 1: i <= 4: i == i + 1) ;}
  acc ==== acc + i:
;{

whole_number @ c == 3:
wooloop (c > 0) ;}
  c == c - 1:
  acc == acc + 10:
;{

not_whole_number @ price == 1.5 + 2.5:
true_or_false @ ok == (acc === 40) && (price > 3.0) && !foof:
gif (ok === toof) ;}
  poof("loops_ok:40"):
;{
"""

_GOOF3_CTRL_3 = """\
xD Objects with # and ~ plus methods and string concatenation
array_of_chars @ who ======== "Doofus":
myObj == #
  whole_number @ x ~ 15,
  array_of_chars @ name ~ who,
  phoof sayHello(array_of_chars @ prefix) ;}
    poof(prefix + who):
  ;{
#:

gif (myObj.x = 15) ;}
  myObj.sayHello("hi:"):
;{
"""

_GOOF3_CTRL_4 = """\
CONSTANT_VARIABLE whole_number @ base == 20:
LOCAL_VARIABLE whole_number @ rem == 23 % 5:
GLOBAL_VARIABLE array_of_chars @ msg == "calc:":
gif ((base + rem * 2) === 26 && (base != rem) || foof) ;}
  poof(msg + "26"):
;{
"""


_BHLISP_CTRL_1 = """\
; Recursive and functional factorial + str/println
(defn fact-1 [a]
    (if (> a 1)
        (* a (fact-1 (- a 1)))
        1))

(defn fact-2 [n] (reduce * 1 (range 1 (inc n))))

(defn distinguish-number [n]
    (str n " is a " (if (>= n 0) "positive" "negative") " number"))

(println (str "f1=" (fact-1 5) "|f2=" (fact-2 6)))
(println (distinguish-number 10))
(println (distinguish-number -5))
"""

_BHLISP_CTRL_2 = """\
; Collections, let, fn, map, cond, and set operations
(let [xs (list 1 2 3)
      ys (map (fn [x] (* x 2)) xs)
      zs (conj ys 8)
      s (hash-set 10 20 30)
      m (assoc nil "k" 99)]
    (println (str (first zs) "|" (last zs) "|" (nth zs 2) "|" (count zs)))
    (println (str (contains? s 20) "|" (contains? s 99) "|" (contains? m "k")))
    (println (cond (< 5 2) "no" (= 3 3) "cond-ok")))
"""

_BHLISP_CTRL_3 = """\
; Java interop and try/catch/finally exceptions
(println (. substring "hello world" 6))
(println (* 2 (. parseInt @java.lang.Integer "21")))
(def msg
    (try
        (+ (/ (+ 5 1) 0) 5)
        (catch @java.lang.ArithmeticException e
            (do
                (println "An error occurred...")
                (. getMessage e)))
        (finally
            (println "Executing finally..."))))
(println msg)
"""

_BHLISP_CTRL_4 = """\
; Variadic math, print without newline, and exit
(print (str "sum=" (+ 1 2 3 4) "|"))
(print (str "diff=" (- 20 3 2) "|"))
(println (str "mm=" (min 9 4 7) ":" (max 9 4 7) ":" (mod 17 5)))
(exit 0)
(println "unreachable")
"""


SPECS = {
    'lowent92036': (
        'lowent_lang',
        'Lowent v1.58.1 low-entropy systems language (period-closed prefix forms, pure fn vs effectful proc with cap io/effects, requires contracts, checked/wrap_*/sat_* widths, struct/enum/match/pipe/for, io.write_all stdout) / CPython WASI',
        'https://github.com/rubidus-api/lowent_lang',
        [
            (_LOWENT_CTRL_1, 'lowent_arith:2:255:52\n'),
            (_LOWENT_CTRL_2, 'shapes:75|20|0\n'),
            (_LOWENT_CTRL_3, 'pipe=50|rect=42|sub=2\n'),
            (_LOWENT_CTRL_4, 'for=15|kept=9|n=14\n'),
        ],
        [
            'module leak .\nuse io .\nfn shout input out cap io . output bool .\ndo\n  return is_ok io.write_all out. 1 "hi\\n" . . .\nend .\n',
            'module ovf .\nfn bump input a u8 . output u8 .\ndo\n  return add a. 1 . .\nend .\nfn main output u8 .\ndo\n  return bump 255 .\nend .\n',
            'module con .\nfn head input xs slice u8 . output u8 .\n  requires gt len xs. . 0 . .\ndo\n  return idx xs. 0 . .\nend .\nfn main output u8 .\ndo\n  return head [] .\nend .\n',
        ],
    ),
    'goof392036': (
        'Goof3',
        'Goof3 statically-typed imperative language (xD/;) comments, : terminators, ;} ;{ closures, even-= assign vs odd-= eq, type @ decls, phoof/yeet/gif/four/wooloop/poof/yack, # ~ # objects) / CPython WASI',
        'https://github.com/kevinusername/Goof3',
        [
            (_GOOF3_CTRL_1, 'fib7=13\n'),
            (_GOOF3_CTRL_2, 'loops_ok:40\n'),
            (_GOOF3_CTRL_3, 'hi:Doofus\n'),
            (_GOOF3_CTRL_4, 'calc:26\n'),
        ],
        [
            'whole_number @ x == "wrong":\n',
            'poof(undeclared_var):\n',
            'gif (42) ;} poof("bad"): ;{\n',
            'poof(123):\n',
        ],
    ),
    'bhlisp92036': (
        'bh-lisp',
        'BH Lisp Clojure-inspired JVM Lisp (; comments, defn/fn/let/def, if/cond/do, try/catch/finally/throw, list/set/hash-set/range/reduce/map/conj/assoc/str, Java interop . @Class, print/println/exit) / CPython WASI',
        'https://github.com/kivBH/bh-lisp',
        [
            (_BHLISP_CTRL_1, 'f1=120|f2=720\n10 is a positive number\n-5 is a negative number\n'),
            (_BHLISP_CTRL_2, '2|8|6|4\ntrue|false|true\ncond-ok\n'),
            (_BHLISP_CTRL_3, 'world\n42\nAn error occurred...\nExecuting finally...\nDivision by zero\n'),
            (_BHLISP_CTRL_4, 'sum=10|diff=15|mm=4:9:2\n'),
        ],
        [
            '(> "hello" 1)\n',
            '(/ 10 0)\n',
            '(println missing-symbol)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92036a.py', k], tests, ref)

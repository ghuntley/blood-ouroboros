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


def _escape_wand_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '%':
            out.append('\\%')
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


def emit_oak(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Oak wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'oaklang84054')


def emit_stackc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main () (int) in\n'
        '    1 "' + _escape_c_double(left) + D + _escape_c_double(right)
        + '" dup 8 ptr.+ ptr.* swp int.* 1 syscall3 pop 0\n'
        'end\n'
    )
    return _make_source(raw, prog, 'stackc84054')


def emit_menai(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'menai84054')


def emit_wand(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_wand_double(left) + D + _escape_wand_double(right) + '"\n'
    return _make_source(raw, prog, 'wand84054')


def emit_roko(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    else:
        left, right = raw.split(D)
        prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'roko84054')


wrap = {
    'oaklang84054': emit_oak,
    'stackc84054': emit_stackc,
    'menai84054': emit_menai,
    'wand84054': emit_wand,
    'roko84054': emit_roko,
}


_OAK_CTRL_1 = """\
// Recursion and from-to-with loop
fn fib = (num n) :
    if n == 1 :
        => 0
    : elsif n == 2 :
        => 1
    : else :
        => fib(n - 1) + fib(n - 2)
    :
:

from 1 to 7 with i :
    print(i, fib(i))
:
"""

_OAK_CTRL_2 = """\
num one = 1
num three = 3
str label = "Oak"
arr items = [10, 20, 30, 40]

fn add = (num a, num b) :
    => a + b
:

print(label + "!", len(items))
print(add(one, three), index(items, 2))
"""

_OAK_CTRL_3 = """\
fn fizzBuzz = (num n) :
    from 1 to n with i :
        if i % 15 == 0 :
            print("FizzBuzz")
        : elsif i % 5 == 0 :
            print("Buzz")
        : elsif i % 3 == 0 :
            print("Fizz")
        : else :
            print(i)
        :
    :
:

fizzBuzz(15)
"""

_OAK_CTRL_4 = """\
bool flag = true
if flag == false :
    print("no")
: else :
    from 1 to 2 with r :
        from 1 to 2 with c :
            print(r, c)
        :
    :
:
num v = 4751
print((v + 109 % 10) * 2 - 4 - v * 2)
"""


_STACKC_CTRL_1 = """\
-- Hello with const and helper function
const STDOUT 1
const SYS_WRITE 1

func puts (string) () in
    dup 8 ptr.+ ptr.* swp int.* STDOUT swp rot swp SYS_WRITE syscall3 pop
end

func add_mul (int, int, int) (int) in
    + *
end

func main () (int) in
    2 3 4 add_mul 14 = if
        "ok:14\\n" puts
    else
        "bad\\n" puts
    fi
    0
end
"""

_STACKC_CTRL_2 = """\
data Point
    ( int x
    , int y
    )

func puts (string) () in
    dup 8 ptr.+ ptr.* swp int.* 1 swp rot swp 1 syscall3 pop
end

func main () (int) in
    10 20 Point.init
    dup 15 Point.x.set
    dup Point.x swp Point.y + 35 = if
        "point=35\\n" puts
    fi
    0 while dup 3 < loop
        "step\\n" puts
        1 +
    pool pop
    0
end
"""

_STACKC_CTRL_3 = """\
func puts (string) () in
    dup 8 ptr.+ ptr.* swp int.* 1 swp rot swp 1 syscall3 pop
end

func main () (int) in
    1 2 3 4 rot4
    match a b c d in
        a 2 = if b 3 = if c 4 = if d 1 = if
            "rot4:ok\\n" puts
        fi fi fi fi
    end
    16 ptr.alloc
    dup "ABCD" 8 ptr.+ ptr.* 4 ptr.@
    1 swp 4 1 syscall3 pop
    ptr.free
    "\\n" puts
    0
end
"""

_STACKC_CTRL_4 = """\
func puts (string) () in
    dup 8 ptr.+ ptr.* swp int.* 1 swp rot swp 1 syscall3 pop
end

func main () (int) in
    3 int.to_float 2.5 float.mul 7.5 float.= if
        7.9 float.to_int 7 = if
            "float:ok\\n" puts
        fi
    fi
    42 int.& dup int.* 42 = if
        int.sizeof 8 = if
            "ptr:ok\\n" puts
        fi
    fi
    ptr.free
    0
end
"""


_MENAI_CTRL_1 = """\
(let
  ((count-words
    (lambda (words)
      (fold-list
        (lambda (acc word)
          (dict-with acc word
            (integer+ 1 (dict-get acc word 0))))
        (dict) words)))
   (top-words
    (lambda (text n)
      (let ((words (string->list (string-downcase text) " "))
            (counts (count-words words))
            (pairs (sort-list
                     (lambda (a b) (integer>? (list-get a 1) (list-get b 1)))
                     (map-list (lambda (key)
                                 (list key (dict-get counts key)))
                               (dict-keys counts)))))
        (list-slice pairs 0 n)))))
  (top-words "the quick brown fox jumps over the lazy dog the fox runs" 3))
"""

_MENAI_CTRL_2 = """\
(let ((area (lambda (r) (float* 3.0 (float* r r))))
      (whole (float->integer (area (integer->float 4)))))
  (string-concat
    (string-upcase "area=")
    (integer->string whole)
    "\n"))
"""

_MENAI_CTRL_3 = """\
(let ((v (vector 10 20 30))
      (s (set-add (set 1 2) 3))
      (xs (list 7 8 9)))
  (list
    (vector-get (vector-set v 1 99) 1)
    (set-has? s 3)
    (match xs
      ((list a b c) (integer+ a (integer* b c)))
      (_ 0))))
"""

_MENAI_CTRL_4 = """\
(let ((fact (lambda (n)
              (if (integer<=? n 1)
                  1
                  (integer* n (fact (integer- n 1))))))
      (evens (filter-list (lambda (x) (integer=? (integer% x 2) 0)) (range 1 8))))
  (list (fact 6) evens (and #t (not #f))))
"""


_WAND_CTRL_1 = """\
uses {FS.Read, Shell(git)}

let timeout = 30s + 500ms |> Duration.to_ms
let quota = 2MB + 512KB |> Size.to_bytes
let msg = "t=%{timeout} q=%{quota}\n"
msg
"""

_WAND_CTRL_2 = """\
let parse = fn x ->
  if x > 0 then Ok x else Error "neg"

let describe = fn r ->
  match r with
  | Ok v -> "ok:%{v}"
  | Error why -> "err:%{why}"

let opt = Some 42
let a = parse 7 |> describe
let b = parse (-1) |> describe
let c = match opt with | Some n -> n | None -> 0
"%{a} %{b} %{c}\n"
"""

_WAND_CTRL_3 = """\
let nums = [1, 2, 3, 4, 5]
let doubled = List.map (fn x -> x * 2) nums
let big = List.filter (fn x -> x > 4) doubled
let total = List.fold_left (fn acc x -> acc + x) 0 big
let lines = String.lines "alpha\nbeta\ngamma" |> List.reverse |> String.concat ","
"%{lines}:%{total}\n"
"""

_WAND_CTRL_4 = """\
let deploy = fn _ ->
  let out = Shell.run! "git push" in
  "pushed:" ++ out

let res = handle deploy () with
| Shell!run _ k -> k "ok"

let aborted = handle Shell.run! "bad" with
| Shell!run _ _ -> "blocked"

"%{res}/%{aborted}\n"
"""


_ROKO_CTRL_1 = r"""; Church numeral encoding, addition, and decoding
(let
  add (\m n f x (m f (n f x)))
  two (church_numeral_encode 2)
  five (church_numeral_encode 5)
  in
  (church_numeral_decode (add two five)))
"""

_ROKO_CTRL_2 = r"""; IO sequencing and equality branching
(do
  (print "alpha")
  ((equals? 7 7) (print "eq-int") (print "neq-int"))
  ((equals? "x" "y") (print "eq-str") (print "neq-str"))
  (print 42))
"""

_ROKO_CTRL_3 = r"""; Lists, pairs, and Z-combinator factorial over Church numerals
(let
  Z (\f ((\x (f (\v (x x v)))) (\x (f (\v (x x v))))))
  mul (\m n f (m (n f)))
  pred (\n f x (n (\g h (h (g f))) (\u x) (\u u)))
  iszero (\n (n (\x false) true))
  one (church_numeral_encode 1)
  fact (Z (\self n (((iszero n) (\_ one) (\_ (mul n (self (pred n))))) 0)))
  pair (cons 10 20)
  xs (list 11 22 33)
  in
  (do
    (print (church_numeral_decode (fact (church_numeral_encode 5))))
    (print (pair true))
    (print (xs false true))))
"""

_ROKO_CTRL_4 = r"""; Reusable lazy IO thunk and nested let bindings
(let
  ping (print "ping")
  mul (\m n f (m (n f)))
  a (church_numeral_encode 6)
  b (church_numeral_encode 7)
  in
  (do
    ping
    ping
    (print (church_numeral_decode (mul a b)))))
"""


SPECS = {
    'oaklang84054': (
        'Oak-Programming-Language',
        'Oak imperative/functional language (num/str/arr/bool/fn declarations, => return, if/elsif/else, from..to..with loops, index/len, recursion, print) / CPython WASI',
        'https://github.com/clementmihailescu/Oak-Programming-Language',
        [
            (_OAK_CTRL_1, '1 0\n2 1\n3 1\n4 2\n5 3\n6 5\n7 8\n'),
            (_OAK_CTRL_2, 'Oak! 4\n4 30\n'),
            (_OAK_CTRL_3, '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n'),
            (_OAK_CTRL_4, '1 1\n1 2\n2 1\n2 2\n14\n'),
        ],
        [
            'num x = "bad"\n',
            'print(10 / 0)\n',
            'print(missing_var)\n',
        ],
    ),
    'stackc84054': (
        'stack-lang-c',
        'Stack statically-typed stack language (func/data/const/extern, int/bool/ptr/string/float, dup/swp/rot/rot4/pop/pick, ptr.alloc/free/+/./@, .&/.*, if/else/fi, match/in/end, while/loop/pool, syscall1/syscall3) / CPython WASI',
        'https://github.com/alexjercan/stack-lang-c',
        [
            (_STACKC_CTRL_1, 'ok:14\n'),
            (_STACKC_CTRL_2, 'point=35\nstep\nstep\nstep\n'),
            (_STACKC_CTRL_3, 'rot4:ok\nABCD\n'),
            (_STACKC_CTRL_4, 'float:ok\nptr:ok\n'),
        ],
        [
            'func helper () (int) in 1 end\n',
            'func main () (int) in "oops" end\n',
            'func main () (int) in 1 if 2 fi end\n',
        ],
    ),
    'menai84054': (
        'menai',
        'Menai pure functional S-expression language (let/lambda, strict integer+/float+/string-*/list/dict/set/vector ops, fold-list/map-list/filter-list/sort-list, if/match) / CPython WASI',
        'https://github.com/m6r-ai/menai',
        [
            (_MENAI_CTRL_1, '(("the" 3) ("fox" 2) ("quick" 1))\n'),
            (_MENAI_CTRL_2, 'AREA=48\n'),
            (_MENAI_CTRL_3, '(99 #t 79)\n'),
            (_MENAI_CTRL_4, '(720 (2 4 6) #t)\n'),
        ],
        [
            '(integer+ 1 2.0)\n',
            '(integer+ 1 missing)\n',
            '(match 5 (1 "one"))\n',
        ],
    ),
    'wand84054': (
        'wand',
        'Wand typed ML-style scripting language (uses manifest, let/in, fn, match Ok/Error/Some/None, |> pipes, %{...} interpolation, Duration/Size/Path/Glob domain types, List/String builtins, handle effects) / CPython WASI',
        'https://github.com/wand-lang/wand',
        [
            (_WAND_CTRL_1, 't=30500 q=2621440\n'),
            (_WAND_CTRL_2, 'ok:7 err:neg 42\n'),
            (_WAND_CTRL_3, 'gamma,beta,alpha:24\n'),
            (_WAND_CTRL_4, 'pushed:ok/blocked\n'),
        ],
        [
            'FS.glob /etc/hosts\n',
            'FS.read_file "missing.txt"\n',
            'match None with | Some x -> x\n',
        ],
    ),
    'roko84054': (
        'rokolisp',
        'RokoLisp embedded lambda-calculus + IO S-expression language (lambda/\\, let..in, do/>>, true/false, cons/nil/list, equals?, church_numeral_encode/decode, print, ; comments) / CPython WASI',
        'https://github.com/TristanCacqueray/rokolisp',
        [
            (_ROKO_CTRL_1, '7\n'),
            (_ROKO_CTRL_2, 'alpha\neq-int\nneq-str\n42\n'),
            (_ROKO_CTRL_3, '120\n10\n22\n'),
            (_ROKO_CTRL_4, 'ping\nping\n42\n'),
        ],
        [
            'missing_var\n',
            '(church_numeral_encode "abc")\n',
            '(print 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84054a.py', k], tests, ref)

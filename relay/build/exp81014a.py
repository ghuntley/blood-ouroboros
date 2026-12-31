"""Builder module for Wave 810 Lane 14 (exp81014): NOS, ligmascript, singulisp."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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


def _escape_double(s):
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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_nos(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        "fn main(def cmd_arguments stack<s>) {\n"
        "    out('" + _escape_single(left) + D + _escape_single(right) + "');\n"
        "}\n"
    )
    return _make_source(raw, prog, 'nos81014')


def emit_ligmascript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '"' + _escape_double(left) + D + _escape_double(right) + '" .\n'
    return _make_source(raw, prog, 'ligmascript81014')


def emit_singulisp(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = (
            '#[external]\n'
            '(defn main [] -> ()\n'
            '  (println! "' + _escape_double(left) + D + _escape_double(right) + '"))\n'
        )
    else:
        left, right = raw.split(D)
        prog = (
            '#[external]\n'
            '(defn main [] -> ()\n'
            '  (print! "' + _escape_double(left) + D + _escape_double(right) + '"))\n'
        )
    return _make_source(raw, prog, 'singulisp81014')


labels = {
    'nos81014': ['NOS', 'Rust-hosted language (def/fn/rtn/loop/loop.on/stack<T>/out) / QuickJS'],
    'ligmascript81014': ['ligmascript', 'Stack-oriented list & arithmetic language (lambda/set/do/repeat/list/list:print/./cr) / QuickJS'],
    'singulisp81014': ['singulisp', 'Statically typed SoA/SPMD Lisp (defstruct/defn/#[no-alloc]/spmd/spmd/reduce/println!) / QuickJS'],
}

wrap = {
    'nos81014': emit_nos,
    'ligmascript81014': emit_ligmascript,
    'singulisp81014': emit_singulisp,
}

bad = {
    'nos81014': [
        '',
        'def x i = 1',  # missing semicolon
        "fn main(def a stack<s>) { out('unterminated); }",
        'def x i = 1 / 0;',
    ],
    'ligmascript81014': [
        '',
        '(lambda 1 2 +',  # unmatched paren
        '"unterminated',
        '1 0 / .',
        'undefined_symbol_check',
    ],
    'singulisp81014': [
        '',
        '(defn main [] -> () (println! "unterminated))',
        '(defn main [] -> () (/ 10 0))',
        '#[no-alloc] (defn bad_alloc [] -> () (SoaVec 1 2)) (defn main [] -> () (bad_alloc))',
    ],
}


_NOS_CTRL1 = """\
/* BASIC NOS MATH & TYPES */
def label s = 'sum=';
def ok b = fls;
fn add (def n1 f, def n2 f)->i {
    rtn n1 + n2;
}
fn main (def cmd_arguments stack<s>) {
    def a i = 14;
    def b f = 22;
    out(label, add(a, b), ',ok=', ok, '\\n');
}
"""

_NOS_CTRL2 = """\
fn range(def number f)->stack<f> {
    def numbers stack<f> = [];
    def counter i = 0;
    loop(fn(){
        numbers.add(counter);
        counter++;
        if(counter == number){
            breack;
        }
    });
    return numbers;
}
fn evenNumbers(def number f)->stack<f> {
    def numbers stack<f> = [];
    loop.on(range(number), fn(_i){
        if((_i % 2) == 0){
            numbers.add(_i);
        }
    });
    return numbers;
}
fn main (def cmd_arguments stack<s>) {
    out(evenNumbers(9), '\\n');
}
"""

_NOS_CTRL3 = """\
fn fact(def n i)->i {
    if (n <= 1) {
        rtn 1;
    } else {
        rtn n * fact(n - 1);
    }
}
fn main (def cmd_arguments stack<s>) {
    def v i = i.parse('6');
    out('fact=', fact(v), '\\n');
}
"""

_LIGMA_CTRL1 = '"hello world" . cr\n'

_LIGMA_CTRL2 = """\
; Fibonacci sequence from README
fibonacci (lambda
    dup 0 == if (
        drop 0
    ) else (
        dup 1 == if (
            drop 1
        ) else (
            dup 1 - fibonacci
            over 2 - fibonacci
            + swap drop
        )
    )
) set

"f(5): " . 5 fibonacci . cr
"f(6): " . 6 fibonacci . cr
"f(7): " . 7 fibonacci . cr
"""

_LIGMA_CTRL3 = """\
; Reverse linked list from README
reverse-list (lambda
    nil swap
    (lambda
        dup next
        rot rot
        over over
        swap setnext
        swap drop
        swap
        dup nil ==
        if (return)
    repeat) do
    drop
) set

(list 1 2 3 4 5) dup
"list:     " . list:print cr
reverse-list
"reversed: " . list:print cr
"""

_SINGU_CTRL1 = """\
#[external]
(defn main [] -> ()
  (println! "Hello, Singulisp!"))
"""

_SINGU_CTRL2 = """\
(defstruct Point
  (x : f32)
  (y : f32)
  (z : f32))

#[no-alloc]
#[fp-mode :fast]
(defn nearest_distance_sq
  [(points : [& [SoaVec Point]])
   (query : Vec3)] -> f32
  (let qx query.x)
  (let qy query.y)
  (let qz query.z)
  (let count (SoaVec/len points))

  #[spmd :width 8 :require]
  (spmd [i count]
    (let dx (- (SoaVec/get-field points i x) qx))
    (let dy (- (SoaVec/get-field points i y) qy))
    (let dz (- (SoaVec/get-field points i z) qz))

    (spmd/reduce min (f32/INF)
      (+ (+ (* dx dx) (* dy dy))
         (* dz dz)))))

#[external]
(defn main [] -> ()
  (let pts (SoaVec
    (Point 10 10 10)
    (Point 1 2 3)
    (Point 2 4 4)))
  (let q (Vec3 1 2 1))
  (println! "nearest_d2=" (nearest_distance_sq pts q)))
"""

_SINGU_CTRL3 = """\
(defn fact [(n : i32)] -> i32
  (if (<= n 1)
    1
    (* n (fact (- n 1)))))

#[external]
(defn main [] -> ()
  (let r (+ (fact 5) 3))
  (println! "res=" r))
"""


def register(reg):
    reg(
        'nos81014',
        'qjs',
        ['--std', '--script', '/tools/exp81014a_nos81014.js'],
        [
            (_NOS_CTRL1, 'sum=36,ok=fls\n'),
            (_NOS_CTRL2, '[0, 2, 4, 6, 8]\n'),
            (_NOS_CTRL3, 'fact=720\n'),
            (emit_nos('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'https://github.com/LUK3D/NOS',
    )
    reg(
        'ligmascript81014',
        'qjs',
        ['--std', '--script', '/tools/exp81014a_ligmascript81014.js'],
        [
            (_LIGMA_CTRL1, 'hello world\n'),
            (_LIGMA_CTRL2, 'f(5): 5\nf(6): 8\nf(7): 13\n'),
            (_LIGMA_CTRL3, 'list:     [1, 2, 3, 4, 5]\nreversed: [5, 4, 3, 2, 1]\n'),
            (emit_ligmascript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'https://github.com/racenis/ligmascript',
    )
    reg(
        'singulisp81014',
        'qjs',
        ['--std', '--script', '/tools/exp81014a_singulisp81014.js'],
        [
            (_SINGU_CTRL1, 'Hello, Singulisp!\n'),
            (_SINGU_CTRL2, 'nearest_d2=4\n'),
            (_SINGU_CTRL3, 'res=123\n'),
            (emit_singulisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'https://github.com/singulisp/singulisp',
    )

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


def emit_useless(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('useless-programming-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '",string);\n'
    return _make_source(raw, prog, 'useless83001')


def emit_ntha(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ntha wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(begin\n  (print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"))\n'
    return _make_source(raw, prog, 'ntha83001')


wrap = {
    'useless83001': emit_useless,
    'ntha83001': emit_ntha,
}


_USELESS_CTRL_1 = """\
// toggle_debug;
int x0 = 0;
int x1 = 1;
int N = 10; // Nth fibonacci number to be calculated
int temp = 0;
for(int i=0: N : 1 )
{
    temp = x1;
    x1 = x1 + x0;
    x0 = temp;
};
print("Fib number:",string);
print(x1,int);

int can_it_do_fib = 1;
int can_it_do_functions = 0;

switch(can_it_do_fib+can_it_do_functions)
{
    case(0)
    {
        print("this is completely useless",string);
    };
    case(1)
    {
        if(can_it_do_fib)
        {
            print("at least it can do fibonacci",string);
        }
        else
        {
            print("at least it can do functions",string);
        };
    };
    default
    {
        print("this is the most useful language ever",string);
    };
};
"""

_USELESS_CTRL_2 = """\
const int LIMIT = 6;
int acc = 0;
int k = 1;
while(k <= LIMIT)
{
    if(k == 4)
    {
        k = k + 1;
        continue;
    };
    acc = acc + k;
    k = k + 1;
};
print(acc,int);

int r = 10;
repeat
{
    r = r - 3;
} until(r <= 2);
print(r,int);
"""

_USELESS_CTRL_3 = """\
float half = 2.5;
float total = half * 2.0 + 1.5;
bool ok = (total > 6.0) && !(false || (3 == 4));
char mark = 'Z';
string msg = "v=" + "ok";
print(total,float);
print(ok,bool);
print(mark,char);
print(msg,string);
"""

_USELESS_CTRL_4 = """\
toggle_debug;
int x;
x = 7;
switch(x % 3)
{
    case(0)
    {
        print("zero",string);
    };
    case(2)
    {
        print("two",string);
    };
    default
    {
        print("one-default",string);
    };
};
for(int j = 5 : 0 : -2)
{
    print(j,int);
};
"""

_NTHA_CTRL_1 = """\
(type Name String)
(type Env [(Name . Expr)])

(data Op Add Sub Mul Div Less Iff)

(data Expr
  (Num Number)
  (Bool Boolean)
  (Var Name)
  (If Expr Expr Expr)
  (Let [Char] Expr Expr)
  (LetRec Name Expr Expr)
  (Lambda Name Expr)
  (Closure Expr Env)
  (App Expr Expr)
  (Binop Op (Expr . Expr)))

(let op-map {:add +
             :sub -
             :mul *
             :div /
             :less <
             :iff =})

(arith-eval : (a -> (b -> Z)) -> ((a x b) -> (Maybe Expr)))
(fn arith-eval [fn (v1 . v2)]
  (Just (Num (fn v1 v2))))

(logic-eval : (a -> (b -> B)) -> ((a x b) -> (Maybe Expr)))
(fn logic-eval [fn (v1 . v2)]
  (Just (Bool (fn v1 v2))))

(let eval-op
  (lambda op v1 v2 =>
    (match (v1 . v2)
      (((Just (Num v1)) . (Just (Num v2))) =>
        (match op
          (Add => (arith-eval (:add op-map) (v1 . v2)))
          (Sub => (arith-eval (:sub op-map) (v1 . v2)))
          (Mul => (arith-eval (:mul op-map) (v1 . v2)))
          (Div => (arith-eval (:div op-map) (v1 . v2)))
          (Less => (logic-eval (:less op-map) (v1 . v2)))
          (Iff => (logic-eval (:iff op-map) (v1 . v2)))))
      (_ => Nothing))))

(eval : [(S x Expr)] -> (Expr -> (Maybe Expr)))
(fn eval [env expr]
  (match expr
    ((Num _) => (Just expr))
    ((Bool _) -> (Just expr))
    ((Var x) => (do Maybe
                  (val <- (lookup x env))
                  (return val)))
    ((If condition consequent alternative) ->
          (match (eval env condition)
            ((Just (Bool true)) -> (eval env consequent))
            ((Just (Bool false)) -> (eval env alternative))
            (_ -> (error "condition should be evaluated to a boolean value"))))
    ((Lambda _ _) -> (Just (Closure expr env)))
    ((App fn arg) -> (let [fnv (eval env fn)]
                      (match fnv
                        ((Just (Closure (Lambda x e) innerenv)) ->
                            (do Maybe
                              (argv <- (eval env arg))
                              (eval ((x . argv) :: innerenv) e)))
                        (_ -> (error "should apply arg to a function")))))
    ((Let x e1 in-e2) => (do Maybe
                          (v <- (eval env e1))
                          (eval ((x . v) :: env) in-e2)))
    ((LetRec x e1 in-e2) -> (eval env (Let "Y" (Lambda "h" (App (Lambda "f" (App (Var "f") (Var "f")))
                                                               (Lambda "f" (App (Var "h")
                                                                                (Lambda "n" (App (App (Var "f") (Var "f"))
                                                                                                 (Var "n")))))))
                                              (Let x (App (Var "Y") (Lambda x e1))
                                                     in-e2))))
    ((Binop op (e1 . e2)) => (let [v1 (eval env e1)
                                   v2 (eval env e2)]
                               (eval-op op v1 v2)))))

(begin
  (print "start")
  (let result (match (eval [] (LetRec "fact" (Lambda "n" (If (Binop Less ((Var "n") . (Num 2)))
                                                             (Num 1)
                                                             (Binop Mul ((Var "n") . (App (Var "fact")
                                                                                          (Binop Sub ((Var "n") . (Num 1))))))))
                                             (App (Var "fact") (Num 5))))
                ((Just (Num num)) => (print (int2str num)))
                (Nothing => (error "oops"))))
  (print result)
  (print "finish"))
"""

_NTHA_CTRL_2 = """\
(fn add3 [a b c] (+ (+ a b) c))
(let add10 (add3 10))
(let add15 (add10 5))

(fn sum-list [xs]
  (match xs
    ([] -> 0)
    ((h :: t) -> (+ h (sum-list t)))))

(fn classify [n]
  (cond
    ((< n 0) "neg")
    ((= n 0) "zero")
    (else "pos")))

(begin
  (print (int2str (add15 7)))
  (print (int2str (sum-list [4 5 6 7])))
  (print (classify -3))
  (print (classify 8)))
"""

_NTHA_CTRL_3 = """\
(fn safe-div [a b]
  (if (= b 0)
    Nothing
    (Just (/ a b))))

(fn chain-div [x y z]
  (do Maybe
    (p <- (safe-div x y))
    (q <- (safe-div p z))
    (return (+ q 1))))

(let cfg {:host "local" :port 8080})

(begin
  (match (chain-div 100 5 2)
    ((Just v) -> (print (++ "ok:" (int2str v))))
    (Nothing -> (print "err")))
  (match (chain-div 100 0 2)
    ((Just v) -> (print (int2str v)))
    (Nothing -> (print "div0")))
  (print (++ (:host cfg) ":" (int2str (:port cfg)))))
"""

_NTHA_CTRL_4 = """\
(fn fib [n]
  (if (< n 2)
    n
    (+ (fib (- n 1)) (fib (- n 2)))))

(let [a (fib 6)
      b (fib 7)
      c (fib 8)]
  (begin
    (print (int2str a))
    (print (int2str b))
    (print (int2str c))))
"""


SPECS = {
    'useless83001': (
        'useless-programming-language',
        'Useless Programming Language (typed decls/const, math/logic exprs, for(init:end:step), while, repeat-until, switch/case/default, print(expr, type)) / CPython WASI',
        'https://github.com/bahaaEldeen1999/useless-programming-language',
        [
            (_USELESS_CTRL_1, 'Fib number:\n89\nat least it can do fibonacci\n'),
            (_USELESS_CTRL_2, '17\n1\n'),
            (_USELESS_CTRL_3, '6.5\ntrue\nZ\nv=ok\n'),
            (_USELESS_CTRL_4, 'one-default\n5\n3\n1\n'),
        ],
        [
            'const int k = 5;\nk = 6;\nprint(k,int);\n',
            'print(missing_var,int);\n',
            'print("oops",int);\n',
        ],
    ),
    'ntha83001': (
        'Ntha',
        'Ntha statically-typed Lisp/Haskell functional language (type/data ADTs, let/fn/lambda, currying, match pattern matching, do Maybe monad, begin, print) / CPython WASI',
        'https://github.com/swr1bm86/Ntha',
        [
            (_NTHA_CTRL_1, 'start\n120\nfinish\n'),
            (_NTHA_CTRL_2, '22\n22\nneg\npos\n'),
            (_NTHA_CTRL_3, 'ok:11\ndiv0\nlocal:8080\n'),
            (_NTHA_CTRL_4, '8\n13\n21\n'),
        ],
        [
            '(error "boom")\n',
            '(match 42 (1 -> "one"))\n',
            '(print missing-symbol)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83001a.py', k], tests, ref)

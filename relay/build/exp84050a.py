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


def _escape_cymling(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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


def emit_jslang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'debug.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jslang84050')


def emit_cymling(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_cymling(left) + D + _escape_cymling(right) + '")\n'
    return _make_source(raw, prog, 'cymling84050')


def emit_doldrums(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'main :: IO ()\nmain = putStrLn "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    else:
        left, right = raw.split(D)
        prog = 'main :: IO ()\nmain = putStr "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'doldrums84050')


def emit_rustedc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rusted-C wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rustedc84050')


def emit_merlin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '{{{{ "' + _escape_c_double(left) + D + _escape_c_double(right) + '" }}}}'
    return _make_source(raw, prog, 'merlin84050')


wrap = {
    'jslang84050': emit_jslang,
    'cymling84050': emit_cymling,
    'doldrums84050': emit_doldrums,
    'rustedc84050': emit_rustedc,
    'merlin84050': emit_merlin,
}


# --- Positive controls ---

_JSLANG_CTRL_1 = """\
// Functions, overloading, arrow functions, for & foreach loops
int factorial(int value) {
    if (value <= 1) {
        return 1;
    } else {
        return value * factorial(value - 1);
    }
}

int max(int i1, int i2) => i1 > i2 ? i1 : i2;
int max(int i1, int i2, int i3) => max(i1, max(i2, i3));

let arr = [3, 9, 4];
int sum = 0;
foreach (let x in arr) {
    sum += x;
}
debug.write(factorial(5).toString() + ":" + max(arr[0], arr[1], arr[2]).toString() + ":" + sum.toString() + "\\n");
"""

_JSLANG_CTRL_2 = """\
// Classes, virtual/override inheritance, base, and operator overloading
class BaseClass {
    virtual int calc() => 12;
}

class ChildClass : BaseClass {
    override int calc() => base.calc() + 3;
}

class Vec2 {
    int x;
    int y;

    constructor(int x, int y) {
        this.x = x;
        this.y = y;
    }

    operator [+] Vec2(Vec2 left, Vec2 right) {
        return new Vec2(left.x + right.x, left.y + right.y);
    }
}

let c = new ChildClass();
let v = new Vec2(1, 2) + new Vec2(3, 4);
debug.write(c.calc().toString() + ":" + (v.x * 10 + v.y).toString() + "\\n");
"""

_JSLANG_CTRL_3 = """\
// Extensions, in operator, arrays, int.tryParse with ref, and loop control
extension(int[]) {
    boolean contains(int value) {
        for (int i = 0; i < this.length; i++) {
            if (this[i] == value) {
                return true;
            }
        }
        return false;
    }
}

int[] a1 = [1, 2];
int[] a2 = [7, 8];
int[] a3 = a1 + a2 + 10;
int parsed;
boolean ok = int.tryParse("42", ref parsed);
int acc = 0;
int idx = 0;
while (idx < a3.length) {
    idx++;
    if (a3[idx - 1] == 7) continue;
    acc += a3[idx - 1];
    if (acc > 20) break;
}
debug.write((10 in a3).toString() + ":" + (5 in a3).toString() + ":" + ok.toString() + ":" + parsed.toString() + ":" + acc.toString() + "\\n");
"""

_JSLANG_CTRL_4 = """\
// Lambdas, fn<> types, is/as/#cast/#typeof, null-coalescing, try/catch/finally
typealias str = string;

int applyTwice(fn<int => int> f, int x) => f(f(x));

int baseVal = 3;
fn<int => int> add3 = a => a + baseVal;
let r = applyTwice(add3, 5);

str s1 = null;
str s2 = s1 ?? "ok";
let t = #typeof(s2);

string caught = "none";
string fin = "";
try {
    throw "boom";
} catch (e) {
    caught = e as string;
} finally {
    fin = "done";
}
int x = #cast(10, int);
debug.write(r.toString() + ":" + s2 + ":" + t.name + ":" + caught + ":" + fin + ":" + x.toString() + "\\n");
"""

_CYMLING_CTRL_1 = """\
// Records with defaults, named args, let, cond, and $expr$ interpolation
type Person(
    name = "Marge"
    age: Int
    height = 16.24
)

val sally = Person("Sally" 15 12.2)
val marge = Person(age=37)

let( (a=marge.age b=sally.age)
     print(cond(gt(a b)
                {"marge($a$)>sally($b$)"}
                {"sally>=marge"}) "\n"))
"""

_CYMLING_CTRL_2 = """\
/* Typealias, interface, lambdas, fluent dot calls, and main */
typealias Num = Int
type Nameable = (name:String?)
interface Named implements Nameable

val add = { x:Int y:Int=10 -> +(x y) }
val double = { x:Int -> *(x 2) }

main( (args:List<String>)
      last(print("hi " args.getOrElse(1 "world") ":" add(5).double() "\n")
           0))
"""

_CYMLING_CTRL_3 = """\
; Vectors, foldLeft, match destructuring, and commas as whitespace
type Box(label:String, weight:Int)
type Tag(code:Int)

val describe = { item ->
    item.match({ (l:label w:weight):Box -> "Box:$l$:$w$" }
               { (c:code):Tag           -> "Tag:$c$" }
               { "Default" })
}

val total = [1, 2, 3, 4].foldLeft(0, { acc, n -> +(acc n) })
print(describe(Box("tea", 7)) "|" describe(Tag(9)) "|" total "\n")
"""

_DOLDRUMS_CTRL_1 = """\
-- Pattern-matched equations, let/in, where, $, and .
fib :: Int -> Int
fib 0 = 1
fib 1 = 1
fib n = fib (n - 1) + fib (n - 2)

calc :: Int
calc = let
  a = 1
  d = c * 2
  b = 2
  c = 3
  in a - b * c + d

double x = x * 2
inc x = x + 1

main :: IO ()
main = do
  print $ fib 6
  print $ (double . inc) 4
  print $ calc + offset
    where
      offset = 10
"""

_DOLDRUMS_CTRL_2 = """\
{- ADTs, case/of, LambdaCase, guards, and records -}
data Shape = Circle Int | Rect Int Int
  deriving (Eq, Show)

data Person = Person { name :: String, age :: Int }

area :: Shape -> Int
area s = case s of
  Circle r -> r * r
  Rect w h -> w * h

classify :: Int -> String
classify n
  | n > 0     = "pos"
  | n < 0     = "neg"
  | otherwise = "zero"

signTag = \\case
  0 -> "zero"
  _ -> "nonzero"

main :: IO ()
main = do
  let p = Person { name = "Ada", age = 36 }
  let p2 = p { age = p.age + 1 }
  putStrLn $ p.name <> ":" <> show p2.age <> ":" <> show (area (Rect 3 7))
  putStrLn $ classify (-5) <> ":" <> signTag 0
"""

_DOLDRUMS_CTRL_3 = """\
-- Typeclasses, lists, ranges, backticks, operator sections, higher-order fns
class Equal a where
  eq :: a -> a -> Bool

instance Equal Int where
  eq x y = x == y

sumList :: [Int] -> Int
sumList [] = 0
sumList (x:xs) = x + sumList xs

main :: IO ()
main = do
  let xs = map (*2) $ filter (>1) [1,3..7]
  print $ sumList xs
  print $ 10 `mod` 3
  print $ eq 4 4
  putStrLn $ "done:" <> show (foldl (+) 0 [1, 2, 3])
"""

_RUSTEDC_CTRL_1 = """\
# Structs, functions, sqrt, pow, and print from README
struct Point2D {
    let x = 0;
    let y = 0;
}

func calculateDistance(point1, point2) {
    return sqrt(pow(point2.x - point1.x, 2) + pow(point2.y - point1.y, 2));
}

func addPoints(point1, point2) {
    return Point2D(point1.x + point2.x, point1.y + point2.y);
}

let pointA = Point2D(1, 2);
let pointB = Point2D(4, 6);
print("dist=", calculateDistance(pointA, pointB))
print(addPoints(pointA, pointB))
"""

_RUSTEDC_CTRL_2 = """\
# Recursion, if/else, while, and boolean operators
func fact(n) {
    if (n <= 1) {
        return 1;
    } else {
        return n * fact(n - 1);
    }
}

let i = 1;
let acc = 0;
while (i <= 5) {
    if (i != 3 && !(i > 5)) {
        acc = acc + i;
    }
    i = i + 1;
}
print("fact=", fact(5), ",acc=", acc)
"""

_RUSTEDC_CTRL_3 = """\
# Field mutation, default struct fields, modulo, and string concatenation
struct Counter {
    let val = 10;
    let step = 3;
}

let c = Counter(5);
c.val = c.val + c.step;
let rem = c.val % 5;
print("val=" + c.val + ",rem=" + rem)
"""

_MERLIN_CTRL_1 = """\
%%%%
    #PRODUTOS[] = [{"TITULO": "Cafe", "PRECO": 2, "ESTOQUE": 5}, {"TITULO": "Cha", "PRECO": 3, "ESTOQUE": 0}, {"TITULO": "Bolo", "PRECO": 4, "ESTOQUE": 2}]
    PRODUTOS | FILTER(@ESTOQUE 0 >) | ADD_FIELD(@TOTAL = @PRECO @ESTOQUE *) | SORT_BY("@TOTAL") | ATUALIZA
%%%%
{{%% #FOR P in PRODUTOS %%}}{{{{ P.TITULO }}}}:{{{{ P.TOTAL }}}};{{%% #END_FOR %%}}
"""

_MERLIN_CTRL_2 = """\
&CREATE_MODULE("HTML.CARD") ::
%%%%
    @FLAG = &ULTIMA_PILHA
    #MODEL = &ULTIMA_PILHA
    $COR = #IF $DEFINED("_PARAMETROS_::COR") :: _PARAMETROS_::COR #ELSE "none"
    &END_LOCAL_ONLY_SCOPE(_PARAMETROS_)
%%%%
[{{{{ MODEL.NOME }}}}:{{%% #IF @FLAG 0 > %%}}{{{{ MODEL.PRECO }}}}{{%% #ELSE %%}}free{{%% #END_IF %%}}:{{{{ $COR }}}}]
&END_MODULE()
{{{{ HTML.CARD({"NOME": "A", "PRECO": 9}, 1, $COR="red") }}}}
{{{{ CARD({"NOME": "B", "PRECO": 5}, 0) }}}}
"""

_MERLIN_CTRL_3 = """\
%%%%
    #ITENS[] = [{"PRECO": 10}, {"PRECO": 20}, {"PRECO": 30}]
    (@TOTAL, @MEDIA, @MAX) = @ITENS.PRECO.SUM().AVG().MAX()
    @ACUM = 100
    &LOCAL_SCOPE
        @TEMP = 15 2 *
        @ACUM += TEMP
    &END_LOCAL_SCOPE
    $CAMPO = "TITULO"
    $TITULO = "Merlin"
    $MSG = $$("total=${@@TOTAL},avg=${@@MEDIA},max=${@@MAX},acum=${@@ACUM},name=$$CAMPO")
%%%%
{{{{ $MSG }}}}
"""


SPECS = {
    'jslang84050': (
        'java-scripting-language',
        'Java/C#-like statically-typed scripting language (classes/virtual/override/extensions/fn<>/lambdas/is-as/try-catch/debug.write) / CPython WASI',
        'https://github.com/Zergatul/java-scripting-language',
        [
            (_JSLANG_CTRL_1, '120:9:16\n'),
            (_JSLANG_CTRL_2, '15:46\n'),
            (_JSLANG_CTRL_3, 'true:false:true:42:21\n'),
            (_JSLANG_CTRL_4, '11:ok:string:boom:done:10\n'),
        ],
        [
            'let x;\n',
            'if (42) { debug.write("bad"); }\n',
            'debug.write(missing_ident);\n',
        ],
    ),
    'cymling84050': (
        'Cymling',
        'Cymling functional record-oriented language (type/typealias/interface/val/let/cond/match/{args->body}/$expr$/print) / CPython WASI',
        'https://github.com/GlenKPeterson/Cymling',
        [
            (_CYMLING_CTRL_1, 'marge(37)>sally(15)\n'),
            (_CYMLING_CTRL_2, 'hi world:30\n'),
            (_CYMLING_CTRL_3, 'Box:tea:7|Tag:9|10\n'),
        ],
        [
            'print(missing_symbol)\n',
            'print(cond(t {"only_two"}))\n',
            'type P(x:Int)\nprint(P(1 2 3))\n',
        ],
    ),
    'doldrums84050': (
        'doldrums',
        'Doldrums purely functional Haskell-like language (equations/ADTs/case/\\case/guards/class-instance/records/do/putStrLn/print) / CPython WASI',
        'https://github.com/mitchellvitez/doldrums',
        [
            (_DOLDRUMS_CTRL_1, '13\n10\n11\n'),
            (_DOLDRUMS_CTRL_2, 'Ada:37:21\nneg:zero\n'),
            (_DOLDRUMS_CTRL_3, '30\n1\nTrue\ndone:6\n'),
        ],
        [
            'main = putStrLn (1 2 3)\n',
            'main = if 42 then putStrLn "a" else putStrLn "b"\n',
            'f 0 = 1\nmain = print (f 2)\n',
        ],
    ),
    'rustedc84050': (
        'rusted-c',
        'Rusted-C structured imperative language (# comments/struct/func/let/return/if-else/while/sqrt/pow/print) / CPython WASI',
        'https://github.com/Ressobe/rusted-c',
        [
            (_RUSTEDC_CTRL_1, 'dist=5\nPoint2D { x: 5, y: 8 }\n'),
            (_RUSTEDC_CTRL_2, 'fact=120,acc=12\n'),
            (_RUSTEDC_CTRL_3, 'val=8,rem=3\n'),
        ],
        [
            'print(undefined_var)\n',
            'func f(a, b) { return a + b; }\nprint(f(1))\n',
            'print(10 / 0)\n',
        ],
    ),
    'merlin84050': (
        'merlin',
        'Merlin RPN stack-based language & template engine (%%%%/{{{{}}}}/{{%% #FOR/#IF %%}}/FILTER/ADD_FIELD/SORT_BY/&CREATE_MODULE/$$()) / CPython WASI',
        'https://github.com/merlinlang/merlin',
        [
            (_MERLIN_CTRL_1, '\nBolo:8;Cafe:10;\n'),
            (_MERLIN_CTRL_2, '\n\n\n[A:9:red]\n\n\n\n[B:free:none]\n\n'),
            (_MERLIN_CTRL_3, '\ntotal=60,avg=20,max=30,acum=130,name=Merlin\n'),
        ],
        [
            '{{{{ 1 2 3 + }}}}\n',
            '%%%% @X = 1 0 / %%%%\n',
            '{{{{ UNDEFINED_VAR }}}}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84050a.py', k], tests, ref)

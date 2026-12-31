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

def emit_theta(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'link Theta.IO\n'
        'capsule Main {\n'
        '    main<Function<Void>> -> {\n'
        '        Theta.IO.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'theta84032')


def emit_divine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DivinePL revelation wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'bless Program {\n'
        '    genesis() {\n'
        '        revelation("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '        return salvation;\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'divine84032')


def emit_crank(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'printf: extern int(fmt: char*, ...);\n'
        'main: int(argc: int, argv: strlit[]) {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '};\n'
    )
    return _make_source(raw, prog, 'crank84032')


def emit_terlan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Terlan println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import std.io.Console.{println}.\n'
        'module Main.\n'
        'pub main(): Unit ->\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '").\n'
    )
    return _make_source(raw, prog, 'terlan84032')


def emit_sizuka(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sizuka out wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'sizuka84032')


def emit_novabasic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NovaBASICv2 PRINT wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'novabasic84032')


wrap = {
    'theta84032': emit_theta,
    'divine84032': emit_divine,
    'crank84032': emit_crank,
    'terlan84032': emit_terlan,
    'sizuka84032': emit_sizuka,
    'novabasic84032': emit_novabasic,
}


# --- Positive controls & negative checks ---

_THETA_CTRL_1 = """\
// Recursion and pattern matching
link Theta.IO

capsule MathFunctions {
    add<Function<Number>> = (a<Number>, b<Number>) -> a + b

    factorial<Function<Number>> = (n<Number>) -> {
        match (n) {
            0 -> 1
            n -> n * factorial(n - 1)
        }
    }

    main<Function<Void>> -> {
        Theta.IO.println(add(19, 23))
        Theta.IO.println(factorial(6))
    }
}
"""

_THETA_CTRL_2 = """\
/- Structs, lists, and destructuring -/
link Theta.IO

capsule DataStructures {
    struct Point {
        x<Number>
        y<Number>
    }

    distance<Function<Number>> = (p1<Point>, p2<Point>) -> {
        return Math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2)
    }

    main<Function<Void>> -> {
        points<List<Point>> = [
            @Point { x: 0, y: 0 },
            @Point { x: 3, y: 4 }
        ]
        { x: x1 } = points[0]
        { x: x2 } = points[1]
        Theta.IO.println("Distance: " + distance(points[0], points[1]))
        Theta.IO.println(x2 - x1)
    }
}
"""

_THETA_CTRL_3 = """\
link Theta.IO

capsule Networking {
    enum Status {
        :SUCCESS
        :FAILURE
        :PENDING
    }

    describe<String> = status<Enum> -> {
        match status {
            :SUCCESS -> 'ok'
            :FAILURE -> 'fail'
            _ -> 'other'
        }
    }

    main<Function<Void>> -> {
        s<Symbol> = Status.SUCCESS
        Theta.IO.println(describe(s))
        Theta.IO.println(Enumerable.includes(Status, :PENDING))
    }
}
"""

_THETA_CTRL_4 = """\
link Theta.IO

capsule PipeDemo {
    inc<Number> = x<Number> -> x + 1
    mul<Number> = (x<Number>, k<Number>) -> x * k

    main<Function<Void>> -> {
        xs<List<Number>> = [10, 20, 30]
        [a, b, c] = xs
        res<Number> = a => inc() => mul(4)
        Theta.IO.println(res + b + c)
    }
}
"""

_DIVINE_CTRL_1 = """\
// Calculator with bless & miracle
import verse "wisdom";

bless Program {
    genesis() {
        covenant OFFSET = 2;
        let num1 = 10;
        let num2 = 5;
        revelation(`Sum: ${this.add(num1, num2) + OFFSET}`);
        revelation(`Mul: ${this.multiply(num1, num2)}`);
        return salvation;
    }

    bless add(a, b) {
        return a + b;
    }

    miracle multiply(a, b) {
        return a * b;
    }
}
"""

_DIVINE_CTRL_2 = """\
// Error handling via attempt_salvation / forgive / confess new Sin
bless Program {
    genesis() {
        attempt_salvation {
            this.divide(10, 0);
        } forgive (err) {
            revelation("Forgiven: " + err.message);
        }
        return salvation;
    }

    bless divide(a, b) {
        if (b === 0) {
            confess new Sin("Division by zero");
        }
        return a / b;
    }
}
"""

_DIVINE_CTRL_3 = """\
@prophesy("Iterative sum check")
bless helper(n) {
    let acc = 0;
    let i = 1;
    while (i <= n) {
        acc += i;
        i += 1;
    }
    return acc;
}

bless Program {
    genesis() {
        let user = { username: "disciple12", active: true };
        if (user.active && helper(5) === 15) {
            revelation(user.username + ":15");
        } else {
            revelation("no");
        }
        return salvation;
    }
}
"""

_DIVINE_CTRL_4 = """\
covenant LIMIT = 4;

bless Program {
    genesis() {
        covenant("Ensure list indexing works");
        let items = [3, 6, 9, 12];
        let total = 0;
        let idx = 0;
        while (idx < LIMIT) {
            total += items[idx];
            idx += 1;
        }
        revelation(total);
        return salvation;
    }
}
"""

_CRANK_CTRL_1 = """\
printf: extern int(fmt: char*, ...);

typedef Animal: struct {
    name: char* = "Animal";
    health: int = 500,
    speed: int = 300,
};

print_animal: void(animal: Animal*) {
    printf("%s:%d:%d\\n", animal.name, animal.health, animal.speed);
}

main: int(argc: int, argv: strlit[]) {
    animal: Animal = Animal: { "Dog", 100, 120 };
    print_animal(&animal);
    return 0;
};
"""

_CRANK_CTRL_2 = """\
printf: extern int(fmt: char*, ...);

main: int(argc: int, argv: strlit[]) {
    sum: int = 0;
    for i: int = 0; i < 6; i += 1 {
        sum += i;
    }
    printf("sum=%d,hex=%d,bin=%d\\n", sum, 0x1A, 0b1010);
    return 0;
};
"""

_CRANK_CTRL_3 = """\
// Out-of-order declaration & scoped enum
main: int(argc: int, argv: strlit[]) {
    c: int = Color.BLUE;
    printf("fib=%d,col=%d\\n", fib(7), c);
    return 0;
};

typedef Color: enum {
    RED = 1,
    GREEN,
    BLUE = 10,
};

fib: int(n: int) {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

printf: extern int(fmt: char*, ...);
"""

_CRANK_CTRL_4 = """\
printf: extern int(fmt: char*, ...);

typedef Vec2: struct {
    x: int = 0;
    y: int = 0;
};

add_vec: Vec2(a: Vec2*, b: Vec2*) {
    out: Vec2 = Vec2: { x = a.x + b.x, y = a.y + b.y };
    return out;
}

main: int(argc: int, argv: strlit[]) {
    v1: Vec2 = Vec2: { 3, 4 };
    v2: Vec2 = Vec2: { 7, 11 };
    v3: Vec2 = add_vec(&v1, &v2);
    printf("(%d,%d)\\n", v3.x, v3.y);
    return 0;
};
"""

_TERLAN_CTRL_1 = """\
import std.io.Console.{println}.

module hello.Main.

/**
 * Hello world and arithmetic check.
 */
pub add(a: Int, b: Int): Int -> a + b.

pub main(): Unit ->
    println("hello:" + add(19, 23)).
"""

_TERLAN_CTRL_2 = """\
import std.io.Console.{println}.

module patterns.Test.

pub parse_route(line: String): Int ->
    case line {
        "GET /users/${id: Int}" where id > 0 -> id;
        _ -> 0
    }.

pub main(): Unit ->
    let "assets/${bucket}/${file}.txt" = "assets/images/logo.txt";
    let uid = parse_route("GET /users/42");
    println(bucket + "/" + file + ":" + uid).
"""

_TERLAN_CTRL_3 = """\
import std.io.Console.{println}.
import std.core.Task.
import std.vm.{Message, Process}.

module example.Inbox.

pub main(): Unit ->
    let target = Process.current[Int]();
    let sender = Task.spawn(() -> target.send(Message.wrap[Int](42)));
    let res = Process.receive[Int]().unwrap();
    println(res == 42).
"""

_TERLAN_CTRL_4 = """\
import std.io.Console.{println}.

module records.Example.

struct User {
    name: String,
    family_name: String,
}

pub full_name({name, family_name} = user: User): String ->
    name + " " + family_name.

pub main(): Unit ->
    let u = User("Ada", "Lovelace");
    println(full_name(u)).
"""

_SIZUKA_CTRL_1 = """\
// Variables and math
say x = 10
say y = 20
out (x + y) * 2
say rem = 10 % 3
out rem
"""

_SIZUKA_CTRL_2 = """\
// Packs (arrays) and nested indexing
say myPack = [10, 20, "Hello"]
myPack[1] = 99
say grid = [[1, 2], [3, 4]]
out myPack[1]
out myPack[2] + ":" + grid[1][0]
"""

_SIZUKA_CTRL_3 = """\
// Conditional branching with and/or
say x = 5
if (x > 0 and x < 10) {
    if (x == 5) {
        out "mid"
    } else {
        out "other"
    }
} else {
    out "out"
}
"""

_SIZUKA_CTRL_4 = """\
// Bounded from-to-as loop and while loop
say sum = 0
from 1 to 5 as i {
    sum = sum + i
}
say c = 3
while c > 0 {
    sum = sum + c
    c = c - 1
}
out "sum=" + sum
"""

_NOVA_CTRL_1 = """\
// Loops: FOR, WHILE, REPEAT
LET sum = 0
FOR LET i = 0 TO 10 STEP 2
    sum = sum + i
END
LET h = 1
REPEAT
    sum = sum + h
    h = h + 1
UNTIL h > 3
PRINT sum
"""

_NOVA_CTRL_2 = """\
// Functions with REF and array slicing
FUNC setVal(arrRef, index, val)
    arrRef[index] = val
ENDFUNC

LET arr = NEW[5]
FOR LET i = 0 TO 4
    arr[i] = i * 10
END
setVal(REF arr, 2, 99)
LET mid = arr[1:4]
PRINT mid
"""

_NOVA_CTRL_3 = """\
// IF/ELSEIF and SWITCH
LET day = "Friday"
SWITCH day
    CASE "Monday":
        PRINT "start"
        BREAK
    CASE "Friday":
        PRINT "end"
        BREAK
    DEFAULT:
        PRINT "mid"
        BREAK
ENDSWITCH

LET n = 9
IF n % 2 == 0 THEN
    PRINT "even"
ELSEIF n % 3 == 0 THEN
    PRINT "div3"
ENDIF
"""

_NOVA_CTRL_4 = """\
// STRUCT, GUARD, IS, COUNT
STRUCT Person
    Name
ENDSTRUCT

FUNC GetNameLength(p)
    GUARD p IS Person ELSE
        RETURN -1
    ENDGUARD
    RETURN COUNT(p.Name)
ENDFUNC

PRINT GetNameLength(NEW Person("Bob Ross"))
PRINT GetNameLength(25)
"""


SPECS = {
    'theta84032': (
        'Theta',
        'Theta statically-typed functional language (capsule/link/struct/enum/:Symbol/match/=>/destructuring/Theta.IO) / CPython WASI',
        'https://github.com/ThetaLang/Theta',
        [
            (_THETA_CTRL_1, '42\n720\n'),
            (_THETA_CTRL_2, 'Distance: 5\n3\n'),
            (_THETA_CTRL_3, 'ok\ntrue\n'),
            (_THETA_CTRL_4, '94\n'),
        ],
        [
            'capsule Main { main<Function<Void>> -> { x = 1\nx = 2\n } }\n',
            'capsule Main { x = 1 }\n',
            'not_a_capsule\n',
        ],
    ),
    'divine84032': (
        'DivinePL',
        'DivinePL JS-inspired language (bless/miracle/genesis/covenant/let/revelation/attempt_salvation-forgive/Sin) / CPython WASI',
        'https://github.com/tristanpoland/DivinePL',
        [
            (_DIVINE_CTRL_1, 'Sum: 17\nMul: 50\n'),
            (_DIVINE_CTRL_2, 'Forgiven: Division by zero\n'),
            (_DIVINE_CTRL_3, 'disciple12:15\n'),
            (_DIVINE_CTRL_4, '30\n'),
        ],
        [
            'bless Program { genesis() { var x = 1; return salvation; } }\n',
            'bless Program { genesis() { covenant X = 1; X = 2; return salvation; } }\n',
            'bless Other { helper() { revelation("hi"); } }\n',
        ],
    ),
    'crank84032': (
        'cranklang',
        'CrankLang statically-typed C-like language (extern/typedef struct/enum/pointers with auto-deref/for/while/printf) / CPython WASI',
        'https://github.com/Xpost2000/cranklang',
        [
            (_CRANK_CTRL_1, 'Dog:100:120\n'),
            (_CRANK_CTRL_2, 'sum=15,hex=26,bin=10\n'),
            (_CRANK_CTRL_3, 'fib=13,col=10\n'),
            (_CRANK_CTRL_4, '(10,15)\n'),
        ],
        [
            'main: int() { x: int = 0; x++; return 0; };\n',
            'main: int() { printf("hi\\n"); return 0; };\n',
            'printf: extern int(fmt: char*, ...);\nmain: int() { x: int = 1 return 0; };\n',
        ],
    ),
    'terlan84032': (
        'terlan',
        'Terlan statically-typed functional language (module/import/pub/let/case-where/string captures/Task-Process/Console.println) / CPython WASI',
        'https://github.com/terlan-lang/terlan',
        [
            (_TERLAN_CTRL_1, 'hello:42\n'),
            (_TERLAN_CTRL_2, 'images/logo:42\n'),
            (_TERLAN_CTRL_3, 'true\n'),
            (_TERLAN_CTRL_4, 'Ada Lovelace\n'),
        ],
        [
            'module Bad.\npub f(u = {a}: User): Int -> 1.\npub main(): Unit -> 1.\n',
            'import std.io.Console.{println}.\nmodule Bad.\npub main(): Unit -> let "${a}${b}" = "xy"; println(a).\n',
            'pub main(): Unit -> 1.\n',
        ],
    ),
    'sizuka84032': (
        'sizuka',
        'Sizuka dynamically-typed imperative language (say/out/packs/if-else/and-or/from-to-as/while) / CPython WASI',
        'https://github.com/Bimbok/sizuka',
        [
            (_SIZUKA_CTRL_1, '60\n1\n'),
            (_SIZUKA_CTRL_2, '99\nHello:3\n'),
            (_SIZUKA_CTRL_3, 'mid\n'),
            (_SIZUKA_CTRL_4, 'sum=21\n'),
        ],
        [
            'undeclared = 5\nout undeclared\n',
            'say a = [1, 2]\nout a[5]\n',
            'out 10 / 0\n',
        ],
    ),
    'novabasic84032': (
        'NovaBASICv2',
        'NovaBASICv2 BASIC-like language (LET/IMMUTABLE/NEW[n]/slicing/FOR-STEP/WHILE/REPEAT-UNTIL/FUNC-REF/SWITCH/GUARD/STRUCT-IS) / CPython WASI',
        'https://github.com/StynH/NovaBASICv2',
        [
            (_NOVA_CTRL_1, '36\n'),
            (_NOVA_CTRL_2, '[10, 99, 30]\n'),
            (_NOVA_CTRL_3, 'end\ndiv3\n'),
            (_NOVA_CTRL_4, '8\n-1\n'),
        ],
        [
            'IMMUTABLE x = 5\nx = 6\nPRINT x\n',
            'LET x = 10 / 0\nPRINT x\n',
            'IF 1 == 1 THEN\nPRINT "unclosed"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84032a.py', k], tests, ref)

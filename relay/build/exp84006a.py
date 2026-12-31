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


def emit_cmakesl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cmakesl wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'int main()\n{\n    cmake::message("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '");\n    return 0;\n}\n'
    )
    return _make_source(raw, prog, 'cmakesl84006')


def emit_rotth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'proc main : u64 do\n    "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '" puts\n    0\nend\n'
    )
    return _make_source(raw, prog, 'rotth84006')


def emit_property(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('property-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '"lib/print.py" python definition import;\n"'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '" print;\n'
    )
    return _make_source(raw, prog, 'property84006')


def emit_nikrisht(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nikrisht wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'nikrisht84006')


def emit_zzz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zzz-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'spit("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'zzz84006')


wrap = {
    'cmakesl84006': emit_cmakesl,
    'rotth84006': emit_rotth,
    'property84006': emit_property,
    'nikrisht84006': emit_nikrisht,
    'zzz84006': emit_zzz,
}


_CMAKESL_CTRL_1 = """\
class hello_world
{
    int foo_getter()
    {
        return foo;
    }

    int foo;
};

int bar = 7;

int main()
{
    cmake::minimum_required(cmake::version(3, 14, 3));
    auto hw_proj = cmake::project("Hello world");
    list<string> sources = { "main.cpp", "util.cpp" };
    hw_proj.add_executable("hw_exec", sources);

    hello_world hw;
    hw.foo = bar + 35;
    cmake::message("Hello CMakeSL World!");
    cmake::message(to_string(hw.foo_getter()));
    cmake::message(to_string(sources.size()));
    return 0;
}
"""

_CMAKESL_CTRL_2 = """\
int fib(int n)
{
    if (n <= 1)
    {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

int main()
{
    for (int i = 5; i <= 8; i++)
    {
        cmake::message(to_string(fib(i)));
    }
    return 0;
}
"""

_CMAKESL_CTRL_3 = """\
int main()
{
    int acc = 0;
    int k = 1;
    while (k <= 10)
    {
        if (k == 8)
        {
            break;
        }
        if (k % 3 == 0)
        {
            k += 1;
            continue;
        }
        acc += k;
        k++;
    }
    bool ok = (acc > 15) && !(false || (2 == 3));
    cmake::message(acc);
    cmake::message(ok);
    return 0;
}
"""

_CMAKESL_CTRL_4 = """\
/* Block comment check */
int main()
{
    list<int> nums = { 10, 20 };
    nums.push_back(30);
    string label = "sum=" + to_string(nums.at(0) + nums.at(1) + nums[2]);
    cmake::message(label);
    cmake::message("len=" + to_string(label.length()));
    return 0;
}
"""

_ROTTH_CTRL_1 = """\
include "std.rh"

proc main : u64 do
    "Hello, world!\\n" puts
    0
end
"""

_ROTTH_CTRL_2 = """\
const BASE : u64 100 end

proc my_rot u64 ptr char : char u64 ptr do
    bind a : u64 b : ptr c : char do
        b c a
    end
end

proc main : u64 do
    10 20 30 my_rot
    BASE + print
    print
    print
    0
end
"""

_ROTTH_CTRL_3 = """\
proc fact : u64 do
    1 swap
    while dup 1 > do
        swap over * swap
        1 -
    end
    drop
end

proc main : u64 do
    5 fact print
    6 fact 700 > if
        "big\\n" puts
    else
        "small\\n" puts
    end
    0
end
"""

_ROTTH_CTRL_4 = """\
proc classify char : do
    cond
        'a' do
            "hello\\n" puts
        else
        'b' do
            "bye\\n" puts
        else
        'c' do
            "get out\\n" puts
        else
            "other\\n" puts
    end
end

proc main : u64 do
    'b' classify
    'a' classify
    'z' classify
    0
end
"""

_PROPERTY_CTRL_1 = """\
"lib/print.py" python definition import;
"lib/string.py" python definition import;
/* `+` and `print` are defined by the imports */
"Hello, " + "World!" print;
x integer declare;
x assign(12);
x. print;
"""

_PROPERTY_CTRL_2 = """\
"lib/print.py" python definition import;

base integer power(exp integer) definition{
    half assign [ exp / 2 ];
    remainder assign [ exp.-(2 * half) ];
    result1 assign [ remainder.then[base]else[1] ];
    result2 assign [ half.then[base.power[half]]else[1] ];
    result3 assign [ result2 * result2 ];
    result1 * result3;
};

2 power(10) print;
3 power(5) print;
"""

_PROPERTY_CTRL_3 = """\
"lib/print.py" python definition import;

x assign(2);
_ print2 definition{
    x!print;
};
x assign(99);
_ print2;
x. print;
1+2*3 print;
1+(2*3) print;
"""

_PROPERTY_CTRL_4 = """\
"lib/print.py" python definition import;

0 do (
    1 then(5 print)else(99 print),
    0 then(5 print)else(99 print)
);
1 assert(1);
"ok" print;
"""

_NIKRISHT_CTRL_1 = """\
# Checks if a number is prime
func isPrime(number) {
    if (number < 2) {
        return false;
    }

    loop (2..<number with i) {
        if (remainder(number, i) == 0) {
            return false;
        }
    }

    return true;
}

write(isPrime(117));
write(isPrime(97));
write(isPrime(2));
"""

_NIKRISHT_CTRL_2 = """\
# Sorts an array using Merge Sort algorithm
func mergeSort(array) {
    if (count(array) <= 1) {
        return array;
    }

    const middle = floor(count(array) / 2);
    const left = mergeSort(slice(array, 1, middle));
    const right = mergeSort(slice(array, middle + 1, count(array)));

    const result = [];
    var i = 1;
    var j = 1;

    loop (i <= count(left) & j <= count(right)) {
        if (left[i] <= right[j]) {
            put(result, left[i]);
            i = i + 1;
        } else {
            put(result, right[j]);
            j = j + 1;
        }
    }

    loop (i <= count(left)) {
        put(result, left[i]);
        i = i + 1;
    }

    loop (j <= count(right)) {
        put(result, right[j]);
        j = j + 1;
    }

    return result;
}

write(mergeSort([10, -1, 2, 5, 0, 9]));
"""

_NIKRISHT_CTRL_3 = """\
const cache = {};

func fibonacci(number) {
    if (has(cache, number)) {
        return cache[number];
    }

    if (number <= 1) {
        return number;
    }

    cache[number] = fibonacci(number - 1) + fibonacci(number - 2);
    return cache[number];
}

write(fibonacci(8));
write(fibonacci(10));
"""

_NIKRISHT_CTRL_4 = """\
func makeAdder(base) {
    func inner(delta) {
        return base + delta;
    }
    return inner;
}

const add10 = makeAdder(10);
var total = 0;
loop (1..<8 with k) {
    if (remainder(k, 2) == 0) {
        continue;
    }
    if (k == 7) {
        break;
    }
    total = total + add10(k);
}
write("total:", total);
"""

_ZZZ_CTRL_1 = """\
lit cel = 42;
lit feh = cel * 9 / 5 + 32;
lit isCool = yea;
lit isLit = nah;
lit name = "Amir Hesham";
spit(feh);
spit(isCool);
spit(isLit);
spit(name);
spit(len(name));
"""

_ZZZ_CTRL_2 = """\
lit age = 16;
fr (age > 18) {
    spit("You can drink");
} lowkey {
    spit("You can't drink");
};

lit canDrink = fr (age > 18) { yea } lowkey { nah };
spit(canDrink);
lit status = fr (age == 16) { "sweet-16" } lowkey { "other" };
spit(status);
"""

_ZZZ_CTRL_3 = """\
lit applyTwice = fun(x, fn) {
    fn(fn(x));
};
spit(applyTwice(2, fun(x) { x * x; }));
spit(fun(x) { x + 5; }(7));

lit add = fun(a) {
    fun(b) {
        a + b;
    };
};
spit(add(2)(3));
"""

_ZZZ_CTRL_4 = """\
lit items = [1, 2, 3, "test", fun(x) { x + 2 }];
lit newItems = push(items, "this is new");
spit(len(newItems));
spit(items[4](40));

lit person = { "name": "Amir", "age": 25, yea: "cool" };
spit(person["name"]);
spit(person["age"]);
spit(person[yea]);
"""


SPECS = {
    'cmakesl84006': (
        'cmakesl',
        'CMakeSL C++-style statically-typed CMake scripting language (classes, functions, list<T>, if/while/for, cmake::version/project/message) / CPython WASI',
        'https://github.com/stryku/cmakesl',
        [
            (_CMAKESL_CTRL_1, 'Hello CMakeSL World!\n42\n2\n'),
            (_CMAKESL_CTRL_2, '5\n8\n13\n21\n'),
            (_CMAKESL_CTRL_3, '19\ntrue\n'),
            (_CMAKESL_CTRL_4, 'sum=60\nlen=6\n'),
        ],
        [
            'int helper() { return 1; }\n',
            'int main() { cmake::message(missing_var); return 0; }\n',
            'int main() { int x = 1 / 0; return 0; }\n',
        ],
    ),
    'rotth84006': (
        'rotth',
        'Rotth Porth-inspired stack-based concatenative language (proc, const, bind, if/else, while/do, cond, puts) / CPython WASI',
        'https://github.com/JohnDowson/rotth',
        [
            (_ROTTH_CTRL_1, 'Hello, world!\n'),
            (_ROTTH_CTRL_2, '110\n30\n20\n'),
            (_ROTTH_CTRL_3, '120\nbig\n'),
            (_ROTTH_CTRL_4, 'bye\nhello\nother\n'),
        ],
        [
            'proc helper : u64 do 1 end\n',
            'proc main : u64 do + 0 end\n',
            'proc main : u64 do "unterminated\n',
        ],
    ),
    'property84006': (
        'property-lang',
        'Property-Lang symbol+property resolution language (left-to-right ops, ./;/!, declare/assign, definition{...}, then/else, do, assert, print) / CPython WASI',
        'https://github.com/Jzhyang1/property-lang',
        [
            (_PROPERTY_CTRL_1, 'Hello, World!\n12\n'),
            (_PROPERTY_CTRL_2, '1024\n243\n'),
            (_PROPERTY_CTRL_3, '2\n99\n9\n7\n'),
            (_PROPERTY_CTRL_4, '5\n99\nok\n'),
        ],
        [
            '"hello" print;\n',
            '"lib/print.py" python definition import;\nmissing_var. print;\n',
            '"lib/print.py" python definition import;\n0 assert(0);\n',
        ],
    ),
    'nikrisht84006': (
        'nikrisht',
        'Nikrisht dynamically-typed JS/Nim-flavored scripting language (var/const, func, if/else, loop a..<b with i, 1-indexed arrays, maps, write) / CPython WASI',
        'https://github.com/LadyBeGood/nikrisht',
        [
            (_NIKRISHT_CTRL_1, 'false\ntrue\ntrue\n'),
            (_NIKRISHT_CTRL_2, '[-1, 0, 2, 5, 9, 10]\n'),
            (_NIKRISHT_CTRL_3, '21\n55\n'),
            (_NIKRISHT_CTRL_4, 'total: 39\n'),
        ],
        [
            'const k = 1; k = 2; write(k);\n',
            'const a = [10, 20]; write(a[0]);\n',
            'write(unknown_ident);\n',
        ],
    ),
    'zzz84006': (
        'zzz-lang',
        'ZZZ-lang Gen-Z-keyword interpreted language (lit, yea/nah, fr/lowkey expression conditionals, fun closures, chains, hashes, spit) / CPython WASI',
        'https://github.com/amirhesham65/zzz-lang',
        [
            (_ZZZ_CTRL_1, '107\nyea\nnah\nAmir Hesham\n11\n'),
            (_ZZZ_CTRL_2, "You can't drink\nnah\nsweet-16\n"),
            (_ZZZ_CTRL_3, '16\n12\n5\n'),
            (_ZZZ_CTRL_4, '6\n42\nAmir\n25\ncool\n'),
        ],
        [
            'spit(undefined_name);\n',
            'lit x = 10 / 0; spit(x);\n',
            'lit f = fun(a) { a + 1; }; spit(f());\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84006a.py', k], tests, ref)

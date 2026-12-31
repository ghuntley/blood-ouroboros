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


def _escape_saw_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit_saw(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sawlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'func main() {\n    print("' + _escape_saw_double(left) + D + _escape_saw_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'saw91030')


def emit_rub(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rub wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'rub91030')


wrap = {
    'saw91030': emit_saw,
    'rub91030': emit_rub,
}


_SAW_CTRL_1 = """\
struct Point {
    x: Int
    y: Int
}

extension Point {
    static func origin() -> Point {
        Point(x: 0, y: 0)
    }

    func magnitude(&self) -> Int {
        self.x * self.x + self.y * self.y
    }

    func translate(&var self, dx: Int, dy: Int) {
        self.x = self.x + dx
        self.y = self.y + dy
    }
}

func main() {
    var p = Point(x: 3, y: 4)
    print(p.magnitude())
    p.translate(1, 1)
    print(p.x)
    print(Point.origin().magnitude())
}
"""

_SAW_CTRL_2 = """\
struct ParseError { message: String }

func parse(empty: Bool) -> Result<Int, ParseError> {
    if empty { return ParseError(message: "empty input") }
    return 42
}

func load_data() -> Result<Int, ParseError> {
    let value = try parse(false)
    return value
}

func main() {
    let n = try! parse(false)
    print(n)

    let value = try parse(true) catch { 0 }
    print(value)

    match parse(false) {
        case Ok(parsed) -> print(parsed),
        case Err(e) -> print(e.message)
    }

    match load_data() {
        case Ok(v) -> print("loaded:{v}"),
        case Err(e) -> print(e.message)
    }
}
"""

_SAW_CTRL_3 = """\
enum Message {
    case Quit,
    case Move(x: Int, y: Int),
    case Write(text: String)
}

func handle(msg: Message) {
    match msg {
        case Quit -> print("quit"),
        case Move(x, y) -> print(x + y),
        case Write(text) -> print(text)
    }
}

struct Version { major: Int, minor: Int }

@synthesize
extension Version: Comparable {}

func main() {
    handle(Message.Move(x: 10, y: 20))
    handle(Message.Write(text: "ok"))
    handle(Message.Quit)
    print(Version(major: 1, minor: 2) < Version(major: 1, minor: 3))
}
"""

_SAW_CTRL_4 = """\
func check_opt(v: Int?) -> Int {
    guard let n = v else {
        return -1
    }
    return n * 2
}

func main() {
    let maybe: Int? = None
    print(maybe ?? 99)
    print(check_opt(None))
    if let x = 7 && x > 0 {
        print(check_opt(x))
    }
    var ages: Map<String, Int> = {:}
    try! ages.insert("ada", 36)
    var sum = 0
    for (name, age) in ages {
        print("{name}:{age}")
        sum += age
    }
    print(sum)
    print(#"raw\\d+"#)
}
"""

_RUB_CTRL_1 = """\
let x = 42;
let y = 3;

fn add(a: Int, b: Int) -> Int {
    a + b
}

print(add(x, y));
print("Hello, Rub!");
"""

_RUB_CTRL_2 = """\
struct Point {
    x: Int,
    y: Int,
}

let p = Point { x: 10, y: 20 };
print(p.x);
p.y = 30;
print(p.y);

fn makeCounter() {
    let count = 0;
    fn() {
        count = count + 1;
        count
    }
}

let counter = makeCounter();
print(counter());
print(counter());
"""

_RUB_CTRL_3 = """\
let i = 0;
let sum = 0;
while i < 6 {
    if i == 3 {
        sum = sum + 100;
    }
    sum = sum + i;
    i = i + 1;
}
print(sum);

let acc = 0;
for(let j = 1; j <= 4; j = j + 1) {
    acc = acc + j * 2;
}
print(acc);
"""

_RUB_CTRL_4 = """\
let nums = [1, 2, 3, 4, 5];
nums.push(6);
print(nums.len());
nums[0] = 99;
print(nums[0]);

let verdict = if nums[0] > 50 {
    "big"
} else {
    "small"
};
print(verdict);
"""


SPECS = {
    'saw91030': (
        'sawlang',
        'Saw systems language (struct, enum, trait/extension, @synthesize, T? optionals/guard let/??, Result/try/catch, match, Vector/Map, {} interpolation, raw strings, print) / CPython WASI',
        'https://github.com/swoodtke/sawlang',
        [
            (_SAW_CTRL_1, '25\n4\n0\n'),
            (_SAW_CTRL_2, '42\n0\n42\nloaded:42\n'),
            (_SAW_CTRL_3, '30\nok\nquit\ntrue\n'),
            (_SAW_CTRL_4, '99\n-1\n14\nada:36\n36\nraw\\d+\n'),
        ],
        [
            'func main() { print(missing_var) }\n',
            'func main() { let x = 1 / 0\n print(x) }\n',
            'func main() { static_assert(1 == 2, "fail") }\n',
        ],
    ),
    'rub91030': (
        'rub',
        'Rub statically-typed interpreted language (type inference, expression-based implicit return, fn closures, struct, Vec<T>, if/while/for, print) / CPython WASI',
        'https://github.com/RaphiMuehlbacher/rub',
        [
            (_RUB_CTRL_1, '45\nHello, Rub!\n'),
            (_RUB_CTRL_2, '10\n30\n1\n2\n'),
            (_RUB_CTRL_3, '115\n20\n'),
            (_RUB_CTRL_4, '6\n99\nbig\n'),
        ],
        [
            'let x: Int = "not-an-int";\nprint(x);\n',
            'print(undefined_name);\n',
            'print(1 + "bad");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91030a.py', k], tests, ref)

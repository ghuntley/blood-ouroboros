"""Builder module for Wave 790 Lane 04 (exp79004): incan, HimalayanCode-PahadiScript-Web-Interpreter, fitz."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _escape_dquoted(s):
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
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def emit_incan(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_dquoted(left) + D + _escape_dquoted(right) + '", end="")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_pahadi(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'shuru() {\n'
        '    bol("%s", "' + _escape_dquoted(left) + D + _escape_dquoted(right) + '");\n'
        '    paucha 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_fitz(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fn main() -> Int {\n'
        '    print("' + _escape_dquoted(left) + D + _escape_dquoted(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'incan79004': [
        'incan',
        'Pythonic Rust-inspired typed language (enum, newtype, model, trait, class with, Result/Ok/Err/?, f-strings) / QuickJS WASI',
    ],
    'pahadi79004': [
        'HimalayanCode-PahadiScript-Web-Interpreter',
        'PahadiScript Hindi-keyword C-style language (shuru, ank, naap, le, bol, agar/magar, phir, jabtak, kaam, paucha, dhancha) / QuickJS WASI',
    ],
    'fitz79004': [
        'fitz',
        'Compiled web-services language (type, fn, let, match, Result/Ok/Err/?, closures, map/filter) / QuickJS WASI',
    ],
}

wrap = {
    'incan79004': emit_incan,
    'pahadi79004': emit_pahadi,
    'fitz79004': emit_fitz,
}

tests = {
    'incan79004': [
        (
            'enum AppError:\n'
            '    InvalidInput(str)\n\n'
            'type Email = newtype str:\n'
            '    def from_str(v: str) -> Result[Email, AppError]:\n'
            '        if "@" not in v:\n'
            '            return Err(AppError.InvalidInput("missing @"))\n'
            '        return Ok(Email(v.lower()))\n\n'
            '@derive(Debug, Eq, Clone)\n'
            'model User:\n'
            '    id: int\n'
            '    email: Email\n'
            '    is_active: bool = true\n\n'
            'trait Loggable:\n'
            '    def log(self, msg: str) -> None:\n'
            '        println(f"[{self.name}] {msg}")\n\n'
            'class UserService with Loggable:\n'
            '    name: str\n'
            '    users: Dict[int, User]\n\n'
            '    def create(mut self, email_str: str) -> Result[User, AppError]:\n'
            '        email = Email.from_str(email_str)?\n'
            '        user = User(id=len(self.users) + 1, email=email)\n'
            '        self.users[user.id] = user\n'
            '        self.log(f"created user {user.id}")\n'
            '        return Ok(user)\n\n'
            'svc = UserService(name="auth")\n'
            'r1 = svc.create("Alice@Example.COM")\n'
            'r2 = svc.create("bad")\n'
            'println(r1.unwrap().email.value, r2.is_err())\n',
            '[auth] created user 1\nalice@example.com true\n',
        ),
        (
            'def fib(n: int) -> int:\n'
            '    if n <= 1:\n'
            '        return n\n'
            '    return fib(n - 1) + fib(n - 2)\n\n'
            'nums = []\n'
            'for i in range(1, 8):\n'
            '    nums.append(fib(i))\n'
            'println(nums)\n',
            '[1, 1, 2, 3, 5, 8, 13]\n',
        ),
        (
            'def safe_div(a: int, b: int) -> Result[int, str]:\n'
            '    if b == 0:\n'
            '        return Err("zero")\n'
            '    return Ok(a // b)\n\n'
            'def calc(x: int, y: int) -> Result[int, str]:\n'
            '    q = safe_div(x, y)?\n'
            '    return Ok(q + 10)\n\n'
            'println(calc(25, 5), calc(10, 0))\n',
            'Ok(15) Err(zero)\n',
        ),
    ],
    'pahadi79004': [
        (
            'kaam ank fact(ank n) {\n'
            '    agar (n <= 1) {\n'
            '        paucha 1;\n'
            '    }\n'
            '    paucha n * fact(n - 1);\n'
            '}\n\n'
            'shuru() {\n'
            '    ank total = 0;\n'
            '    phir (ank i = 1; i <= 5; i++) {\n'
            '        total += fact(i);\n'
            '    }\n'
            '    bol("sum=%d\\n", total);\n'
            '    paucha 0;\n'
            '}\n',
            'sum=153\n',
        ),
        (
            'dhancha Point {\n'
            '    ank x;\n'
            '    ank y;\n'
            '};\n\n'
            'shuru() {\n'
            '    dhancha Point p;\n'
            '    p.x = 3;\n'
            '    p.y = 4;\n'
            '    le ok = sahi;\n'
            '    agar (ok && (p.x * p.x + p.y * p.y == 25)) {\n'
            '        bol("norm2=%d\\n", p.x * p.x + p.y * p.y);\n'
            '    } magar {\n'
            '        bol("bad\\n");\n'
            '    }\n'
            '    paucha 0;\n'
            '}\n',
            'norm2=25\n',
        ),
        (
            'ank shuru() {\n'
            '    ank n = 0;\n'
            '    ank acc = 0;\n'
            '    jabtak (n < 10) {\n'
            '        n++;\n'
            '        agar (n % 2 == 0) {\n'
            '            chalo;\n'
            '        }\n'
            '        agar (n > 7) {\n'
            '            bas;\n'
            '        }\n'
            '        acc += n;\n'
            '    }\n'
            '    bol("odd=%d\\n", acc);\n'
            '    roko(0);\n'
            '}\n',
            'odd=16\n',
        ),
    ],
    'fitz79004': [
        (
            'type Task {\n'
            '    id: Int = 0\n'
            '    title: Str\n'
            '    done: Bool = false\n'
            '}\n\n'
            'fn label(t: Task?) -> Str {\n'
            '    return match t {\n'
            '        null => "none",\n'
            '        u => u.title + (if u.done { " [x]" } else { " [ ]" })\n'
            '    }\n'
            '}\n\n'
            'fn main() -> Int {\n'
            '    let t1 = Task { id: 1, title: "ship", done: true }\n'
            '    println(label(t1) + " | " + label(null))\n'
            '    return 0\n'
            '}\n',
            'ship [x] | none\n',
        ),
        (
            'fn parse_pos(n: Int) -> Result<Int> {\n'
            '    if n <= 0 {\n'
            '        return Err("non-positive")\n'
            '    }\n'
            '    return Ok(n * 2)\n'
            '}\n\n'
            'fn double_sum(a: Int, b: Int) -> Result<Int> {\n'
            '    let x = parse_pos(a)?\n'
            '    let y = parse_pos(b)?\n'
            '    return Ok(x + y)\n'
            '}\n\n'
            'fn main() -> Int {\n'
            '    let r1 = double_sum(3, 4)\n'
            '    let r2 = double_sum(3, -1)\n'
            '    println(str(r1) + " " + str(r2))\n'
            '    return 0\n'
            '}\n',
            'Ok(14) Err(non-positive)\n',
        ),
        (
            'fn main() -> Int {\n'
            '    let xs = [1, 2, 3, 4, 5, 6]\n'
            '    let evens = xs.filter(fn(x) => x % 2 == 0).map(fn(x) => x * 10)\n'
            '    let m = {"a": 1, "b": 2}\n'
            '    m.remove("a")\n'
            '    println(evens.join(",") + " len=" + str(m.len()))\n'
            '    return 0\n'
            '}\n',
            '20,40,60 len=1\n',
        ),
    ],
}

bad = {
    'incan79004': 'def broken()\n    println("missing colon")\n',
    'pahadi79004': 'shuru() {\n    ank x = 1 + "oops";\n    paucha 0;\n}\n',
    'fitz79004': 'fn main() -> Int {\n    let x = 1 + "bad"\n    return 0\n}\n',
}


def register(reg):
    reg(
        'incan79004',
        'qjs',
        ['--std', '--script', '/tools/exp79004a_incan79004.js'],
        tests['incan79004'],
        'https://github.com/encero-systems/incan',
    )
    reg(
        'pahadi79004',
        'qjs',
        ['--std', '--script', '/tools/exp79004a_pahadi79004.js'],
        tests['pahadi79004'],
        'https://github.com/ankush850/HimalayanCode-PahadiScript-Web-Interpreter',
    )
    reg(
        'fitz79004',
        'qjs',
        ['--std', '--script', '/tools/exp79004a_fitz79004.js'],
        tests['fitz79004'],
        'https://github.com/Thegreekman76/fitz',
    )

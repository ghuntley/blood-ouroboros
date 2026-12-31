D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_emela_str(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '#' and i + 1 < n and s[i + 1] == '{': out.append('\\#')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
        i += 1
    return ''.join(out)


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        call = 'stdout.print_line("' + _escape_emela_str(left) + D + _escape_emela_str(right) + '")'
    else:
        left, right = raw.split(D)
        call = 'stdout.print("' + _escape_emela_str(left) + D + _escape_emela_str(right) + '")'
    prog = (
        "import Std.Process.{Process, Stdout}\n\n"
        "fn main() {\n"
        "  with Process() {\n"
        "    stdout <- Stdout\n"
        "    " + call + "\n"
        "  }\n"
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'emela79038': ['emela', 'Emela functional programming language with first-class algebraic effects, handlers, ADTs, match, and escape / QuickJS WASI'],
}

wrap = {'emela79038': emit}

tests = {
    'emela79038': [
        (
            "import Std.Console.{Console, SystemConsole}\n\n"
            "fn sum(xs: List[Int], acc: Int) -> Int {\n"
            "  xs match {\n"
            "    [] -> acc\n"
            "    [x, ..rest] -> sum(rest, acc + x)\n"
            "  }\n"
            "}\n\n"
            "fn fizzbuzz(n: Int) -> String {\n"
            "  (n % 3, n % 5) match {\n"
            "    (0, 0) -> \"FizzBuzz\"\n"
            "    (0, _) -> \"Fizz\"\n"
            "    (_, 0) -> \"Buzz\"\n"
            "    _ -> Int.to_string(n)\n"
            "  }\n"
            "}\n\n"
            "fn main() {\n"
            "  with SystemConsole {\n"
            "    console <- Console\n"
            "    console.print_line(Int.to_string(sum(List.range(1, 101), 0)))\n"
            "    line = List.range(1, 6)\n"
            "      |> List.map(fizzbuzz)\n"
            "      |> List.join(\" \")\n"
            "    console.print_line(line)\n"
            "  }\n"
            "}\n",
            "5050\n1 2 Fizz 4 Buzz\n",
        ),
        (
            "import Std.Console.{Console, SystemConsole}\n\n"
            "error NotFound(id: Int) derive Show\n"
            "type User(id: Int, name: String)\n\n"
            "effect Users {\n"
            "  fn find(id: Int) -> User fails NotFound\n"
            "}\n\n"
            "handler SampleUsers: Users {\n"
            "  fn find(id) {\n"
            "    id match {\n"
            "      1 -> User(id: 1, name: \"alice\")\n"
            "      _ -> fail NotFound(id:)\n"
            "    }\n"
            "  }\n"
            "}\n\n"
            "fn greet(id: Int) -> String {\n"
            "  users <- Users\n"
            "  user = users.find(id)\n"
            "  \"Hello, #{user.name}!\"\n"
            "} escape {\n"
            "  NotFound(id:) -> \"guest:#{id}\"\n"
            "}\n\n"
            "fn main() {\n"
            "  with SystemConsole, SampleUsers {\n"
            "    console <- Console\n"
            "    console.print_line(greet(1))\n"
            "    console.print_line(greet(7))\n"
            "  }\n"
            "}\n",
            "Hello, alice!\nguest:7\n",
        ),
        (
            "import Std.Process.{Process, Stdout}\n\n"
            "enum Priority {\n"
            "  Low\n"
            "  High\n"
            "} derive Eq, Ord, Show\n\n"
            "type Task(title: String, priority: Priority)\n\n"
            "trait Describe {\n"
            "  fn describe(self) -> String\n"
            "}\n\n"
            "impl Task: Describe {\n"
            "  fn describe(self) { \"#{self.title}(#{self.priority})\" }\n"
            "}\n\n"
            "fn main() {\n"
            "  with Process() {\n"
            "    stdout <- Stdout\n"
            "    tasks = [Task(title: \"a\", priority: Low), Task(title: \"b\", priority: High)]\n"
            "    out = List.filter(tasks, |t| t.priority > Low) |> List.map(Describe.describe) |> List.join(\",\")\n"
            "    stdout.print_line(out)\n"
            "  }\n"
            "}\n",
            "b(High)\n",
        ),
    ],
}

bad = {
    'emela79038': (
        "import Std.Console.{Console, SystemConsole}\n"
        "error Boom(msg: String) derive Show\n"
        "fn main() {\n"
        "  fail Boom(msg: \"unhandled\")\n"
        "}\n"
    ),
}


def register(reg):
    reg(
        'emela79038',
        'qjs',
        ['--std', '--script', '/tools/exp79038b_emela79038.js'],
        tests['emela79038'],
        'https://github.com/emela-lang/emela',
    )

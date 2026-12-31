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


def emit_cardamom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['import io;', 'import str;', '', 'fn main() -> void {']

    def emit_chunks(s):
        buf = []
        for ch in s:
            o = ord(ch)
            if 32 <= o <= 126 and ch not in ('"', '\\', '$'):
                buf.append(ch)
            else:
                if buf:
                    lines.append('    io.print("' + ''.join(buf) + '");')
                    buf.clear()
                lines.append(f'    io.print(str.fromASCII({o}));')
        if buf:
            lines.append('    io.print("' + ''.join(buf) + '");')

    emit_chunks(left)
    lines.append('    io.print("' + D + '");')
    emit_chunks(right)
    lines.append('}')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'cardamom92043')


wrap = {
    'cardamom92043': emit_cardamom,
}


_CARDAMOM_CTRL_1 = """\
import io;
import str;

public class Person(private name: string, private age: int) {
    private address: string = "1 High Road";

    public getAddress() -> string {
        return this.address;
    }

    public birthday() -> int {
        this.age += 1;
        return this.age;
    }

    public getName() -> string {
        return this.name;
    }
}

fn main() -> void {
    let p: Person = new Person("Ethan", 17);
    io.println("Hello, $1! You live at $2.", p.getName(), p.getAddress());
    io.println("Happy $1 birthday, $2!", p.birthday(), p.getName());
    io.println(str.repeat("ab", 3));
}
"""

_CARDAMOM_CTRL_2 = """\
import math.{abs, sqrt as root};
import io.{println};
import str as s;

fn identity<T>(x: T) -> T {
    return x;
}

fn firstOr<T>(xs: T[], fallback: T) -> T {
    if (xs.len() > 0) {
        return xs[0];
    }
    return fallback;
}

fn main() -> void {
    let value: float = root(9.0) + abs(-2);
    let empty: int[] = [];
    let xs: int[] = [10, 20];
    let a: int = identity(5);
    let b: string = identity("hi");
    let c: int = identity<int>(7);
    println(s.fromFloat(value));
    println(s.fromInt(firstOr(empty, 99)));
    println(s.fromInt(firstOr(xs, 0) + a + c));
    println(b);
}
"""

_CARDAMOM_CTRL_3 = """\
import io;
import str;

trait Printable {
    text() -> string;
}

public class Box<T>(private value: T) {
    public get() -> T {
        return this.value;
    }
}

impl Printable for int {
    public text() -> string {
        return str.fromInt(this);
    }
}

impl<T> Printable for Box<T> where T: Printable {
    public text() -> string {
        return "Box(" + this.value.text() + ")";
    }
}

fn render<T>(value: &T) -> string where T: Printable {
    return value.text();
}

fn show(value: &dynamic Printable) {
    io.println(value.text());
}

fn main() -> void {
    let number: int = 42;
    let nested: Box<Box<int>> = new Box<Box<int>>(new Box<int>(7));
    io.println(render(number));
    show(as &dynamic Printable (&number));
    show(as &dynamic Printable (&nested));
}
"""

_CARDAMOM_CTRL_4 = """\
import io;
import str;

fn twice(x: int) -> int {
    return x * 2;
}

fn apply(f: fn(int) -> int, v: int) -> int {
    return f(v);
}

fn bump(x: &mut int) -> void {
    x += 3;
}

fn readonly(x: &int) -> int {
    return x + 1;
}

fn main() -> void {
    let double: int = 10;
    let union: int = 5;
    bump(double);
    let fs: (fn(int) -> int)[] = [twice];
    let r: int = apply(fs[0], readonly(union));
    let sub: string = str.substring("Cardamom", 0, 4);
    let code: int = str.charCodeAt(sub, 0);
    io.println("$1|$2|$3|$4|$5", double, r, sub, code, str.contains("Cardamom", "dam"));
}
"""


SPECS = {
    'cardamom92043': (
        'Cardamom',
        'Cardamom statically-typed OOP/generic/trait language (modules, classes, monomorphized generics, structural & dynamic traits, &T/&mut T borrows, io/str/math) / CPython WASI',
        'https://github.com/ethanolchik/Cardamom',
        [
            (
                _CARDAMOM_CTRL_1,
                'Hello, Ethan! You live at 1 High Road.\n'
                'Happy 18 birthday, Ethan!\n'
                'ababab\n',
            ),
            (
                _CARDAMOM_CTRL_2,
                '5.0\n'
                '99\n'
                '22\n'
                'hi\n',
            ),
            (
                _CARDAMOM_CTRL_3,
                '42\n'
                '42\n'
                'Box(Box(7))\n',
            ),
            (
                _CARDAMOM_CTRL_4,
                '13|12|Card|67|true\n',
            ),
        ],
        [
            'import io;\nfn bad(x: &int) -> void { x += 1; }\nfn main() -> void { let n: int = 1; bad(n); }\n',
            'import io;\nfn bump(x: &mut int) -> void { x += 1; }\nfn main() -> void { bump(5); }\n',
            'import io;\ntrait Printable { text() -> string; }\nfn main() -> void { let h: &dynamic Printable = as &dynamic Printable (&42); }\n',
            'import io;\nfn main() -> void { let xs = []; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92043a.py', k], tests, ref)

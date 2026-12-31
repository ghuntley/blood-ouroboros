import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif o == 10:
            out.append('\\n')
        elif o == 13:
            out.append('\\r')
        elif o == 9:
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    out.append('"')
    return ''.join(out)


def _chunks(s, tmpl):
    if not s:
        return ''
    step = 65536
    return ''.join(tmpl.format(_esc_dq(s[i:i + step])) for i in range(0, len(s), step))


def emit_cecil(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        _chunks(left, 'print({});\n')
        + 'print("' + D + '");\n'
        + _chunks(right, 'print({});\n')
    )
    src = Source(code)
    src.raw = raw
    return src


def py_wrap(t):
    m = '__EXP65027_D__'
    while m in t:
        m = '_' + m + '_'
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(t.replace(D, m)) + ".replace(" + json.dumps(m) + ",d),end='')\n"


def js_wrap(t):
    m = '__EXP65027_D__'
    while m in t:
        m = '_' + m + '_'
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(t.replace(D, m)) + ".split(" + json.dumps(m) + ").join(d));\n"


wrap = {'cecil65027': emit_cecil}
labels = {'cecil65027': ['Cecil', 'Craig Chambers prototype OOP, multiple dispatch, predicate objects and closures / CPython WASI']}

tests = [
    (
        """object Shape;
object Circle isa Shape;
object Rect isa Shape;
method collide(a@Shape, b@Shape) { "S-S"; }
method collide(a@Circle, b@Rect) { "C-R"; }
method collide(a@Rect, b@Circle) { "R-C"; }
print(collide(Circle, Rect), ":", collide(Rect, Circle), ":", collide(Circle, Circle));
""",
        'C-R:R-C:S-S',
    ),
    (
        """object Stack;
var field size(s@Stack) := 0;
predicate Empty(s@Stack) when s.size = 0;
method status(s@Stack) { "nonempty"; }
method status(s@Empty) { "empty"; }
let s := object isa Stack { size := 0 };
print(status(s), ":");
s.size := 3;
print(status(s));
""",
        'empty:nonempty',
    ),
    (
        """let f := &(x, y) { x * y + 2; };
let var i := 0;
let var acc := 0;
while({ i < 3 }, {
  acc := acc + eval(f, i, 2);
  i := i + 1;
});
print_line(acc);
""",
        '12\n',
    ),
]

bad = {
    'cecil65027': """object A;
method only_a(x@A) { x; }
only_a(42);
"""
}


def register(reg):
    reg('cecil65027', 'python', ['-B', '/tools/exp65027b.py', 'cecil65027'], tests, 'en.wikipedia.org/wiki/Cecil_(programming_language)')

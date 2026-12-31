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


def emit_rave(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'import <std/io>\nint main() {\n'
        + _chunks(left, '  std::printf("%s", {});\n')
        + '  std::printf("%s", "' + D + '");\n'
        + _chunks(right, '  std::printf("%s", {});\n')
        + '  return 0;\n}\n'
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


wrap = {'rave65027': emit_rave}
labels = {'rave65027': ['Rave', 'Statically typed systems language with namespaces, structs, aliases and std::printf / CPython WASI']}

tests = [
    (
        """import <std/io>
struct Vec2 {
  int x;
  int y;
  Vec2 this(int x, int y) {
    this.x = x;
    this.y = y;
  } => this;
  int dot(Vec2 o) => this.x * o.x + this.y * o.y;
}
int main() {
  Vec2 a = Vec2(3, 4);
  Vec2 b = Vec2(6, 6);
  std::printf("%d", a.dot(b));
  return 0;
}
""",
        '42',
    ),
    (
        """import <std/io>
namespace math {
  alias num = int;
  num fact(num n) {
    num r = 1;
    for (int i = 2; i <= n; i++) {
      r *= i;
    }
    return r;
  }
}
int main() {
  std::printf("%s:%d", "5!", math::fact(5));
  return 0;
}
""",
        '5!:120',
    ),
    (
        """import <std/io>
int main() {
  std::puts("Rave");
  return 0;
}
""",
        'Rave\n',
    ),
]

bad = {
    'rave65027': """int main() {
  std::printf("%d", missing_var);
  return 0;
}
"""
}


def register(reg):
    reg('rave65027', 'python', ['-B', '/tools/exp65027d.py', 'rave65027'], tests, 'github.com/Ttimofeyka/Rave')

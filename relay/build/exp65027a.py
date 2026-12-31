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


def emit_alef(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'void main()\n{\n'
        + _chunks(left, '  print({});\n')
        + '  print("' + D + '");\n'
        + _chunks(right, '  print({});\n')
        + '}\n'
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


wrap = {'alef65027': emit_alef}
labels = {'alef65027': ['Alef', 'Bell Labs Plan 9 concurrent CSP channels, par/alt, tuples, adt and rescue / CPython WASI']}

tests = [
    (
        """(int, int) swap(int a, int b) {
  return (b, a);
}
void main() {
  chan(int) c1, c2;
  int x, y;
  alloc c1, c2;
  par {
    { c1 <- 40; }
    {
      alt {
        case x = <-c1: c2 <- (x + 2); break;
        case y = <-c2: break;
      }
    }
  }
  (x, y) = swap(<-c2, 7);
  print("%d:%d", x, y);
}
""",
        '7:42',
    ),
    (
        """adt Point {
  int x, y;
  int sum() {
    return self.x + self.y;
  }
};
void main() {
  Point p;
  p.x = 15;
  p.y = 27;
  print("%d", p.sum());
}
""",
        '42',
    ),
    (
        """void check(int n) {
  rescue {
    print("err");
    return;
  }
  if (n < 0)
    raise;
  print("ok");
}
void main() {
  check(1);
  print("-");
  check(-1);
}
""",
        'ok-err',
    ),
]

bad = {
    'alef65027': """void main() {
  chan(int) c;
  alloc c;
  par {
    { int v = <-c; }
  }
}
"""
}


def register(reg):
    reg('alef65027', 'python', ['-B', '/tools/exp65027a.py', 'alef65027'], tests, 'en.wikipedia.org/wiki/Alef_(programming_language)')

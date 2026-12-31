import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_sq(s):
    out = ["'"]
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("''")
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
    out.append("'")
    return ''.join(out)


def _chunks(s, tmpl):
    if not s:
        return ''
    step = 65536
    return ''.join(tmpl.format(_esc_sq(s[i:i + step])) for i in range(0, len(s), step))


def emit_nianio(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'def main() {\n'
        + _chunks(left, '  c_std_lib::print({});\n')
        + "  c_std_lib::print('" + D + "');\n"
        + _chunks(right, '  c_std_lib::print({});\n')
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


wrap = {'nianiolang65027': emit_nianio}
labels = {'nianiolang65027': ['nianiolang', 'Value-semantics procedural language with variants, match, hashes, fora/rep and ref / CPython WASI']}

tests = [
    (
        """def unwrap_or(val, dflt) {
  match (val) case :ok(var x) {
    return x;
  } case :none {
    return dflt;
  }
}
def main() {
  var a = unwrap_or(:ok(42), 0);
  var b = unwrap_or(:none, 99);
  c_std_lib::print(a . ':' . b);
}
""",
        '42:99',
    ),
    (
        """def bump(ref a, x) {
  array::push(ref a, x);
}
def main() {
  var arr = [10, 20];
  bump(ref arr, 12);
  var s = 0;
  fora var v (arr) {
    s += v;
  }
  c_std_lib::print(s);
}
""",
        '42',
    ),
    (
        """def main() {
  var h = {k => 'hi'};
  rep var i (3) {
    h{k} .= i;
  }
  c_std_lib::print(h{'k'} . string::lf());
}
""",
        'hi012\n',
    ),
]

bad = {
    'nianiolang65027': """def inc(ref x) { return x + 1; }
def main() {
  var a = 5;
  inc(a);
}
"""
}


def register(reg):
    reg('nianiolang65027', 'python', ['-B', '/tools/exp65027c.py', 'nianiolang65027'], tests, 'github.com/nianiolang/nl')

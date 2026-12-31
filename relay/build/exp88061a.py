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


def _escape_ziguana_double(s):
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


def emit_ziguana(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ziguana wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn int main() {\n'
        '    print("' + _escape_ziguana_double(left) + D + _escape_ziguana_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ziguana88061')


def emit_bhailang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bhailang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'hi bhai\n'
        'bol bhai "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'bye bhai\n'
    )
    return _make_source(raw, prog, 'bhailang88061')


wrap = {
    'ziguana88061': emit_ziguana,
    'bhailang88061': emit_bhailang,
}


# --- Positive controls ---

_ZIGUANA_CTRL_1 = """\
// Basic main entry and print
fn int main() {
    int a = 6;
    int b = 3;
    int sum = a + b;
    print("Ziguana Says: Hi ({sum})");
    return 0;
}
"""

_ZIGUANA_CTRL_2 = """\
// Functions, if/else, and string interpolation
fn int clamp(int x, int lo, int hi) {
    if (x < lo) {
        return lo;
    } else if (x > hi) {
        return hi;
    } else {
        return x;
    }
}

fn int main() {
    int r1 = clamp(12, 0, 10);
    int r2 = clamp(-4, 0, 10);
    print("Clamped: {r1}, {r2}");
    return 0;
}
"""

_ZIGUANA_CTRL_3 = """\
// Bitwise, shift, precedence, and while loop
fn int fib(int n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn int main() {
    int bits = (1 << 4) | (3 & 5) ^ 2;
    int i = 0;
    int acc = 0;
    while (i < 5) {
        acc = acc + fib(i);
        i = i + 1;
    }
    bool ok = bits == 19 && !(acc == 0);
    print("bits={bits} acc={acc} ok={ok}");
    return 0;
}
"""

_ZIGUANA_CTRL_4 = """\
// Arrays, indexing, mutation, and void helper
fn void swap_ends(int[] arr, int n) {
    int tmp = arr[0];
    arr[0] = arr[n - 1];
    arr[n - 1] = tmp;
    return;
}

fn int main() {
    int[] nums = [10, 20, 30, 40];
    swap_ends(nums, len(nums));
    int first = nums[0];
    int total = nums[0] + nums[1] + nums[2] + nums[3];
    print("first={first} total={total}");
    return 0;
}
"""

_BHAILANG_CTRL_1 = """\
This will be ignored before entrypoint

hi bhai
  // Basic print and ignored outer text
  bol bhai "Hello bhai";
bye bhai

This too after bye bhai
"""

_BHAILANG_CTRL_2 = """\
hi bhai
  bhai ye hai a = 10;
  bhai ye hai b = "two";
  bhai ye hai c = 15;
  a = a + 1;
  c *= 2;
  {
    bhai ye hai b = 20;
    bol bhai a + b, c;
  }
  bol bhai 5, 'ok', nalla, sahi, galat, b;
bye bhai
"""

_BHAILANG_CTRL_3 = """\
hi bhai
  bhai ye hai a = 22;
  agar bhai (a < 20) {
    bol bhai "lt20";
  } nahi to bhai (a < 25) {
    bol bhai "lt25";
  } warna bhai {
    bol bhai "ge25";
  }
bye bhai
"""

_BHAILANG_CTRL_4 = """\
hi bhai
  bhai ye hai a = 0;
  jab tak bhai (a < 10) {
    a += 1;
    agar bhai (a == 5) {
      bol bhai "skip", a;
      agla dekh bhai;
    }
    agar bhai (a == 6) {
      bas kar bhai;
    }
    bol bhai a;
  }
  bol bhai "done";
bye bhai
"""


SPECS = {
    'ziguana88061': (
        'ziguana',
        'Ziguana statically-typed C-transpiled language (fn <ret> name(), int/bool/string/void/array types, full arithmetic/bitwise/shift/logical precedence, static type & return-path checking, if/else, while, {var} string interpolation, print()) / CPython WASI',
        'https://github.com/homebrew-foss/ziguana',
        [
            (_ZIGUANA_CTRL_1, 'Ziguana Says: Hi (9)\n'),
            (_ZIGUANA_CTRL_2, 'Clamped: 10, 0\n'),
            (_ZIGUANA_CTRL_3, 'bits=19 acc=7 ok=true\n'),
            (_ZIGUANA_CTRL_4, 'first=40 total=100\n'),
        ],
        [
            'fn int main() { int x = "wrong"; return 0; }\n',
            'fn int no_ret(int x) { if (x > 0) { return 1; } }\nfn int main() { return 0; }\n',
            'fn int main() { print("unterminated\n); return 0; }\n',
            'fn int helper() { return 1; }\n',
        ],
    ),
    'bhailang88061': (
        'bhai-lang',
        'BhaiLang Hindi/Hinglish-themed dynamically-typed imperative language (hi bhai ... bye bhai, // comments, bhai ye hai, block scopes, nalla/sahi/galat/number/string, agar bhai/nahi to bhai/warna bhai, jab tak bhai/bas kar bhai/agla dekh bhai, multi-arg bol bhai) / CPython WASI',
        'https://github.com/DulLabs/bhai-lang',
        [
            (_BHAILANG_CTRL_1, 'Hello bhai\n'),
            (_BHAILANG_CTRL_2, '31 30\n5 ok nalla sahi galat two\n'),
            (_BHAILANG_CTRL_3, 'lt25\n'),
            (_BHAILANG_CTRL_4, '1\n2\n3\n4\nskip 5\ndone\n'),
        ],
        [
            'bol bhai "missing hi/bye";\n',
            'hi bhai\n  bol bhai "missing bye bhai";\n',
            'hi bhai\n  bhai ye hai x = 10\nbye bhai\n',
            'hi bhai\n  bas kar bhai;\nbye bhai\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88061a.py', k], tests, ref)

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


def emit_machan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MachanScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Machane!!\npara("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'machan88025')


wrap = {
    'machan88025': emit_machan,
}


# --- Positive controls & negative checks ---

_MACHAN_CTRL_1 = """\
Machane!!
// Variables, constants, conditionals (ipo/anengi/alengi ipo/alengi), and switch machane
ithu x = 5 aanu
ithu const tag = "v3" aanu
/* multi-line
   comment */
ipo (x > 10) anengi {
  para("big");
} alengi ipo (x == 5) anengi {
  para("tag=", tag, " x=", x);
} alengi {
  para("other");
}

ithu choice = 2 aanu
switch machane (choice) {
  ipo 1 anengi {
    para("one");
  }
  ipo 2 anengi {
    para("two");
  }
  onnum_alengi {
    para("default");
  }
}
"""

_MACHAN_CTRL_2 = """\
Machane!!
// Recursive functions, for machane loops, while (machane ... aavane vare), nirth, and aavane
machane pani fib(n) {
  ipo (n <= 1) anengi {
    return n;
  }
  return fib(n - 1) + fib(n - 2);
}

for machane (ithu i = 0 aanu : i < 6 : i = i + 1) enit {
  para("Fib(", i, ") = ", fib(i));
}

ithu n = 0 aanu
machane (true) aavane vare {
  n = n + 1;
  ipo (n == 2) anengi {
    aavane;
  }
  ipo (n > 4) anengi {
    nirth;
  }
  para("loop=", n);
}
"""

_MACHAN_CTRL_3 = """\
Machane!!
// Objects, arrays, compound assignment, and array/object native functions
ithu student = { name: "Anu", marks: [80, 90] } aanu
array_push(student.marks, 100);
ithu last = array_pop(student.marks) aanu
ithu sum = 0 aanu
for machane (ithu i = 0 aanu : i < array_length(student.marks) : i = i + 1) enit {
  sum += student.marks[i]
}
para(student.name, " sum=", sum, " popped=", last);
para("joined=", array_join(array_slice([1, 2, 3, 4], 1, 3), "-"));
para("has=", object_has(student, "name"), " keys=", array_join(object_keys(student), ","));
"""

_MACHAN_CTRL_4 = """\
Machane!!
// Strings, math, type checks, logical ops, and try-catch (machane try cheyu / pidiku)
ithu msg = "Hello World" aanu
para(string_upper(string_substring(msg, 0, 5)), " len=", string_length(msg));
para("split=", array_join(string_split(string_lower(msg), " "), "|"));
para("math=", sqrt(16), ",", power(2, 5), ",", fact(4), ",", abs(-7));
para("types=", number_ano(42), ",", string_ano(msg), ",", array_ano([1]), ",", object_ano({ a: 1 }));

machane pani safeDiv(a, b) {
  machane try cheyu {
    ipo (b == 0 && !false) anengi {
      return a / b;
    }
    return a / b;
  } pidiku (err) {
    para("caught:", err);
    return null;
  }
}

ithu res = safeDiv(10, 0) aanu
ipo (res == null || false) anengi {
  para("done=null");
}
"""

SPECS = {
    'machan88025': (
        'machan-script',
        'MachanScript Malayalam-keyword scripting language (Machane!!, ithu/const/aanu, ipo/anengi/alengi, switch machane, machane/aavane/vare, for machane/enit, nirth/aavane, machane pani/return, try cheyu/pidiku, para) / CPython WASI',
        'https://github.com/GeorgeET15/machan-script',
        [
            (_MACHAN_CTRL_1, 'tag=v3 x=5\ntwo\n'),
            (_MACHAN_CTRL_2, 'Fib(0) = 0\nFib(1) = 1\nFib(2) = 1\nFib(3) = 2\nFib(4) = 3\nFib(5) = 5\nloop=1\nloop=3\nloop=4\n'),
            (_MACHAN_CTRL_3, 'Anu sum=170 popped=100\njoined=2-3\nhas=true keys=name,marks\n'),
            (_MACHAN_CTRL_4, 'HELLO len=11\nsplit=hello|world\nmath=4,32,24,7\ntypes=true,true,true,true\ncaught:Division by zero\ndone=null\n'),
        ],
        [
            'para("missing Machane header");\n',
            'Machane!!\npara("unterminated);\n',
            'Machane!!\nithu const c = 1 aanu\nc = 2;\n',
            'Machane!!\npara(undefined_var);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88025a.py', k], tests, ref)

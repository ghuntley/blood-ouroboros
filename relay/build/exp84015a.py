"""Build module for Wave 840 Lane a15: mariposa, nodots-lang, slew, lexer-thing."""

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw: str, text: str, k: str) -> Source:
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_string(s: str) -> str:
    left, right = s.split(D)

    def esc(part: str) -> str:
        out = []
        for ch in part:
            o = ord(ch)
            if ch == "\\":
                out.append("\\\\")
            elif ch == '"':
                out.append('\\"')
            elif ch == "\n":
                out.append("\\n")
            elif ch == "\r":
                out.append("\\r")
            elif ch == "\t":
                out.append("\\t")
            elif o < 32 or o >= 127:
                out.append(f"\\x{o:02x}")
            else:
                out.append(ch)
        return "".join(out)

    return esc(left) + D + esc(right)


def emit_mariposa(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("Mariposa wrapper requires trailing LF")
    body = _escape_c_string(raw[:-1])
    return _make_source(raw, f'print("{body}")\n', "mariposa84015")


def emit_nodots(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("nodots-lang wrapper requires trailing LF")
    body = _escape_c_string(raw[:-1])
    return _make_source(raw, f'log("{body}");\n', "nodots84015")


def emit_slew(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    body = _escape_c_string(raw)
    return _make_source(raw, f'console.Print("{body}");\n', "slew84015")


def emit_lexerthing(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("lexer-thing wrapper requires trailing LF")
    body = _escape_c_string(raw[:-1])
    return _make_source(raw, f'print "{body}";\n', "lexerthing84015")


def _wrap_common(t: str):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@@__MK__"
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
        if has_marker:
            s = s.replace(marker, marker + "a")
        s = (
            s.replace("\\", marker + "b")
            .replace("'", marker + "q")
            .replace('"', marker + "d")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t: str) -> str:
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "String.fromCharCode(34)"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"String.fromCharCode({o})"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t: str) -> str:
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "'\"'"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    "mariposa84015": emit_mariposa,
    "nodots84015": emit_nodots,
    "slew84015": emit_slew,
    "lexerthing84015": emit_lexerthing,
}

# --- Positive & Negative Test Suites ---
_MARIPOSA_TIMETRAVEL = """def f(t):
  y = 2
  at t:
    x = $y

def main():
  x = 1
  t = now()
  print(x)
  f(t)
  t_past = now()
  print("present")
  at t_future:
    print("future")
  print("later")
  at t_past:
    t_future = $(now())

main()
"""

_MARIPOSA_CHAIN = """def reverse(lst):
  res = []
  for x in lst:
    res = [x] + res
  res

i = 0
for t in reverse([now(), now(), now(), now(), now()]):
  at t:
    print($i)
  i = i + 1
"""

_MARIPOSA_FACT = """def fact(n):
  res = 1
  if n > 1:
    res = n * fact(n - 1)
  res

a, b = 7, 6
print(a * b + fact(5))
"""

_NODOTS_COLL = """some_dict = dict("a", 2, "b", 3);
mut(some_dict, "a", "hi!");
log(at(some_dict, "a"));
xs = join(list(1), list(2, 3));
log(len(xs));
"""

_NODOTS_LOOP_FIB = """sum = 0;
for (i = 0; i < 6; i = i + 1)
  sum = sum + i;
rof
log(sum);

fun fib(x)
  if (x == 0 or x == 1)
    return x;
  fi
  return fib(x - 1) + fib(x - 2);
nuf
log(fib(10));
"""

_NODOTS_CLOSURE = """fun closure()
  z = 0;
  fun inner()
    z = z + 1;
    return z;
  nuf
  return inner;
nuf

fn add(i32 a, i32 b) -> i32
  return a + b;
nf

c = closure();
log(c());
log(c());
log(add(4, 5));
"""

_SLEW_FIB = """func fib(n) {
  return n < 2 ? n : fib(--n) + fib(--n);
}

for (i := 0; i < 5; ++i) {
  if (i > 0) {
    console.Print(",")
  }
  console.Print(i)
}
console.Println();
console.Println(fib(10));
"""

_SLEW_OBJ_STR = """a := "thing";
a[0] = "somet";
console.Println(a);

obj := {
  val: 40,
  method: func(x) {
    return this.val + arguments[0];
  },
};
console.Println(obj.method(2));
"""

_SLEW_LIBS = """arr := [3, 7];
array.Push(arr, 9);
last := array.Pop(arr);
console.Println(string.ToUpper("abc"), math.Abs(-last), number.ToString(255, 16));
"""

_LT_SCOPE = """let x = 10;
{
  let x = 20;
  print x;
}
print x;
"""

_LT_LOOPS = """let sum = 0;
for (let i = 1; i <= 5; i = i + 1) {
  sum = sum + i;
}
if (sum == 15 and !false) {
  print "ok";
} else {
  print "bad";
}
"""

_LT_FIB = """func fib(n) {
  if (n <= 1) return n;
  return fib(n - 2) + fib(n - 1);
}
print fib(12);
"""

SPECS = {
    "mariposa84015": (
        "mariposa",
        "Python-inspired time-travel language with now()/at/parent-frame $() / CPython WASI",
        "https://github.com/ambulancja/mariposa",
        [
            (_MARIPOSA_TIMETRAVEL, "2\npresent\nlater\nfuture\n"),
            (_MARIPOSA_CHAIN, "4\n3\n2\n1\n0\n"),
            (_MARIPOSA_FACT, "162\n"),
            (emit_mariposa('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, "Z"), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "def main():\n  t = now()\n  at t:\n    print(1)\n  at t:\n    print(2)\n\nmain()\n",
            "def main():\n  flag = True\n  t = now()\n  if flag:\n    at t:\n      flag = False\n\nmain()\n",
            "def main():\n  x = 1\n  t = now()\n  at t:\n    x = $x + 1\n  print(x)\n\nmain()\n",
            "def main():\n  print($1)\n\nmain()\n",
        ],
    ),
    "nodots84015": (
        "nodots-lang",
        "Dotless dynamic & static language with fun..nuf/if..fi/for..rof/closures / CPython WASI",
        "https://github.com/healeycodes/nodots-lang",
        [
            (_NODOTS_COLL, "hi!\n3\n"),
            (_NODOTS_LOOP_FIB, "15\n55\n"),
            (_NODOTS_CLOSURE, "1\n2\n9\n"),
            (emit_nodots('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, "Z"), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "if (true) log(1);\n",
            "log(10 / 0);\n",
            "log(undefined_var);\n",
        ],
    ),
    "slew84015": (
        "slew",
        "Go/JS-style scripting language with :=, objects, closures, and stdlib / CPython WASI",
        "https://github.com/btbd/slew",
        [
            (_SLEW_FIB, "0,1,2,3,4\n55\n"),
            (_SLEW_OBJ_STR, "something\n42\n"),
            (_SLEW_LIBS, "ABC 9 ff\n"),
            (emit_slew('a"b\'c\\d\n__INSERT_TABLE__\nZ').replace(D, "Q"), 'a"b\'c\\d\nQ\nZ'),
        ],
        [
            "undeclared_x = 5;\n",
            "console.Println(1 / 0);\n",
            'console.Print("unterminated);\n',
        ],
    ),
    "lexerthing84015": (
        "lexer-thing",
        "Rust-hosted imperative language with let/func/lexical block scopes / CPython WASI",
        "https://github.com/Squirrelcoding/lexer-thing",
        [
            (_LT_SCOPE, "20\n10\n"),
            (_LT_LOOPS, "ok\n"),
            (_LT_FIB, "144\n"),
            (emit_lexerthing('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, "Z"), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "let x = 1\n",
            "print 5 / 0;\n",
            "print missing_name;\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp84015.py", k], tests, ref)

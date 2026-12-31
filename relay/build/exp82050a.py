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


def emit_tailwindrs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('TailwindRS wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '<div class="app">\n'
        '  <div class="const-t-["' + _escape_c_double(left) + D + _escape_c_double(right) + '"]"></div>\n'
        '  <div class="text-[{t}]"></div>\n'
        '</div>\n'
    )
    return _make_source(raw, prog, 'tailwindrs82050')


def emit_leafmin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Leaf-min wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'leafmin82050')


def emit_fh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = (
        'fn main() {\n'
        '    print("' + el + D + er + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'fh82050')


wrap = {
    'tailwindrs82050': emit_tailwindrs,
    'leafmin82050': emit_leafmin,
    'fh82050': emit_fh,
}


# --- Positive controls & negative checks ---

_TAILWINDRS_CTRL_1 = """\
<div class="app">
  <div class="state-sum-0"></div>
  <div class="each-n-[1 to 5]">
    <div class="if-[n % 2 === 0]">
      <div class="set-sum-[sum + n]"></div>
    </div>
    <div class="else">
      <div class="set-sum-[sum + n * 10]"></div>
    </div>
  </div>
  <div class="text-[sum={sum}]"></div>
</div>
"""

_TAILWINDRS_CTRL_2 = """\
<div class="app">
  <div class="function-add_mul prop-a-i64 prop-b-i64">
    <div class="return-[(a + b) * 2]"></div>
  </div>
  <div class="const-name-["Ada"]"></div>
  <div class="const-res-[add_mul(10, 11)]"></div>
  <div class="dark:text-[hi {name}:{res}]"></div>
</div>
"""

_TAILWINDRS_CTRL_3 = """\
<div class="app">
  <div class="object-Enemy prop-hp-i64 prop-tag-text can-copy">
    <div class="function-label">
      <div class="return-[self.tag + ":" + self.hp]"></div>
    </div>
  </div>
  <div class="const-e-[Enemy(35, "bot")]"></div>
  <div class="text-[{e.label()}]"></div>
</div>
"""

_LEAFMIN_CTRL_1 = """\
# Task, loop, English arithmetic, and conditional expression
set bonus always = 5

task score(x) {
    set v to (x plus bonus) times 2 modulo 10
    set tag = if v > 4 then "hi" else "lo"
    return tag + ":" + v
}

for n from 1 to 5 by 2
    print(score(n))
"""

_LEAFMIN_CTRL_2 = """\
# Ranges, comprehensions, slicing, negative indexing, mutation
set nums to for x in 1..6 (x * x)
set tail to nums[-1]
set sub to nums[1..4]
change nums[2] to 99
print(tail)
print(sub)
print(nums)
"""

_LEAFMIN_CTRL_3 = """\
# Recursive task and indented if/else if/else
task fact(n)
    if n <= 1
        return 1
    else
        return n * fact(n - 1)

set res to fact(5)
if res > 100
    print("fact=" + res)
else if res == 100
    print("eq")
else
    print("small")
"""

_FH_CTRL_1 = """\
let Ship = {
    "move": fn(self, dt) { self.x = self.x + self.speed * dt; return self; },
    "describe": fn(self) { let name = self.name; return "${name} at x=" + self.x; },
};

fn new_ship(name, speed = 2.5) {
    return setproto({"name": name, "x": 0, "speed": speed}, Ship);
}

fn main() {
    let fleet = [new_ship("Kestrel"), new_ship("Pike", 4)];
    for (let i = 0; i < len(fleet); i++) {
        fleet[i]:move(2);
    }
    sort(fleet, fn(a, b) { return a.x > b.x; });
    printf("%s\\n", fleet[0]:describe());

    let save = json.parse(json.stringify({"best": fleet[0].name}));
    printf("%s\\n", string.upper(save.best));

    let r = pcall(json.parse, "{ not json");
    if (!r.ok) {
        print("bad save file, using defaults\\n");
    }
}
"""

_FH_CTRL_2 = """\
fn make_counter(num) {
    return {
        "next": fn() { num = num + 1; },
        "read": fn() { return num; },
    };
}

fn main() {
    let c1 = make_counter(0);
    let c2 = make_counter(10);
    c1.next();
    c2.next();
    c1.next();
    let fns = [];
    for (let i = 1; i <= 3; i++) {
        let k = i * 10;
        append(fns, fn() { return k; });
    }
    printf("%d,%d,%d\\n", c1.read(), c2.read(), fns[0]() + fns[2]());
}
"""

_FH_CTRL_3 = """\
fn fib(n) {
    if (n >= 2) {
        return fib(n - 1) + fib(n - 2);
    } else {
        return n;
    }
}

fn main() {
    let cfg = {"nested": {"port": 8080}};
    let missing = null;
    printf("%d:%s:%s\\n", fib(10), cfg?.["nested"]?.["port"], missing?.["x"]);
}
"""


SPECS = {
    'tailwindrs82050': (
        'tailwindrs',
        'TailwindRS HTML/Tailwind-class Rust-like language (app/const-/state-/set-/text-/if-/else/each-/function/prop-/object/dark:) / CPython WASI',
        'https://github.com/mmarinovic/tailwindrs',
        [
            (_TAILWINDRS_CTRL_1, 'sum=96\n'),
            (_TAILWINDRS_CTRL_2, 'hi Ada:42\n'),
            (_TAILWINDRS_CTRL_3, 'bot:35\n'),
        ],
        [
            '<div class="app"><div class="const-x-1"></div><div class="set-x-[2]"></div></div>\n',
            '<div class="app"><div class="text-[{missing}]"></div>\n',
        ],
    ),
    'leafmin82050': (
        'leaf-min',
        'Leaf-min dynamic language (set/always/change/task/if-then-else/for-from-to-by/for-in/ranges/lists/slices/English math/print) / CPython WASI',
        'https://github.com/jindalujjwal0720/leaf-min',
        [
            (_LEAFMIN_CTRL_1, 'lo:2\nhi:6\nlo:0\n'),
            (_LEAFMIN_CTRL_2, '36\n[4, 9, 16]\n[1, 4, 99, 16, 25, 36]\n'),
            (_LEAFMIN_CTRL_3, 'fact=120\n'),
        ],
        [
            'set PI always = 3\nchange PI to 4\n',
            'print(unknown_task(1))\n',
        ],
    ),
    'fh82050': (
        'FH',
        'FH C99 register-VM scripting language (let/fn/closures/maps/setproto/:/for/while/if/${var}/?.[]/pcall/json/string/print/printf) / CPython WASI',
        'https://github.com/MuresanVladMihail/FH',
        [
            (_FH_CTRL_1, 'Pike at x=8\nPIKE\nbad save file, using defaults\n'),
            (_FH_CTRL_2, '2,11,40\n'),
            (_FH_CTRL_3, '55:8080:null\n'),
        ],
        [
            'fn main() { assert(false, "boom"); }\n',
            'fn main() { let x = 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82050a.py', k], tests, ref)

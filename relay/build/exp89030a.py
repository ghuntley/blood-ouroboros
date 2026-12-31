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


def _escape_anakin_double(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        else:
            o = ord(c)
            if o < 32 or o == 127:
                raise ValueError(f'Unsupported control byte {o:#x} in ANAKIN string literal')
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


def emit_anakin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('anakin-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_anakin_double(left) + D + _escape_anakin_double(right) + '"\n'
    return _make_source(raw, prog, 'anakin89030')


wrap = {
    'anakin89030': emit_anakin,
}


_ANAKIN_CTRL_1 = """\
# Arithmetic, conditions, loops, and f-strings
a = 10 / 2
b = 7 / 2
c = 2 ** 3 + 17 // 5 - 17 % 5
say f"{a}|{b}|{c}"

score = 15
if score >= 18:
    say "adult"
elif score >= 13:
    say "teen"
else:
    say "child"

total = 0
for i in range(1, 7):
    if i == 3:
        continue
    if i == 6:
        break
    total += i
say total

ticks = 0
repeat 4:
    ticks += 2
say "big" if ticks > 5 else "small"
"""

_ANAKIN_CTRL_2 = """\
# Functions, defaults, keyword args, recursion, lambdas, global, nothing
counter = 0

func bump(step=1):
    global counter
    counter += step

func greet(name, mark="!"):
    return "Hi " + name + mark

func fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

say greet(mark="?", name="Ana")
say bump(3)
bump()
say counter
say fib(8)

double = func(x) => x * 2
nums = [1, 2, 3, 4, 5]
evens = filter(func(x) => x % 2 == 0, nums)
say map(double, evens)
"""

_ANAKIN_CTRL_3 = """\
# Classes, inheritance, to_text, and try/catch/finally
class Animal:
    func init(self, name):
        self.name = name
    func to_text(self):
        return self.name

class Dog(Animal):
    func init(self, name, sound):
        Animal.init(self, name)
        self.sound = sound
    func speak(self):
        return self.name + ":" + self.sound

d = Dog("Rex", "woof")
say d
say d.speak()

try:
    bad = "a" + 1
    say bad
catch err:
    say "caught:" + err
finally:
    say "done"

try:
    fail("custom_boom")
catch msg:
    say msg
"""

_ANAKIN_CTRL_4 = """\
# Lists, slicing, comprehensions, tuple unpack, dicts, and built-in methods
items = [1, 2, 3]
items[0] += 10
items.append(4)
say items[1:]
say items[-1]

big = [n * 2 for n in items if n > 2]
say big

x = 10
y = 20
x, y = y, x
say f"{x},{y}"

ages = {"Ana": 16, "Bob": 21}
names = keys(ages)
say join("-", names)
say upper(replace("hello world", "world", "anakin"))

words = ["bbb", "a", "cc"]
sort(words, func(w) => length(w))
say words
"""


SPECS = {
    'anakin89030': (
        'anakin-language',
        'ANAKIN 0.1.0 indentation-based imperative/OOP/functional language (say, func, lambda, class/inheritance, list comprehensions, f-strings, try/catch/finally) / CPython WASI',
        'https://github.com/gio6767/anakin-language',
        [
            (_ANAKIN_CTRL_1, '5|3.5|9\nteen\n12\nbig\n'),
            (_ANAKIN_CTRL_2, 'Hi Ana?\nnothing\n4\n21\n[4, 8]\n'),
            (_ANAKIN_CTRL_3, 'Rex\nRex:woof\ncaught:Cannot use + on text and number\ndone\ncustom_boom\n'),
            (_ANAKIN_CTRL_4, '[2, 3, 4]\n4\n[22, 6, 8]\n20,10\nAna-Bob\nHELLO ANAKIN\n[\'a\', \'cc\', \'bbb\']\n'),
        ],
        [
            'say "a" + 1\n',
            'say missing_var\n',
            'if 1:\n    say "nope"\n',
            'if true:\n\tsay "tab indent"\n',
            'fail("uncaught")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89030a.py', k], tests, ref)

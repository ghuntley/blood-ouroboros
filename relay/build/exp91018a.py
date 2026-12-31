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


def emit_spaghett(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'spaghett91018')


def emit_cantan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cantan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'term.writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cantan91018')


wrap = {
    'spaghett91018': emit_spaghett,
    'cantan91018': emit_cantan,
}


_SPAGHETT_CTRL_1 = """\
-- Variables, arithmetic, concat, conditionals, loops, functions
local x = 5
local a = 10
local b = 3
printl(a + b)
printl(a % b)
printl("Spaghett" .. " v" .. "1.0")

if x > 5 then
    printl("big")
elseif x == 5 then
    printl("exact")
else
    printl("small")
end

local i = 1
while i <= 3 do
    print(i)
    i = i + 1
end
printl("")

for j = 1, 5, 1 do
    print(j)
end
printl("")

func add(u, v)
    return u + v
end
printl(add(3, 4))
"""

_SPAGHETT_CTRL_2 = """\
-- Closures, tables, error handling with pcall
func makeCounter()
    local count = 0
    return func()
        count = count + 1
        return count
    end
end

local counter = makeCounter()
printl(counter())
printl(counter())
printl(counter())

local t = {x = 1, y = 2}
printl(t.x)
t.z = 3
printl(t.z)

local ok, err = pcall(func()
    error("something went wrong")
end)
printl(ok)
printl(err)
"""

_SPAGHETT_CTRL_3 = """\
-- Coroutines: create, resume, yield, status, wrap, spawn, wait
local co = coroutine.create(func()
    printl("step 1")
    coroutine.yield()
    printl("step 2")
end)

printl(coroutine.status(co))
coroutine.resume(co)
printl(coroutine.status(co))
coroutine.resume(co)
printl(coroutine.status(co))

local iter = coroutine.wrap(func()
    for i = 1, 3, 1 do
        coroutine.yield(i * 10)
    end
end)
printl(iter())
printl(iter())
printl(iter())

coroutine.spawn(func()
    printl("A start")
    coroutine.wait(0)
    printl("A end")
end)

coroutine.spawn(func()
    printl("B start")
    coroutine.wait(0)
    printl("B end")
end)
"""

_SPAGHETT_CTRL_4 = """\
-- Break, null, boolean logic, nested table keys, os.clock
local flag = true
local nothing = null
printl(flag and not false)
printl(nothing)

local grid = {[1] = "one", [2] = "two"}
printl(grid[1] .. ":" .. grid[2])

local sum = 0
for k = 1, 10, 1 do
    if k == 6 then
        break
    end
    sum = sum + k
end
printl(sum)
printl(os.clock() >= 0)
"""


_CANTAN_CTRL_1 = """\
for(n in range(16))
    let res = ""
    if(n % 3 == 0)
        res += "Fizz"
    end
    if(n % 5 == 0)
        res += "Buzz"
    end
    if(res == "")
        res += repr(n)
    end
    term.writeln(res)
end
"""

_CANTAN_CTRL_2 = """\
let quicksort(l)
    if(l.size() <= 1) ret l end

    let pivot = l[l.size() // 2]

    let smaller = []
    let equal = []
    let greater = []
    for(x in l)
        if(x < pivot)
            smaller.push(x)
        elseif(x > pivot)
            greater.push(x)
        else
            equal.push(x)
        end
    end

    ret quicksort(smaller) + equal + quicksort(greater)
end

let l = [5, 7, 8, 10, 1, 2]
term.log(quicksort(l))
"""

_CANTAN_CTRL_3 = """\
let Person(name, age)
    let self = {
        name = name,
        age = age,
        talk()
            term.writeln("What up, I'm " + self.name + ", I'm " + repr(self.age))
        end,
        grow_up()
            self.age = self.age + 1
        end,
    }
    ret self
end

let me = Person("Jared", 19)
me.talk()
me.grow_up()
me.talk()
"""

_CANTAN_CTRL_4 = """\
let acc = 0
let i = 0
while(i < 10)
    i += 1
    if(i % 2 == 0)
        continue
    end
    if(i > 7)
        break
    end
    acc += i
end
term.writeln(repr(acc))
term.log(range(2, 10, 3))
"""


SPECS = {
    'spaghett91018': (
        'Spaghett--',
        'Spaghett-- Lua-inspired dynamically-typed scripting language (local scoping, func closures, tables, if/elseif/else, while/for, error/pcall, cooperative coroutines create/resume/yield/status/wrap/spawn/wait, print/printl) / CPython WASI',
        'https://github.com/Vyrexier/Spaghett--',
        [
            (_SPAGHETT_CTRL_1, '13\n1\nSpaghett v1.0\nexact\n123\n12345\n7\n'),
            (_SPAGHETT_CTRL_2, '1\n2\n3\n1\n3\nfalse\nsomething went wrong\n'),
            (_SPAGHETT_CTRL_3, 'suspended\nstep 1\nsuspended\nstep 2\ndead\n10\n20\n30\nA start\nB start\nA end\nB end\n'),
            (_SPAGHETT_CTRL_4, 'true\nnull\none:two\n15\ntrue\n'),
        ],
        [
            'error("uncaught failure")\n',
            'printl(missing_var)\n',
            'printl(10 / 0)\n',
            'if 1 > 0 then printl(1)\n',
        ],
    ),
    'cantan91018': (
        'cantan',
        'cantan dynamically-typed stack/register VM language (let bindings/functions, ret, for-in/range, if/elseif/else/end, lists size/push/indexing/+ concat, structs with self methods, repr, term.writeln, term.log) / CPython WASI',
        'https://github.com/jade-guiton/cantan',
        [
            (
                _CANTAN_CTRL_1,
                'FizzBuzz\n1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (_CANTAN_CTRL_2, '[1, 2, 5, 7, 8, 10]\n'),
            (
                _CANTAN_CTRL_3,
                "What up, I'm Jared, I'm 19\nWhat up, I'm Jared, I'm 20\n",
            ),
            (_CANTAN_CTRL_4, '16\n[2, 5, 8]\n'),
        ],
        [
            'term.writeln(missing_symbol)\n',
            'term.writeln(repr(5 // 0))\n',
            'let xs = [1, 2]\nterm.writeln(repr(xs[9]))\n',
            'let broken =\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91018a.py', k], tests, ref)

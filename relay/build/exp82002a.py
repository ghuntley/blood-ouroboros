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


def emit_suny(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Suny wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'suny82002')


def emit_vexold(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('vex-old wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'require "stdio"\n\n'
        'def main(argc, argv)\n'
        '    io.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        'end\n'
    )
    return _make_source(raw, prog, 'vexold82002')


def emit_liturgy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'intone("' + _escape_c_double(left) + D + _escape_c_double(right) + '", end="")\n'
    return _make_source(raw, prog, 'liturgy82002')


def emit_atsl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'begin script Relay\n'
        '  call write <- "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'end script Relay\n'
    )
    return _make_source(raw, prog, 'atsl82002')


def emit_labscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LabScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'report "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'labscript82002')


wrap = {
    'suny82002': emit_suny,
    'vexold82002': emit_vexold,
    'liturgy82002': emit_liturgy,
    'atsl82002': emit_atsl,
    'labscript82002': emit_labscript,
}


# --- Positive controls ---

_SUNY_CTRL_1 = """\
function bubble_sort(a) do
    n = size(a)
    i = 0
    while i < n do
        swapped = false
        j = 0
        while j < n - i - 1 do
            if a[j] > a[j + 1] then
                tmp = a[j]
                a[j] = a[j + 1]
                a[j + 1] = tmp
                swapped = true
            end
            j = j + 1
        end

        if not swapped then
            break
        end

        i = i + 1
    end
    return a
end

print(bubble_sort([2, 3, 1, 5, 3]))
"""

_SUNY_CTRL_2 = """\
function fib(n) do
    if n <= 1 then
        return n
    end
    return fib(n - 1) + fib(n - 2)
end

acc = 0
for i = 1, 6 do
    if i == 3 then
        continue
    end
    acc = acc + i
end
print("fib8=" + str(fib(8)) + " acc=" + str(acc))
"""

_SUNY_CTRL_3 = """\
cfg = {"mode": "fast", "limit": 4}
vals = []
k = 0
while k < cfg["limit"] do
    if k == 0 then
        push(vals, "zero")
    elseif k == 1 then
        push(vals, "one")
    else
        push(vals, "num:" + str(k))
    end
    k = k + 1
end
print(cfg["mode"], size(vals), vals)
"""

_VEXOLD_CTRL_1 = """\
require "stdio"
require "libc"

$Name = "vex"

def main(argc, argv)
    io.println("Hello, World!")
    my_var = "This is my variable, dont touch it!"
    libc.printf("My name is %s\\n", $Name)
    my_var = "I touched it ;D"
    for arg in argv
        io.println(arg)
    end
    if argc >= 69
        return 420
    end
    io.println(my_var)
    return 0
end
"""

_VEXOLD_CTRL_2 = """\
require "stdio"

def fact(n)
    if n <= 1
        return 1
    end
    return n * fact(n - 1)
end

def main()
    i = 1
    sum = 0
    while i <= 5
        if i % 2 == 0
            sum = sum + i
        end
        i = i + 1
    end
    io.println("fact6=" + str(fact(6)) + " even=" + str(sum))
end
"""

_VEXOLD_CTRL_3 = """\
require "libc"

$Factor = 3

def main(argc, argv)
    total = 0
    for x in 1..5
        total = total + x * $Factor
    end
    libc.printf("argc=%d total=%d\\n", argc, total)
end
"""

_LITURGY_CTRL_1 = """\
consecrated MAX_ATTEMPTS: int = 3


rite divide(a: float, b: float) -> float:
    augur:
        b be nay Void
        b != 0
    render a / b


rite flaky(attempts: list) -> Void:
    attempts.append(1)
    proclaim MotiveFailure("the spirit is silent")


rite main() -> Void:
    intone(f"++ 6 / 2 is {divide(6, 2)} ++")

    attempt:
        divide(1, 0)
    curse ImpureOffering styled omen:
        intone(f"++ {omen} ++")

    seen = []
    attempt:
        litany(MAX_ATTEMPTS, resting=0, curse=MotiveFailure):
            flaky(seen)
    curse MotiveFailure:
        intone(f"++ attempts: {measure(seen)} ++")


introit:
    main()
"""

_LITURGY_CTRL_2 = """\
within datetime invoke datetime, imperialtime

introit:
    a = imperialtime(2026, 12, 14, 19, 30)
    intone(a)
    intone(f"{a}")
    intone(a.isoformat())
    intone(imperialtime(2005, 7, 18, 16, 0))
    intone(imperialtime(2000, 12, 31, 23, 59))
    intone(imperialtime(2001, 1, 1))
    intone(isinstance(a, datetime))
"""

_LITURGY_CTRL_3 = """\
pattern Relic:
    rite emit(self, tag: str) -> str:
        render f"relic:{tag}"

unsanctioned rite legacy_sum(n):
    acc = 0
    foreach x among span(n):
        should x == twice:
            persist
        lest x > thrice:
            cease
        otherwise:
            acc += x
    render acc

rite show(sep: str = ":") -> Void:
    r = Relic()
    kw = dict(intone=twice, render=thrice)
    intone(r.emit("alpha"), legacy_sum(6), kw["intone"], kw["render"], sep=sep)

introit:
    show()
"""

_ATSL_CTRL_1 = """\
begin script Fib
  begin function f
    as int with int x

    begin if x <= 1 then
      return x
    end if

    return (call f <- x - 1) + (call f <- x - 2)
  end function f

  call writeln <- "The 12th term of the Fibonacci sequence is: ", (call f <- 12)
end script Fib
"""

_ATSL_CTRL_2 = """\
begin script Loops
  int sum = 0
  int i = 1
  begin while i <= 6
    begin if i % 2 == 0 then
      sum = sum + i
    else if i == 5 then
      sum = sum + 10
    else
      sum = sum + 1
    end if
    i = i + 1
  end while
  call writeln <- "sum=", sum
end script Loops
"""

_ATSL_CTRL_3 = """\
begin script Calc
  begin function addMul
    as int with int a, int b, int c
    return (a + b) * c
  end function addMul

  string tag = "ok"
  int res = (call addMul <- 3, 4, 5)
  call writeln <- tag, ":", res
end script Calc
"""

_LABSCRIPT_CTRL_1 = """\
sample greeting = "Hello, LabScript!";
report greeting;

procedure factorial(n) {
    if (n <= 1) conclude 1;
    conclude n * factorial(n - 1);
}

report "10! = " + str(factorial(10));
"""

_LABSCRIPT_CTRL_2 = """\
procedure makeCounter() {
    sample count = 0;
    conclude procedure() {
        count++;
        conclude count;
    };
}

sample counter = makeCounter();
report counter();
report counter();

sample out = [];
iterate (sample i = 0; i < 10; i++) {
    if (i == 6) halt;
    if (i % 2 != 0) skip;
    push(out, i);
}
report out;
"""

_LABSCRIPT_CTRL_3 = """\
sample list = [1, "two", true, [3, 4]];
list[0] = 100;
sample word = "hello"[1];
sample parts = split(toUpper(trim("  a,b,c  ")), ",");
report str(list[0]) + ":" + str(list[3][1]) + ":" + word + ":" + str(len(parts)) + ":" + typeOf(parts);
"""


SPECS = {
    'suny82002': (
        'Suny',
        'Suny Lua/Python-inspired scripting language (function/do/end, while, if/elseif/else, lists, maps, size, print) / CPython WASI',
        'https://github.com/solarity-lab/Suny',
        [
            (_SUNY_CTRL_1, '[1, 2, 3, 3, 5]\n'),
            (_SUNY_CTRL_2, 'fib8=21 acc=18\n'),
            (_SUNY_CTRL_3, 'fast 4 [zero, one, num:2, num:3]\n'),
        ],
        [
            'while true do\n    x = 1\n',
            'print(missing_var)\n',
        ],
    ),
    'vexold82002': (
        'vex-old',
        'Vex minimal imperative language (require, $CONST bindings, def/end, for-in, while, if/else, io.println, libc.printf) / CPython WASI',
        'https://github.com/hanabidotdev/vex-old',
        [
            (_VEXOLD_CTRL_1, 'Hello, World!\nMy name is vex\nvex-old\nI touched it ;D\n'),
            (_VEXOLD_CTRL_2, 'fact6=720 even=6\n'),
            (_VEXOLD_CTRL_3, 'argc=1 total=30\n'),
        ],
        [
            'require "stdio"\n$Name = "vex"\n$Name = "other"\n',
            'def main()\n    io.println("missing require")\nend\n',
        ],
    ),
    'liturgy82002': (
        'tech-priest-liturgy',
        'Tech-Priest Liturgy esoteric ritual language (rite/should/foreach/render/attempt/curse/intone/consecrated/litany/augur/introit/imperialtime) / CPython WASI',
        'https://github.com/Another-workation-farang/tech-priest-liturgy',
        [
            (_LITURGY_CTRL_1, '++ 6 / 2 is 3.0 ++\n++ the omens forbid it -- b != 0 ++\n++ attempts: 3 ++\n'),
            (_LITURGY_CTRL_2, '0 952 026.M3\n0 952 026.M3\n2026-12-14T19:30:00\n0 543 005.M3\n0 999 000.M2\n0 000 001.M3\nTrue\n'),
            (_LITURGY_CTRL_3, 'relic:alpha:4:2:3\n'),
        ],
        [
            'rite greet(name):\n    intone(name)\n',
            'consecrated PORT: int = 8080\nPORT = 9090\n',
        ],
    ),
    'atsl82002': (
        'ATSL',
        'Aerodlyn Test Scripting Language (begin script/function/if/while, as <type> with <params>, call <-, write/writeln) / CPython WASI',
        'https://github.com/Aerodlyn/ATSL',
        [
            (_ATSL_CTRL_1, 'The 12th term of the Fibonacci sequence is: 144\n'),
            (_ATSL_CTRL_2, 'sum=24\n'),
            (_ATSL_CTRL_3, 'ok:35\n'),
        ],
        [
            'begin script Alpha\n  call write <- "mismatch"\nend script Beta\n',
            'begin script BadCall\n  call missingFn <- 1\nend script BadCall\n',
        ],
    ),
    'labscript82002': (
        'LabScript',
        'LabScript science-themed scripting language (sample/procedure/conclude/report/monitor/iterate/halt/skip/closures/arrays/stdlib) / CPython WASI',
        'https://github.com/james719-code/LabScript',
        [
            (_LABSCRIPT_CTRL_1, 'Hello, LabScript!\n10! = 3628800\n'),
            (_LABSCRIPT_CTRL_2, '1\n2\n[0, 2, 4]\n'),
            (_LABSCRIPT_CTRL_3, '100:4:e:3:array\n'),
        ],
        [
            'report 10 / 0;\n',
            'undeclared = 5;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82002a.py', k], tests, ref)

"""Builder module for Wave 810 Lane 23 (exp81023a): DariX, kura, WPL, bpl3, gengo."""
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _build_lut():
    lut = [None] * 128
    for o in range(128):
        ch = chr(o)
        if ch == '\\':
            lut[o] = '\\\\'
        elif ch == '"':
            lut[o] = '\\"'
        elif ch == '\n':
            lut[o] = '\\n'
        elif ch == '\r':
            lut[o] = '\\r'
        elif ch == '\t':
            lut[o] = '\\t'
        elif ch == '{':
            lut[o] = '\\{'
        elif o < 32 or o == 127:
            lut[o] = f'\\x{o:02x}'
        else:
            lut[o] = ch
    return lut


_LUT = _build_lut()
_TRANS = {o: _LUT[o] for o in range(128)}


def dyn(d, k=None):
    assert isinstance(d, str) and d.isascii()
    return d.translate(_TRANS)


def _make_source(raw, prog, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert prog.isascii() and prog.count(D) == 1
    res = Source(prog)
    res.raw = raw
    res.k = k
    return res


def emit_darix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DariX wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print("{dyn(left)}{D}{dyn(right)}")\n'
    return _make_source(raw, prog, 'darix81023')


def emit_kura(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'use "stdio.h"\nfn main() => stdio.printf("%s", "{dyn(left)}{D}{dyn(right)}")\n'
    return _make_source(raw, prog, 'kura81023')


def emit_wpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'(stdout .s "{dyn(left)}{D}{dyn(right)}")\n'
    return _make_source(raw, prog, 'wpl81023')


def emit_bpl3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern printf(fmt: string, ...);\n'
        'frame main() ret int {\n'
        f'    printf("%s", "{dyn(left)}{D}{dyn(right)}");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bpl381023')


def emit_gengo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('gengo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print("{dyn(left)}{D}{dyn(right)}");\n'
    return _make_source(raw, prog, 'gengo81023')


def _slot(t):
    m = '@@EXP81023A_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    before, after = body.split(slot)
    lut_json = json.dumps(_LUT)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const lut = {lut_json};\n'
        f'std.out.puts({json.dumps(before)});\n'
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  parts.push(lut[d.charCodeAt(i)]);\n'
        '  if (parts.length >= 65536) { std.out.puts(parts.join("")); parts.length = 0; }\n'
        '}\n'
        'if (parts.length) std.out.puts(parts.join(""));\n'
        f'std.out.puts({json.dumps(after)});\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    trans_json = json.dumps({str(o): _LUT[o] for o in range(128)})
    return (
        "d = '__INSERT_TABLE__'\n"
        f'_tr = {{int(k): v for k, v in {trans_json}.items()}}\n'
        'enc = d.translate(_tr)\n'
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


wrap = {
    'darix81023': emit_darix,
    'kura81023': emit_kura,
    'wpl81023': emit_wpl,
    'bpl381023': emit_bpl3,
    'gengo81023': emit_gengo,
}

SPECS = {
    'darix81023': (
        'DariX',
        'Dynamically-typed C++17 language (var/func/lambda/class/__init__/if/elif/else/for/while/try-catch/array/map/set) / QuickJS',
        'https://github.com/shayanheidari01/DariX',
        '/tools/exp81023a_darix.js',
        [
            (
                'func factorial(n) {\n'
                '    if (n <= 1) { return 1 }\n'
                '    return n * factorial(n - 1)\n'
                '}\n'
                'var dbl = lambda x: x * 2\n'
                'print(factorial(5), dbl(21))\n',
                '120 42\n',
            ),
            (
                'class Animal {\n'
                '    var name = ""\n'
                '    func __init__(name) { self.name = name }\n'
                '    func speak() { return self.name + " speaks" }\n'
                '}\n'
                'var cat = Animal("Cat")\n'
                'print(cat.speak())\n',
                'Cat speaks\n',
            ),
            (
                'import array\n'
                'import set\n'
                'var arr = [1, 2, 3, 4, 5]\n'
                'var big = array.filter(arr, lambda x: x > 3)\n'
                'var scaled = array.map(big, lambda x: x * 10)\n'
                'print(scaled)\n'
                'print(set.from_array([1, 2, 2, 3]))\n',
                '[40, 50]\n[1, 2, 3]\n',
            ),
            (
                'try {\n'
                '    var r = 10 / 0\n'
                '    print(r)\n'
                '} catch (ZeroDivisionError e) {\n'
                '    print("caught:", e)\n'
                '} finally {\n'
                '    print("done")\n'
                '}\n',
                'caught: division by zero\ndone\n',
            ),
        ],
        [
            'var x = 1 / 0\n',
            'print(unknown_var)\n',
            'func broken(a {\n',
            'var s = "unterminated\n',
        ],
    ),
    'kura81023': (
        'kura',
        'Functional declarative UI and C-interop language (type sum/record ADTs, fn, match with guards, let, record update, {expr} interpolation, stdio.printf) / QuickJS',
        'https://github.com/s0cks/kura',
        '/tools/exp81023a_kura.js',
        [
            (
                'use "stdio.h"\n'
                'type Message = Increment | Decrement | Set(Int)\n'
                'type State = { value: Int, label: String }\n'
                'fn init(): State => { value: 1, label: "ok" }\n'
                'fn update(msg: Message, st: State): State =>\n'
                '  match msg {\n'
                '    Increment => { st | value += 1 }\n'
                '    Decrement => { st | value -= 1 }\n'
                '    Set(n) => { st | value: n }\n'
                '    _ => st\n'
                '  }\n'
                'fn main() => {\n'
                '  let s1 = update(Increment, init())\n'
                '  let s2 = update(Set(42), s1)\n'
                '  stdio.printf("%s:%d:%d\\n", s2.label, s1.value, s2.value)\n'
                '}\n',
                'ok:2:42\n',
            ),
            (
                'use "stdio.h"\n'
                'fn classify(n: Int): String =>\n'
                '  match n {\n'
                '    x if x > 0 => "pos:{x}"\n'
                '    x if x < 0 => "neg"\n'
                '    _ => "zero"\n'
                '  }\n'
                'fn main() => {\n'
                '  let items = [5, 0, -2]\n'
                '  let out = for _, x in items => classify(x)\n'
                '  stdio.printf("%s,%s,%s\\n", out[0], out[1], out[2])\n'
                '}\n',
                'pos:5,zero,neg\n',
            ),
            (
                'use "stdio.h"\n'
                'type Position = { x: Float, y: Float }\n'
                'type Rect = { pos: Position, width: Float, height: Float }\n'
                'fn apply-print-rect(rect: Rect) =>\n'
                '  stdio.printf("%.2f,%s\\n", rect.width, "done")\n'
                'fn print-rect(x: Float, y: Float, w: Float, h: Float) =>\n'
                '  stdio.printf("%d:%d:%d\\n", x + y, w, h)\n'
                'fn main() => print-rect(10, 20, 240, 120)\n',
                '30:240:120\n',
            ),
            (
                'use "stdio.h"\n'
                'fn fact(n: Int): Int => if n <= 1 { 1 } else { n * fact(n - 1) }\n'
                'fn main() => stdio.printf("fact=%d\\n", fact(6))\n',
                'fact=720\n',
            ),
        ],
        [
            'use "stdio.h"\nfn helper() => 1\n',
            'use "stdio.h"\nfn main() => stdio.printf("%d", 1 / 0)\n',
            'use "stdio.h"\nfn main() => "unterminated\n',
            'fn main() => unknown_sym\n',
        ],
    ),
    'wpl81023': (
        'WPL',
        'Binary-operator parenthesized language ((var = expr), ([args] => {body}) lambdas, ! calls, ? conditionals, @ loops, array :/:=/- 0, stdout/stderr .d/.s) / QuickJS',
        'https://github.com/MESYETI/WPL',
        '/tools/exp81023a_wpl.js',
        [
            (
                '(sort = ([array] => {\n'
                '  (n = (array - 0)) ;\n'
                '  ((n > 1) ? {\n'
                '    (i = 1) ;\n'
                '    ({i < n} @ {\n'
                '      (key = ((array : i) : 0)) ;\n'
                '      (j = (i - 1)) ;\n'
                '      ({{j >= 0} && {key < ((array : j) : 0)}} @ {\n'
                '        ((array : (j + 1)) := ((array : j) : 0)) ;\n'
                '        (j = (j - 1))\n'
                '      }) ;\n'
                '      ((array : (j + 1)) := key) ;\n'
                '      (i = (i + 1))\n'
                '    })\n'
                '  }) ;\n'
                '  array\n'
                '})) ;\n'
                '(arr = (sort ! [[5 2 4 1 3]])) ;\n'
                '(k = 0) ;\n'
                '({k < (arr - 0)} @ {\n'
                '  (stdout .d ((arr : k) : 0)) ;\n'
                '  (stdout .s " ") ;\n'
                '  (k = (k + 1))\n'
                '}) ;\n'
                '(stdout .s "\\n")\n',
                '1 2 3 4 5 \n',
            ),
            (
                '(sum = ([a b c] => { ((a + b) * c) })) ;\n'
                '(res = (sum ! [3 4 6])) ;\n'
                '(stdout .s "res=") ;\n'
                '(stdout .d res) ;\n'
                '(stdout .s "\\n")\n',
                'res=42\n',
            ),
            (
                '(x = 1) ;\n'
                '(acc = 1) ;\n'
                '({x <= 6} @ {\n'
                '  (acc = (acc * x)) ;\n'
                '  (x = (x + 1))\n'
                '}) ;\n'
                '(stdout .d acc) ;\n'
                '(stdout .s "\\n")\n',
                '720\n',
            ),
        ],
        [
            '(stdout .d (1 / 0))\n',
            '(stdout .s missing_var)\n',
            '(1 + 2\n',
            '(unknown_stream .s "hi")\n',
        ],
    ),
    'bpl381023': (
        'bpl3',
        'Statically-typed systems language (extern printf, frame/ret, local var: type, struct/methods, generics, if/else, loop, backtick interpolation, IO) / QuickJS',
        'https://github.com/pr0h0/bpl3',
        '/tools/exp81023a_bpl3.js',
        [
            (
                'extern printf(fmt: string, ...);\n'
                'struct Point {\n'
                '    x: int,\n'
                '    y: int,\n'
                '    frame new(x: int, y: int) ret Point {\n'
                '        local p: Point;\n'
                '        p.x = x;\n'
                '        p.y = y;\n'
                '        return p;\n'
                '    }\n'
                '    frame show(this: Point) ret void {\n'
                '        printf("Point(%d, %d)\\n", this.x, this.y);\n'
                '    }\n'
                '}\n'
                'frame main() ret int {\n'
                '    local p: Point = Point.new(10, 20);\n'
                '    p.show();\n'
                '    return 0;\n'
                '}\n',
                'Point(10, 20)\n',
            ),
            (
                'import [Array] from "std/array.bpl";\n'
                'import [IO] from "std/io.bpl";\n'
                'frame main() ret int {\n'
                '    local numbers: Array<int> = Array<int>.new(3);\n'
                '    numbers.push(10);\n'
                '    numbers.push(20);\n'
                '    numbers.push(30);\n'
                '    local i: int = 0;\n'
                '    local sum: int = 0;\n'
                '    loop (i < numbers.len()) {\n'
                '        sum = sum + numbers.get(i);\n'
                '        i = i + 1;\n'
                '    }\n'
                '    IO.printIntLn(sum);\n'
                '    numbers.destroy();\n'
                '    return 0;\n'
                '}\n',
                '60\n',
            ),
            (
                'extern printf(fmt: string, ...);\n'
                'struct Box<T> {\n'
                '    value: T,\n'
                '    frame new(val: T) ret Box<T> {\n'
                '        local b: Box<T>;\n'
                '        b.value = val;\n'
                '        return b;\n'
                '    }\n'
                '}\n'
                'frame main() ret int {\n'
                '    local b: Box<int> = Box<int>.new(42);\n'
                '    local name: string = "BPL";\n'
                '    printf("%s", `${name}=${b.value}\\n`);\n'
                '    return 0;\n'
                '}\n',
                'BPL=42\n',
            ),
        ],
        [
            'frame helper() ret int { return 1; }\n',
            'extern printf(fmt: string, ...); frame main() ret int { printf("%d", 1 / 0); return 0; }\n',
            'frame main() ret int { local x: int = unknown_id; return 0; }\n',
            'frame main() ret int { return 0\n',
        ],
    ),
    'gengo81023': (
        'gengo',
        'Typed imperative scripting language (int/float/string/array, function -> type, loop, if/elif/otherwise, AND/OR/NOT, print/size/length/push/pop) / QuickJS',
        'https://github.com/dmitrii-artuhov/gengo',
        '/tools/exp81023a_gengo.js',
        [
            (
                'array arr = ["1", "2", "3", "4", "5"];\n'
                'function concat(a: array) -> string {\n'
                '    int sz = size(a);\n'
                '    string res = "";\n'
                '    loop(int i = 0; i < sz; i = i + 1) {\n'
                '        res = res + a[i];\n'
                '    };\n'
                '    return res;\n'
                '};\n'
                'print(arr);\n'
                'print(concat(arr));\n',
                '[1, 2, 3, 4, 5]\n12345\n',
            ),
            (
                'function factorial(a: int) -> int {\n'
                '    if(a == 0) {\n'
                '        return 1;\n'
                '    }\n'
                '    otherwise {\n'
                '        return a * factorial(a - 1);\n'
                '    };\n'
                '};\n'
                'print(factorial(10));\n',
                '3628800\n',
            ),
            (
                'int a = 10;\n'
                'if (a == 10 AND NOT (a < 5)) {\n'
                '    a = 11;\n'
                '} elif (a == 11) {\n'
                '    a = 12;\n'
                '} otherwise {\n'
                '    a = 0;\n'
                '};\n'
                'float b = 2 * 4.5 - 1;\n'
                'print(a);\n'
                'print(b);\n',
                '11\n8.000000\n',
            ),
        ],
        [
            'int a = 10 / 0\n',
            'int a = 10; a = a + undefined_var\n',
            'string s = 123\n',
            'if (1) { print(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, script, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', script], tests, ref)

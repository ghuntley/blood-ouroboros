D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_vx(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fn main() -> i32 {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_salam(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'func main:\n'
        '    print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_kantan(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'import "io";\n'
        'def main() {\n'
        '    io.printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_haze(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_ellang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('El-Language print requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_mochascript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('MochaScript say requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_rhea(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Rhea render! requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'render! "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_gmm(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('G-- print requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'vx81013': [
        'Vx',
        'Vx heterogeneous-systems language (Tensor<T, [dims]>, transfer, spawn on(Topology), @ matmul, grad autodiff, print) / QuickJS WASI',
    ],
    'salam81013': [
        'Salam',
        'Salam general-purpose language (func/end, if/elif/else, while/for, print/println) / QuickJS WASI',
    ],
    'kantan81013': [
        'kantan-lang',
        'Kantan C-modernized systems language (import, def, struct, enum, methods, defer, new/delete, io.printf) / QuickJS WASI',
    ],
    'haze81013': [
        'haze',
        'Haze design-by-contract language (type invariant, checked ?, fn =>, for-in, print) / QuickJS WASI',
    ],
    'ellang81013': [
        'El-Language',
        'El Language / Ellang indentation-(=) VM language (function, var, if/for/while, array broadcast, print) / QuickJS WASI',
    ],
    'mochascript81013': [
        'mochascript',
        'MochaScript expression-based Python/Lisp hybrid (say, if-else (...), string % format, functions, arrays) / QuickJS WASI',
    ],
    'rhea81013': [
        'rhea',
        'Rhea dynamic vector language (val, while, if-expression, render!, vector arithmetic) / QuickJS WASI',
    ],
    'gmm81013': [
        'G--',
        'G-- S-expression scripting language (%%, function, let, set, ret, if, when, apply, cc, print) / QuickJS WASI',
    ],
}

wrap = {
    'vx81013': emit_vx,
    'salam81013': emit_salam,
    'kantan81013': emit_kantan,
    'haze81013': emit_haze,
    'ellang81013': emit_ellang,
    'mochascript81013': emit_mochascript,
    'rhea81013': emit_rhea,
    'gmm81013': emit_gmm,
}

tests = {
    'vx81013': [
        (
            'fn main() -> i32 {\n'
            '  let a = Tensor<f32, [4, 4]>::fill(2.0);\n'
            '  let b = Tensor<f32, [4, 4]>::fill(3.0);\n'
            '  let mut c = Tensor<f32, [4, 4], Memory::NPU_HBM>::new();\n'
            '  let a_npu = transfer(a, Memory::NPU_HBM);\n'
            '  let b_npu = transfer(b, Memory::NPU_HBM);\n'
            '  spawn on(Topology::NPU[0]) {\n'
            '    c = a_npu @ b_npu;\n'
            '  }\n'
            '  let c_host = transfer(c, Memory::CPU_DRAM);\n'
            '  print(c_host[0][0]);\n'
            '  return 0;\n'
            '}\n',
            '24',
        ),
        (
            'fn loss(x: f32) -> f32 {\n'
            '  return x * x + 2.0 * x;\n'
            '}\n'
            'fn main() -> i32 {\n'
            '  let dx: f32 = grad(loss, 3.0);\n'
            '  print("dx=", dx);\n'
            '  return 0;\n'
            '}\n',
            'dx= 8',
        ),
        (
            'fn main() -> i32 {\n'
            '  let mut sum = 0;\n'
            '  for i in 1..6 {\n'
            '    if i % 2 == 1 {\n'
            '      sum = sum + i;\n'
            '    }\n'
            '  }\n'
            '  println("odd=", sum);\n'
            '  return 0;\n'
            '}\n',
            'odd= 9\n',
        ),
    ],
    'salam81013': [
        (
            'func main:\n'
            '    println "Hello, World!"\n'
            'end\n',
            'Hello, World!\n',
        ),
        (
            'func fact(n):\n'
            '    if n <= 1:\n'
            '        return 1\n'
            '    end\n'
            '    return n * fact(n - 1)\n'
            'end\n'
            'func main:\n'
            '    println "fact5:", fact(5)\n'
            'end\n',
            'fact5: 120\n',
        ),
        (
            'func main:\n'
            '    let total = 0\n'
            '    for i in 1..5:\n'
            '        total = total + i\n'
            '    end\n'
            '    print "sum=" + total\n'
            'end\n',
            'sum=10',
        ),
    ],
    'kantan81013': [
        (
            'import "io" as stdout;\n'
            'def main() {\n'
            '    let s = 0;\n'
            '    for let i = 0; i < 4; i = i + 1 {\n'
            '        s = s + i;\n'
            '    }\n'
            '    stdout.printf("sum=%d\\n", s);\n'
            '}\n',
            'sum=6\n',
        ),
        (
            'import "io" as _;\n'
            'type Address struct { city: string, hnr: string }\n'
            'type Person struct { name: string, age: i32, address: Address }\n'
            'def make_person(name: string, city: string, age: i32): Person {\n'
            '    return Person { name: name, age: age, address: Address { city: city, hnr: "100" } };\n'
            '}\n'
            'def main(): void {\n'
            '    let p = make_person("Peter", "Berlin", 20);\n'
            '    let hans = p;\n'
            '    hans.address.city = "Neuss";\n'
            '    hans.name = "Hans";\n'
            '    printf("%s:%s|%s:%s\\n", p.name, p.address.city, hans.name, hans.address.city);\n'
            '}\n',
            'Peter:Berlin|Hans:Neuss\n',
        ),
        (
            'import "io";\n'
            'type MyEnum enum { First = 2, Second, Third }\n'
            'type Struct struct { name: string }\n'
            'def (s: Struct) show(n: i32) {\n'
            '    io.printf("%s:%d\\n", s.name, n);\n'
            '}\n'
            'def main() {\n'
            '    let ptr = new 42;\n'
            '    defer delete ptr;\n'
            '    Struct{ name: "ok" }.show(*ptr + MyEnum.Second);\n'
            '}\n',
            'ok:45\n',
        ),
    ],
    'haze81013': [
        (
            'fn main() {\n'
            '    for x in ["hello", "world"] {\n'
            '        println(x)\n'
            '    }\n'
            '}\n',
            'hello\nworld\n',
        ),
        (
            'type Positive = i32 : invariant self > 0\n'
            'fn half(n Positive) i32 => n / 2\n'
            'fn main() {\n'
            '    print(half(10))\n'
            '}\n',
            '5',
        ),
        (
            'type Positive = i32 : invariant self > 0\n'
            'fn main() {\n'
            '    let a = Positive { 7 }?\n'
            '    let b = Positive { -3 }?\n'
            '    println(a.is_ok(), a.unwrap(), b.is_ok())\n'
            '}\n',
            'true 7 false\n',
        ),
    ],
    'ellang81013': [
        (
            'function factorial(var int n) =\n'
            '  if(n <= 1) =\n'
            '    return 1;\n'
            '  return n * factorial(n - 1);\n'
            'print factorial(5);\n',
            '120\n',
        ),
        (
            'function fib(var int n) =\n'
            '  if(n <= 1) =\n'
            '    return n;\n'
            '  return fib(n - 1) + fib(n - 2);\n'
            'var int i = 0;\n'
            'while(i < 6) =\n'
            '  print fib(i);\n'
            '  i++;\n',
            '0\n1\n1\n2\n3\n5\n',
        ),
        (
            'function sumOf(var int numbers[3]) =\n'
            '  return numbers[0] + numbers[1] + numbers[2];\n'
            'function makeArray() =\n'
            '  var int result[3] = {10, 20, 30};\n'
            '  return result;\n'
            'print sumOf([1, 2, 3]);\n'
            'print sumOf(10);\n'
            'print makeArray()[1];\n',
            '6\n30\n20\n',
        ),
    ],
    'mochascript81013': [
        (
            'my_var = 10;\n'
            'my_2nd_var = if my_var == 5 ( 1.2 ) else ( 5 );\n'
            'say my_2nd_var;\n',
            '5\n',
        ),
        (
            'name = "Mocha";\n'
            'say "Hello, {}!" % name;\n',
            'Hello, Mocha!\n',
        ),
        (
            'fn add_mul(a, b) ( (a + b) * 2 );\n'
            'xs = [1, 2, 3];\n'
            'say "{}->{}" % [xs[1], add_mul(3, 4)];\n',
            '2->14\n',
        ),
    ],
    'rhea81013': [
        (
            '#!/usr/bin/rhea\n'
            'val count = 2\n'
            'while(count > 0) {\n'
            '    val bottle = if(count == 1) "bottle" else "bottles"\n'
            '    render! count + " " + bottle\n'
            '    count = count - 1\n'
            '}\n',
            '2 bottles\n1 bottle\n',
        ),
        (
            'val a = [1, 2, 3]\n'
            'val b = [4, 5, 6]\n'
            'val c = (a + b) * 2\n'
            'render! sum(c)\n',
            '42\n',
        ),
        (
            'fn sq(x) {\n'
            '    return x * x\n'
            '}\n'
            'render! "sq(7)=" + sq(7)\n',
            'sq(7)=49\n',
        ),
    ],
    'gmm81013': [
        (
            '(%%\n'
            '    (function isFizz num (== 0 (% (ret num) 3)))\n'
            '    (function isBuzz num (== 0 (% (ret num) 5)))\n'
            '    (function isNeither num (not (or (isFizz (ret num)) (isBuzz (ret num)))))\n'
            '    (function letsgo counter max\n'
            '        (when (< (ret counter) (+ (ret max) 1))\n'
            '            (%%\n'
            '                (print\n'
            '                    (when (isFizz (ret counter)) "Fizz")\n'
            '                    (when (isBuzz (ret counter)) "Buzz")\n'
            '                    (when (isNeither (ret counter)) (ret counter)))\n'
            '                (letsgo (+ (ret counter) 1) (ret max)))))\n'
            '    (letsgo 1 5))\n',
            '1\n2\nFizz\n4\nBuzz\n',
        ),
        (
            '(%%\n'
            '    (set i 0)\n'
            '    (function while c b\n'
            '        (if (== no (apply (ret c)))\n'
            '            (%%\n'
            '                (apply (ret b))\n'
            '                (while (ret c) (ret b)))\n'
            '            no))\n'
            '    (function body\n'
            '        (%%\n'
            '            (print (ret i))\n'
            '            (set i (+ 1 (ret i)))))\n'
            '    (function cond (< 2 (ret i)))\n'
            '    (while cond body))\n',
            '0\n1\n2\n',
        ),
        (
            '(%%\n'
            '    (let x 6\n'
            '        (let y 7\n'
            '            (print (cc "mul=" (* (ret x) (ret y)))))))\n',
            'mul=42\n',
        ),
    ],
}

bad = {
    'vx81013': (
        'fn main() -> i32 {\n'
        '  let a = Tensor<f32, [2, 2]>::fill(1.0);\n'
        '  spawn on(Topology::NPU[0]) { let x = a[0][0]; }\n'
        '  return 0;\n'
        '}\n'
    ),
    'salam81013': 'func main:\n    println missing_var\nend\n',
    'kantan81013': 'import "io";\ndef main() { io.printf("%d", missing_sym); }\n',
    'haze81013': (
        'type Positive = i32 : invariant self > 0\n'
        'fn half(n Positive) i32 => n / 2\n'
        'fn main() { print(half(-4)) }\n'
    ),
    'ellang81013': (
        'var int x = 1;\n'
        'if(true) =\n'
        '  var int x = 2;\n'
        '  print x;\n'
    ),
    'mochascript81013': 'say missing_var;\n',
    'rhea81013': 'render! missing_sym\n',
    'gmm81013': '(print (ret missing_sym))\n',
}

REFS = {
    'vx81013': 'https://github.com/vx-lang/Vx',
    'salam81013': 'https://github.com/SalamLang/Salam',
    'kantan81013': 'https://github.com/Funkschy/kantan-lang',
    'haze81013': 'https://github.com/haze-language/haze',
    'ellang81013': 'https://github.com/DelfinIbnKadafi/El-Language',
    'mochascript81013': 'https://github.com/hedgenull/mochascript',
    'rhea81013': 'https://github.com/rhea-language/rhea',
    'gmm81013': 'https://github.com/ReyAnthony/G--',
}


def register(reg):
    for k in labels:
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp81013a_{k}.js'],
            tests[k],
            REFS[k],
        )

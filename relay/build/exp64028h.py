D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    '\0': '\\0',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = dict(_JS_TRANS)


def emit(raw):
    t = Source('import chisel3._\nclass Emit extends Module{val io=IO(new Bundle{});print("' + raw.translate(_ESC) + '")}\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "const d='"
        + D
        + "';std.out.puts('"
        + a.translate(_JS_TRANS)
        + mark
        + b.translate(_JS_TRANS)
        + "'.split('"
        + mark
        + "').join(d));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "d='"
        + D
        + "';print('"
        + a.translate(_PY_TRANS)
        + mark
        + b.translate(_PY_TRANS)
        + "'.replace('"
        + mark
        + "',d),end='')\n"
    )


labels = {
    'chisel64028': ['chisel', 'Scala-embedded Chisel 3 Hardware Construction Language: Module, IO Bundle, RegInit, Wire, Mux, :=, printf simulation / QuickJS'],
}

wrap = {'chisel64028': emit}

bad = [
    'import chisel3._\nclass Bad extends Module { val io = IO(new Bundle { val x = Input(UInt(8.W)) }); io.x := 1.U }\n',
    'class Plain { }\n',
    'import chisel3._\nclass Unfinished extends Module { val io = ',
]

_TESTS = [
    (
        'import chisel3._\n'
        'class Counter extends Module {\n'
        '  val io = IO(new Bundle {\n'
        '    val en = Input(Bool())\n'
        '    val out = Output(UInt(8.W))\n'
        '  })\n'
        '  val reg = RegInit(0.U)\n'
        '  reg := Mux(io.en, reg + 1.U, reg)\n'
        '  io.out := reg\n'
        '  printf("c=%d;", io.out)\n'
        '}\n'
        'simulate(new Counter()) { c =>\n'
        '  poke(c.io.en, 1)\n'
        '  step(3)\n'
        '  expect(c.io.out, 3)\n'
        '  println("done")\n'
        '}\n',
        'c=0;c=1;c=2;done\n',
    ),
    (
        'import chisel3._\n'
        'class Adder extends Module {\n'
        '  val io = IO(new Bundle {\n'
        '    val a = Input(UInt(4.W))\n'
        '    val b = Input(UInt(4.W))\n'
        '    val sum = Output(UInt(4.W))\n'
        '  })\n'
        '  val w = Wire(UInt(4.W))\n'
        '  w := io.a + io.b\n'
        '  io.sum := w\n'
        '  printf(p"s=${io.sum}\\n")\n'
        '}\n'
        'simulate(new Adder()) { c =>\n'
        '  poke(c.io.a, 10)\n'
        '  poke(c.io.b, 9)\n'
        '  step(1)\n'
        '}\n',
        's=3\n',
    ),
    (
        'import chisel3._\n'
        'class ElabLoop extends Module {\n'
        '  val io = IO(new Bundle {})\n'
        '  for (i <- 1 to 4) {\n'
        '    print(i)\n'
        '  }\n'
        '  println("")\n'
        '}\n',
        '1234\n',
    ),
    (
        'import chisel3._\n'
        'class ParamMod(val w: Int) extends Module {\n'
        '  val io = IO(new Bundle { val out = Output(UInt(w.W)) })\n'
        '  io.out := 255.U\n'
        '  printf("hex=%x\\n", io.out)\n'
        '}\n'
        'simulate(new ParamMod(4)) { c =>\n'
        '  step(1)\n'
        '}\n',
        'hex=f\n',
    ),
]


def register(reg):
    reg(
        'chisel64028',
        'qjs',
        ['--std', '--script', '/tools/exp64028h_chisel64028.js'],
        _TESTS,
        'github.com/freechipsproject/chisel3',
    )

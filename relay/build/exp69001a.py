import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape(s, quote='"'):
    assert s.isascii(), "Source must be ASCII"
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == quote: out.append('\\' + quote)
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif 32 <= o < 127: out.append(c)
        else: out.append(f'\\x{o:02x}')
    return ''.join(out)

def _chunks(s, size=16384):
    return [s[i:i+size] for i in range(0, len(s), size)]

def _wrap_firrtl(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['circuit Relay :\n  module Relay :\n    input clock : Clock\n']
    for c in _chunks(left):
        parts.append(f'    printf(clock, UInt<1>(1), "%s", "{_escape(c)}")\n')
    parts.append(f'    printf(clock, UInt<1>(1), "%s", "{D}")\n')
    for c in _chunks(right):
        parts.append(f'    printf(clock, UInt<1>(1), "%s", "{_escape(c)}")\n')
    parts.append('    stop(clock, UInt<1>(1), 0)\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_cool(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['class Main inherits IO {\n  main() : Object {\n    {\n']
    for c in _chunks(left):
        parts.append(f'      out_string("{_escape(c)}");\n')
    parts.append(f'      out_string("{D}");\n')
    for c in _chunks(right):
        parts.append(f'      out_string("{_escape(c)}");\n')
    parts.append('    }\n  };\n};\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_order(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    items = [f'8emit("{_escape(c)}")' for c in _chunks(left)]
    items.append(f'8emit("{D}")')
    items.extend(f'8emit("{_escape(c)}")' for c in _chunks(right))
    res = Source('ORDER_PP(8do(\n' + ',\n'.join(items) + '\n))\n')
    res.raw = raw
    return res

def _wrap_winbatch(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [f'WriteStdout("{_escape(c)}")\n' for c in _chunks(left)]
    parts.append(f'WriteStdout("{D}")\n')
    parts.extend(f'WriteStdout("{_escape(c)}")\n' for c in _chunks(right))
    res = Source(''.join(parts))
    res.raw = raw
    return res

def _wrap_oil(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [f"write --end '' -- '{_escape(c, quote=chr(39))}'\n" for c in _chunks(left)]
    parts.append(f"write --end '' -- '{D}'\n")
    parts.extend(f"write --end '' -- '{_escape(c, quote=chr(39))}'\n" for c in _chunks(right))
    res = Source(''.join(parts))
    res.raw = raw
    return res

def dyn(d, k):
    return d

def _marker(s):
    i = 0
    while True:
        m = f'@T{i}@'
        if m not in s:
            return m
        i += 1

def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    m = _marker(a + b)
    return f"std.out.puts(({json.dumps(a + m + b)}).split({json.dumps(m)}).join('{D}'));\n"

def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    m = _marker(a + b)
    return f"print({repr(a + m + b)}.replace({repr(m)}, '{D}'), end='')\n"

wrap = {
    'firrtl69001': _wrap_firrtl,
    'cool69001': _wrap_cool,
    'order69001': _wrap_order,
    'winbatch69001': _wrap_winbatch,
    'oil69001': _wrap_oil,
}

labels = {
    'firrtl69001': ['FIRRTL', 'UC Berkeley RTL hardware IR with UInt/SInt bitvectors, reg/wire/node, <=, when/else, printf and stop / CPython WASI'],
    'cool69001': ['Classroom Object Oriented Language', 'Stanford COOL OOP language with inherits, @ static dispatch, ~ negation, let..in, case..of..esac and IO / CPython WASI'],
    'order69001': ['Order', 'Order-PP functional C-preprocessor metaprogramming with ORDER_PP, 8fn, 8let, 8seq_foldl, 8print and 8emit / CPython WASI'],
    'winbatch69001': ['Winbatch', 'Wilson WindowWare WIL scripting with If/For/While/Select, #DefineFunction, StrCat/ItemExtract and WriteStdout / CPython WASI'],
    'oil69001': ['oil', 'Oils YSH expression & block shell language with var/setvar, proc/func, => pipelines, $[expr] splicing and write / CPython WASI'],
}

tests = {
    'firrtl69001': [
        ('circuit Counter :\n  module Counter :\n    input clock : Clock\n    input reset : UInt<1>\n    reg cnt : UInt<8>, clock with : (reset => (reset, UInt<8>(0)))\n    cnt <= add(cnt, UInt<8>(1))\n    when eq(cnt, UInt<8>(4)) :\n      printf(clock, UInt<1>(1), "%d\\n", cnt)\n      stop(clock, UInt<1>(1), 0)\n', '4\n'),
        ('circuit Bits :\n  module Bits :\n    input clock : Clock\n    node x = cat(UInt<4>(10), UInt<4>(5))\n    node hi = bits(x, 7, 4)\n    node m = mux(gt(hi, UInt<4>(8)), x, UInt<8>(0))\n    printf(clock, UInt<1>(1), "%d %d\\n", m, hi)\n    stop(clock, UInt<1>(1), 0)\n', '165 10\n'),
        ('circuit Signed :\n  module Signed :\n    input clock : Clock\n    node a = neg(SInt<8>(6))\n    node b = mul(a, SInt<8>(7))\n    printf(clock, UInt<1>(1), "%d\\n", b)\n    stop(clock, UInt<1>(1), 0)\n', '-42\n'),
    ],
    'cool69001': [
        ('class Base {\n  val() : Int { 20 };\n};\nclass Sub inherits Base {\n  val() : Int { 42 };\n  test() : Int { self@Base.val() + val() };\n};\nclass Main inherits IO {\n  main() : Object { out_int((new Sub).test()) };\n};\n', '62'),
        ('class Main inherits IO {\n  main() : Object {\n    let i : Int <- 1, s : Int <- 0 in {\n      while i <= 5 loop {\n        s <- s + i;\n        i <- i + 1;\n      } pool;\n      out_int(s + ~2);\n    }\n  };\n};\n', '13'),
        ('class A { tag() : String { "A" }; };\nclass B inherits A { tag() : String { "B" }; };\nclass Main inherits IO {\n  main() : Object {\n    let x : A <- new B in\n      case x of\n        b : B => out_string(b.tag().concat(":hi!"));\n        a : A => out_string(a.tag());\n      esac\n  };\n};\n', 'B:hi!'),
    ],
    'order69001': [
        ('#define ORDER_PP_DEF_8fib ORDER_PP_FN(8fn(8N, 8if(8less(8N, 2), 8N, 8add(8fib(8sub(8N, 1)), 8fib(8sub(8N, 2))))))\nORDER_PP(8print(8fib(8)))\n', '21'),
        ('ORDER_PP(8print(8seq_foldl(8fn(8A, 8X, 8add(8A, 8X)), 0, 8seq_map(8fn(8N, 8mul(8N, 8N)), 8seq_iota(1, 4)))))\n', '30'),
        ('ORDER_PP(8let((8S, 8seq(1, 4, 9)), 8do(8print(8head(8S), 8space), 8seq_for_each(8fn(8X, 8print(8X, 8space)), 8tail(8S)), 8print(8newline))))\n', '1 4 9 \n'),
    ],
    'winbatch69001': [
        ('#DefineFunction SumOdd(n)\n  s = 0\n  For i = 1 To n Step 2\n    s = s + i\n  Next\n  Return s\n#EndFunction\nMessage("Res", SumOdd(9))\n', '25\n'),
        ('lst = "alpha,beta,gamma"\nMessage("Item", StrUpper(ItemExtract(2, lst, ",")))\n', 'BETA\n'),
        ('i = 1\nout = ""\nWhile i <= 3\n  Select i\n    Case 1\n      out = StrCat(out, "10")\n    Case 2\n      out = StrCat(out, "-20")\n    Case 3\n      out = StrCat(out, "-30")\n  EndSelect\n  i = i + 1\nEndWhile\nMessage("Seq", out)\n', '10-20-30\n'),
    ],
    'oil69001': [
        ('func sq(x) {\n  return (x * x)\n}\nvar s = 0\nfor i in (0 ..< 5) {\n  setvar s = s + sq(i)\n}\nwrite -- $s\n', '30\n'),
        ("var d = {k: 42}\nproc show(v) {\n  if (v > 10) {\n    write -- \"val=$[v]\"\n  } else {\n    write -- \"small\"\n  }\n}\nshow $[d['k']]\n", 'val=42\n'),
        ("var xs = ['a', 'b', 'c']\nwrite --end '' -- $[xs => join(',')]\n", 'a,b,c'),
    ],
}

bad = {
    'firrtl69001': ['circuit Bad :\n  module Bad :\n    input clock : Clock\n    printf(clock, UInt<1>(1), "%d", missing)\n', 'bad_token'],
    'cool69001': ['class Main { main() : Int { 1 + }; };', 'class NoMain { f() : Int { 1 }; };', 'class Main inherits IO { main() : Object { 1 / 0 }; };'],
    'order69001': ['ORDER_PP(8add(1))', 'ORDER_PP(8div(1, 0))', 'ORDER_PP(8missing(1))'],
    'winbatch69001': ['If 1 Then\n  x = 1\n', 'x = 1 / 0\n', 'Message("T", StrSub("a"))'],
    'oil69001': ['var x = ', 'func f(a) { return (a + ) }', 'write -- $missing_var'],
}

refs = {
    'firrtl69001': 'pldb.io/concepts/firrtl.html',
    'cool69001': 'pldb.io/concepts/cool.html',
    'order69001': 'rosettacode.org/wiki/Category:Order',
    'winbatch69001': 'pldb.io/concepts/winbatch.html',
    'oil69001': 'pldb.io/concepts/oil.html',
}

def register(reg):
    for k in ('firrtl69001', 'cool69001', 'order69001', 'winbatch69001', 'oil69001'):
        reg(k, 'python', ['-B', '/tools/exp69001a.py', k], tests[k], refs[k])

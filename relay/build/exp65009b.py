import json

D = "__INSERT_TABLE__"
SLOT = "__EXP650_SLOT__"


class Source(str):
    pass


def _esc_cstr(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def emit_streem(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'print("{body}")\n')
    t.raw = raw
    return t


def emit_systemverilog(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(
        "module wrap_top;\n"
        "initial begin\n"
        f'  $write("%s", "{body}");\n'
        "end\n"
        "endmodule\n"
    )
    t.raw = raw
    return t


def emit_nydp(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'(pr "{body}")\n')
    t.raw = raw
    return t


def emit_babel(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'"{body}" <<\n')
    t.raw = raw
    return t


def _pascal_args(s):
    args = []
    buf = []
    for c in s:
        o = ord(c)
        if o < 32 or o >= 127:
            if buf:
                args.append("'" + "".join(buf) + "'")
                buf = []
            args.append(f"chr({o})")
        elif c == "'":
            buf.append("''")
        else:
            buf.append(c)
    if buf:
        args.append("'" + "".join(buf) + "'")
    return args


def emit_pascalplus(raw):
    a, b = _check_raw(raw)
    stmts = []
    parts = _pascal_args(a) + [f"'{D}'"] + _pascal_args(b)
    for idx in range(0, len(parts), 64):
        chunk = ", ".join(parts[idx : idx + 64])
        stmts.append(f"  write({chunk});")
    body = "\n".join(stmts) if stmts else "  write('');"
    t = Source(f"program pwrap;\nbegin\n{body}\nend.\n")
    t.raw = raw
    return t


labels = {
    "streem65009": ["Streem", "Matz stream-based concurrent dataflow language (matz/streem) / QuickJS WASI"],
    "systemverilog65009": ["SystemVerilog", "IEEE 1800 SystemVerilog procedural hardware language / QuickJS WASI"],
    "nydp65009": ["nydp", "Arc-inspired Lisp dialect (conanite/nydp) with [...] and f:g / QuickJS WASI"],
    "babel65009": ["Babel", "Clayton Bauman untyped stack-based postfix HLL / QuickJS WASI"],
    "pascalplus65009": ["Pascal Plus", "Queen's University Pascal-Plus with envelope/***, process, and monitor / QuickJS WASI"],
}

wrap = {
    "streem65009": emit_streem,
    "systemverilog65009": emit_systemverilog,
    "nydp65009": emit_nydp,
    "babel65009": emit_babel,
    "pascalplus65009": emit_pascalplus,
}

bad = {
    "streem65009": [
        'print("unterminated)',
        'seq(3) | unknown_stage | stdout',
        'print(10 / 0)',
    ],
    "systemverilog65009": [
        'module broken; initial begin $display("hi"); end',
        'module broken; initial begin $display("%d", missing_sig); end endmodule',
        'module broken; initial begin $display("%d", 9 / 0); end endmodule',
    ],
    "nydp65009": [
        '(prn "unclosed"',
        '(prn unknown_nydp)',
        '(prn (/ 10 0))',
    ],
    "babel65009": [
        '"unclosed',
        'unknown_word <<',
        '10 0 / <<',
    ],
    "pascalplus65009": [
        'program bad; begin writeln(1); end',
        'program bad; begin writeln(unknown_id); end.',
        'program bad; begin writeln(10 div 0); end.',
    ],
}


def register(reg):
    reg(
        "streem65009",
        "qjs",
        ["--std", "--script", "/tools/exp65009b_streem65009.js"],
        [
            (
                'seq(10) | filter { x -> x % 3 == 0 } | map { x -> x * 2 } | stdout\n',
                "6\n12\n18\n",
            ),
            (
                '{\n  emit(10)\n  emit(20)\n  emit(30)\n} | map { x -> x + 5 } | stdout\n',
                "15\n25\n35\n",
            ),
            (
                'seq(5) | map { x ->\n  if (x % 2 == 0) emit("even")\n  else skip\n} | stdout\n',
                "even\neven\n",
            ),
            (
                'def triple(n) { n * 3 }\nprint("v=", triple(14), "\\n")\n',
                "v=42\n",
            ),
        ],
        "github.com/matz/streem",
    )

    reg(
        "systemverilog65009",
        "qjs",
        ["--std", "--script", "/tools/exp65009b_systemverilog65009.js"],
        [
            (
                'module tb;\n  function int fact(int n);\n    if (n <= 1) return 1;\n    return n * fact(n - 1);\n  endfunction\n  initial begin\n    $display("fact5=%0d hex=%h", fact(5), 8\'h2a);\n  end\nendmodule\n',
                "fact5=120 hex=2a\n",
            ),
            (
                'module loop_tb;\n  int acc = 0;\n  initial begin\n    for (int i = 1; i <= 6; i++) acc += i;\n    $write("sum=%0d ", acc);\n    $display("ok");\n  end\nendmodule\n',
                "sum=21 ok\n",
            ),
            (
                'module bits_tb;\n  logic [7:0] v = 8\'b1010_0101;\n  initial begin\n    $display("bin=%b ch=%c", v >> 4, 66);\n  end\nendmodule\n',
                "bin=1010 ch=B\n",
            ),
            (
                'module rep_tb;\n  int k = 1;\n  initial begin\n    repeat (4) k = k * 3;\n    $display("pow=%0d", k);\n  end\nendmodule\n',
                "pow=81\n",
            ),
        ],
        "rosettacode.org/wiki/Category:SystemVerilog",
    )

    reg(
        "nydp65009",
        "qjs",
        ["--std", "--script", "/tools/exp65009b_nydp65009.js"],
        [
            (
                '(def inc (x) (+ x 1))\n(def dbl (x) (* x 2))\n(prn (map dbl:inc \'(1 2 3 4)))\n',
                "(4 6 8 10)\n",
            ),
            (
                '(prn (map [+ _ 10] \'(5 15 25)))\n',
                "(15 25 35)\n",
            ),
            (
                '(def classify (n)\n  (if (< n 0) "neg" (= n 0) "zero" "pos"))\n(pr (classify -3) "," (classify 0) "," (classify 7) "\\n")\n',
                "neg,zero,pos\n",
            ),
            (
                '(let (a 6 b 7) (prn "prod=" (* a b)))\n',
                "prod= 42\n",
            ),
        ],
        "github.com/conanite/nydp",
    )

    reg(
        "babel65009",
        "qjs",
        ["--std", "--script", "/tools/exp65009b_babel65009.js"],
        [
            (
                'main : {\n  "bits=" << 8 3 shl %d << cr <<\n}\n',
                "bits=64\n",
            ),
            (
                '{ 1 } { "yes" } { "no" } ifte << cr <<\n',
                "yes\n",
            ),
            (
                'sq : { dup * }\n7 sq %d << cr <<\n',
                "49\n",
            ),
            (
                '{ "x" << } 4 times cr <<\n',
                "xxxx\n",
            ),
        ],
        "rosettacode.org/wiki/Category:Babel",
    )

    reg(
        "pascalplus65009",
        "qjs",
        ["--std", "--script", "/tools/exp65009b_pascalplus65009.js"],
        [
            (
                "program envtest;\n"
                "envelope guard;\n"
                "begin\n"
                "  write('[init]');\n"
                "  ***;\n"
                "  writeln('[done]');\n"
                "end;\n"
                "instance g : guard;\n"
                "begin\n"
                "  write('body');\n"
                "end.\n",
                "[init]body[done]\n",
            ),
            (
                "program looptest;\n"
                "var i, s : integer;\n"
                "begin\n"
                "  s := 0;\n"
                "  for i := 1 to 6 do s := s + i;\n"
                "  writeln('sum=', s, ' ch=', chr(67));\n"
                "end.\n",
                "sum=21 ch=C\n",
            ),
            (
                "program functest;\n"
                "function fact(n : integer) : integer;\n"
                "begin\n"
                "  if n <= 1 then fact := 1 else fact := n * fact(n - 1);\n"
                "end;\n"
                "begin\n"
                "  writeln(fact(5));\n"
                "end.\n",
                "120\n",
            ),
            (
                "program reptest;\n"
                "var k : integer;\n"
                "begin\n"
                "  k := 1;\n"
                "  repeat\n"
                "    k := k * 2;\n"
                "  until k >= 32;\n"
                "  writeln('k=', k);\n"
                "end.\n",
                "k=32\n",
            ),
        ],
        "pldb.io/concepts/pascal-plus.html",
    )


def dyn(d, k=None):
    return d


def _slot(t):
    m = SLOT
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )

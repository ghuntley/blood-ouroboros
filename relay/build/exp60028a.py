"""exp60028a: 6 distinct languages from part28.csv (LYaPAS, QUIKTRAN, EQLog, SIMPAS, Ottawa Euclid, HASL)."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code, raw):
    assert code.count(D) == 1, f"Expected 1 {D}, got {code.count(D)}"
    assert code.isascii(), "Wrapped source must be pure ASCII"
    s = Source(code)
    s.raw = raw
    return s


_C_TRANS = str.maketrans(
    {
        "\\": "\\\\",
        '"': '\\"',
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
        "\0": "\\0",
        **{chr(i): f"\\x{i:02x}" for i in range(1, 32) if chr(i) not in "\n\r\t"},
        chr(127): "\\x7f",
    }
)


def _c_esc(s):
    return s.translate(_C_TRANS)


def _sq_esc(s):
    return s.replace("'", "''")


def _split_raw(raw):
    assert raw.isascii(), "raw must be ASCII"
    assert raw.count(D) == 1, f"raw must contain {D} exactly once"
    return raw.split(D)


def _lyapas_wrap(raw):
    a, b = _split_raw(raw)
    parts = []
    if a:
        parts.append('!"' + _c_esc(a) + '"')
    parts.append('!"' + D + '"')
    if b:
        parts.append('!"' + _c_esc(b) + '"')
    parts.append("**\n")
    return _make_source(" ".join(parts), raw)


def _quiktran_wrap(raw):
    a, b = _split_raw(raw)
    lines = []

    def emit_seg(seg):
        chunks = seg.split("\n")
        for line in chunks[:-1]:
            lines.append("      PRINT '(A)', '" + _sq_esc(line) + "'")
        if chunks[-1]:
            lines.append("      PRINT '($,A)', '" + _sq_esc(chunks[-1]) + "'")

    emit_seg(a)
    lines.append("      PRINT '($,A)', '" + D + "'")
    emit_seg(b)
    lines.append("      STOP")
    lines.append("      END\n")
    return _make_source("\n".join(lines), raw)


def _eqlog_wrap(raw):
    a, b = _split_raw(raw)
    parts = []
    if a:
        parts.append('write "' + _c_esc(a) + '" .')
    parts.append('write "' + D + '" .')
    if b:
        parts.append('write "' + _c_esc(b) + '" .')
    return _make_source("\n".join(parts) + "\n", raw)


def _simpas_wrap(raw):
    a, b = _split_raw(raw)
    stmts = []

    def emit_seg(seg):
        chunks = seg.split("\n")
        for line in chunks[:-1]:
            stmts.append("  writeln('" + _sq_esc(line) + "');")
        if chunks[-1]:
            stmts.append("  write('" + _sq_esc(chunks[-1]) + "');")

    emit_seg(a)
    stmts.append("  write('" + D + "');")
    emit_seg(b)
    code = "program Emit;\nbegin\n" + "\n".join(stmts) + "\nend.\n"
    return _make_source(code, raw)


def _euclid_wrap(raw):
    a, b = _split_raw(raw)
    parts = []
    if a:
        parts.append('put "' + _c_esc(a) + '" ..')
    parts.append('put "' + D + '" ..')
    if b:
        parts.append('put "' + _c_esc(b) + '" ..')
    return _make_source("\n".join(parts) + "\n", raw)


def _hasl_wrap(raw):
    a, b = _split_raw(raw)
    parts = []
    if a:
        parts.append('"' + _c_esc(a) + '"')
    parts.append('"' + D + '"')
    if b:
        parts.append('"' + _c_esc(b) + '"')
    return _make_source(" ++ ".join(parts) + "\n", raw)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    tag = "__TBL28__"
    while tag in t:
        tag += "_"
    body = t.replace(D, tag)
    code = (
        "std.out.puts("
        + json.dumps(body, ensure_ascii=True)
        + ".split("
        + json.dumps(tag, ensure_ascii=True)
        + ').join("'
        + D
        + '"));\n'
    )
    return _make_source(code, t)


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    tag = "__TBL28__"
    while tag in t:
        tag += "_"
    body = t.replace(D, tag)
    code = (
        "print("
        + json.dumps(body, ensure_ascii=True)
        + ".replace("
        + json.dumps(tag, ensure_ascii=True)
        + ', "'
        + D
        + '"), end="")\n'
    )
    return _make_source(code, t)


wrap = {
    "lyapas60028": _lyapas_wrap,
    "quiktran60028": _quiktran_wrap,
    "eqlog60028": _eqlog_wrap,
    "simpas60028": _simpas_wrap,
    "ottawaeuclid60028": _euclid_wrap,
    "hasl60028": _hasl_wrap,
}

labels = {
    "lyapas60028": ["LYaPAS", "Logical vector synthesis, octal literals, tau/ya registers and jumps / CPython WASI"],
    "quiktran60028": ["QUIKTRAN", "Interactive conversational FORTRAN with arithmetic IF, DO loops and FORMAT / CPython WASI"],
    "eqlog60028": ["EQLog", "Order-sorted equational rewriting and Horn-clause narrowing / CPython WASI"],
    "simpas60028": ["SIMPAS", "Event-oriented discrete-system simulation Pascal / CPython WASI"],
    "ottawaeuclid60028": ["Ottawa Euclid", "Verification-oriented modules, invariants and pre/post contracts / CPython WASI"],
    "hasl60028": ["HASL", "Applicative SASL-descendant with unification binding and fail object / CPython WASI"],
}

refs = {
    "lyapas60028": "en.wikipedia.org/wiki/LYaPAS",
    "quiktran60028": "en.wikipedia.org/wiki/QUIKTRAN",
    "eqlog60028": "pldb.io/concepts/eqlog.html",
    "simpas60028": "pldb.io/concepts/simpas.html",
    "ottawaeuclid60028": "pldb.io/concepts/ottawa-euclid.html",
    "hasl60028": "pldb.io/concepts/hasl.html",
}

tests = {
    "lyapas60028": [
        ("52 \\/ 25 (+) 7 ! **", "70"),
        ('25 : 4 ! !"," ya ! **', "1,5"),
        ("3 =N P1) N ! N - 1 =N ^+1 **", "321"),
    ],
    "quiktran60028": [
        (
            "      N = 6\n      M = 7\n      K = N * M\n      IF (K - 40) 10, 10, 20\n   10 STOP\n   20 PRINT 30, K\n   30 FORMAT ($, 4HK = , I2)\n      STOP\n      END\n",
            "K = 42",
        ),
        (
            "      ISUM = 0\n      DO 10 I = 1, 5\n      ISUM = ISUM + I\n   10 CONTINUE\n      PRINT 20, ISUM\n   20 FORMAT ($, I2)\n      END\n",
            "15",
        ),
        (
            "      X = 2.5\n      Y = X * 2.0 + 1.5\n      IF (Y .GT. 6.0) PRINT 10, Y\n   10 FORMAT ($, F4.1)\n      END\n",
            " 6.5",
        ),
    ],
    "eqlog60028": [
        (
            "mod NAT is\n  sorts Nat NzNat .\n  subsort NzNat < Nat .\n  op 0 : -> Nat .\n  op s : Nat -> NzNat .\n  op _+_ : Nat Nat -> Nat .\n  vars X Y : Nat .\n  eq 0 + Y = Y .\n  eq s(X) + Y = s(X + Y) .\nendm\nreduce s(s(0)) + s(0) .\n",
            "s(s(s(0)))\n",
        ),
        (
            "mod ORD is\n  sorts Nat Bool .\n  op 0 : -> Nat .\n  op s : Nat -> Nat .\n  op true : -> Bool .\n  op false : -> Bool .\n  op leq : Nat Nat -> Bool .\n  vars X Y : Nat .\n  eq leq(0, Y) = true .\n  eq leq(s(X), 0) = false .\n  cq leq(s(X), s(Y)) = true if leq(X, Y) = true .\n  cq leq(s(X), s(Y)) = false if leq(X, Y) = false .\nendm\nreduce leq(s(0), s(s(0))) .\n",
            "true\n",
        ),
        (
            "mod SOL is\n  sorts Nat .\n  op 0 : -> Nat .\n  op s : Nat -> Nat .\n  op _+_ : Nat Nat -> Nat .\n  vars X Y : Nat .\n  eq 0 + Y = Y .\n  eq s(X) + Y = s(X + Y) .\nendm\nsolve s(0) + X = s(s(s(0))) .\n",
            "X = s(s(0))\n",
        ),
    ],
    "simpas60028": [
        (
            "program Sim1;\nevent Tick(v: integer);\nbegin\n  write(Time, ':', v, ' ');\nend;\nbegin\n  initialize;\n  SCHEDULE Tick(2) AT 10;\n  SCHEDULE Tick(1) IN 5;\n  START SIMULATION;\nend.\n",
            "5:1 10:2 ",
        ),
        (
            "program Sim2;\ntype Job = entity id: integer; end;\nvar j: ^Job;\nevent Done(p: ^Job);\nbegin\n  write('D', p^.id, '@', Time);\n  DESTROY(p);\nend;\nevent Start(p: ^Job);\nbegin\n  write('S', p^.id, '@', Time, ',');\n  SCHEDULE Done(p) IN 3;\nend;\nbegin\n  initialize;\n  CREATE(j);\n  j^.id := 7;\n  SCHEDULE Start(j) AT 2;\n  START SIMULATION;\nend.\n",
            "S7@2,D7@5",
        ),
        (
            "program Sim3;\nvar i, tot: integer;\nevent Add(n: integer);\nbegin\n  tot := tot + n;\nend;\nbegin\n  initialize;\n  tot := 0;\n  for i := 1 to 4 do\n    SCHEDULE Add(i * 10) IN i;\n  START SIMULATION;\n  write(tot);\nend.\n",
            "100",
        ),
    ],
    "ottawaeuclid60028": [
        (
            "type Counter = module\n  export (Inc, Get)\n  var val : integer\n  invariant val >= 0\n  procedure Inc (step : integer)\n    pre step > 0\n    post val >= step\n  begin\n    val := val + step\n  end Inc\n  function Get () returns r : integer\n  begin\n    r := val\n  end Get\nbegin\n  val := 0\nend module\nvar c : Counter\nc.Inc(6)\nc.Inc(7)\nput c.Get() ..\n",
            "13",
        ),
        (
            "var sum : integer := 0\nfor i : 1 .. 5 loop\n  if i mod 2 = 0 then\n    sum := sum + i * 2\n  elsif i = 5 then\n    sum := sum + 10\n  else\n    sum := sum + i\n  end if\nend for\nassert sum = 26\nput sum ..\n",
            "26",
        ),
        (
            "function Gcd (a : integer; b : integer) returns g : integer\n  pre a > 0 and b > 0\n  post g > 0\nbegin\n  var x : integer := a\n  var y : integer := b\n  while x <> y loop\n    if x > y then\n      x := x - y\n    else\n      y := y - x\n    end if\n  end while\n  g := x\nend Gcd\nput Gcd(48, 18) ..\n",
            "6",
        ),
    ],
    "hasl60028": [
        ("fact 0 = 1; fact n = n * fact (n - 1); fact 6", "720"),
        ('same x x = "yes"; same x y = "no"; same 5 5 ++ "," ++ same 5 6', "yes,no"),
        ("map f [] = []; map f (x:xs) = f x : map f xs; sq n = n * n; map sq [2, 3, 4]", "[4, 9, 16]"),
    ],
}

bad = {
    "lyapas60028": "89 **",
    "quiktran60028": "      GO TO 999\n      END\n",
    "eqlog60028": "mod BAD is eq = . endm\n",
    "simpas60028": "program Bad; begin SCHEDULE Missing(1) AT 0; end.\n",
    "ottawaeuclid60028": "procedure P (x : integer) pre x > 0 begin put x .. end P\nP(-1)\n",
    "hasl60028": "f x = x; f x y = y; f 1",
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp60028a.py", k], tests[k], refs[k])

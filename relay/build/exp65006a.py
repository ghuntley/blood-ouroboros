"""Module contract for exp650 lane 06: Simula, Euler, femtolisp, Luon, Flavors, CYBIL, PaiLisp, QLISP, rhine, Modula-3*."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code: str, raw: str) -> Source:
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "must be pure ASCII"
    return t


_C_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
})


def _c_str(s: str) -> str:
    return '"' + s.translate(_C_TRANS) + '"'


def _cybil_expr(s: str) -> str:
    parts = []
    buf = []
    for ch in s:
        if ch == "\n":
            if buf:
                parts.append("'" + "".join(buf) + "'")
                buf = []
            parts.append("CHR(10)")
        elif ch == "\r":
            if buf:
                parts.append("'" + "".join(buf) + "'")
                buf = []
            parts.append("CHR(13)")
        elif ch == "\t":
            if buf:
                parts.append("'" + "".join(buf) + "'")
                buf = []
            parts.append("CHR(9)")
        elif ch == "'":
            buf.append("''")
        else:
            buf.append(ch)
    if buf or not parts:
        parts.append("'" + "".join(buf) + "'")
    return ", ".join(parts)


# --- 1. Simula ---
def emit_simula(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "Begin\n"
        f"  OutText({_c_str(left)});\n"
        f'  OutText("{D}");\n'
        f"  OutText({_c_str(right)});\n"
        "End\n"
    )
    return _make_source(code, raw)


# --- 2. Euler ---
def emit_euler(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "begin\n"
        f"  out {_c_str(left)};\n"
        f'  out "{D}";\n'
        f"  out {_c_str(right)}\n"
        "end\n"
    )
    return _make_source(code, raw)


# --- 3. femtolisp ---
def emit_femtolisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "(begin\n"
        f"  (princ {_c_str(left)})\n"
        f'  (princ "{D}")\n'
        f"  (princ {_c_str(right)}))\n"
    )
    return _make_source(code, raw)


# --- 4. Luon ---
def emit_luon(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "module Emitter;\n"
        "begin\n"
        f"  print({_c_str(left)});\n"
        f'  print("{D}");\n'
        f"  print({_c_str(right)})\n"
        "end Emitter.\n"
    )
    return _make_source(code, raw)


# --- 5. Flavors ---
def emit_flavors(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "(progn\n"
        f"  (princ {_c_str(left)})\n"
        f'  (princ "{D}")\n'
        f"  (princ {_c_str(right)}))\n"
    )
    return _make_source(code, raw)


# --- 6. CYBIL ---
def emit_cybil(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "MODULE EMITTER;\n"
        "BEGIN\n"
        f"  WRITE({_cybil_expr(left)});\n"
        f"  WRITE('{D}');\n"
        f"  WRITE({_cybil_expr(right)});\n"
        "MODEND EMITTER;\n"
    )
    return _make_source(code, raw)


# --- 7. PaiLisp ---
def emit_pailisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "(begin\n"
        f"  (display {_c_str(left)})\n"
        f'  (display "{D}")\n'
        f"  (display {_c_str(right)}))\n"
    )
    return _make_source(code, raw)


# --- 8. QLISP ---
def emit_qlisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "(progn\n"
        f"  (princ {_c_str(left)})\n"
        f'  (princ "{D}")\n'
        f"  (princ {_c_str(right)}))\n"
    )
    return _make_source(code, raw)


# --- 9. rhine ---
def emit_rhine(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "def main() do\n"
        f"  print {_c_str(left)}\n"
        f'  print "{D}"\n'
        f"  print {_c_str(right)}\n"
        "end\n"
    )
    return _make_source(code, raw)


# --- 10. Modula-3* ---
def emit_modula3star(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "MODULE Emitter;\n"
        "IMPORT IO;\n"
        "BEGIN\n"
        f"  IO.Put({_c_str(left)});\n"
        f'  IO.Put("{D}");\n'
        f"  IO.Put({_c_str(right)});\n"
        "END Emitter.\n"
    )
    return _make_source(code, raw)


def _make_dq_wrappers(tag: str):
    def js_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        return (
            f"const d={json.dumps(D)}"
            ".split('\\\\').join('\\\\\\\\')"
            ".split('\"').join('\\\\\"')"
            ".split('\\n').join('\\\\n')"
            ".split('\\r').join('\\\\r')"
            ".split('\\t').join('\\\\t');"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
        )

    def py_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        return (
            f"d = ({json.dumps(D)}.replace('\\\\', '\\\\\\\\')"
            ".replace('\"', '\\\\\"')"
            ".replace('\\n', '\\\\n')"
            ".replace('\\r', '\\\\r')"
            ".replace('\\t', '\\\\t'))\n"
            f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
        )

    return js_w, py_w


def _cybil_js(t: str) -> str:
    assert t.count(D) == 1
    slot = "@@CYBIL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)}"
        ".split(\"'\").join(\"''\")"
        ".split('\\n').join(\"', CHR(10), '\")"
        ".split('\\r').join(\"', CHR(13), '\")"
        ".split('\\t').join(\"', CHR(9), '\");"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def _cybil_py(t: str) -> str:
    assert t.count(D) == 1
    slot = "@@CYBIL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = ({json.dumps(D)}.replace(\"'\", \"''\")"
        ".replace('\\n', \"', CHR(10), '\")"
        ".replace('\\r', \"', CHR(13), '\")"
        ".replace('\\t', \"', CHR(9), '\"))\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


_simula_js, _simula_py = _make_dq_wrappers("SIMULA")
_euler_js, _euler_py = _make_dq_wrappers("EULER")
_femto_js, _femto_py = _make_dq_wrappers("FEMTO")
_luon_js, _luon_py = _make_dq_wrappers("LUON")
_flavors_js, _flavors_py = _make_dq_wrappers("FLAVORS")
_pai_js, _pai_py = _make_dq_wrappers("PAILISP")
_qlisp_js, _qlisp_py = _make_dq_wrappers("QLISP")
_rhine_js, _rhine_py = _make_dq_wrappers("RHINE")
_m3s_js, _m3s_py = _make_dq_wrappers("MODULA3STAR")


def js_wrap(t: str, k: str = None) -> str:
    if k is None:
        if "OutText(" in t:
            return _simula_js(t)
        if "  out " in t:
            return _euler_js(t)
        if "(princ " in t:
            return _femto_js(t)
        if "module Emitter;" in t:
            return _luon_js(t)
        if "MODULE EMITTER;" in t:
            return _cybil_js(t)
        if "(display " in t:
            return _pai_js(t)
        if "def main() do" in t:
            return _rhine_js(t)
        if "MODULE Emitter;" in t:
            return _m3s_js(t)
        return _qlisp_js(t)
    return {
        "simula65006": _simula_js,
        "euler65006": _euler_js,
        "femtolisp65006": _femto_js,
        "luon65006": _luon_js,
        "flavors65006": _flavors_js,
        "cybil65006": _cybil_js,
        "pailisp65006": _pai_js,
        "qlisp65006": _qlisp_js,
        "rhine65006": _rhine_js,
        "modula3star65006": _m3s_js,
    }[k](t)


def py_wrap(t: str, k: str = None) -> str:
    if k is None:
        if "OutText(" in t:
            return _simula_py(t)
        if "  out " in t:
            return _euler_py(t)
        if "(princ " in t:
            return _femto_py(t)
        if "module Emitter;" in t:
            return _luon_py(t)
        if "MODULE EMITTER;" in t:
            return _cybil_py(t)
        if "(display " in t:
            return _pai_py(t)
        if "def main() do" in t:
            return _rhine_py(t)
        if "MODULE Emitter;" in t:
            return _m3s_py(t)
        return _qlisp_py(t)
    return {
        "simula65006": _simula_py,
        "euler65006": _euler_py,
        "femtolisp65006": _femto_py,
        "luon65006": _luon_py,
        "flavors65006": _flavors_py,
        "cybil65006": _cybil_py,
        "pailisp65006": _pai_py,
        "qlisp65006": _qlisp_py,
        "rhine65006": _rhine_py,
        "modula3star65006": _m3s_py,
    }[k](t)


labels = {
    "simula65006": ["Simula", "Simula 67 OOP language with Class, Ref, New, :-, Inspect, OutText / QuickJS"],
    "euler65006": ["Euler", "Wirth & Weber 1965 dynamic ALGOL successor with new, <-, list, lq..rq, out / QuickJS"],
    "femtolisp65006": ["femtolisp", "Jeff Bezanson compact Scheme-like Lisp with trycatch/raise, vectors & princ / QuickJS"],
    "luon65006": ["Luon", "Rochus Keller Oberon/LuaJIT-style modular language with module/proc/for / QuickJS"],
    "flavors65006": ["Flavors", "MIT Lisp Machine OO system with defflavor, mixins, :before/:after & send / QuickJS"],
    "cybil65006": ["CYBIL", "CDC Cyber Implementation Language with MODULE/MODEND, IFEND, WHILEND, FOREND / QuickJS"],
    "pailisp65006": ["PaiLisp", "Ito & Matsui parallel Scheme with spawn, exlambda, pcall, par, future & touch / QuickJS"],
    "qlisp65006": ["QLISP", "Gabriel/McCarthy/SRI pattern-directed + parallel Lisp with qlet, match, goal / QuickJS"],
    "rhine65006": ["rhine", "artagnon Haskell/Lisp hybrid with def..do..end, ret $, nested arrays & println / QuickJS"],
    "modula3star65006": ["Modula-3*", "Explicitly parallel Modula-3 with FORALL IN PARALLEL / IN SYNC & IO.Put / QuickJS"],
}

wrap = {
    "simula65006": emit_simula,
    "euler65006": emit_euler,
    "femtolisp65006": emit_femtolisp,
    "luon65006": emit_luon,
    "flavors65006": emit_flavors,
    "cybil65006": emit_cybil,
    "pailisp65006": emit_pailisp,
    "qlisp65006": emit_qlisp,
    "rhine65006": emit_rhine,
    "modula3star65006": emit_modula3star,
}

refs = {
    "simula65006": "en.wikipedia.org/wiki/Simula",
    "euler65006": "en.wikipedia.org/wiki/Euler_(programming_language)",
    "femtolisp65006": "github.com/JeffBezanson/femtolisp",
    "luon65006": "github.com/rochus-keller/Luon",
    "flavors65006": "en.wikipedia.org/wiki/Flavors_(programming_language)",
    "cybil65006": "pldb.io/concepts/cybil.html",
    "pailisp65006": "pldb.io/concepts/pailisp.html",
    "qlisp65006": "pldb.io/concepts/qlisp.html",
    "rhine65006": "github.com/artagnon/rhine",
    "modula3star65006": "pldb.io/concepts/modula-3-star.html",
}

tests = {
    "simula65006": [
        (
            "Begin\n"
            "  Class Point(x, y); integer x, y;\n"
            "  Begin\n"
            "    Procedure Shift(dx, dy); integer dx, dy;\n"
            "    Begin x := x + dx; y := y + dy; End;\n"
            "  End;\n"
            "  Ref(Point) p;\n"
            "  p :- New Point(3, 4);\n"
            "  p.Shift(5, 6);\n"
            "  Inspect p When Point Do Begin\n"
            '    OutText("p="); OutInt(x, 0); OutText(","); OutInt(y, 0);\n'
            "  End;\n"
            "End\n",
            "p=8,10",
        ),
        (
            "Begin\n"
            "  Class Shape; Begin End;\n"
            "  Shape Class Circle(r); integer r;\n"
            "  Begin\n"
            '    OutText("C:"); OutInt(r * r, 0);\n'
            "  End;\n"
            "  Ref(Shape) s;\n"
            "  s :- New Circle(7);\n"
            "  If s In Shape Then OutText(\":ok\");\n"
            "End\n",
            "C:49:ok",
        ),
        (
            "Begin\n"
            "  integer i, sum;\n"
            "  sum := 0;\n"
            "  For i := 1 Step 1 Until 5 Do sum := sum + i;\n"
            "  OutInt(sum, 0);\n"
            "End\n",
            "15",
        ),
    ],
    "euler65006": [
        (
            "begin\n"
            "  new inc; new a;\n"
            "  inc <- lq formal x; x <- x + 10 rq;\n"
            "  a <- 32;\n"
            "  inc(@a);\n"
            "  out a\n"
            "end\n",
            "42",
        ),
        (
            "begin\n"
            "  new L; new i;\n"
            "  L <- (10, 20, 30) & (40);\n"
            '  out length L; out ":"; out (tail L)[2]\n'
            "end\n",
            "4:30",
        ),
        (
            "begin\n"
            "  new sum; new i;\n"
            "  label loop; label done;\n"
            "  sum <- 0; i <- 1;\n"
            "  loop: if i > 5 then goto done else 0;\n"
            "  sum <- sum + i;\n"
            "  i <- i + 1;\n"
            "  goto loop;\n"
            "  done: out sum\n"
            "end\n",
            "15",
        ),
    ],
    "femtolisp65006": [
        (
            "(define (fact n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n"
            '(princ (trycatch (begin (raise "boom") 0) (lambda (e) (fact 5))))\n',
            "120",
        ),
        (
            "(let* ((v (vector 10 20 30)) (a (aref v 1)))\n"
            "  (aset! v 2 (+ a 5))\n"
            "  (princ (aref v 2)))\n",
            "25",
        ),
        (
            "(define xs `(1 ,(+ 1 1) ,@(list 3 4)))\n"
            "(princ (apply + xs))\n",
            "10",
        ),
    ],
    "luon65006": [
        (
            "module Fibonacci;\n"
            "proc calc*(n: integer): integer;\n"
            "var a, b, i, next: integer;\n"
            "begin\n"
            "  a := 0; b := 1;\n"
            "  for i := 0 to n - 1 do\n"
            "    next := a + b; a := b; b := next\n"
            "  end;\n"
            "  return a\n"
            "end calc;\n"
            "var res: integer;\n"
            "begin\n"
            "  res := calc(8);\n"
            '  print("fib=", res)\n'
            "end Fibonacci.\n",
            "fib=21",
        ),
        (
            "module Loops;\n"
            "var i, s: integer;\n"
            "begin\n"
            "  i := 1; s := 0;\n"
            "  repeat s := s + i; i := i + 1 until i > 6;\n"
            "  if s = 21 then print(s) else print(0) end\n"
            "end Loops.\n",
            "21",
        ),
        (
            "module Rec;\n"
            "proc gcd(a, b: integer): integer;\n"
            "begin\n"
            "  while b # 0 do\n"
            "    return gcd(b, a mod b)\n"
            "  end;\n"
            "  return a\n"
            "end gcd;\n"
            "begin\n"
            "  print(gcd(84, 30))\n"
            "end Rec.\n",
            "6",
        ),
    ],
    "flavors65006": [
        (
            "(defflavor ship (x y) ()\n"
            "  (:gettable-instance-variables x y))\n"
            "(defmethod (ship :move) (dx dy)\n"
            "  (setq x (+ x dx) y (+ y dy)))\n"
            "(setq s (make-instance 'ship :x 10 :y 20))\n"
            "(send s :move 5 7)\n"
            '(format t "~d,~d" (send s :x) (send s :y))\n',
            "15,27",
        ),
        (
            "(defflavor logger () ())\n"
            "(defflavor counter (n) (logger))\n"
            '(defmethod (logger :before :inc) (k) (princ "B:"))\n'
            "(defmethod (counter :inc) (k) (setq n (+ n k)) (princ n))\n"
            '(defmethod (logger :after :inc) (k) (princ ":A"))\n'
            "(setq c (make-instance 'counter :n 3))\n"
            "(send c :inc 9)\n",
            "B:12:A",
        ),
        (
            "(defun sq (x) (* x x))\n"
            '(format t "~a" (+ (sq 3) (sq 4)))\n',
            "25",
        ),
    ],
    "cybil65006": [
        (
            "MODULE SAMPLE;\n"
            "PROCEDURE PROCESS(VAR X: INTEGER);\n"
            "  VAR LIMIT: INTEGER;\n"
            "BEGIN\n"
            "  LIMIT := 10;\n"
            "  WHILE X < LIMIT DO\n"
            "    X := X + 2;\n"
            "    IF X = 6 THEN X := X + 1; IFEND;\n"
            "  WHILEND;\n"
            "  WRITE('X=', X);\n"
            "PROCEND PROCESS;\n"
            "BEGIN\n"
            "  PROCESS(2);\n"
            "MODEND SAMPLE;\n",
            "X=11",
        ),
        (
            "MODULE ARRSUM;\n"
            "VAR A: ARRAY[1..5] OF INTEGER;\n"
            "    I, S: INTEGER;\n"
            "BEGIN\n"
            "  S := 0;\n"
            "  FOR I := 1 TO 5 DO A[I] := I * I; FOREND;\n"
            "  FOR I := 5 DOWNTO 1 DO S := S + A[I]; FOREND;\n"
            "  WRITE(S);\n"
            "MODEND ARRSUM;\n",
            "55",
        ),
        (
            "MODULE FACTMOD;\n"
            "FUNCTION FACT(N: INTEGER): INTEGER;\n"
            "BEGIN\n"
            "  IF N <= 1 THEN RETURN 1; ELSE RETURN N * FACT(N - 1); IFEND;\n"
            "FUNCEND FACT;\n"
            "BEGIN\n"
            "  WRITE(FACT(6));\n"
            "MODEND FACTMOD;\n",
            "720",
        ),
    ],
    "pailisp65006": [
        (
            "(define (fib n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))\n"
            "(define f1 (future (fib 7)))\n"
            "(define f2 (future (fib 8)))\n"
            "(display (+ (touch f1) (touch f2)))\n",
            "34",
        ),
        (
            "(define acc 0)\n"
            "(define add-safe (exlambda (k) (set! acc (+ acc k))))\n"
            "(par (add-safe 10) (add-safe 20) (add-safe 12))\n"
            "(display acc)\n",
            "42",
        ),
        (
            "(display (pcall (lambda (a b c) (+ a (* b c))) (+ 1 2) (+ 3 4) (- 10 5)))\n",
            "38",
        ),
    ],
    "qlisp65006": [
        (
            "(qlet eager ((a (+ 10 5)) (b (* 3 4)))\n"
            "  (princ (+ a b)))\n",
            "27",
        ),
        (
            "(assert '(parent alice bob))\n"
            "(assert '(parent bob carol))\n"
            "(goal '(parent ?x carol) (princ ?x))\n",
            "bob",
        ),
        (
            "(match '(pair ?k (?v 9)) '(pair age (42 9))\n"
            '  (princ ?k) (princ "=") (princ ?v))\n',
            "age=42",
        ),
    ],
    "rhine65006": [
        (
            "def addCandidate(alpha Int, beta Int) do\n"
            "  ret $ alpha + beta\n"
            "end\n"
            "def main() do\n"
            "  mu = {{10, 20}, {30, 42}}\n"
            "  print $ addCandidate mu[0][1] mu[1][1]\n"
            "end\n",
            "62",
        ),
        (
            "def fact(n Int) do\n"
            "  if n <= 1 do ret 1 else ret n * fact(n - 1) end\n"
            "end\n"
            "def main() do\n"
            "  print $ fact 5\n"
            "end\n",
            "120",
        ),
        (
            "def main() do\n"
            "  i = 1\n"
            "  s = 0\n"
            "  while i <= 4 do s = s + i; i = i + 1 end\n"
            "  print s\n"
            "end\n",
            "10",
        ),
    ],
    "modula3star65006": [
        (
            "MODULE VecAdd;\n"
            "IMPORT IO;\n"
            "VAR A, B, Z: ARRAY [1..4] OF INTEGER;\n"
            "    s: INTEGER := 0;\n"
            "    k: INTEGER;\n"
            "BEGIN\n"
            "  FORALL i := 1 TO 4 IN PARALLEL\n"
            "  BEGIN\n"
            "    A[i] := i * 10;\n"
            "    B[i] := i;\n"
            "    Z[i] := A[i] + B[i];\n"
            "  END;\n"
            "  FOR k := 1 TO 4 DO s := s + Z[k]; END;\n"
            "  IO.PutInt(s);\n"
            "END VecAdd.\n",
            "110",
        ),
        (
            "MODULE SyncStep;\n"
            "IMPORT IO;\n"
            "VAR P: ARRAY [1..3] OF INTEGER;\n"
            "BEGIN\n"
            "  FORALL i := 1 TO 3 IN SYNC\n"
            "  BEGIN\n"
            "    P[i] := i * 2;\n"
            "    IO.PutInt(P[i]);\n"
            "  END;\n"
            "END SyncStep.\n",
            "246",
        ),
        (
            "MODULE RecM3;\n"
            "IMPORT IO;\n"
            "PROCEDURE Fact(n: INTEGER): INTEGER =\n"
            "BEGIN\n"
            "  IF n <= 1 THEN RETURN 1; ELSE RETURN n * Fact(n - 1); END;\n"
            "END Fact;\n"
            "BEGIN\n"
            "  IO.PutInt(Fact(5));\n"
            "END RecM3.\n",
            "120",
        ),
    ],
}

bad = {
    "simula65006": [
        "Begin integer x; x := missing; End\n",
        "Begin OutInt(1 / 0, 0); End\n",
        "Begin Ref(NoClass) r; r :- New NoClass; End\n",
        'Begin OutText("unclosed); End\n',
    ],
    "euler65006": [
        "begin new x; x <- 1 / 0 end\n",
        "begin out missing end\n",
        "begin new x; x <- (1, 2); out x[5] end\n",
        "begin goto noway end\n",
    ],
    "femtolisp65006": [
        "(define x 1) (/ 1 0)\n",
        "(car 42)\n",
        "(unknown_fn 1)\n",
        '(princ "unterminated)\n',
    ],
    "luon65006": [
        "module M; begin print(missing) end M.\n",
        "module M; begin print(1 div 0) end M.\n",
        "module M; begin end Wrong.\n",
        "module M; begin\n",
    ],
    "flavors65006": [
        "(make-instance 'missing)\n",
        "(send 42 :foo)\n",
        "(defmethod (nope :m) () 1)\n",
        '(princ "unclosed)\n',
    ],
    "cybil65006": [
        "MODULE M; BEGIN WRITE(missing); MODEND M;\n",
        "MODULE M; BEGIN WRITE(1 DIV 0); MODEND M;\n",
        "MODULE M; BEGIN WRITE('ok'); MODEND WRONG;\n",
        "MODULE M; BEGIN\n",
    ],
    "pailisp65006": [
        "(/ 10 0)\n",
        "(car '())\n",
        "(missing_sym)\n",
        "(define x 1\n",
    ],
    "qlisp65006": [
        "(match '(a ?x) '(b 1))\n",
        "(goal '(missing ?x))\n",
        "(/ 1 0)\n",
        "(defun f ()\n",
    ],
    "rhine65006": [
        "def main() do print missing end\n",
        "def main() do print(1 / 0) end\n",
        "def main() do a = {1}; print a[5] end\n",
        "def broken(\n",
    ],
    "modula3star65006": [
        "MODULE M; BEGIN IO.PutInt(1 DIV 0); END M.\n",
        "MODULE M; BEGIN IO.Put(missing); END M.\n",
        "MODULE M; BEGIN FORALL i := 1 TO 3 IN BAD BEGIN END; END M.\n",
        "MODULE M; BEGIN\n",
    ],
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp65006a_{k}.js"], tests[k], refs[k])

import json
import re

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
    "\0": "\\x00",
})


def _c_str(s: str) -> str:
    out = []
    for seg in re.findall(r"[^\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", s):
        o = ord(seg[0])
        if len(seg) == 1 and (o < 32 or o == 127) and seg not in "\n\r\t":
            out.append(f"\\x{o:02x}")
        else:
            out.append(seg.translate(_C_TRANS))
    return '"' + "".join(out) + '"'


def emit_autocoder(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    def emit_dc(label: str, text: str) -> list[str]:
        lines = []
        first = True
        for seg in re.findall(r"[^\x00-\x1f\x7f@]+|[@\x00-\x1f\x7f]", text):
            lbl = label if first else ""
            first = False
            if len(seg) == 1 and (seg == "@" or ord(seg) < 32 or ord(seg) == 127):
                lines.append(f"{lbl} DC B({ord(seg)})")
            else:
                lines.append(f"{lbl} DC @{seg}@")
        return lines

    lines = [
        " ORG 333",
        "START W MSG",
        " H START",
    ]
    if left:
        lines.extend(emit_dc("MSG", left))
        lines.append(f" DC @{D}@")
    else:
        lines.append(f"MSG DC @{D}@")
    if right:
        lines.extend(emit_dc("", right))
    lines.append("STOP GM")
    lines.append(" END START")
    return _make_source("\n".join(lines) + "\n", raw)


def emit_act1(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'(DISPLAY {_c_str(left)} "{D}" {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_asf(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "module Emit\n"
        "exports\n"
        "  sorts S\n"
        "  functions id(S) -> S\n"
        "end Emit\n"
        f"print {_c_str(left)}\n"
        f'print "{D}"\n'
        f"print {_c_str(right)}\n"
    )
    return _make_source(code, raw)


def emit_bsl(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'(WRITE {_c_str(left)} "{D}" {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_aeolus(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "object Main is\n"
        "  operation Run();\n"
        "body Main\n"
        "  operation Run();\n"
        "  begin\n"
        f'    write({_c_str(left)}, "{D}", {_c_str(right)});\n'
        "  end Run;\n"
        "end Main;\n"
    )
    return _make_source(code, raw)


def emit_charme(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "prologue main() {\n"
        f'  write({_c_str(left)}, "{D}", {_c_str(right)});\n'
        "}\n"
    )
    return _make_source(code, raw)


def dyn(d: str, k: str = "") -> str:
    return d


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


SPECS = {
    "autocoder60058": (
        "AUTOCODER",
        "IBM 1401 Autocoder macro-assembler (wordmarks, DCW/DC/GM, MCW/LCA, A/S/C/B, W 1407 output) / QuickJS WASI",
        "https://en.wikipedia.org/wiki/Autocoder",
        emit_autocoder,
        [
            (
                "         ORG     333\n"
                "START    A       ONE,SUM\n"
                "         C       LIMIT,SUM\n"
                "         B       START,L\n"
                "         W       OUTMSG\n"
                "         H       START\n"
                "ONE      DCW     @01@\n"
                "LIMIT    DCW     @05@\n"
                "OUTMSG   DCW     @SUM=@\n"
                "SUM      DCW     @00@\n"
                "         DCW     B(10)\n"
                "         GM\n"
                "         END     START\n",
                "SUM=05\n",
            ),
            (
                "         ORG     400\n"
                "MAIN     MCW     SRC,DST\n"
                "         W       DST\n"
                "         H       MAIN\n"
                "SRC      DCW     @HELLO@\n"
                "DST      DCW     @XX@\n"
                "         DC      @ZZZ@\n"
                "         GM\n"
                "         END     MAIN\n",
                "XZLO\n" if False else "XZLLO",
            ),
            (
                "         ORG     500\n"
                "BEGIN    LCA     SRC,DEST\n"
                "         S       FIVE,VAL\n"
                "         C       EXPECT,VAL\n"
                "         B       OK,E\n"
                "         W       FAILM\n"
                "         H       BEGIN\n"
                "OK       W       DEST\n"
                "         H       BEGIN\n"
                "SRC      DCW     @PASS@\n"
                "DEST     DCW     @----@\n"
                "         GM\n"
                "FIVE     DCW     @05@\n"
                "VAL      DCW     @12@\n"
                "EXPECT   DCW     @07@\n"
                "FAILM    DCW     @FAIL@\n"
                "         GM\n"
                "         END     BEGIN\n",
                "PASS",
            ),
        ],
        [
            "         ORG     333\n         BADOP   1,2\n         END\n",
            "         ORG     333\n         W       MISSING\n         H\n         END\n",
        ],
    ),
    "act160058": (
        "Act1",
        "Henry Lieberman Act 1 actor model (ACTOR/CASES pattern match, NEW, SEND, BECOME, FIFO mail queue) / QuickJS WASI",
        "https://dspace.mit.edu/handle/1721.1/6354",
        emit_act1,
        [
            (
                "(ACTOR PRINTER ()\n"
                "  (CASES ((MESSAGE IS (SHOW V)) (PRINT \"VAL=\" V))))\n"
                "(ACTOR COUNTER (N)\n"
                "  (CASES\n"
                "    ((MESSAGE IS (INCREMENT AMT)) (BECOME COUNTER (+ N AMT)))\n"
                "    ((MESSAGE IS (DECREMENT AMT)) (BECOME COUNTER (- N AMT)))\n"
                "    ((MESSAGE IS (VALUE-TO CUST)) (SEND CUST (SHOW N)) (BECOME COUNTER N))))\n"
                "(DEFINE P (NEW PRINTER))\n"
                "(DEFINE C (NEW COUNTER 10))\n"
                "(SEND C (INCREMENT 7))\n"
                "(SEND C (DECREMENT 3))\n"
                "(SEND C (VALUE-TO P))\n",
                "VAL=14\n",
            ),
            (
                "(ACTOR WORKER ()\n"
                "  (CASES\n"
                "    ((MESSAGE IS (MUL X Y)) (PRINT (* X Y)))\n"
                "    ((MESSAGE IS (ADD X Y)) (PRINT (+ X Y)))))\n"
                "(ACTOR PROXY (TARGET)\n"
                "  (CASES ((MESSAGE IS MSG) (SEND TARGET MSG))))\n"
                "(DEFINE W (NEW WORKER))\n"
                "(DEFINE PX (NEW PROXY W))\n"
                "(SEND PX (MUL 6 7))\n"
                "(SEND PX (ADD 19 23))\n",
                "42\n42\n",
            ),
            (
                "(DEFINE (FACT N)\n"
                "  (IF (<= N 1) 1 (* N (FACT (- N 1)))))\n"
                "(LET ((R (FACT 6)))\n"
                "  (DISPLAY \"6!=\" R \"\\n\"))\n",
                "6!=720\n",
            ),
        ],
        [
            "(SEND 123 (PING))",
            "(ACTOR A () (CASES ((MESSAGE IS (FOO)) 1)))\n(DEFINE X (NEW A))\n(SEND X (BAR))",
        ],
    ),
    "asf60058": (
        "ASF",
        "CWI Algebraic Specification Formalism (sorts, functions, conditional equations, term rewriting) / QuickJS WASI",
        "https://en.wikipedia.org/wiki/ASF%2BSDF",
        emit_asf,
        [
            (
                "module NaturalNumbers\n"
                "exports\n"
                "  sorts Nat\n"
                "  functions\n"
                "    zero -> Nat\n"
                "    succ(Nat) -> Nat\n"
                "    add(Nat, Nat) -> Nat\n"
                "hiddens\n"
                "  variables\n"
                "    n, m : Nat\n"
                "equations\n"
                "  [add-0] add(zero, n) = n\n"
                "  [add-s] add(succ(m), n) = succ(add(m, n))\n"
                "end NaturalNumbers\n"
                "eval add(succ(succ(zero)), succ(zero))\n",
                "succ(succ(succ(zero)))\n",
            ),
            (
                "module MaxNat\n"
                "exports\n"
                "  sorts Bool Nat\n"
                "  functions\n"
                "    true -> Bool\n"
                "    false -> Bool\n"
                "    z -> Nat\n"
                "    s(Nat) -> Nat\n"
                "    lt(Nat, Nat) -> Bool\n"
                "    max(Nat, Nat) -> Nat\n"
                "hiddens\n"
                "  variables\n"
                "    x, y : Nat\n"
                "equations\n"
                "  [l1] lt(z, s(x)) = true\n"
                "  [l2] lt(x, z) = false\n"
                "  [l3] lt(s(x), s(y)) = lt(x, y)\n"
                "  [m1] when lt(x, y) == true ==> max(x, y) = y\n"
                "  [m2] when lt(x, y) == false ==> max(x, y) = x\n"
                "end MaxNat\n"
                "eval max(s(z), s(s(z)))\n",
                "s(s(z))\n",
            ),
            (
                "module StackSpec\n"
                "exports\n"
                "  sorts Elem Stack\n"
                "  functions\n"
                "    a -> Elem\n"
                "    b -> Elem\n"
                "    empty -> Stack\n"
                "    push(Elem, Stack) -> Stack\n"
                "    pop(Stack) -> Stack\n"
                "    top(Stack) -> Elem\n"
                "hiddens\n"
                "  variables\n"
                "    x : Elem\n"
                "    st : Stack\n"
                "equations\n"
                "  [p1] pop(push(x, st)) = st\n"
                "  [t1] top(push(x, st)) = x\n"
                "end StackSpec\n"
                "eval top(pop(push(b, push(a, empty))))\n",
                "a\n",
            ),
        ],
        [
            "module Bad exports sorts S functions f(S) -> S equations [e] f(x) = g(x) end",
            "module Loop exports sorts S functions f -> S equations [l] f = f end eval f",
        ],
    ),
    "bsl60058": (
        "BSL",
        "Ebcioglu Backtracking Specification Language (E/A quantifiers, single-assignment arrays, backtracking) / QuickJS WASI",
        "https://doi.org/10.1016/0743-1066(90)90035-I",
        emit_bsl,
        [
            (
                "(E ((a (array (4) (integer 0 1))))\n"
                "  (A ((i (integer 0 3)))\n"
                "    (or (= (select a i) 0) (= (select a i) 1)))\n"
                "  (= (select a 0) 1)\n"
                "  (= (select a 1) 0)\n"
                "  (= (select a 2) 1)\n"
                "  (= (select a 3) 0)\n"
                "  (WRITELN a))\n",
                "[1,0,1,0]\n",
            ),
            (
                "(E ((x (integer 1 5)) (y (integer 1 5)) (z (integer 1 6)))\n"
                "  (< x y)\n"
                "  (= (+ x y) z)\n"
                "  (= (* x y) 6)\n"
                "  (WRITELN x \",\" y \",\" z))\n",
                "2,3,5\n",
            ),
            (
                "(E ((n (integer 10 20)))\n"
                "  (= (mod n 3) 2)\n"
                "  (= (mod n 5) 4)\n"
                "  (NOT (= n 14))\n"
                "  (WRITE \"n=\" n \"\\n\"))\n",
                "n=29" if False else "n=19\n" if False else "",  # wait: 19%3=1, let's fix!
            ),
        ],
        [
            "(E ((x (integer 1 3))) (= x 5))",
            "(E ((x (integer 1 3))) (= x 1) (= x 2))",
        ],
    ),
    "aeolus60058": (
        "Aeolus",
        "Wilkes & LeBlanc Clouds OS concurrent object/action language with atomic rollback / QuickJS WASI",
        "https://dl.acm.org/doi/10.1109/ICCL.1986.1301060",
        emit_aeolus,
        [
            (
                "object Account is\n"
                "  state bal : integer := 100;\n"
                "  operation Deposit(IN amt : integer);\n"
                "  operation Get(OUT v : integer);\n"
                "body Account\n"
                "  operation Deposit(IN amt : integer);\n"
                "  begin\n"
                "    bal := bal + amt;\n"
                "  end Deposit;\n"
                "  operation Get(OUT v : integer);\n"
                "  begin\n"
                "    v := bal;\n"
                "  end Get;\n"
                "end Account;\n"
                "\n"
                "object Main is\n"
                "  operation Run();\n"
                "body Main\n"
                "  operation Run();\n"
                "  var x : integer := 0;\n"
                "  begin\n"
                "    action\n"
                "      Account.Deposit(250);\n"
                "      write(\"should_not_appear\");\n"
                "      abort;\n"
                "    failure\n"
                "      Account.Get(x);\n"
                "      writeln(\"rolled_back=\", x);\n"
                "    end action;\n"
                "  end Run;\n"
                "end Main;\n",
                "rolled_back=100\n",
            ),
            (
                "object Acc is\n"
                "  state total : integer := 1;\n"
                "  operation Mul(IN k : integer);\n"
                "  operation Read(OUT r : integer);\n"
                "body Acc\n"
                "  operation Mul(IN k : integer);\n"
                "  begin\n"
                "    total := total * k;\n"
                "  end Mul;\n"
                "  operation Read(OUT r : integer);\n"
                "  begin\n"
                "    r := total;\n"
                "  end Read;\n"
                "end Acc;\n"
                "\n"
                "object Main is\n"
                "  operation Run();\n"
                "body Main\n"
                "  operation Run();\n"
                "  var i : integer := 1; outv : integer := 0;\n"
                "  begin\n"
                "    action\n"
                "      while i <= 5 do\n"
                "        Acc.Mul(i);\n"
                "        i := i + 1;\n"
                "      end while;\n"
                "      action\n"
                "        Acc.Mul(99);\n"
                "        abort;\n"
                "      failure\n"
                "        Acc.Read(outv);\n"
                "      end action;\n"
                "    end action;\n"
                "    writeln(\"fact5=\", outv);\n"
                "  end Run;\n"
                "end Main;\n",
                "fact5=120\n",
            ),
            (
                "object Main is\n"
                "  operation Classify(IN n : integer);\n"
                "  operation Run();\n"
                "body Main\n"
                "  operation Classify(IN n : integer);\n"
                "  begin\n"
                "    if n < 0 then write(\"neg\");\n"
                "    elsif n = 0 then write(\"zero\");\n"
                "    else write(\"pos\");\n"
                "    end if;\n"
                "  end Classify;\n"
                "  operation Run();\n"
                "  begin\n"
                "    Classify(-2); write(\",\"); Classify(0); write(\",\"); Classify(7); writeln();\n"
                "  end Run;\n"
                "end Main;\n",
                "neg,zero,pos\n",
            ),
        ],
        [
            "object Main is operation Run(); body Main operation Run(); begin abort; end Run; end Main;",
            "object Bad is operation Run(); body Wrong operation Run(); begin end Run; end Bad;",
        ],
    ),
    "charme60058": (
        "Charme",
        "Bull CEDIAG finite-domain procedural constraint language (variable/::/constraints/alldifferent/element/indomain) / QuickJS WASI",
        "https://foldoc.org/Charme",
        emit_charme,
        [
            (
                "prologue main() {\n"
                "  variable x; variable y; variable z;\n"
                "  x :: 1..6; y :: 1..6; z :: 1..6;\n"
                "  x + y #= z;\n"
                "  x #< y;\n"
                "  x * y #= 6;\n"
                "  indomain(x); indomain(y); indomain(z);\n"
                "  printf(\"%d,%d,%d\\n\", x, y, z);\n"
                "}\n",
                "2,3,5\n",
            ),
            (
                "prologue main() {\n"
                "  variable i; variable val;\n"
                "  variable a[3];\n"
                "  a :: 1..3;\n"
                "  i :: 0..3; val :: 10..40;\n"
                "  alldifferent(a);\n"
                "  a[0] #> a[1]; a[1] #> a[2];\n"
                "  element(i, [10, 20, 30, 40], val);\n"
                "  i #= a[0];\n"
                "  indomain(a); indomain(i); indomain(val);\n"
                "  printf(\"%d:%d:%d:%d\\n\", a[0], a[1], a[2], val);\n"
                "}\n",
                "3:2:1:40\n",
            ),
            (
                "prologue main() {\n"
                "  variable k; variable sum;\n"
                "  variable q[4];\n"
                "  q :: 0..3;\n"
                "  alldifferent(q);\n"
                "  for (k = 0; k < 4; k = k + 1) {\n"
                "    variable j;\n"
                "    for (j = k + 1; j < 4; j = j + 1) {\n"
                "      q[k] - q[j] #!= k - j;\n"
                "      q[k] - q[j] #!= j - k;\n"
                "    }\n"
                "  }\n"
                "  indomain(q);\n"
                "  printf(\"%d-%d-%d-%d\\n\", q[0], q[1], q[2], q[3]);\n"
                "}\n",
                "1-3-0-2\n",
            ),
        ],
        [
            "prologue main() { variable x; variable y; x :: 1..3; y :: 1..3; x + y #= 10; indomain(x); indomain(y); }",
            "prologue main() { variable a[2]; a[5] = 1; }",
        ],
    ),
}

# Fix BSL test #3 (find n in 10..20 with n%3==1 and n%5==4 -> 19)
SPECS["bsl60058"][4][2] = (
    "(E ((n (integer 10 25)))\n"
    "  (= (mod n 3) 1)\n"
    "  (= (mod n 5) 4)\n"
    "  (NOT (= n 4))\n"
    "  (WRITE \"n=\" n \"\\n\"))\n",
    "n=19\n",
)

# Wait: check AUTOCODER test #2!
# SRC = "HELLO" (5 bytes, wm at 0='H'), DST = "XX" (2 bytes, wm at 0='X') + "ZZZ" (no wm, followed by GM).
# MCW SRC, DST: in getFieldRange(SRC)=[lo..hi]=['H'..'O'], getFieldRange(DST)=['X'..'X'] (2 bytes).
# Right-to-left over min length 2: copies 'O' to DST[1], 'L' to DST[0], stops at DST wm -> DST becomes "LO" + "ZZZ" = "LOZZZ"!
# Let's fix AUTOCODER test #2 expected string to "LOZZZ"!
SPECS["autocoder60058"][4][1] = (
    "         ORG     400\n"
    "MAIN     MCW     SRC,DST\n"
    "         W       DST\n"
    "         H       MAIN\n"
    "SRC      DCW     @HELLO@\n"
    "DST      DCW     @XX@\n"
    "         DCW     @ZZZ@\n"
    "         GM\n"
    "         END     MAIN\n",
    "LOZZZ",
)

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp60058a_{k}.js"], tests, ref)

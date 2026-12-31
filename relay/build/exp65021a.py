"""Build module for M4 Queue Expansion Wave 650 Lane 21 (part21.csv)."""
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "elan65021": [
        "Elan",
        "ALGOL-family packet and stepwise refinement language / CPython WASI",
    ],
    "zil65021": [
        "ZIL",
        "Infocom angle-bracket MDL adventure language / CPython WASI",
    ],
    "michelson65021": [
        "michelson",
        "Tezos statically-typed stack smart contract VM / CPython WASI",
    ],
    "cito65021": [
        "Ć",
        "Portable static OOP library language (Cito) / CPython WASI",
    ],
    "cgol65021": [
        "CGOL",
        "Vaughan Pratt top-down operator precedence ALGOL-Lisp / CPython WASI",
    ],
    "oaklisp65021": [
        "Oaklisp",
        "Object-oriented Scheme with first-class types and add-method / CPython WASI",
    ],
    "loglisp65021": [
        "LOGLISP",
        "Robinson-Sibert Horn-clause logic and LISP hybrid / CPython WASI",
    ],
    "agsscript65021": [
        "Adventure Game Studio Script",
        "C-style game scripting with managed Strings, structs and Display / CPython WASI",
    ],
}

refs = {
    "elan65021": "rosettacode.org/wiki/Category:Elan",
    "zil65021": "archive.org/details/Learning_ZIL_Steven_Eric_Meretzky_1989",
    "michelson65021": "pldb.io/concepts/michelson.html",
    "cito65021": "github.com/pfusik/cito",
    "cgol65021": "pldb.io/concepts/cgol.html",
    "oaklisp65021": "pldb.io/concepts/oaklisp.html",
    "loglisp65021": "pldb.io/concepts/loglisp.html",
    "agsscript65021": "pldb.io/concepts/ags-script.html",
}

tests = {
    "elan65021": [
        (
            "PROC main :\n"
            "  compute sum;\n"
            "  putline(s).\n"
            "compute sum:\n"
            "  INT VAR s :: 0;\n"
            "  INT VAR i;\n"
            "  FOR i FROM 1 UPTO 5 REP s := s + i ENDREP\n"
            "ENDPROC\n",
            "15\n",
        ),
        (
            "INT VAR n :: 7;\n"
            "IF n > 5 THEN put(\"HI\") ELSE put(\"LO\") FI;\n",
            "HI",
        ),
        (
            "INT VAR k :: 3;\n"
            "REP put(k); k := k - 1 UNTIL k = 0 ENDREP;\n",
            "321",
        ),
    ],
    "zil65021": [
        (
            "<ROUTINE FACT (N \"AUX\" (ACC 1))\n"
            "  <REPEAT ()\n"
            "    <COND (<L? .N 2> <RETURN .ACC>)>\n"
            "    <SET ACC <* .ACC .N>>\n"
            "    <SET N <- .N 1>>>>\n"
            "<ROUTINE MAIN ()\n"
            "  <TELL \"6!=\" N <FACT 6> CR>>\n",
            "6!=720\n",
        ),
        (
            "<SETG SCORE 42>\n"
            "<ROUTINE MAIN ()\n"
            "  <COND (<G? ,SCORE 40> <TELL \"WIN\">)\n"
            "        (T <TELL \"LOSE\">)>>\n",
            "WIN",
        ),
        (
            "<ROUTINE MAIN ()\n"
            "  <PRINTC 65>\n"
            "  <PRINTC 66>>\n",
            "AB",
        ),
    ],
    "michelson65021": [
        (
            "parameter int;\n"
            "storage int;\n"
            "code {\n"
            "  DROP;\n"
            "  PUSH int 6;\n"
            "  PUSH int 7;\n"
            "  MUL;\n"
            "  NIL operation;\n"
            "  PAIR\n"
            "};\n",
            "42",
        ),
        (
            "parameter string;\n"
            "storage string;\n"
            "code {\n"
            "  DROP;\n"
            '  PUSH string "!";\n'
            '  PUSH string "hi";\n'
            "  PAIR;\n"
            "  CONCAT;\n"
            "  NIL operation;\n"
            "  PAIR\n"
            "};\n",
            "hi!",
        ),
        (
            "parameter int;\n"
            "storage int;\n"
            "code {\n"
            "  DROP;\n"
            "  PUSH int 5;\n"
            "  PUSH int 0;\n"
            "  SWAP;\n"
            "  DUP; PUSH int 0; SWAP; COMPARE; GT;\n"
            "  LOOP {\n"
            "    DUP; DIP { ADD };\n"
            "    PUSH int 1; SWAP; SUB;\n"
            "    DUP; PUSH int 0; SWAP; COMPARE; GT\n"
            "  };\n"
            "  DROP;\n"
            "  NIL operation;\n"
            "  PAIR\n"
            "};\n",
            "15",
        ),
    ],
    "cito65021": [
        (
            "public class Math {\n"
            "  public static int Fib(int n) {\n"
            "    if (n <= 1) return n;\n"
            "    return Fib(n - 1) + Fib(n - 2);\n"
            "  }\n"
            "  public static void Main() {\n"
            "    Console.Write(Fib(8));\n"
            "  }\n"
            "}\n",
            "21",
        ),
        (
            "public class Loop {\n"
            "  public static void Main() {\n"
            '    string s = "ci";\n'
            "    for (int i = 0; i < 3; i++) {\n"
            '      s += "!";\n'
            "    }\n"
            "    Console.WriteLine(s);\n"
            "  }\n"
            "}\n",
            "ci!!!\n",
        ),
        (
            "public class Consts {\n"
            "  public const int K = 10;\n"
            "  public static void Main() {\n"
            "    Console.Write(K * 4 + 2);\n"
            "  }\n"
            "}\n",
            "42",
        ),
    ],
    "cgol65021": [
        (
            "define fact(n) := if n < 2 then 1 else n * fact(n - 1);\n"
            "princ(fact(5))\n",
            "120",
        ),
        (
            "let s := 0 in (\n"
            "  for i in 1 to 4 do s := s + i * i;\n"
            "  print(s)\n"
            ")\n",
            "30\n",
        ),
        (
            "% compute power %\n"
            "princ(2 ** 3 + 1)\n",
            "9",
        ),
    ],
    "oaklisp65021": [
        (
            "(define <acc> (make type '(bal) (list object)))\n"
            "(define deposit (make operation))\n"
            "(add-method (deposit (<acc> bal) self n)\n"
            "  (set! bal (+ bal n))\n"
            "  bal)\n"
            "(define a (make <acc> 100))\n"
            "(display (deposit a 50))\n",
            "150",
        ),
        (
            "(define speak (make operation))\n"
            "(define <dog> (make type '() (list object)))\n"
            "(define <pup> (make type '() (list <dog>)))\n"
            '(add-method (speak (<dog>) self) "woof")\n'
            "(define p (make <pup>))\n"
            "(display (speak p))\n",
            "woof",
        ),
        (
            "(let ((x 6) (y 7))\n"
            "  (display (* x y))\n"
            "  (newline))\n",
            "42\n",
        ),
    ],
    "loglisp65021": [
        (
            "(assert (edge 1 2))\n"
            "(assert (edge 2 3))\n"
            "(assert (edge 3 4))\n"
            "(assert (path ?x ?y) :- (edge ?x ?y))\n"
            "(assert (path ?x ?z) :- (edge ?x ?y) (path ?y ?z))\n"
            "(princ (length (all ?d (path 1 ?d))))\n",
            "3",
        ),
        (
            "(assert (likes alice tea))\n"
            "(assert (likes bob coffee))\n"
            "(princ (any ?who (likes ?who coffee)))\n",
            "bob",
        ),
        (
            "(defun sq (x) (* x x))\n"
            "(princ (sq 9))\n"
            "(terpri)\n",
            "81\n",
        ),
    ],
    "agsscript65021": [
        (
            "struct Hero { int hp; int lvl; };\n"
            "function game_start() {\n"
            "  Hero h;\n"
            "  h.hp = 50;\n"
            "  h.lvl = 3;\n"
            '  Display("HP=%d,LVL=%d", h.hp, h.lvl);\n'
            "}\n",
            "HP=50,LVL=3",
        ),
        (
            "function game_start() {\n"
            '  String s = "AGS";\n'
            '  s = s.Append("!");\n'
            '  Display("%s:%d", s, s.Length);\n'
            "}\n",
            "AGS!:4",
        ),
        (
            "enum Mode { OFF = 0, ON = 42 };\n"
            "function game_start() {\n"
            "  if (ON > OFF) {\n"
            '    Display("%d", ON);\n'
            "  }\n"
            "}\n",
            "42",
        ),
    ],
}

bad = {
    "elan65021": ["PROC bad : put(x) ENDPROC", "INT VAR := 5;"],
    "zil65021": ["<ROUTINE MAIN () <TELL ,MISSING>>", "<ROUTINE BROKEN ()"],
    "michelson65021": ["parameter int; storage int; code { DROP; PUSH int 1; NIL operation; };", "parameter badtype;"],
    "cito65021": ["public class A { public static void Main() { int x = 1 / 0; } }", "public class B {"],
    "cgol65021": ["let x := 1 in y", "if 1 then"],
    "oaklisp65021": ["(define a (make <missing>))", "(display missing_var)"],
    "loglisp65021": ["(princ missing_sym)", "(assert (bad ?x"],
    "agsscript65021": ["function game_start() { int x = 1 / 0; }", "function broken() {"],
}


def _c_escape(s):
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def _split_dq_char(s, fn_name):
    items = []
    for part in re.split(r"([\x00-\x1f\x7f]+)", s):
        if not part:
            continue
        if ord(part[0]) < 32 or ord(part[0]) == 127:
            for c in part:
                items.append(f"{fn_name}({ord(c)})")
        else:
            items.append('"' + part.replace('"', '""') + '"')
    return items


def _check_raw(raw):
    if not isinstance(raw, str) or not raw.isascii() or raw.count(D) != 1:
        raise ValueError("raw must be ASCII containing __INSERT_TABLE__ exactly once")
    return raw.split(D)


def _wrap_source(raw, rendered):
    assert rendered.count(D) == 1 and rendered.isascii()
    t = Source(rendered)
    t.raw = raw
    return t


def _emit_elan(raw):
    left, right = _check_raw(raw)
    items = _split_dq_char(left, "char") + [f'"{D}"'] + _split_dq_char(right, "char")
    lines = ["put(" + ",".join(items[i : i + 120]) + ");" for i in range(0, len(items), 120)]
    return _wrap_source(raw, "\n".join(lines) + "\n")


def _emit_zil(raw):
    left, right = _check_raw(raw)
    prog = f'<ROUTINE MAIN () <TELL "{_c_escape(left)}" "{D}" "{_c_escape(right)}">>\n'
    return _wrap_source(raw, prog)


def _emit_michelson(raw):
    left, right = _check_raw(raw)
    prog = (
        "parameter unit;\n"
        "storage string;\n"
        "code {\n"
        "  DROP;\n"
        f'  PUSH string "{D}";\n'
        f'  PUSH string "{_c_escape(left)}";\n'
        "  PAIR;\n"
        "  CONCAT;\n"
        f'  PUSH string "{_c_escape(right)}";\n'
        "  SWAP;\n"
        "  PAIR;\n"
        "  CONCAT;\n"
        "  NIL operation;\n"
        "  PAIR\n"
        "};\n"
    )
    return _wrap_source(raw, prog)


def _emit_cito(raw):
    left, right = _check_raw(raw)
    prog = (
        "public class Relay {\n"
        "  public static void Main() {\n"
        f'    Console.Write("{_c_escape(left)}" + "{D}" + "{_c_escape(right)}");\n'
        "  }\n"
        "}\n"
    )
    return _wrap_source(raw, prog)


def _emit_cgol(raw):
    left, right = _check_raw(raw)
    prog = f'princ("{_c_escape(left)}"); princ("{D}"); princ("{_c_escape(right)}")\n'
    return _wrap_source(raw, prog)


def _emit_oaklisp(raw):
    left, right = _check_raw(raw)
    prog = f'(display (string-append "{_c_escape(left)}" "{D}" "{_c_escape(right)}"))\n'
    return _wrap_source(raw, prog)


def _emit_loglisp(raw):
    left, right = _check_raw(raw)
    prog = f'(princ "{_c_escape(left)}")\n(princ "{D}")\n(princ "{_c_escape(right)}")\n'
    return _wrap_source(raw, prog)


def _emit_ags(raw):
    left, right = _check_raw(raw)
    prog = (
        "function game_start() {\n"
        f'  Display("%s", "{_c_escape(left)}" + "{D}" + "{_c_escape(right)}");\n'
        "}\n"
    )
    return _wrap_source(raw, prog)


wrap = {
    "elan65021": _emit_elan,
    "zil65021": _emit_zil,
    "michelson65021": _emit_michelson,
    "cito65021": _emit_cito,
    "cgol65021": _emit_cgol,
    "oaklisp65021": _emit_oaklisp,
    "loglisp65021": _emit_loglisp,
    "agsscript65021": _emit_ags,
}


def dyn(d, k=None):
    return d


def _unique_tag(t):
    for cand in ("@TBL@", "~TBL~", "!TBL!", "^TBL^"):
        if cand not in t:
            return cand
    i = 0
    while True:
        cand = f"@T{i}@"
        if cand not in t:
            return cand
        i += 1


def py_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("py_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"d='{D}'\nprint({body!r}.replace({tag!r},d),end='')\n"


def _js_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def js_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("js_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"const d='{D}';std.out.puts('{_js_sq(body)}'.split('{tag}').join(d));\n"


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp65021a.py", k], tests[k], refs[k])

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


def emit_mixal(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "        ORIG    1000\n"
        "START   OUT     MSG1(19)\n"
        "        OUT     MSGD(19)\n"
        "        OUT     MSG2(19)\n"
        "        HLT\n"
        f"MSG1    STR     {_c_str(left)}\n"
        f'MSGD    STR     "{D}"\n'
        f"MSG2    STR     {_c_str(right)}\n"
        "        END     START\n"
    )
    return _make_source(code, raw)


def emit_paf(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f'10 IMPRIMER {_c_str(left)} "{D}" {_c_str(right)}\n'
        "20 FIN\n"
    )
    return _make_source(code, raw)


def emit_local(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'print({_c_str(left)}, "{D}", {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_qute(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'(display {_c_str(left)} "{D}" {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_odl(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "interface Emit { attribute String val; }\n"
        f'print({_c_str(left)}, "{D}", {_c_str(right)});\n'
    )
    return _make_source(code, raw)


def emit_poppl(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "#lang pop-pl\n"
        "initially\n"
        f"  emit {_c_str(left)}\n"
        f'  emit "{D}"\n'
        f"  emit {_c_str(right)}\n"
    )
    return _make_source(code, raw)


def emit_netlinxerb(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    def nl_parts(s: str) -> list[str]:
        items = []
        for seg in re.findall(r"[^\x00-\x1f\x7f'\"]+|[\x00-\x1f\x7f'\"]", s):
            if len(seg) == 1 and (seg in "'\"" or ord(seg) < 32 or ord(seg) == 127):
                items.append(str(ord(seg)))
            else:
                seg = seg.replace("<%", "<', '%")
                items.append("'" + seg + "'")
        return items

    parts = nl_parts(left) + [f"'{D}'"] + nl_parts(right)
    code = f'DEFINE_START\n{{\n  SEND_STRING 0, "{",".join(parts)}";\n}}\n'
    return _make_source(code, raw)


def emit_regex(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'print({_c_str(left)}, "{D}", {_c_str(right)});\n'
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
    "mixal62020": (
        "MIXAL",
        "Donald Knuth MIX 1009 assembly language (ORIG, EQU, CON, ALF, rA/rX/rI1..rI6, OUT unit 18/19, HLT) / QuickJS WASI",
        "https://en.wikipedia.org/wiki/MIX_(abstract_machine)",
        emit_mixal,
        [
            (
                "        ORIG    3000\n"
                "START   ENTA    0\n"
                "        ENT1    5\n"
                "LOOP    ADD     ONE\n"
                "        DEC1    1\n"
                "        J1P     LOOP\n"
                "        CMPA    FIVE\n"
                "        JNE     BAD\n"
                "        OUT     OKMSG(18)\n"
                "        HLT\n"
                "BAD     OUT     ERRMSG(18)\n"
                "        HLT\n"
                "ONE     CON     1\n"
                "FIVE    CON     5\n"
                "OKMSG   ALF     \"SUM=5\"\n"
                "        ORIG    3100\n"
                "ERRMSG  ALF     \"FAIL \"\n"
                "        END     START\n",
                "SUM=5\n",
            ),
            (
                "        ORIG    1000\n"
                "MAIN    LDA     A\n"
                "        MUL     B\n"
                "        STX     RES\n"
                "        LDA     RES\n"
                "        CMPA    EXPECT\n"
                "        JE      PASS\n"
                "        HLT\n"
                "PASS    OUT     LINE(18)\n"
                "        HLT\n"
                "A       CON     6\n"
                "B       CON     7\n"
                "EXPECT  CON     42\n"
                "RES     CON     0\n"
                "LINE    ALF     \"MIX42\"\n"
                "        END     MAIN\n",
                "MIX42\n",
            ),
            (
                "        ORIG    2000\n"
                "GO      ENTA    12\n"
                "        SUB     FOUR\n"
                "        CHAR\n"
                "        STA     BUF\n"
                "        STX     BUF+1\n"
                "        OUT     BUF(18)\n"
                "        HLT\n"
                "FOUR    CON     4\n"
                "BUF     CON     0\n"
                "        CON     0\n"
                "        END     GO\n",
                "0000000008\n",
            ),
        ],
        [
            "        ORIG    1000\n        BOGUS   1\n        HLT\n        END     1000\n",
            "        ORIG    1000\n        LDA     MISSING\n        HLT\n        END     1000\n",
        ],
    ),
    "paf62020": (
        "PAF",
        "Dmitri Starynkevitch 1957 Programmation Automatique des Formules (CAB 500 formulas, POSER, CALCULER, SI/ALLER EN, IMPRIMER) / QuickJS WASI",
        "https://en.wikipedia.org/wiki/Programmation_Automatique_des_Formules",
        emit_paf,
        [
            (
                "D=B2-4AC\n"
                "X=(-B+VD)/2A\n"
                "Y=(-B-VD)/2A\n"
                "10 POSER A=1\n"
                "20 POSER B=-5\n"
                "30 POSER C=6\n"
                "40 CALCULER D\n"
                "50 SI D<0 ALLER EN 100\n"
                "60 CALCULER X,Y\n"
                "70 IMPRIMER AVEC 1 DEC RC 'R:' X Y\n"
                "80 ALLER EN 120\n"
                "100 IMPRIMER RC 'NONE'\n"
                "120 FIN\n",
                "R:3.0 2.0\n",
            ),
            (
                "S=S+I\n"
                "10 POSER S=0\n"
                "20 POSER I=1\n"
                "30 SI I>5 ALLER EN 70\n"
                "40 CALCULER S\n"
                "50 POSER I=I+1\n"
                "60 ALLER EN 30\n"
                "70 IMPRIMER RC 'SUM=' S\n"
                "80 FIN\n",
                "SUM=15\n",
            ),
            (
                "D=B2-4AC\n"
                "10 POSER A=1\n"
                "20 POSER B=2\n"
                "30 POSER C=3\n"
                "40 CALCULER D\n"
                "50 SI D<0 ALLER EN 80\n"
                "60 IMPRIMER 'SOL'\n"
                "70 ALLER EN 90\n"
                "80 IMPRIMER 'NO_REAL'\n"
                "90 FIN\n",
                "NO_REAL",
            ),
        ],
        [
            "10 CALCULER UNDEF\n20 FIN\n",
            "10 POSER X=1\n20 ALLER EN 999\n30 FIN\n",
        ],
    ),
    "local62020": (
        "local",
        "Vollmer et al. PLDI 2019 LoCal Location Calculus (letregion, letloc, packed byte buffers, case traversal) / QuickJS WASI",
        "https://recurial.com/pldi19main.pdf",
        emit_local,
        [
            (
                "data Tree = Leaf Int | Node Tree Tree\n"
                "fn sumTree(t) =\n"
                "  case t of\n"
                "    Leaf n -> n\n"
                "  | Node l r -> sumTree(l) + sumTree(r)\n"
                "letregion r in\n"
                "letloc l0 = start r in\n"
                "let t = Node @ l0 (Leaf 15) (Node (Leaf 20) (Leaf 7)) in\n"
                "println(sumTree(t))\n",
                "42\n",
            ),
            (
                "data List = Nil | Cons Int List\n"
                "fn length(xs) =\n"
                "  case xs of\n"
                "    Nil -> 0\n"
                "  | Cons h t -> 1 + length(t)\n"
                "letregion reg in\n"
                "letloc l0 = start reg in\n"
                "let xs = Cons @ l0 10 (Cons 20 (Cons 30 Nil)) in\n"
                "println(length(xs))\n",
                "3\n",
            ),
            (
                "data Pair = MkPair Int Int\n"
                "letregion r in\n"
                "letloc la = start r in\n"
                "let a = MkPair @ la 6 7 in\n"
                "letloc lb = after(Pair @ la) in\n"
                "let b = MkPair @ lb 3 4 in\n"
                "let p1 = case a of MkPair x y -> x * y in\n"
                "let p2 = case b of MkPair x y -> x + y in\n"
                "print(p1 + p2)\n",
                "49",
            ),
        ],
        [
            "data T = A Int | B Int\ncase (A 1) of A x -> x\n",
            "letloc l = start missing in print(1)\n",
        ],
    ),
    "qute62020": (
        "QUTE",
        "Sato & Sakurai 1986 functional-logic language (S-expr lambda, unification =, fresh, and/or backtracking) / QuickJS WASI",
        "https://semanticscholar.org/paper/ab3aba994b5448a0d11e05a3344e7cee6615030b",
        emit_qute,
        [
            (
                "(fresh (x y z)\n"
                "  (and (= (list 1 x 3) (list y 2 z))\n"
                "       (print x \",\" y \",\" z)))\n",
                "2,1,3\n",
            ),
            (
                "(def append\n"
                "  (lambda (xs ys zs)\n"
                "    (if (= xs nil)\n"
                "        (= ys zs)\n"
                "      (fresh (zr)\n"
                "        (and (= zs (cons (car xs) zr))\n"
                "             (append (cdr xs) ys zr))))))\n"
                "(fresh (out)\n"
                "  (and (append (list 10 20) (list 30 40) out)\n"
                "       (print out)))\n",
                "(10 20 30 40)\n",
            ),
            (
                "(fresh (a)\n"
                "  (or (and (= a 1) (= a 2))\n"
                "      (and (= a 7) (display (* a 6)))))\n",
                "42",
            ),
        ],
        [
            "(print unknown_var)",
            "(def f (lambda (x) x)) (f 1 2)",
        ],
    ),
    "odl62020": (
        "Object Definition Language",
        "ODMG Object Definition Language (interface, extends, keys, attribute, inverse relationship sync) / QuickJS WASI",
        "https://handwiki.org/wiki/Object_Definition_Language",
        emit_odl,
        [
            (
                "interface Manager {\n"
                "  keys id;\n"
                "  attribute String name;\n"
                "  relationship Set<Employee> employees inverse Employee::manager;\n"
                "}\n"
                "interface Employee {\n"
                "  keys id;\n"
                "  attribute String name;\n"
                "  relationship Manager manager inverse Manager::employees;\n"
                "}\n"
                "create Manager m1 (id: 1, name: \"Alice\");\n"
                "create Employee e1 (id: 10, name: \"Bob\");\n"
                "create Employee e2 (id: 11, name: \"Carol\");\n"
                "link e1.manager = m1;\n"
                "link e2.manager = m1;\n"
                "println(e1.manager, \"|\", m1.employees);\n",
                "Manager(1)|[Employee(10),Employee(11)]\n",
            ),
            (
                "interface Person {\n"
                "  keys pid;\n"
                "  attribute String fullName;\n"
                "}\n"
                "interface Student extends Person {\n"
                "  attribute Int credits;\n"
                "}\n"
                "create Student s1 (pid: 42, fullName: \"Ada\", credits: 30);\n"
                "println(s1.fullName, \":\", s1.credits);\n",
                "Ada:30\n",
            ),
            (
                "interface Box {\n"
                "  keys tag;\n"
                "  attribute String label;\n"
                "}\n"
                "create Box b (tag: \"k1\", label: \"ready\");\n"
                "print(b.label);\n",
                "ready",
            ),
        ],
        [
            "interface A { keys id; } create A x (id: 1); create A y (id: 1);",
            "interface B extends Missing { attribute Int x; }",
        ],
    ),
    "poppl62020": (
        "Patient-Oriented Prescription Programming Language",
        "Northwestern/Utah GPCE 2015 POP-PL clinical reactive prescription DSL (#lang pop-pl, initially, giveBolus, whenever new) / QuickJS WASI",
        "https://users.cs.northwestern.edu/~sfq833/pop-pl/",
        emit_poppl,
        [
            (
                "#lang pop-pl\n"
                "used by JessieBrownVA\n"
                "weight = 80\n"
                "initially\n"
                "  giveBolus 80 units/kg of: HEParin by: iv\n"
                "infusion:\n"
                "  whenever new aPTTResult\n"
                "    aPTTResult < 45 | giveBolus 40 units/kg of: HEParin by: iv\n"
                "    aPTTResult >= 45 and aPTTResult <= 70 | setRate 18 units/kg/hr of: HEParin by: iv\n"
                "    else | hold HEParin for: 1h\n"
                "event aPTTResult = 38\n"
                "event aPTTResult = 60\n"
                "event aPTTResult = 90\n",
                "BOLUS 6400 (80 units/kg) HEParin via iv\n"
                "BOLUS 3200 (40 units/kg) HEParin via iv\n"
                "INFUSE 1440 (18 units/kg/hr) HEParin via iv\n"
                "HOLD HEParin for 1h\n",
            ),
            (
                "#lang pop-pl\n"
                "weight = 60\n"
                "initially\n"
                "  setRate 5 mg/hr of: Insulin by: iv\n"
                "infusion:\n"
                "  whenever new glucose\n"
                "    glucose < 70 | hold Insulin for: 30m\n"
                "    else | setRate 3 mg/hr of: Insulin by: iv\n"
                "event glucose = 65\n",
                "INFUSE 5 (5 mg/hr) Insulin via iv\n"
                "HOLD Insulin for 30m\n",
            ),
            (
                "#lang pop-pl\n"
                "initially\n"
                "  emit \"RX_OK\"\n",
                "RX_OK",
            ),
        ],
        [
            "initially\n  emit \"missing lang header\"\n",
            "#lang pop-pl\ninitially\n  unknownCommand 10\n",
        ],
    ),
    "netlinxerb62020": (
        "NetLinx+ERB",
        "ERB-templated AMX NetLinx (<% %> / <%= %> Ruby template expansion + DEFINE_START/FOR/IF/SEND_STRING/ITOA) / QuickJS WASI",
        "https://pldb.io/concepts/netlinx-erb.html",
        emit_netlinxerb,
        [
            (
                "<% base = 10 %>\n"
                "DEFINE_VARIABLE\n"
                "INTEGER x = <%= base + 5 %>;\n"
                "DEFINE_START\n"
                "{\n"
                "  <% 3.times do |k| %>\n"
                "  SEND_STRING 0, \"'K<%= k %>=', ITOA(x + <%= k %>), 10\";\n"
                "  <% end %>\n"
                "}\n",
                "K0=15\nK1=16\nK2=17\n",
            ),
            (
                "<% mode = 1 %>\n"
                "DEFINE_VARIABLE\n"
                "INTEGER i;\n"
                "INTEGER acc = 0;\n"
                "DEFINE_START\n"
                "{\n"
                "  FOR (i = 1; i <= 4; i++) {\n"
                "    acc = acc + i;\n"
                "  }\n"
                "  <% if mode == 1 %>\n"
                "  SEND_STRING 0, \"'ACC=', ITOA(acc), 10\";\n"
                "  <% else %>\n"
                "  SEND_STRING 0, \"'SKIP', 10\";\n"
                "  <% end %>\n"
                "}\n",
                "ACC=10\n",
            ),
            (
                "DEFINE_START\n"
                "{\n"
                "  SEND_STRING 0, \"'A', 61, ITOA(6 * 7)\";\n"
                "}\n",
                "A=42",
            ),
        ],
        [
            "<% unclosed erb\nDEFINE_START { }",
            "DEFINE_VARIABLE INTEGER x; DEFINE_START { SEND_STRING 0, UNDEF; }",
        ],
    ),
    "regex62020": (
        "Regular Expressions",
        "Kleene/PCRE Regular Expressions (match, captures, global replace, split, print) / QuickJS WASI",
        "https://en.wikipedia.org/wiki/Regular_expression",
        emit_regex,
        [
            (
                "captures /^([a-z]+)-(\\d+)-([A-Z]+)$/ \"item-42-OK\";\n"
                "replace /(\\w+)=(\\d+)/g \"$2:$1\" \"a=1 b=2\";\n",
                "item|42|OK\n1:a 2:b\n",
            ),
            (
                "match /[a-z]+/g \"12ab34cd56\";\n"
                "split /[,;]+/ \"x,y;;z\";\n",
                "ab,cd\nx,y,z\n",
            ),
            (
                "replace /foo/i \"bar\" \"FOO_1\";\n",
                "bar_1\n",
            ),
        ],
        [
            "match /([unclosed/ \"abc\";",
            "captures /xyz/ \"abc\";",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp62020a_{k}.js"], tests, ref)

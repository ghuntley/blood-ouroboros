import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _make_source(code, raw, k):
    assert code.count(D) == 1
    assert code.isascii()
    s = Source(code)
    s.raw = raw
    s.k = k
    return s


def emit_lcf(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'WRITE {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "lcf62023")


def emit_rdf(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'WRITE {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "rdf62023")


def emit_palingol(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'print {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "palingol62023")


def emit_oot(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'put {_q(a)}, "{D}", {_q(b)} ..\n'
    return _make_source(code, raw, "oot62023")


def emit_plits(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'print({_q(a)}, "{D}", {_q(b)});\n'
    return _make_source(code, raw, "plits62023")


def emit_raise(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write({_q(a)}, "{D}", {_q(b)});\n'
    return _make_source(code, raw, "raise62023")


def emit_sassy(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'printf("%s%s%s", {_q(a)}, "{D}", {_q(b)});\n'
    return _make_source(code, raw, "sassy62023")


wrap = {
    "lcf62023": emit_lcf,
    "rdf62023": emit_rdf,
    "palingol62023": emit_palingol,
    "oot62023": emit_oot,
    "plits62023": emit_plits,
    "raise62023": emit_raise,
    "sassy62023": emit_sassy,
}


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    m = next(f"@@T{i}@@" for i in range(1000) if f"@@T{i}@@" not in s)
    tpl = s.replace(D, m, 1)
    return f"print({json.dumps(tpl)}.replace({json.dumps(m)}, {json.dumps(D)}), end='')\n"


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    m = next(f"@@T{i}@@" for i in range(1000) if f"@@T{i}@@" not in s)
    tpl = s.replace(D, m, 1)
    if tpl.endswith("\n"):
        return f"print({json.dumps(tpl[:-1])}.split({json.dumps(m)}).join({json.dumps(D)}));\n"
    return f"std.out.puts({json.dumps(tpl)}.split({json.dumps(m)}).join({json.dumps(D)}));\n"


labels = {
    "lcf62023": [
        "LCF",
        "Robin Milner PP-lambda goal-directed theorem prover with SIMPL/CASES/INDUCT / QuickJS",
    ],
    "rdf62023": [
        "Relational Data File",
        "RAND 1965 propositional triple store and INFEREX forward-chaining engine / QuickJS",
    ],
    "palingol62023": [
        "Palingol",
        "Institut Curie declarative RNA/DNA secondary structure and palindrome matcher / QuickJS",
    ],
    "oot62023": [
        "OOT",
        "Object-Oriented Turing classes, exports, inheritance and pointers / QuickJS",
    ],
    "plits62023": [
        "PLITS",
        "Feldman distributed slot-message modules with transaction keys / QuickJS",
    ],
    "raise62023": [
        "RAISE",
        "RAISE Specification Language (RSL) schemes, sets, lists, quantifiers and axioms / QuickJS",
    ],
    "sassy62023": [
        "Sassy",
        "Colorado State Single-Assignment C (SA-C) with parallel array windows and reductions / QuickJS",
    ],
}

tests = {
    "lcf62023": [
        (
            "AXIOM id_add : add(0, X) == X;\n"
            "GOAL add(0, (TT -> 42 | 99)) == 42;\n"
            "SIMPL;\nQED;\n",
            "QED\n",
        ),
        (
            "DEF cond_id(b) = (b -> TT | (b -> FF | TT));\n"
            "GOAL cond_id(x) << TT;\n"
            "CASES x;\nSIMPL;\nSIMPL;\nSIMPL;\nQED;\n",
            "QED\n",
        ),
        (
            "DEF f(x) = (TT -> 1 | f(x));\n"
            "GOAL f(a) << 1;\n"
            "INDUCT f;\nSIMPL;\nSIMPL;\nQED;\n"
            'WRITE "induct_ok\\n";\n',
            "QED\ninduct_ok\n",
        ),
    ],
    "rdf62023": [
        (
            "FACT (alice AUTHORED paper1)\n"
            'FACT (paper1 SUBJECT-INDEXED-UNDER "pattern-recognition")\n'
            "IF (x AUTHORED y) AND (y SUBJECT-INDEXED-UNDER z) THEN (x RESEARCHES z)\n"
            "QUERY (x RESEARCHES z)\n",
            "x=alice, z=pattern-recognition\n",
        ),
        (
            "FACT (bob HEAD-OF team1)\n"
            "FACT (team1 SUBUNIT-OF divisionA)\n"
            "FACT (divisionA SUBUNIT-OF corpX)\n"
            "IF (x SUBUNIT-OF y) AND (y SUBUNIT-OF z) THEN (x SUBUNIT-OF z)\n"
            "IF (p HEAD-OF u) AND (u SUBUNIT-OF ?org) THEN (p EMPLOYED-BY ?org)\n"
            "QUERY (bob EMPLOYED-BY ?org)\n",
            "?org=divisionA\n?org=corpX\n",
        ),
        (
            "FACT (node1 REACH node2)\n"
            "FACT (node2 REACH node3)\n"
            "IF (x REACH y) AND (y REACH z) THEN (x REACH z)\n"
            "QUERY (node1 REACH node9)\n",
            "NONE\n",
        ),
    ],
    "palingol62023": [
        (
            'seq rna1 = "AAAGGCCUAA";\n'
            "helix h1(2..2, wobble: false);\n"
            "loop lp1(2..2);\n"
            "pattern hairpin = h1, lp1, ~h1;\n"
            "match hairpin in rna1;\n",
            "3..8:AGGCCU\n",
        ),
        (
            'seq rna2 = "CGGAAACUG";\n'
            "helix stem(3..3, wobble: true);\n"
            "loop l(3..3);\n"
            "pattern p = stem, l, ~stem;\n"
            "match p in rna2;\n",
            "1..9:CGGAAACUG\n",
        ),
        (
            'seq dna1 = "TTATAA";\n'
            'pattern tata = "TATA";\n'
            "match tata in dna1;\n",
            "2..5:TATA\n",
        ),
    ],
    "oot62023": [
        (
            "class Counter\n"
            "  export inc, get\n"
            "  var v : int := 0\n"
            "  proc inc(d : int) v := v + d end inc\n"
            "  fcn get : int result v end get\n"
            "end Counter\n"
            "var c : ^Counter\n"
            "new Counter, c\n"
            "c->inc(15)\n"
            "c->inc(27)\n"
            "put c->get\n",
            "42\n",
        ),
        (
            "class Base\n"
            "  export greet\n"
            '  fcn greet : string result "hi" end greet\n'
            "end Base\n"
            "class Sub\n"
            "  inherit Base\n"
            "  export tag\n"
            '  fcn tag : string result greet + "!" end tag\n'
            "end Sub\n"
            "var s : ^Sub\n"
            "new Sub, s\n"
            "put s->tag\n",
            "hi!\n",
        ),
        (
            "var total : int := 0\n"
            "for i : 1 .. 5\n"
            "  total := total + i * i\n"
            "end for\n"
            'if total > 50 then put "big:", total else put "small:", total end if\n',
            "big:55\n",
        ),
    ],
    "plits62023": [
        (
            "module Adder()\n"
            "  receive (a: x, b: y, sender: replyTo, tx: k);\n"
            "  send replyTo slots (ans: x + y) tx k;\n"
            "end Adder\n"
            "spawn Adder() -> pid;\n"
            "var t1 := newtx;\n"
            "send pid slots (a: 19, b: 23) tx t1;\n"
            "receive (ans: r) tx t1;\n"
            "println(r);\n",
            "42\n",
        ),
        (
            "module Echo()\n"
            "  receive (v: x, sender: p, tx: k);\n"
            "  send p slots (v: x * 2) tx k;\n"
            "end Echo\n"
            "spawn Echo() -> e1;\n"
            "spawn Echo() -> e2;\n"
            "var k1 := newtx;\nvar k2 := newtx;\n"
            "send e1 slots (v: 10) tx k1;\n"
            "send e2 slots (v: 21) tx k2;\n"
            "receive (v: r2) tx k2;\n"
            "receive (v: r1) tx k1;\n"
            'println(r2, ",", r1);\n',
            "42,20\n",
        ),
        (
            "module Filter(limit)\n"
            "  receive (n: val, sender: s) where val >= limit;\n"
            "  send s slots (ok: val);\n"
            "end Filter\n"
            "spawn Filter(10) -> f;\n"
            "send f slots (n: 3);\n"
            "send f slots (n: 15);\n"
            "receive (ok: res) from f;\n"
            "println(res);\n",
            "15\n",
        ),
    ],
    "raise62023": [
        (
            "scheme SET_OPS = class\n"
            "  value\n"
            "    s1 : Int-set = {1, 2, 3},\n"
            "    s2 : Int-set = {x | x isin {1..6} :- x > 4},\n"
            "    u : Int-set = s1 union s2\n"
            "  axiom\n"
            "    [card_ok] card u = 5,\n"
            "    [all_pos] all x isin u :- x > 0\n"
            "end\n"
            "check;\n"
            "eval card u;\n",
            "ALL AXIOMS VALID (2)\n5\n",
        ),
        (
            "scheme REC = class\n"
            "  value\n"
            "    fact(n : Int) : Int = if n <= 1 then 1 else n * fact(n - 1) end\n"
            "  axiom\n"
            "    [f5] fact(5) = 120\n"
            "end\n"
            "check;\n"
            "eval fact(6);\n",
            "ALL AXIOMS VALID (1)\n720\n",
        ),
        (
            "scheme LISTS = class\n"
            "  value\n"
            "    xs : Int-list = <. 10, 20 .> ^ <. 30 .>\n"
            "end\n"
            "eval (hd xs) + (len xs);\n",
            "13\n",
        ),
    ],
    "sassy62023": [
        (
            "int32 main() {\n"
            "  int32 A[4] = [1, 2, 3, 4];\n"
            "  int32 B[4] = for elem x in A return(x * x);\n"
            "  int32 s = sum(B);\n"
            '  printf("%d\\n", s);\n'
            "  return s;\n"
            "}\n",
            "30\n",
        ),
        (
            "int32 M[2, 3] = [[1, 2, 3], [4, 5, 6]];\n"
            "int32 W[1, 2] = for window w[2, 2] in M return(sum(w));\n"
            'printf("%s\\n", W);\n',
            "[[12,16]]\n",
        ),
        (
            "int32 data[5] = [0, 1, 1, 2, 1];\n"
            "int32 h[3] = histogram(data, 3);\n"
            'printf("%s:%d\\n", h, max(data));\n',
            "[1,3,1]:2\n",
        ),
    ],
}

bad = {
    "lcf62023": "GOAL TT == FF;\nSIMPL;\nQED;\n",
    "rdf62023": "FACT (x REL y)\n",
    "palingol62023": 'seq s = "AAAA";\nmatch missing in s;\n',
    "oot62023": "class C\n  var secret : int := 1\nend C\nvar o : ^C\nnew C, o\nput o->secret\n",
    "plits62023": "receive (a: x);\n",
    "raise62023": "scheme S = class\n  axiom [bad] 1 = 2\nend\ncheck;\n",
    "sassy62023": "int32 x = 1;\nx = 2;\n",
}

refs = {
    "lcf62023": "pldb.io/concepts/lcf.html",
    "rdf62023": "pldb.io/concepts/relational-data-file.html",
    "palingol62023": "pldb.io/concepts/palingol.html",
    "oot62023": "en.wikipedia.org/wiki/Turing_(programming_language)",
    "plits62023": "dl.acm.org/doi/10.1145/359114.359127",
    "raise62023": "en.wikipedia.org/wiki/RAISE_Specification_Language",
    "sassy62023": "pldb.io/concepts/sassy.html",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp62023a_{k}.js"], tests[k], refs[k])

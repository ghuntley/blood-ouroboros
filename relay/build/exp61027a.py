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


def _sq(s):
    return "'" + s.replace("'", "''") + "'"


def _make_source(code, raw, k):
    assert code.count(D) == 1
    assert code.isascii()
    s = Source(code)
    s.raw = raw
    s.k = k
    return s


def emit_ifps(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'WRITE {_q(a)}, "{D}", {_q(b)}\n'
    return _make_source(code, raw, "ifps61027")


def emit_equel(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'printf("%s%s%s", {_q(a)}, "{D}", {_q(b)});\n'
    return _make_source(code, raw, "equel61027")


def emit_giotto(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'print {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "giotto61027")


def emit_foop(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write {_q(a)} . write "{D}" . write {_q(b)} .\n'
    return _make_source(code, raw, "foop61027")


def emit_demeter(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'print {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "demeter61027")


def emit_hspec(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'main = putStr ({_q(a)} ++ "{D}" ++ {_q(b)})\n'
    return _make_source(code, raw, "hspec61027")


def emit_kris(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'(write {_q(a)}) (write "{D}") (write {_q(b)})\n'
    return _make_source(code, raw, "kris61027")


def emit_educe(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f"?- write({_sq(a)}), write('{D}'), write({_sq(b)}).\n"
    return _make_source(code, raw, "educe61027")


def emit_joycep(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write({_q(a)}, "{D}", {_q(b)});\n'
    return _make_source(code, raw, "joycep61027")


wrap = {
    "ifps61027": emit_ifps,
    "equel61027": emit_equel,
    "giotto61027": emit_giotto,
    "foop61027": emit_foop,
    "demeter61027": emit_demeter,
    "hspec61027": emit_hspec,
    "kris61027": emit_kris,
    "educe61027": emit_educe,
    "joycep61027": emit_joycep,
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
    "ifps61027": [
        "IFPS",
        "Execucom financial matrix modeling, NPV/IRR, dependency solver and WHAT IF / QuickJS",
    ],
    "equel61027": [
        "Equel",
        "Ingres embedded QUEL relational query preprocessor with cursor loops / QuickJS",
    ],
    "giotto61027": [
        "Giotto",
        "UC Berkeley time-triggered modal real-time control with LET scheduling / QuickJS",
    ],
    "foop61027": [
        "FOOP",
        "Goguen-Meseguer functional and object-oriented equational term rewriting / QuickJS",
    ],
    "demeter61027": [
        "DEMETER",
        "Lieberherr adaptive programming with class dictionaries, strategies and visitors / QuickJS",
    ],
    "hspec61027": [
        "Hspec",
        "Haskell behavior-driven specification DSL and expectation evaluator / QuickJS",
    ],
    "kris61027": [
        "KRIS",
        "DFKI ALC description logic TBox/ABox tableau reasoner / QuickJS",
    ],
    "educe61027": [
        "EDUCE",
        "ECRC deductive database coupling Prolog resolution with relational sets / QuickJS",
    ],
    "joycep61027": [
        "JOYCE+",
        "Brinch Hansen concurrent CSP-style agents, typed ports and poll alternation / QuickJS",
    ],
}

tests = {
    "ifps61027": [
        (
            "MODEL BUDGET\nCOLUMNS YEAR 1 THRU 3\n10 REV = 100, 120, 150\n20 COST = 60\n30 PROFIT = REV - COST\nSOLVE\nPRINT PROFIT\n",
            "PROFIT: 40, 60, 90\n",
        ),
        (
            "MODEL CAP\nCOLUMNS 1 THRU 3\n10 CF = 110, 121, 133.1\n20 RATE = 0.10\n30 VAL = NPV(RATE, CF, -200)\nSOLVE\nPRINT VAL\n",
            "VAL: 100, 100, 100\n",
        ),
        (
            "MODEL SIM\nCOLUMNS 1 THRU 3\n10 TAX = PROFIT * 0.25\n20 PROFIT = 80, 100, 120\nSOLVE\nPRINT TAX\nWHAT IF\nPROFIT = 200, 200, 200\nSOLVE\nPRINT TAX\n",
            "TAX: 20, 25, 30\nTAX: 50, 50, 50\n",
        ),
    ],
    "equel61027": [
        (
            "## int sal;\n## char name[20];\n## create emp (name = c, sal = i)\n## range of e is emp\n"
            '## append to emp (name = "Ada", sal = 120)\n## append to emp (name = "Bob", sal = 80)\n'
            '## retrieve (name = e.name, sal = e.sal) where e.sal > 100 ## {\nprintf("%s:%d\\n", name, sal);\n## }\n',
            "Ada:120\n",
        ),
        (
            "## int total;\n## create item (grp = c, qty = i)\n## range of x is item\n"
            '## append to item (grp = "a", qty = 15)\n## append to item (grp = "a", qty = 27)\n'
            '## replace x (qty = x.qty + 1) where x.grp == "a"\n'
            '## retrieve (total = sum(x.qty)) ## {\nprintf("sum=%d\\n", total);\n## }\n',
            "sum=44\n",
        ),
        (
            "## int cnt;\n## create p (id = i)\n## range of r is p\n"
            "## append to p (id = 1)\n## append to p (id = 2)\n## append to p (id = 3)\n"
            "## delete r where r.id < 2\n"
            '## retrieve (cnt = count(r.id)) ## {\nprintf("%d\\n", cnt);\n## }\n',
            "2\n",
        ),
    ],
    "giotto61027": [
        (
            "sensor int s := [10, 20, 30, 40];\n"
            "output int y := 0;\n"
            "task double(s) output (y) { y := s * 2; }\n"
            "driver log(y) { println y; }\n"
            "mode Run() period 2 {\n  actfreq 1 do log;\n  taskfreq 1 do double;\n}\n"
            "start Run ticks 4;\n",
            "0\n20\n",
        ),
        (
            "sensor int sw := [0, 1, 1, 0];\n"
            "actuator int a := 0;\n"
            "driver d_off() { println \"OFF\"; }\n"
            "driver d_on() { println \"ON\"; }\n"
            "mode Off() period 1 {\n  actfreq 1 do d_off;\n  exitfreq 1 when sw == 1 do On;\n}\n"
            "mode On() period 1 {\n  actfreq 1 do d_on;\n  exitfreq 1 when sw == 0 do Off;\n}\n"
            "start Off ticks 3;\n",
            "OFF\nOFF\nON\n",
        ),
        (
            "output int acc := 1;\n"
            "task step(acc) output (acc) { acc := acc + 5; }\n"
            "driver show(acc) { println acc; }\n"
            "mode Main() period 2 {\n  actfreq 2 do show;\n  taskfreq 1 do step;\n}\n"
            "start Main ticks 3;\n",
            "1\n1\n6\n",
        ),
    ],
    "foop61027": [
        (
            "fmod NAT is\n  sorts Nat .\n  op s : Nat -> Nat .\n  op add : Nat Nat -> Nat .\n  var X Y : Nat .\n"
            "  eq add(z, Y) = Y .\n  eq add(s(X), Y) = s(add(X, Y)) .\nendfm\n"
            "reduce add(s(s(z)), s(z)) .\n",
            "s(s(s(z)))\n",
        ),
        (
            "omod ACCOUNT is\n  class Acc | bal : Int .\n  var O : Oid . var B A : Int .\n"
            "  ceq deposit(< O : Acc | bal : B >, A) = < O : Acc | bal : B + A > if A > 0 .\nendo\n"
            "reduce deposit(< a1 : Acc | bal : 10 >, 32) .\n",
            "< a1 : Acc | bal : 42 >\n",
        ),
        (
            "fmod MATH is\n  sorts Int .\n  var N : Int .\n"
            "  eq fact(N) = if N == 0 then 1 else N * fact(N - 1) fi .\nendfm\n"
            "reduce fact(5) .\n",
            "120\n",
        ),
    ],
    "demeter61027": [
        (
            "Company = depts List(Dept) .\nDept = emps List(Emp) .\nEmp = salary Int .\n"
            "let total = 0;\n"
            "visitor SumV { before Emp { total := total + this.salary; } }\n"
            "let e1 = new Emp(salary: 20); let e2 = new Emp(salary: 22);\n"
            "let c = new Company(depts: [new Dept(emps: [e1, e2])]);\n"
            'traverse(c, "from Company to Emp", SumV);\nprintln total;\n',
            "42\n",
        ),
        (
            "Tree = left Node right Node .\nNode : Leaf | Skip .\nLeaf = val Int .\nSkip = val Int .\n"
            "let s = 0;\n"
            "visitor LeafV { before Leaf { s := s + this.val; } before Skip { s := s + this.val; } }\n"
            "let t = new Tree(left: new Leaf(val: 7), right: new Skip(val: 99));\n"
            'traverse(t, "from Tree bypassing { Skip } to Leaf", LeafV);\nprintln s;\n',
            "7\n",
        ),
        (
            "A = b B .\nB = c C .\nC = x Int .\n"
            "visitor TraceV { before A { print \"A\" } before B { print \"B\" } before C { print \"C\" } after A { println \"!\" } }\n"
            "let root = new A(b: new B(c: new C(x: 1)));\n"
            'traverse(root, "from A via B to C", TraceV);\n',
            "ABC!\n",
        ),
    ],
    "hspec61027": [
        (
            'main = hspec $ do\n  describe "List" $ do\n'
            '    it "reverses" $ reverse [1, 2, 3] `shouldBe` [3, 2, 1]\n'
            '    it "sums" $ sum (map (\\x -> x * x) [1..3]) `shouldBe` 14\n',
            "2 examples, 0 failures\n",
        ),
        (
            'main = hspec $ do\n  context "Predicates" $ do\n'
            '    it "checks even" $ 42 `shouldSatisfy` even\n'
            '    it "checks elem" $ "hspec" `shouldContain` "spec"\n'
            '    it "checks not eq" $ (2 + 2) `shouldNotBe` 5\n',
            "3 examples, 0 failures\n",
        ),
        (
            'main = putStrLn (let xs = filter odd [1..5] in if length xs == 3 then "ok" else "bad")\n',
            "ok\n",
        ),
    ],
    "kris61027": [
        (
            "(define-concept mother (and woman (some has-child human)))\n"
            "(define-concept parent (and human (some has-child human)))\n"
            "(implies woman human)\n"
            "(subsumes? parent mother)\n",
            "true\n",
        ),
        (
            "(implies dog animal)\n"
            "(implies cat (not dog))\n"
            "(satisfiable? (and dog cat))\n",
            "false\n",
        ),
        (
            "(implies (some has-child doctor) proud-parent)\n"
            "(instance alice (some has-child (and doctor human)))\n"
            "(instance? alice proud-parent)\n",
            "true\n",
        ),
    ],
    "educe61027": [
        (
            "relation(emp, [name, dept, sal]).\n"
            "insert(emp(ada, eng, 120)).\n"
            "insert(emp(bob, sales, 90)).\n"
            "insert(emp(carol, eng, 150)).\n"
            "high_eng(N) :- emp(N, eng, S), S >= 120.\n"
            "?- retrieve(N, high_eng(N), L), writeln(L).\n",
            "[ada,carol]\n",
        ),
        (
            "relation(edge, [u, v]).\n"
            "insert(edge(a, b)). insert(edge(b, c)). insert(edge(c, d)).\n"
            "reach(X, Y) :- edge(X, Y).\n"
            "reach(X, Y) :- edge(X, Z), reach(Z, Y).\n"
            "?- count_agg(Y, reach(a, Y), C), writeln(C).\n",
            "3\n",
        ),
        (
            "relation(item, [k, cost]).\n"
            "insert(item(p, 15)). insert(item(q, 27)).\n"
            "?- sum_agg(C, item(_, C), Total), writeln(Total).\n",
            "42\n",
        ),
    ],
    "joycep61027": [
        (
            "port msg = [val(int), done];\n"
            "agent Producer(out: msg)\n  out ! val(20);\n  out ! val(22);\n  out ! done;\nend;\n"
            "channel c: msg;\n"
            "spawn Producer(c);\n"
            "var sum := 0;\nvar active := true;\n"
            "while active do\n  poll c ? val(x) -> sum := sum + x; | c ? done -> active := false; end;\nend;\n"
            "writeln(sum);\n",
            "42\n",
        ),
        (
            "agent Echo(inp, out, n)\n  var v := 0;\n  inp ? num(v);\n  out ! num(v * n);\nend;\n"
            "channel a, b;\n"
            "spawn Echo(a, b, 6);\n"
            "a ! num(7);\n"
            "var res := 0;\n"
            "b ? num(res);\n"
            "writeln(res);\n",
            "42\n",
        ),
        (
            "agent Worker(ch, x)\n  if x > 10 then ch ! msg(\"big\"); else ch ! msg(\"small\"); end;\nend;\n"
            "channel q;\n"
            "spawn Worker(q, 5);\n"
            "var s := \"\";\n"
            "q ? msg(s);\n"
            "writeln(s);\n",
            "small\n",
        ),
    ],
}

bad = {
    "ifps61027": "MODEL BAD\n10 A = B\n20 B = A\nSOLVE\n",
    "equel61027": "## retrieve (x = u.name) ## { ## }\n",
    "giotto61027": "task t() { }\nmode Bad() period 5 {\n  taskfreq 2 do t;\n}\nstart Bad ticks 1;\n",
    "foop61027": "omod BROKEN is\n  reduce 1 .\n",
    "demeter61027": 'A = x Int .\nB = y Int .\nvisitor V { }\nlet a = new A(x: 1);\ntraverse(a, "from A to B", V);\n',
    "hspec61027": 'main = hspec $ do\n  it "fails" $ (1 + 1) `shouldBe` 3\n',
    "kris61027": "(define-concept broken (and a",
    "educe61027": "relation(t, [a, b]).\ninsert(t(1)).\n",
    "joycep61027": "channel c;\nvar x := 0;\nc ? val(x);\n",
}

refs = {
    "ifps61027": "en.wikipedia.org/wiki/IFPS",
    "equel61027": "en.wikipedia.org/wiki/QUEL_query_languages",
    "giotto61027": "pldb.io/concepts/giotto.html",
    "foop61027": "dblp.org/rec/books/mit/shriverW87/GoguenM87.html",
    "demeter61027": "pldb.io/concepts/demeter.html",
    "hspec61027": "hspec.github.io/",
    "kris61027": "pldb.io/concepts/kris.html",
    "educe61027": "pldb.io/concepts/educe.html",
    "joycep61027": "pldb.io/concepts/joycep.html",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp61027a_{k}.js"], tests[k], refs[k])

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    return json.dumps(s, ensure_ascii=True)


def _slot(s):
    tok = '@TBL@'
    while tok in s:
        tok = '@' + tok + '@'
    return tok


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"const d = {json.dumps(D)};\nstd.out.puts({tpl}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"d = {json.dumps(D)}\nprint({tpl}.replace({json.dumps(slot)}, d), end='')\n"


def emit_comskee(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'BEGIN\n  WRITE({_qstr(left)}, "{D}", {_qstr(right)});\nEND.\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_croma(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'(pr {_qstr(left)} "{D}" {_qstr(right)})\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_dacapo(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'UNIT Emit;\nBODY\n  seqbegin\n    WRITE({_qstr(left)}, "{D}", {_qstr(right)});\n  end;\nEND Emit.\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_dsl90(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'INITIAL\n  PRINT {_qstr(left)}, "{D}", {_qstr(right)}\nEND\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


labels = {
    'comskee61024': ['COMSKEE', '1973 Saarland linguistic/string-processing language (STRING, SET, DICTIONARY, PROCEDURE) / CPython WASI'],
    'croma61024': ['Croma', '2005 Patrick Collison Lisp dialect (fn, def, let, str, link) / CPython WASI'],
    'dacapo61024': ['DACAPO', 'Dortmund Modula-2-based HDL (UNIT, seqbegin, parbegin) / CPython WASI'],
    'dsl9061024': ['DSL/90', '1965 IBM Digital Simulation Language (INITIAL, DYNAMIC, sorted DERIVATIVE, INTEG) / CPython WASI'],
}

tests = {
    'comskee61024': [
        (
            'STRING word;\n'
            'DICTIONARY lex;\n'
            'SET tags;\n'
            'BEGIN\n'
            '  word := SUBSTR("COMSKEE", 4, 4);\n'
            '  lex["stem"] := word;\n'
            '  tags := {"N", "V"} + {"ADJ"};\n'
            '  IF "V" IN tags THEN\n'
            '    WRITE(lex["stem"], ":", LENGTH(lex["stem"]));\n'
            '  END;\n'
            'END.\n',
            'SKEE:4',
        ),
        (
            'PROCEDURE fact(n);\n'
            'BEGIN\n'
            '  IF n <= 1 THEN RETURN 1; END;\n'
            '  RETURN n * fact(n - 1);\n'
            'END;\n'
            'BEGIN\n'
            '  WRITELN(fact(5));\n'
            'END.\n',
            '120\n',
        ),
        (
            'INTEGER i, s;\n'
            'BEGIN\n'
            '  s := 0;\n'
            '  FOR i := 1 TO 6 DO s := s + i; END;\n'
            '  WRITE(s);\n'
            'END.\n',
            '21',
        ),
    ],
    'croma61024': [
        (
            '(def double (fn (x) (+ x x)))\n'
            '(pr (double 21))\n',
            '42',
        ),
        (
            '(let ((xs (list 1 2 3)))\n'
            '  (pr (str (car xs) "-" (car (cdr xs)))))\n',
            '1-2',
        ),
        (
            '(pr (link "Go" (fn (hdrs) (str \'you \'clicked "me"))))\n',
            '<a href="#">Go</a>:youclickedme',
        ),
        (
            '(def sum-to (fn (n acc)\n'
            '  (if (= n 0) acc (sum-to (- n 1) (+ acc n)))))\n'
            '(print (sum-to 5 0))\n',
            '15\n',
        ),
    ],
    'dacapo61024': [
        (
            'UNIT SwapTest;\n'
            'BODY\n'
            '  VAR a, b : INTEGER;\n'
            '  seqbegin\n'
            '    a := 10; b := 20;\n'
            '    parbegin\n'
            '      a := b;\n'
            '      b := a;\n'
            '    end;\n'
            '    WRITE(a, ",", b);\n'
            '  end;\n'
            'END SwapTest.\n',
            '20,10',
        ),
        (
            'UNIT RegBit;\n'
            'INTERFACE\n'
            '  INPUT d : BIT;\n'
            '  OUTPUT q : BIT;\n'
            'BODY\n'
            '  VAR i : INTEGER;\n'
            '  seqbegin\n'
            '    q := 0;\n'
            '    FOR i := 1 TO 4 DO\n'
            '      q := q + i;\n'
            '    END;\n'
            '    IF q > 5 THEN WRITE(q); ELSE WRITE(0); END;\n'
            '  end;\n'
            'END RegBit.\n',
            '10',
        ),
        (
            'UNIT Logic;\n'
            'BODY\n'
            '  VAR x, y : INTEGER;\n'
            '  seqbegin\n'
            '    x := 6; y := 3;\n'
            '    WRITE(x XOR y, ":", x AND y);\n'
            '  end;\n'
            'END Logic.\n',
            '5:2',
        ),
    ],
    'dsl9061024': [
        (
            'INITIAL\n'
            '  CONSTANT rate = 2.0\n'
            '  TIMER FINTIM = 1.0, DELT = 0.25\n'
            'DYNAMIC\n'
            'DERIVATIVE\n'
            '  * Notice x_dot is written BEFORE x, testing DSL/90 dependency sorting\n'
            '  x_dot = rate * 3.0\n'
            '  x = INTEG(x_dot, 4.0)\n'
            'END\n'
            'TERMINAL\n'
            '  PRINT "x=", x\n'
            'END\n',
            'x=10',
        ),
        (
            'INITIAL\n'
            '  CONSTANT a = 6, b = 7\n'
            '  PRINT a * b\n'
            'END\n',
            '42',
        ),
        (
            'INITIAL\n'
            '  TIMER FINTIM = 2.0, DELT = 0.5\n'
            'DERIVATIVE\n'
            '  vel = acc * 2.0\n'
            '  pos = INTEG(vel, 1.0)\n'
            '  acc = 3.0\n'
            'END\n'
            'TERMINAL\n'
            '  PRINT pos\n'
            'END\n',
            '13',
        ),
    ],
}

bad = {
    'comskee61024': ['BEGIN WRITE(missing_var); END.', 'BEGIN x := 1 / 0; END.'],
    'croma61024': ['(pr unbound)', '(car nil)'],
    'dacapo61024': ['UNIT A; BODY seqbegin WRITE(1); end; END B.', 'UNIT A; BODY seqbegin x := 1; end; END A.'],
    'dsl9061024': ['DERIVATIVE\n  a = b + 1\n  b = a + 1\nEND\n', 'INITIAL\n  PRINT missing_var\nEND\n'],
}

refs = {
    'comskee61024': 'en.wikipedia.org/wiki/Comskee',
    'croma61024': 'en.wikipedia.org/wiki/Croma',
    'dacapo61024': 'foldoc.org/DACAPO',
    'dsl9061024': 'pldb.io/concepts/dsl-90.html',
}

wrap = {
    'comskee61024': emit_comskee,
    'croma61024': emit_croma,
    'dacapo61024': emit_dacapo,
    'dsl9061024': emit_dsl90,
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp61024a.py', k], tests[k], refs[k])

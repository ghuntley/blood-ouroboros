import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_ca(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'ca61028'
    return s


def emit_krl0(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'(write "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw; s.k = 'krl061028'
    return s


def emit_foral(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'PRINT "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'foral61028'
    return s


def emit_jpldis(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?? "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'jpldis61028'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'ca61028': ['Concurrent Aggregates (CA)', 'Chien & Dally MIT parallel aggregate OOP language / CPython WASI'],
    'krl061028': ['KRL-0', 'Bobrow & Winograd Xerox PARC frame knowledge representation language / CPython WASI'],
    'foral61028': ['FORAL', 'Senko IBM DIAM II contextual binary-network query language / CPython WASI'],
    'jpldis61028': ['JPLDIS', 'NASA JPL interactive database query and manipulation language / CPython WASI'],
}

wrap = {
    'ca61028': emit_ca,
    'krl061028': emit_krl0,
    'foral61028': emit_foral,
    'jpldis61028': emit_jpldis,
}

tests = {
    'ca61028': [
        (
            'aggregate Counter {\n'
            '  int count = 0;\n'
            '  Counter(int base) { count = base + my_rep_id; }\n'
            '  int add_all(int x) {\n'
            '    if (my_rep_id + 1 < total_reps) {\n'
            '      reply count + x + sibling(my_rep_id + 1).add_all(x);\n'
            '    }\n'
            '    reply count + x;\n'
            '  }\n'
            '}\n'
            'void main() {\n'
            '  c :=- Counter(4, 10);\n'
            '  println(c.add_all(1));\n'
            '}\n',
            '50\n',  # (10+1)+(11+1)+(12+1)+(13+1) = 11+12+13+14 = 50
        ),
        (
            'aggregate Worker {\n'
            '  int hits = 0;\n'
            '  int ping(int v) { hits = hits + v; reply my_rep_id; }\n'
            '  int get_hits() { reply hits; }\n'
            '}\n'
            'void main() {\n'
            '  w :=- Worker(2);\n'
            '  int a = w.ping(5);\n'
            '  int b = w.ping(7);\n'
            '  int c = w.ping(3);\n'
            '  print(a, b, c, ":", w.get_hits(), ",", w.get_hits());\n'
            '}\n',
            '010:7,8',
        ),
        (
            'int fact(int n) {\n'
            '  if (n <= 1) return 1;\n'
            '  return n * fact(n - 1);\n'
            '}\n'
            'println("6!=", fact(6));\n',
            '6!=720\n',
        ),
        (
            emit_ca('CA1\n"__INSERT_TABLE__"\tCA2\n').replace(D, 'a9X'),
            'CA1\n"a9X"\tCA2\n',
        ),
    ],
    'krl061028': [
        (
            '(unit Person (age 30) (species "human"))\n'
            '(unit Employee (SELF (a Person)) (role "engineer"))\n'
            '(let j (a Employee with name = "Joe" age = 42)\n'
            '  (writeln (the name of j) ":" (the role of j) ":" (the species of j) ":" (the age of j)))\n',
            'Joe:engineer:human:42\n',
        ),
        (
            '(unit Vehicle (wheels 4))\n'
            '(unit Car (SELF (a Vehicle)) (fuel "gas"))\n'
            '(let c (a Car with color = "red")\n'
            '  (if (match c Vehicle)\n'
            '    (write (the color of c) " w=" (+ (the wheels of c) 2))\n'
            '    (write "no")))\n',
            'red w=6',
        ),
        (
            '(unit Node (val 7))\n'
            '(write "v=" (* (the val of Node) 6))\n',
            'v=42',
        ),
        (
            emit_krl0('K1\n"__INSERT_TABLE__"\\K2\n').replace(D, 'b8X'),
            'K1\n"b8X"\\K2\n',
        ),
    ],
    'foral61028': [
        (
            'FACT DEPT (DEPT-NO=10, DNAME="ENG")\n'
            'FACT DEPT (DEPT-NO=20, DNAME="OPS")\n'
            'FACT EMP (EMP-NO=1, DEPT-NO=10, SALARY=15)\n'
            'FACT EMP (EMP-NO=2, DEPT-NO=10, SALARY=18)\n'
            'FACT EMP (EMP-NO=3, DEPT-NO=20, SALARY=10)\n'
            'OUTPUT <= DEPT (WHERE COUNT (EMP (WHERE SALARY GT 12)) GT 1)\n',
            'DEPT-NO=10 DNAME=ENG\n',
        ),
        (
            'FACT ADDRESS (ADDR-ID=1, CITY="NYC")\n'
            'FACT DEPT (ADDR-ID=1, DEPT-NO=5, MGR="ADA")\n'
            'FACT EMP (DEPT-NO=5, EMP-NO=9, SALARY=99)\n'
            'OUTPUT <= ADDRESS FOR DEPT (MGR) FOR EMP (EMP-NO, SALARY)\n',
            '1:ADA:9:99\n',
        ),
        (
            'FACT ITEM (CODE="A", QTY=4)\n'
            'FACT ITEM (CODE="B", QTY=9)\n'
            'OUTPUT <= ITEM (CODE, QTY)\n',
            'CODE=A QTY=4\nCODE=B QTY=9\n',
        ),
        (
            emit_foral('F1\n"__INSERT_TABLE__"\tF2\n').replace(D, 'c7X'),
            'F1\n"c7X"\tF2\n',
        ),
    ],
    'jpldis61028': [
        (
            'CREATE emp WITH name (C20), dept (C10), salary (N5)\n'
            'APPEND ("Ada", "Eng", 100)\n'
            'APPEND ("Bob", "Ops", 80)\n'
            'APPEND ("Cy", "Eng", 120)\n'
            'REPLACE salary WITH salary + 10 FOR dept = "Eng"\n'
            'LIST name, salary FOR dept = "Eng"\n'
            'SUM salary TO tot FOR dept = "Eng"\n'
            '?? tot\n',
            'Ada 110\nCy 130\n240',
        ),
        (
            'CREATE nums WITH v (N5)\n'
            'STORE 1 TO i\n'
            'DO WHILE i <= 4\n'
            '  APPEND (i * i)\n'
            '  STORE i + 1 TO i\n'
            'ENDDO\n'
            'COUNT TO cnt FOR v >= 4\n'
            'SUM v TO s\n'
            '? cnt\n'
            '?? s\n',
            '3\n30',
        ),
        (
            'CREATE log WITH tag (C10)\n'
            'APPEND ("drop")\n'
            'APPEND ("keep")\n'
            'DELETE FOR tag = "drop"\n'
            'LIST\n',
            'keep\n',
        ),
        (
            emit_jpldis('J1\n"__INSERT_TABLE__"\\J2\n').replace(D, 'd6X'),
            'J1\n"d6X"\\J2\n',
        ),
    ],
}

bad = {
    'ca61028': 'void main() { int x = unknown_var; }',
    'krl061028': '(the missing_slot of (a UnknownUnit))',
    'foral61028': 'OUTPUT <= UNKNOWN_ENTITY (A)',
    'jpldis61028': 'APPEND ("no_table")',
}

refs = {
    'ca61028': 'dl.acm.org/doi/10.1145/99163.99170',
    'krl061028': 'pldb.io/concepts/krl-0.html',
    'foral61028': 'pldb.io/concepts/foral.html',
    'jpldis61028': 'en.wikipedia.org/wiki/JPLDIS',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp61028a.py', k], tests[k], refs[k])

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def _sq_body(raw):
    a, b = _check_raw(raw)
    return a.replace("'", "''") + D + b.replace("'", "''")


def emit_shortcode(raw):
    t = Source(f"58 '{_sq_body(raw)}'\n08\n")
    t.raw = raw
    return t


def emit_tsql2(raw):
    t = Source(f"SELECT '{_sq_body(raw)}';\n")
    t.raw = raw
    return t


def emit_srdl(raw):
    t = Source(f"print '{_sq_body(raw)}';\n")
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP630_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "shortcode63007": emit_shortcode,
    "tsql263007": emit_tsql2,
    "srdl63007": emit_srdl,
}

labels = {
    "shortcode63007": [
        "Short Code",
        "1949 Mauchly BINAC/UNIVAC two-digit opcode algebraic pseudocode / CPython WASI",
    ],
    "tsql263007": [
        "TSQL2",
        "Snodgrass 1995 Temporal SQL-92 with VALIDTIME PERIOD and predicates / CPython WASI",
    ],
    "srdl63007": [
        "SRDL",
        "Klaeren 1984 algebraic specification language with distfix rewriting / CPython WASI",
    ],
}

tests = {
    "shortcode63007": [
        ("A0 03 4\nB0 03 5\nC0 03 3\nX0 03 09 A0 07 B0 02 C0\n58 X0\n08\n", "27\n"),
        ("A0 03 10\nB0 03 15\nX0 03 06 09 A0 01 B0 02\n58 X0\n08\n", "5\n"),
        ("A0 03 20\nB0 03 4\nX0 03 A0 04 B0\n58 X0\n58 'DONE'\n08\n", "5\nDONE"),
    ],
    "tsql263007": [
        (
            "CREATE TABLE Employee (Name CHAR(20), Dept CHAR(20), Salary INT) AS VALIDTIME PERIOD(DATE);\n"
            "NONSEQUENCED VALIDTIME INSERT INTO Employee (Name, Dept, Salary) VALUES ('Alice', 'Sales', 50000, PERIOD [1993-01-01 - 1993-08-01]);\n"
            "NONSEQUENCED VALIDTIME INSERT INTO Employee (Name, Dept, Salary) VALUES ('Bob', 'Sales', 60000, PERIOD [1994-01-01 - 1994-12-31]);\n"
            "SELECT E.Name, E.Salary FROM Employee AS E VALID VALID(E) INTERSECT PERIOD [1993-06-01 - 1993-12-31] WHERE E.Dept = 'Sales' AND VALID(E) OVERLAPS PERIOD [1993-06-01 - 1993-12-31];\n",
            "Alice|50000 [1993-06-01..1993-08-01]\n",
        ),
        (
            "CREATE TABLE Log (Tag CHAR(10), Val INT) AS VALIDTIME PERIOD(DATE);\n"
            "NONSEQUENCED VALIDTIME INSERT INTO Log VALUES ('A', 10, PERIOD [1995-01-01 - 1995-03-01]);\n"
            "NONSEQUENCED VALIDTIME INSERT INTO Log VALUES ('B', 20, PERIOD [1995-03-01 - 1995-05-01]);\n"
            "SELECT L.Tag FROM Log AS L WHERE VALID(L) MEETS PERIOD [1995-03-01 - 1995-04-01];\n",
            "A\n",
        ),
        (
            "SELECT 'TSQL2 OK\n';\n",
            "TSQL2 OK\n",
        ),
    ],
    "srdl63007": [
        (
            "specification Nat is\n"
            "  sorts nat\n"
            "  ops 0 : -> nat; succ : nat -> nat; _ + _ : nat * nat -> nat;\n"
            "  vars x, y : nat\n"
            "  axioms 0 + y = y; succ(x) + y = succ(x + y);\n"
            "end Nat\n"
            "eval succ(succ(0)) + succ(0);\n",
            "succ(succ(succ(0)))\n",
        ),
        (
            "specification Bool is\n"
            "  sorts bool\n"
            "  ops true : -> bool; false : -> bool; _ * _ : bool * bool -> bool;\n"
            "  vars q : bool\n"
            "  axioms true * q = q; false * q = false;\n"
            "end Bool\n"
            "eval true * false;\n",
            "false\n",
        ),
        (
            "print 'SRDL OK\n';\n",
            "SRDL OK\n",
        ),
    ],
}

bad = {
    "shortcode63007": [
        "X0 03 Z9\n58 X0\n08\n",
        "X0 03 09 1 07 2\n08\n",
        "X0 03 10 04 0\n08\n",
    ],
    "tsql263007": [
        "SELECT X FROM MissingTable;\n",
        "CREATE TABLE T (A INT) AS VALIDTIME PERIOD(DATE);\nNONSEQUENCED VALIDTIME INSERT INTO T VALUES (1, PERIOD [1995-05-01 - 1995-01-01]);\n",
        "SELECT 'unterminated;\n",
    ],
    "srdl63007": [
        "specification A is sorts nat end B\n",
        "specification Loop is sorts s ops f : s -> s vars x : s axioms f(x) = f(f(x)) end Loop\neval f(a);\n",
        "eval a +;\n",
    ],
}

refs = {
    "shortcode63007": "en.wikipedia.org/wiki/Short_Code_(computer_language)",
    "tsql263007": "pldb.io/concepts/tsql2.html",
    "srdl63007": "foldoc.org/SRDL",
}


def register(reg):
    for k in ("shortcode63007", "tsql263007", "srdl63007"):
        reg(k, "python", ["-B", "/tools/exp63007a.py", k], tests[k], refs[k])

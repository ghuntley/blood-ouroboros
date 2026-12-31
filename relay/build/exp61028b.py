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


def emit_funlog(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write("{_c_esc(a)}{D}{_c_esc(b)}").\n')
    s.raw = raw; s.k = 'funlog61028'
    return s


def emit_featurecpp(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'int main() {{\n  cout << "{_c_esc(a)}{D}{_c_esc(b)}";\n}}\n')
    s.raw = raw; s.k = 'featurecpp61028'
    return s


def emit_educe(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?- write("{_c_esc(a)}{D}{_c_esc(b)}").\n')
    s.raw = raw; s.k = 'educe61028'
    return s


def emit_irdata(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'BEGIN_PROGRAM ;\n  WRITE ("{_c_esc(a)}{D}{_c_esc(b)}") ;\nEND_PROGRAM ;\n')
    s.raw = raw; s.k = 'irdata61028'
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
    'funlog61028': ['FUNLOG', 'Subrahmanyam & You functional-logic language with equational rewriting / QuickJS'],
    'featurecpp61028': ['FeatureC++', 'Feature-Oriented Programming C++ extension with refines and super:: / QuickJS'],
    'educe61028': ['EDUCE*', 'Bocca ECRC deductive Prolog + relational DBMS query language / QuickJS'],
    'irdata61028': ['IRDATA', 'DIN 66313 industrial robot intermediate motion language / QuickJS'],
}

wrap = {
    'funlog61028': emit_funlog,
    'featurecpp61028': emit_featurecpp,
    'educe61028': emit_educe,
    'irdata61028': emit_irdata,
}

tests = {
    'funlog61028': [
        (
            'plus(0, Y) = Y.\n'
            'plus(s(X), Y) = s(plus(X, Y)).\n'
            'sum_is(A, B, R) :- R = plus(A, B).\n'
            '?- sum_is(s(0), s(s(0)), R), writeln(R).\n',
            's(s(s(0)))\n',
        ),
        (
            'fact(0) = 1.\n'
            'fact(N) = N * fact(N - 1).\n'
            '?- R = fact(5), write("fact5=", R).\n',
            'fact5=120',
        ),
        (
            'len([]) = 0.\n'
            'len([H|T]) = 1 + len(T).\n'
            '?- L = len([10, 20, 30, 40]), write(L).\n',
            '4',
        ),
        (
            emit_funlog('FL1\n"__INSERT_TABLE__"\tFL2\n').replace(D, 'e5X'),
            'FL1\n"e5X"\tFL2\n',
        ),
    ],
    'featurecpp61028': [
        (
            'class List {\n'
            'public:\n'
            '  int count = 0;\n'
            '  void put(int v) { count = count + v; }\n'
            '};\n'
            'refines class List {\n'
            'public:\n'
            '  int calls = 0;\n'
            '  void put(int v) {\n'
            '    super::put(v);\n'
            '    calls++;\n'
            '  }\n'
            '};\n'
            'int main() {\n'
            '  List xs = new List();\n'
            '  xs.put(10);\n'
            '  xs.put(32);\n'
            '  cout << xs.count << ":" << xs.calls << endl;\n'
            '}\n',
            '42:2\n',
        ),
        (
            'class Box { public: int x = 3; int get() { return x; } };\n'
            'refines class Box { public: int get() { return super::get() * 2; } };\n'
            'refines class Box { public: int get() { return super::get() + 1; } };\n'
            'int main() {\n'
            '  Box b = new Box();\n'
            '  write(b.get());\n'
            '}\n',
            '7',
        ),
        (
            'int main() {\n'
            '  int i = 1;\n'
            '  int s = 0;\n'
            '  while (i <= 5) { s += i; i++; }\n'
            '  printf("sum=%d", s);\n'
            '}\n',
            'sum=15',
        ),
        (
            emit_featurecpp('FC1\n"__INSERT_TABLE__"\\FC2\n').replace(D, 'f4X'),
            'FC1\n"f4X"\\FC2\n',
        ),
    ],
    'educe61028': [
        (
            'employee(1, "Ada", 10, 120000).\n'
            'employee(2, "Bob", 20, 85000).\n'
            'employee(3, "Cy", 10, 110000).\n'
            'department(10, "Research", "London").\n'
            'department(20, "Ops", "Paris").\n'
            'high_earner(ID, Name, Sal) :- employee(ID, Name, _, Sal), Sal > 100000.\n'
            'emp_loc(Name, Loc) :- employee(_, Name, Dept, _), department(Dept, _, Loc).\n'
            '?- high_earner(_, Name, Sal), emp_loc(Name, "London"), writeln(Name, ":", Sal).\n',
            'Ada:120000\nCy:110000\n',
        ),
        (
            'supervises(1, 2).\n'
            'supervises(2, 3).\n'
            'supervises(3, 4).\n'
            'is_superior(M, E) :- supervises(M, E).\n'
            'is_superior(M, E) :- supervises(M, X), is_superior(X, E).\n'
            '?- is_superior(1, E), write(E, " ").\n',
            '2 3 4 ',
        ),
        (
            'node(a).\n'
            'node(b).\n'
            'blocked(b).\n'
            'open_node(X) :- node(X), not(blocked(X)).\n'
            '?- open_node(N), write(N).\n',
            'a',
        ),
        (
            emit_educe('ED1\n"__INSERT_TABLE__"\tED2\n').replace(D, 'g3X'),
            'ED1\n"g3X"\tED2\n',
        ),
    ],
    'irdata61028': [
        (
            'BEGIN_PROGRAM ;\n'
            '  TOOL_DEF T_GUN ( 0.0, 0.0, 10.0, 0.0, 0.0, 0.0 ) ;\n'
            '  POS_DEF P1 := CARTESIAN ( 3.0, 4.0, -10.0, 0.0, 0.0, 0.0 ) ;\n'
            '  EXEC_MOTION MOTION_TYPE := CP_LIN, TARGET := P1, VELOCITY := 2.5, TOOL := T_GUN ;\n'
            '  SET_IO ( OUT_CH := 12, STATE := ON ) ;\n'
            '  REPORT_POS ;\n'
            'END_PROGRAM ;\n',
            'POS=(3.0,4.0,0.0) DIST=5.00 TIME=2.00 IO[12]=ON\n',
        ),
        (
            'BEGIN_PROGRAM ;\n'
            '  POS_DEF P1 := CARTESIAN ( 30.0, 40.0, 0.0, 0.0, 0.0, 0.0 ) ;\n'
            '  POS_DEF P2 := CARTESIAN ( 30.0, 40.0, 12.0, 0.0, 0.0, 0.0 ) ;\n'
            '  EXEC_MOTION MOTION_TYPE := PTP, TARGET := P1, VELOCITY := 10.0 ;\n'
            '  EXEC_MOTION MOTION_TYPE := CP_LIN, TARGET := P2, VELOCITY := 4.0 ;\n'
            '  REPORT_POS ;\n'
            'END_PROGRAM ;\n',
            'POS=(30.0,40.0,12.0) DIST=62.00 TIME=8.00\n',
        ),
        (
            'BEGIN_PROGRAM ;\n'
            '  SET_IO ( OUT_CH := 1, STATE := OFF ) ;\n'
            '  WRITE ("ROBOT-READY") ;\n'
            'END_PROGRAM ;\n',
            'ROBOT-READY',
        ),
        (
            emit_irdata('IR1\n"__INSERT_TABLE__"\\IR2\n').replace(D, 'h2X'),
            'IR1\n"h2X"\\IR2\n',
        ),
    ],
}

bad = {
    'funlog61028': 'p(1). ?- p(2).',  # failed query
    'featurecpp61028': 'refines class Missing { int x; }; int main() {}',  # refining unknown class
    'educe61028': 'fact(1). ?- fact(2).',  # failed query
    'irdata61028': 'BEGIN_PROGRAM ; EXEC_MOTION TARGET := NO_SUCH_POS ; END_PROGRAM ;',  # unknown position
}

refs = {
    'funlog61028': 'dblp.org/rec/conf/slp/SubrahmanyamY84',
    'featurecpp61028': 'rosettacode.org/wiki/Category:FeatureC%2B%2B',
    'educe61028': 'pldb.io/concepts/educe-star.html',
    'irdata61028': 'en.wikipedia.org/wiki/IRDATA',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp61028b_{k}.js'], tests[k], refs[k])

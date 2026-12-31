import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_miracula(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit "' + _esc_dq(ch) + '"\n')
    parts.append('emit "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('emit "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'miracula62015')


def emit_nectar(raw):
    left, right = raw.split(D)
    parts = ['func main() -> int {\n']
    for ch in _chunk(left):
        parts.append('  put "' + _esc_dq(ch) + '";\n')
    parts.append('  put "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  put "' + _esc_dq(ch) + '";\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'nectar62015')


def emit_oplan(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit "' + _esc_dq(ch) + '";\n')
    parts.append('emit "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('emit "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'oplan62015')


def emit_pasion(raw):
    left, right = raw.split(D)
    parts = ['program Emit;\nbegin\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'pasion62015')


def emit_phl(raw):
    left, right = raw.split(D)
    parts = ['module emit;\nextern printf;\n@Integer main [\n']
    for ch in _chunk(left):
        parts.append('  printf("' + _esc_dq(ch) + '");\n')
    parts.append('  printf("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n]\n')
    return _make_source(raw, ''.join(parts), 'phl62015')


def emit_refinedc(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n']
    for ch in _chunk(left):
        parts.append('  printf("' + _esc_dq(ch) + '");\n')
    parts.append('  printf("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'refinedc62015')


def emit_rol(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('write("' + _esc_dq(ch) + '")')
    items.append('write("' + D + '")')
    for ch in _chunk(right):
        items.append('write("' + _esc_dq(ch) + '")')
    return _make_source(raw, '?- ' + ', '.join(items) + '.\n', 'rol62015')


def emit_samedl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PUT("' + _esc_dq(ch) + '");\n')
    parts.append('PUT("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('PUT("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'samedl62015')


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP62015_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + '.replace(' + json.dumps(m) + ',d),end="")\n'


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP62015_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + '.split(' + json.dumps(m) + ').join(d));\n'


wrap = {
    'miracula62015': emit_miracula,
    'nectar62015': emit_nectar,
    'oplan62015': emit_oplan,
    'pasion62015': emit_pasion,
    'phl62015': emit_phl,
    'refinedc62015': emit_refinedc,
    'rol62015': emit_rol,
    'samedl62015': emit_samedl,
}

SPECS = {
    'miracula62015': (
        'Miracula',
        'Stefan Kahrs LFCS lazy Miranda subset (pattern equations, guards, list comprehensions, infinite streams) / CPython WASI',
        'foldoc.org/Miracula',
        [
            (
                'from n = n : from (n + 1)\n'
                'take 0 _ = []\n'
                'take _ [] = []\n'
                'take n (x : xs) = x : take (n - 1) xs\n'
                '! take 5 (from 10)\n',
                '[10,11,12,13,14]\n',
            ),
            (
                'fac 0 = 1\n'
                'fac n = n * fac (n - 1)\n'
                'evens xs = [y | y <- xs; (y mod 2) == 0]\n'
                '! evens [1..6]\n'
                '! fac 5\n',
                '[2,4,6]\n120\n',
            ),
            (
                'gcd a b = a, a == b\n'
                '        = gcd (a - b) b, a > b\n'
                '        = gcd a (b - a), otherwise\n'
                '! gcd 42 56\n',
                '14\n',
            ),
            (
                emit_miracula('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'f 0 = 1\n! f 2\n',
            '! [1, 2\n',
        ],
    ),
    'nectar62015': (
        'nectar',
        'Nectar language (func/var declarations, control flow, say/put output) / CPython WASI',
        'pldb.io/concepts/nectar.html',
        [
            (
                'func fact(n: int) -> int {\n'
                '  if (n <= 1) { return 1; }\n'
                '  return n * fact(n - 1);\n'
                '}\n'
                'func main() -> int {\n'
                '  say "FACT=", fact(5);\n'
                '  return 0;\n'
                '}\n',
                'FACT=120\n',
            ),
            (
                'func main() -> int {\n'
                '  var i = 1;\n'
                '  var acc = 0;\n'
                '  while (i <= 6) {\n'
                '    if (i % 2 == 0) { acc = acc + i; }\n'
                '    i = i + 1;\n'
                '  }\n'
                '  say acc;\n'
                '  return 0;\n'
                '}\n',
                '12\n',
            ),
            (
                'func main() -> int {\n'
                '  put "A";\n'
                '  put "B";\n'
                '  say "C";\n'
                '  return 0;\n'
                '}\n',
                'ABC\n',
            ),
            (
                emit_nectar('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'func main() -> int {\n  say missing;\n  return 0;\n}\n',
            'func broken( {\n',
        ],
    ),
    'oplan62015': (
        'O-plan',
        'University of Edinburgh O-Plan Task Formalism (TF) HTN planner (schema, expands, network, order, effects) / CPython WASI',
        'aiai.ed.ac.uk/project/oplan/',
        [
            (
                'schema build_house;\n'
                '  vars ?site;\n'
                '  expands (build ?site);\n'
                '  network\n'
                '    n1 (lay_foundation ?site),\n'
                '    n2 (erect_walls ?site),\n'
                '    n3 (put_roof ?site);\n'
                '  order n1 -> n2, n2 -> n3;\n'
                '  conditions (cleared ?site);\n'
                '  effects (built ?site);\n'
                'end_schema;\n'
                'init (cleared lotA);\n'
                'plan (build lotA);\n',
                '1:(lay_foundation lotA)\n2:(erect_walls lotA)\n3:(put_roof lotA)\n',
            ),
            (
                'schema ship_pkg;\n'
                '  vars ?p, ?dst;\n'
                '  expands (deliver ?p ?dst);\n'
                '  network\n'
                '    a (pack ?p),\n'
                '    b (label ?p ?dst),\n'
                '    c (dispatch ?p ?dst);\n'
                '  order b -> c, a -> b;\n'
                'end_schema;\n'
                'plan (deliver box1 NYC);\n',
                '1:(pack box1)\n2:(label box1 NYC)\n3:(dispatch box1 NYC)\n',
            ),
            (
                'schema step_a;\n'
                '  expands (prep ?x);\n'
                '  effects (ready ?x);\n'
                'end_schema;\n'
                'schema step_b;\n'
                '  expands (run ?x);\n'
                '  conditions (ready ?x);\n'
                'end_schema;\n'
                'schema pipeline;\n'
                '  expands (job ?x);\n'
                '  network p (prep ?x), r (run ?x);\n'
                '  order p -> r;\n'
                'end_schema;\n'
                'plan (job unit7);\n',
                '1:(prep unit7)\n2:(run unit7)\n',
            ),
            (
                emit_oplan('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'schema cyc; expands (go); network a (x), b (y); order a -> b, b -> a; end_schema;\nplan (go);\n',
            'plan (unmatched_goal);\n',
        ],
    ),
    'pasion62015': (
        'PASION',
        'Raczynski Pascal discrete-event simulation language (program, process, events/event, time, schedule, run_sim) / CPython WASI',
        'pldb.io/concepts/pasion.html',
        [
            (
                'program Sim1;\n'
                'process Client;\n'
                'events\n'
                '  event Arrival;\n'
                '  begin\n'
                '    writeln("ARR:", time);\n'
                '    schedule(Departure, 2.5);\n'
                '  end;\n'
                '  event Departure;\n'
                '  begin\n'
                '    writeln("DEP:", time);\n'
                '    terminate;\n'
                '  end;\n'
                'end;\n'
                'begin\n'
                '  init_sim;\n'
                '  generate(Client, 1.0);\n'
                '  run_sim;\n'
                'end.\n',
                'ARR:1.0\nDEP:3.5\n',
            ),
            (
                'program SimCount;\n'
                'var total: integer;\n'
                'process Job;\n'
                'events\n'
                '  event Tick;\n'
                '  begin\n'
                '    total := total + 1;\n'
                '    if total < 3 then schedule(Tick, 1.0);\n'
                '  end;\n'
                'end;\n'
                'begin\n'
                '  init_sim;\n'
                '  total := 0;\n'
                '  generate(Job, 0.0);\n'
                '  run_sim;\n'
                '  writeln("TOTAL=", total, " T=", time);\n'
                'end.\n',
                'TOTAL=3 T=2.0\n',
            ),
            (
                'program Calc;\n'
                'var i, acc: integer;\n'
                'begin\n'
                '  acc := 1;\n'
                '  for i := 1 to 5 do acc := acc * i;\n'
                '  writeln(acc);\n'
                'end.\n',
                '120\n',
            ),
            (
                emit_pasion('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'program Bad;\nbegin\n  generate(NoSuchProc, 1.0);\nend.\n',
            'program Unclosed;\nbegin\n  writeln("x")\n',
        ],
    ),
    'phl62015': (
        'PHL',
        'Pegged High-level Language (module, extern printf, class @Name, field getters/setters, :: calls) / CPython WASI',
        'rosettacode.org/wiki/Category:PHL',
        [
            (
                'module classes;\n'
                'extern printf;\n'
                'class @MyClass {\n'
                '  field @Integer myField { get: get_myField, set: set_myField };\n'
                '  new [ this.set_myField(2); ]\n'
                '  @Void method [ this.set_myField(this::get_myField() + 1); ]\n'
                '};\n'
                '@Integer main [\n'
                '  var obj = new @MyClass;\n'
                '  printf("obj.myField = %d\\n", obj::get_myField());\n'
                '  obj::method();\n'
                '  printf("obj.myField = %d\\n", obj::get_myField());\n'
                '  return 0;\n'
                ']\n',
                'obj.myField = 2\nobj.myField = 3\n',
            ),
            (
                'module fact;\n'
                'extern printf;\n'
                '@Integer fact(@Integer n) [\n'
                '  if (n <= 1) [ return 1; ]\n'
                '  return n * fact(n - 1);\n'
                ']\n'
                '@Integer main [\n'
                '  printf("%d\\n", fact(6));\n'
                '  return 0;\n'
                ']\n',
                '720\n',
            ),
            (
                'module looptest;\n'
                'extern printf;\n'
                '@Integer main [\n'
                '  var i = 1;\n'
                '  var s = 0;\n'
                '  while (i <= 5) [\n'
                '    s = s + i;\n'
                '    i = i + 1;\n'
                '  ]\n'
                '  printf("S=%d\\n", s);\n'
                '  return 0;\n'
                ']\n',
                'S=15\n',
            ),
            (
                emit_phl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'module bad;\n@Integer main [ printf("%d", undefVar); return 0; ]\n',
            'module broken;\n@Integer main [\n',
        ],
    ),
    'refinedc62015': (
        'Refined C',
        'MPI-SWS RefinedC refinement/ownership C ([[rc::args]], &own<T> alias check, pointers, C statements) / CPython WASI',
        'pldb.io/concepts/refined-c.html',
        [
            (
                '[[rc::parameters("p1 : loc", "p2 : loc")]]\n'
                '[[rc::args("p1 @ &own<int<i32>>", "p2 @ &own<int<i32>>")]]\n'
                '[[rc::ensures("own p1 : int<i32>", "own p2 : int<i32>")]]\n'
                'void int_ptrs(int* p1, int* p2) {\n'
                '  *p1 = 1;\n'
                '  *p2 = *p2 + 42;\n'
                '}\n'
                'int main() {\n'
                '  int a = 10;\n'
                '  int b = 8;\n'
                '  int_ptrs(&a, &b);\n'
                '  printf("%d:%d\\n", a, b);\n'
                '  return 0;\n'
                '}\n',
                '1:50\n',
            ),
            (
                'int fact(int n) {\n'
                '  int acc = 1;\n'
                '  while (n > 1) { acc = acc * n; n = n - 1; }\n'
                '  return acc;\n'
                '}\n'
                'int main() {\n'
                '  printf("F=%d\\n", fact(5));\n'
                '  return 0;\n'
                '}\n',
                'F=120\n',
            ),
            (
                'int main() {\n'
                '  int k = 7;\n'
                '  if (k % 2 == 1) puts("ODD"); else puts("EVEN");\n'
                '  return 0;\n'
                '}\n',
                'ODD\n',
            ),
            (
                emit_refinedc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '[[rc::args("p1 @ &own<int<i32>>", "p2 @ &own<int<i32>>")]]\n'
            'void clash(int* p1, int* p2) { *p1 = 1; *p2 = 2; }\n'
            'int main() { int a = 0; clash(&a, &a); return 0; }\n',
            'int main() { int x = \n',
        ],
    ),
    'rol62015': (
        'ROL',
        'Mengchi Liu Rule-based Object Language (class/isa schemas, o+ defaults, object facts, :- deductive rules) / CPython WASI',
        'pldb.io/concepts/rol.html',
        [
            (
                'class person [ name => string, birthyear o+ 1945 ]\n'
                'class employee isa person [ salary => integer ]\n'
                'bob : employee [ name -> "Bob Smith", salary -> 55000 ]\n'
                'alice : employee [ name -> "Alice", birthyear -> 1980, salary -> 40000 ]\n'
                'high_earner(X, Y) :- X : employee [ name -> N, salary -> S, birthyear -> Y ], S > 50000.\n'
                '?- high_earner(Who, Yr), writeln(Who, ":", Yr).\n',
                'bob:1945\n',
            ),
            (
                'class item [ price => integer, tax o+ 5 ]\n'
                'pen : item [ price -> 20 ]\n'
                'total(X, T) :- X : item [ price -> P, tax -> Tx ], T is P + Tx.\n'
                '?- total(pen, T), writeln("TOTAL=", T).\n',
                'TOTAL=25\n',
            ),
            (
                'edge(n1, n2).\n'
                'edge(n2, n3).\n'
                'reach(X, Y) :- edge(X, Y).\n'
                'reach(X, Z) :- edge(X, Y), reach(Y, Z).\n'
                '?- reach(n1, n3), writeln("OK").\n',
                'OK\n',
            ),
            (
                emit_rol('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class item [ price => integer ]\npen : item [ price -> 10 ]\n?- pen : item [ price -> 99 ].\n',
            'class broken [ x => \n',
        ],
    ),
    'samedl62015': (
        'SAMeDL',
        'ISO/IEC 12227 SQL Ada Module Description Language (MODULE, PROCEDURE, SQL SELECT/INSERT INTO) / CPython WASI',
        'adahome.com/Resources/SAMeDL',
        [
            (
                'MODULE personnel_module;\n'
                '  LANGUAGE ADA;\n'
                '  AUTHORIZATION "DB_ADMIN";\n'
                '  DECLARE\n'
                '    EMP_ID INTEGER;\n'
                '    EMP_NAME CHARACTER VARYING(30);\n'
                '  PROCEDURE get_emp(IN p_id INTEGER, OUT p_name CHARACTER VARYING(30), OUT p_sal INTEGER);\n'
                '    SQL SELECT emp_name, salary INTO :p_name, :p_sal FROM employees WHERE id = :p_id;\n'
                'END_MODULE;\n'
                'CREATE TABLE employees (id INTEGER, emp_name CHARACTER VARYING(30), salary INTEGER);\n'
                'INSERT INTO employees VALUES (101, "Ada", 95000);\n'
                'INSERT INTO employees VALUES (102, "Bob", 72000);\n'
                'CALL personnel_module.get_emp(101, out_name, out_sal);\n'
                'PUTLN(out_name, ":", out_sal);\n',
                'Ada:95000\n',
            ),
            (
                'MODULE inv;\n'
                '  LANGUAGE ADA;\n'
                '  PROCEDURE add_part(IN pid INTEGER, IN pname CHARACTER VARYING(20), IN qty INTEGER);\n'
                '    SQL INSERT INTO parts VALUES (:pid, :pname, :qty);\n'
                '  PROCEDURE find_qty(IN pid INTEGER, OUT q INTEGER);\n'
                '    SQL SELECT qty INTO :q FROM parts WHERE id = :pid;\n'
                'END_MODULE;\n'
                'CREATE TABLE parts (id INTEGER, pname CHARACTER VARYING(20), qty INTEGER);\n'
                'CALL inv.add_part(7, "Bolt", 42);\n'
                'CALL inv.find_qty(7, res_q);\n'
                'PUTLN("QTY=", res_q);\n',
                'QTY=42\n',
            ),
            (
                'PUT("X");\n'
                'PUT("Y");\n'
                'PUTLN("Z");\n',
                'XYZ\n',
            ),
            (
                emit_samedl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'MODULE m; PROCEDURE q(IN x INTEGER, OUT y INTEGER); SQL SELECT val INTO :y FROM t WHERE id = :x; END_MODULE;\n'
            'CREATE TABLE t (id INTEGER, val INTEGER);\n'
            'CALL m.q(999, outv);\n',
            'MODULE broken;\nLANGUAGE ADA;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62015a.py', k], tests, ref)

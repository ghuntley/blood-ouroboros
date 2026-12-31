import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw):
    assert raw.isascii() and raw.count(D) == 1
    out = Source(code)
    out.raw = raw
    assert out.isascii() and out.count(D) == 1
    return out


def _sq_runs(s):
    """Split ASCII string into ('safe_run', bytes_or_str) tokens without single quotes or control chars."""
    out = []
    run = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != "'":
            run.append(ch)
        else:
            if run:
                out.append((True, ''.join(run)))
                run = []
            out.append((False, o))
    if run:
        out.append((True, ''.join(run)))
    return out


def _plm_items(s):
    items = []
    for is_run, val in _sq_runs(s):
        if is_run:
            items.append("'" + val + "'")
        else:
            items.append(f'0{val:02X}H')
    return items


def emit_plm(raw):
    left, right = raw.split(D)
    parts = _plm_items(left) + ["'" + D + "'"] + _plm_items(right)
    code = (
        'PROG: DO;\n'
        '  DECLARE T(*) BYTE DATA(' + ','.join(parts) + ');\n'
        '  DECLARE I DWORD;\n'
        '  DO I = 0 TO LAST(T);\n'
        '    OUTPUT(1) = T(I);\n'
        '  END;\n'
        'END PROG;\n'
    )
    return _make_source(code, raw)


def _pl11_items(s):
    items = []
    for is_run, val in _sq_runs(s):
        if is_run:
            items.append("'" + val + "'")
        else:
            items.append(str(val))
    return items


def emit_pl11(raw):
    left, right = raw.split(D)
    parts = _pl11_items(left) + ["'" + D + "'"] + _pl11_items(right)
    code = (
        'BEGIN\n'
        '  BYTE ARRAY S = (' + ','.join(parts) + ');\n'
        '  WRITE(S);\n'
        'END.\n'
    )
    return _make_source(code, raw)


def _aspol_stmts(s):
    stmts = []
    for is_run, val in _sq_runs(s):
        if is_run:
            stmts.append("write('" + val + "');")
        else:
            stmts.append(f'putch({val});')
    return stmts


def emit_aspol(raw):
    left, right = raw.split(D)
    body = _aspol_stmts(left) + ["write('" + D + "');"] + _aspol_stmts(right)
    code = 'sim table_emit;\nbegin\n  ' + '\n  '.join(body) + '\nend.\n'
    return _make_source(code, raw)


def _rigal_items(s):
    items = []
    for is_run, val in _sq_runs(s):
        if is_run:
            items.append("'" + val + "'")
        else:
            items.append(f'#CHR({val})')
    return items


def emit_rigal(raw):
    left, right = raw.split(D)
    parts = _rigal_items(left) + ["'" + D + "'"] + _rigal_items(right)
    code = '#main\n  OUT << ' + ' '.join(parts) + ';\n##\n'
    return _make_source(code, raw)


def _iitran_items(s):
    items = []
    for is_run, val in _sq_runs(s):
        if is_run:
            items.append("'" + val + "'")
        else:
            items.append(f'CHAR({val})')
    return items


def emit_iitran(raw):
    left, right = raw.split(D)
    lines = []
    l_items = _iitran_items(left)
    r_items = _iitran_items(right)
    for i in range(0, len(l_items), 32):
        lines.append('PRINT ' + ', '.join(l_items[i:i + 32]))
    lines.append("PRINT '" + D + "'")
    for i in range(0, len(r_items), 32):
        lines.append('PRINT ' + ', '.join(r_items[i:i + 32]))
    code = '\n'.join(lines) + '\nSTOP\n'
    return _make_source(code, raw)


def _ti_escape(s):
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
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)


def emit_titanium(raw):
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('System.out.print("' + _ti_escape(left) + '");')
    stmts.append('System.out.print("' + D + '");')
    if right:
        stmts.append('System.out.print("' + _ti_escape(right) + '");')
    code = 'public class Main {\n  public static void main(String[] args) {\n    ' + '\n    '.join(stmts) + '\n  }\n}\n'
    return _make_source(code, raw)


def _unused_tag(s):
    i = 0
    while f'@@T{i}@@' in s:
        i += 1
    return f'@@T{i}@@'


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({json.dumps(body)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {
    'plm60006': emit_plm,
    'pl1160006': emit_pl11,
    'aspol60006': emit_aspol,
    'rigal60006': emit_rigal,
    'iitran60006': emit_iitran,
    'titanium60006': emit_titanium,
}

labels = {
    'plm60006': ['PL/M', 'Intel 8080/8086 systems language / C17 WASI'],
    'pl1160006': ['PL-11', 'CERN PDP-11 high-level assembler / C17 WASI'],
    'aspol60006': ['ASPOL', 'CDC discrete-event process simulation language / C17 WASI'],
    'rigal60006': ['RIGAL', 'Auguston rule-based AST pattern-matching language / C17 WASI'],
    'iitran60006': ['IITRAN', 'IIT student-oriented procedural language / C17 WASI'],
    'titanium60006': ['Titanium', 'UC Berkeley parallel Java dialect with Point/RectDomain / C17 WASI'],
}

tests = {
    'plm60006': [
        (
            "PROG: DO;\n"
            "  DECLARE DCL LITERALLY 'DECLARE';\n"
            "  DCL (A, B) BYTE;\n"
            "  DCL MSG(*) BYTE DATA('OK:');\n"
            "  DCL I BYTE;\n"
            "  FACT: PROCEDURE(N) ADDRESS;\n"
            "    DECLARE N BYTE;\n"
            "    IF N <= 1 THEN RETURN 1;\n"
            "    RETURN N * FACT(N - 1);\n"
            "  END FACT;\n"
            "  DO I = 0 TO LAST(MSG); OUTPUT(1) = MSG(I); END;\n"
            "  A = FACT(4);\n"
            "  B = 2;\n"
            "  DO CASE B;\n"
            "    OUTPUT(1) = 'X';\n"
            "    OUTPUT(1) = 'Y';\n"
            "    OUTPUT(1) = '0' + (A / 10);\n"
            "  END;\n"
            "  OUTPUT(1) = '0' + (A MOD 10);\n"
            "END PROG;",
            'OK:24',
        ),
        (
            "M: DO;\n"
            "  DECLARE X BYTE, PTR ADDRESS, V BASED PTR BYTE;\n"
            "  X = 65;\n"
            "  PTR = .X;\n"
            "  V = V + 3;\n"
            "  OUTPUT(1) = X;\n"
            "  OUTPUT(1) = LOW(0142H);\n"
            "END M;",
            'DB',
        ),
        (
            "S: DO;\n"
            "  DECLARE B(4) BYTE DATA('AB', 43H, '$');\n"
            "  CALL BDOS(9, .B);\n"
            "  CALL BDOS(2, 10);\n"
            "END S;",
            'ABC\n',
        ),
        (
            "L: DO;\n"
            "  DECLARE (K, S) ADDRESS;\n"
            "  S = 0;\n"
            "  DO K = 1 TO 10 BY 2; S = S + K; END;\n"
            "  OUTPUT(1) = '0' + (S / 10);\n"
            "  OUTPUT(1) = '0' + (S MOD 10);\n"
            "END L;",
            '25',
        ),
    ],
    'pl1160006': [
        (
            "BEGIN\n"
            "  COMMENT PDP-11 register and REF parameter test;\n"
            "  BYTE ARRAY MSG = ('R0=', 65);\n"
            "  PROCEDURE INC(REF A);\n"
            "  BEGIN\n"
            "    A := A + 10;\n"
            "  END;\n"
            "  R0 := #20;\n"
            "  INC(REF(R0));\n"
            "  WRITE(MSG, ':', R0);\n"
            "END.",
            'R0=A:42',
        ),
        (
            "BEGIN\n"
            "  INTEGER I, S;\n"
            "  S := 0;\n"
            "  FOR I := 1 STEP 2 UNTIL 9 DO S := S + I;\n"
            "  WRITE('S=', S);\n"
            "END.",
            'S=25',
        ),
        (
            "BEGIN\n"
            "  INTEGER ARRAY A(4);\n"
            "  INTEGER I;\n"
            "  FOR I := 0 STEP 1 UNTIL LAST(A) DO A(I) := (I + 1) * 10;\n"
            "  WRITE(A(2), '+', A(3));\n"
            "END.",
            '30+40',
        ),
        (
            "BEGIN\n"
            "  BYTE B;\n"
            "  B := 72;\n"
            "  OUTCH(B);\n"
            "  OUTCH(105);\n"
            "END.",
            'Hi',
        ),
    ],
    'aspol60006': [
        (
            "sim cpu_sched;\n"
            "facility cpu;\n"
            "process job(id, dur);\n"
            "begin\n"
            "  reserve cpu;\n"
            "  writeln('J', id, '@', time);\n"
            "  hold(dur);\n"
            "  release cpu;\n"
            "  writeln('D', id, '@', time);\n"
            "end;\n"
            "begin\n"
            "  initiate job(1, 5);\n"
            "  hold(1);\n"
            "  initiate job(2, 3);\n"
            "end.",
            'J1@0\nD1@5\nJ2@5\nD2@8\n',
        ),
        (
            "sim mem_pool;\n"
            "storage ram(10);\n"
            "process task(id, need, dur);\n"
            "begin\n"
            "  allocate(need) from ram;\n"
            "  writeln('A', id, '@', time);\n"
            "  hold(dur);\n"
            "  deallocate(need) from ram;\n"
            "end;\n"
            "begin\n"
            "  initiate task(1, 6, 4);\n"
            "  initiate task(2, 6, 2);\n"
            "end.",
            'A1@0\nA2@4\n',
        ),
        (
            "sim sync_ev;\n"
            "event ready;\n"
            "process waiter;\n"
            "begin\n"
            "  wait ready;\n"
            "  write('W@', time);\n"
            "end;\n"
            "begin\n"
            "  initiate waiter;\n"
            "  hold(7);\n"
            "  set ready;\n"
            "end.",
            'W@7',
        ),
        (
            "sim loop_sim;\n"
            "integer i, s;\n"
            "begin\n"
            "  s := 0;\n"
            "  for i := 1 to 5 do s := s + i * i;\n"
            "  write('SS=', s);\n"
            "end.",
            'SS=55',
        ),
    ],
    'rigal60006': [
        (
            "#eval\n"
            "  (. '+' $a $b .) -> RETURN #eval($a) + #eval($b); ;;\n"
            "  (. '*' $a $b .) -> RETURN #eval($a) * #eval($b); ;;\n"
            "  $n -> RETURN $n;\n"
            "##\n"
            "#main\n"
            "  $ast := (. '+' 20 (. '*' 2 11 .) .);\n"
            "  OUT << 'RES=' #eval($ast);\n"
            "##",
            'RES=42',
        ),
        (
            "#collect\n"
            "  (. 'KEEP' <* $xs *> 'END' .) -> RETURN $xs; ;;\n"
            "  ONFAIL RETURN (. 'NONE' .);\n"
            "##\n"
            "#main\n"
            "  $r := #collect((. 'KEEP' 'A' 'B' 'C' 'END' .));\n"
            "  FORALL $x IN $r DO OUT << $x; OD;\n"
            "  OUT << ':' #LEN($r);\n"
            "##",
            'ABC:3',
        ),
        (
            "#pair_eq\n"
            "  (. $x $x .) -> RETURN 'SAME'; ;;\n"
            "  (. $x $y .) -> RETURN 'DIFF';\n"
            "##\n"
            "#main\n"
            "  OUT << #pair_eq((. 5 5 .)) '/' #pair_eq((. 5 6 .));\n"
            "##",
            'SAME/DIFF',
        ),
        (
            "#main\n"
            "  $lst := (. 10 .);\n"
            "  $lst !:= 20;\n"
            "  $lst !:= 30;\n"
            "  $sum := 0;\n"
            "  FORALL $v IN $lst DO\n"
            "    IF $v > 15 -> $sum := $sum + $v; FI;\n"
            "  OD;\n"
            "  OUT <] $sum;\n"
            "##",
            '50\n',
        ),
    ],
    'iitran60006': [
        (
            "INTEGER I, SUM = 0\n"
            "CHARACTER MSG = 'SUM='\n"
            "DO I = 1 TO 6\n"
            "  SUM = SUM + I\n"
            "END\n"
            "PRINT MSG, SUM\n"
            "STOP\n"
            "PRINT 'DEAD'",
            'SUM=21',
        ),
        (
            "PROCEDURE FIB(N)\n"
            "  IF N <= 1 THEN\n"
            "    RETURN N\n"
            "  END\n"
            "  RETURN FIB(N - 1) + FIB(N - 2)\n"
            "END\n"
            "PRINT 'F7=', FIB(7)",
            'F7=13',
        ),
        (
            "CHARACTER S = 'IITRAN/360'\n"
            "PRINT SUBSTR(S, 1, 6), ':', LENGTH(S)",
            'IITRAN:10',
        ),
        (
            "INTEGER A(4), I\n"
            "DO I = 1 TO 4\n"
            "  A(I) = I * I\n"
            "END\n"
            "PRINTLN A(3) + A(4)",
            '25\n',
        ),
    ],
    'titanium60006': [
        (
            'immutable class Pair {\n'
            '  public final int a;\n'
            '  public final int b;\n'
            '  public Pair(int x, int y) { a = x; b = y; }\n'
            '  public int sum() { return a + b; }\n'
            '}\n'
            'public class Main {\n'
            '  public static void main(String[] args) {\n'
            '    RectDomain<2> D = [1:2, 1:3];\n'
            '    int [2d] grid = new int[D];\n'
            '    foreach (p in D) {\n'
            '      grid[p] = p[0] * 10 + p[1];\n'
            '    }\n'
            '    Pair pr = new Pair(grid[[2, 1]], grid[[2, 3]]);\n'
            '    System.out.println("P=" + Ti.thisProc() + "/" + Ti.numProcs() + ":" + pr.sum());\n'
            '  }\n'
            '}',
            'P=0/1:44\n',
        ),
        (
            'public class Main {\n'
            '  public static void main(String[] args) {\n'
            '    RectDomain<1> R = [0:6:2];\n'
            '    int s = 0;\n'
            '    foreach (p in R) { s = s + p[0]; }\n'
            '    System.out.print("S=" + s + ":" + R.size());\n'
            '  }\n'
            '}',
            'S=12:4',
        ),
        (
            'public class Main {\n'
            '  public static int fact(int n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '  }\n'
            '  public static void main(String[] args) {\n'
            '    Point<2> p = [3, 2] + [2, -2];\n'
            '    System.out.print(fact(p[0]));\n'
            '  }\n'
            '}',
            '120',
        ),
        (
            'public class Main {\n'
            '  public static void main(String[] args) {\n'
            '    int x = broadcast 42 from 0;\n'
            '    Ti.barrier();\n'
            '    System.out.print((char)(x + 23));\n'
            '  }\n'
            '}',
            'A',
        ),
    ],
}

bad = {
    'plm60006': [
        'PROG: DO; DECLARE X BYTE; X = 10 / 0; END PROG;',
        'PROG: DO; Y = 5; END PROG;',
        'PROG: DO; DECLARE X BYTE;',
    ],
    'pl1160006': [
        'BEGIN INTEGER X; X := 10 / 0; END.',
        'BEGIN Y := 5; END.',
        'BEGIN INTEGER X; X := ; END.',
    ],
    'aspol60006': [
        'begin integer x; x := 1 div 0; end.',
        'begin reserve missing_fac; end.',
        'begin integer x;',
    ],
    'rigal60006': [
        '#main $x := 1 / 0; ##',
        '#helper OUT << 1; ##',
        '#main OUT << "unterminated; ##',
    ],
    'iitran60006': [
        'INTEGER X\nX = 1 / 0',
        'PRINT UNDECLARED_VAR',
        'DO I = 1 TO 3\nPRINT I',
    ],
    'titanium60006': [
        'public class Main { public static void main(String[] args) { int x = 1 / 0; } }',
        'public class Main { public static void main(String[] args) { int x = unknownVar; } }',
        'public class Main { public static void main(String[] args) {',
    ],
}

refs = {
    'plm60006': 'en.wikipedia.org/wiki/PL/M',
    'pl1160006': 'en.wikipedia.org/wiki/PL-11',
    'aspol60006': 'pldb.io/concepts/aspol.html',
    'rigal60006': 'pldb.io/concepts/rigal.html',
    'iitran60006': 'en.wikipedia.org/wiki/IITRAN',
    'titanium60006': 'pldb.io/concepts/titanium.html',
}

vms = {
    'plm60006': 'exp60006a',
    'pl1160006': 'exp60006b',
    'aspol60006': 'exp60006c',
    'rigal60006': 'exp60006d',
    'iitran60006': 'exp60006e',
    'titanium60006': 'exp60006f',
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(s)) >= 2 for s in zip(*ts)), k
        reg(k, vms[k], [], ts, refs[k])

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _esc_cstr(s):
    out = []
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
    return "".join(out)


def _esc_bmax(s):
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == "~":
            cur.append("~~")
        elif ch == '"':
            cur.append("~q")
        elif ch == "\n":
            cur.append("~n")
        elif ch == "\r":
            cur.append("~r")
        elif ch == "\t":
            cur.append("~t")
        elif o < 32 or o >= 127:
            if cur:
                parts.append('"' + "".join(cur) + '"')
                cur = []
            parts.append(f"Chr({o})")
        else:
            cur.append(ch)
    if cur:
        parts.append('"' + "".join(cur) + '"')
    if not parts:
        return '""'
    return "+".join(parts)


def emit_blitzmax(raw):
    left, right = raw.split(D) if D in raw else ("", "")
    lines = ["SuperStrict"]
    for c in _chunk(left):
        lines.append(f"WriteStdout({_esc_bmax(c)})")
    lines.append(f'WriteStdout("{D}")')
    for c in _chunk(right):
        lines.append(f"WriteStdout({_esc_bmax(c)})")
    return _make_source(raw, "\n".join(lines) + "\n", "blitzmax66000")


def emit_niosii(raw):
    left, right = raw.split(D)
    lines = [".data", "msg_start:"]
    for c in _chunk(left):
        lines.append(f'.ascii "{_esc_cstr(c)}"')
    lines.append(f'.ascii "{D}"')
    for c in _chunk(right):
        lines.append(f'.ascii "{_esc_cstr(c)}"')
    lines.extend([
        "msg_end:",
        ".text",
        ".global _start",
        "_start:",
        "  movia r5, msg_start",
        "  movia r6, msg_end",
        "  sub r6, r6, r5",
        "  movi r4, 1",
        "  movi r2, 4",
        "  trap",
        "  movi r4, 0",
        "  movi r2, 1",
        "  trap",
    ])
    return _make_source(raw, "\n".join(lines) + "\n", "niosii66000")


def emit_lispkit(raw):
    left, right = raw.split(D)
    calls = [f'(WRITE "{_esc_cstr(c)}")' for c in _chunk(left)]
    calls.append(f'(WRITE "{D}")')
    calls.extend(f'(WRITE "{_esc_cstr(c)}")' for c in _chunk(right))
    return _make_source(raw, "(SEQ\n  " + "\n  ".join(calls) + ")\n", "lispkit66000")


def _pascal_lit(s):
    if not s:
        return "''"
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            cur.append("''")
        elif o < 32 or o >= 127:
            if cur:
                parts.append("'" + "".join(cur) + "'")
                cur = []
            parts.append(f"#{o}")
        else:
            cur.append(ch)
    if cur:
        parts.append("'" + "".join(cur) + "'")
    return "".join(parts)


def emit_bnrpascal(raw):
    left, right = raw.split(D)
    stmts = ["PROGRAM TableOut;", "BEGIN"]
    for c in _chunk(left):
        stmts.append(f"  Write({_pascal_lit(c)});")
    stmts.append(f"  Write('{D}');")
    for c in _chunk(right):
        stmts.append(f"  Write({_pascal_lit(c)});")
    stmts.append("END.")
    return _make_source(raw, "\n".join(stmts) + "\n", "bnrpascal66000")


def _fortran_expr(s):
    if not s:
        return "''"
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            cur.append("''")
        elif o < 32 or o >= 127:
            if cur:
                parts.append("'" + "".join(cur) + "'")
                cur = []
            parts.append(f"CHAR({o})")
        else:
            cur.append(ch)
    if cur:
        parts.append("'" + "".join(cur) + "'")
    return "//".join(parts)


def emit_refinedfortran(raw):
    left, right = raw.split(D)
    lines = ["      PROGRAM TBLOUT"]
    for c in _chunk(left, 16384):
        lines.append(f"      WRITE(*, '(A,$)') {_fortran_expr(c)}")
    lines.append(f"      WRITE(*, '(A,$)') '{D}'")
    for c in _chunk(right, 16384):
        lines.append(f"      WRITE(*, '(A,$)') {_fortran_expr(c)}")
    lines.append("      END")
    return _make_source(raw, "\n".join(lines) + "\n", "refinedfortran66000")


def _extalgol_items(s):
    if not s:
        return ['""']
    items = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            cur.append('""')
        elif o < 32 or o >= 127:
            if cur:
                items.append('"' + "".join(cur) + '"')
                cur = []
            items.append(f"CHAR({o})")
        else:
            cur.append(ch)
    if cur:
        items.append('"' + "".join(cur) + '"')
    return items


def emit_extalgol(raw):
    left, right = raw.split(D)
    lines = ["BEGIN", "  FILE OUT (KIND=REMOTE);"]
    for c in _chunk(left, 16384):
        lines.append("  WRITE(OUT, *, " + ", ".join(_extalgol_items(c)) + ");")
    lines.append(f'  WRITE(OUT, *, "{D}");')
    for c in _chunk(right, 16384):
        lines.append("  WRITE(OUT, *, " + ", ".join(_extalgol_items(c)) + ");")
    lines.append("END.")
    return _make_source(raw, "\n".join(lines) + "\n", "extalgol66000")


def _st_stmts(s):
    stmts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            cur.append("''")
        elif (o < 32 and o not in (9, 10)) or o >= 127:
            if cur:
                stmts.append("Transcript show: '" + "".join(cur) + "'.")
                cur = []
            stmts.append(f"Transcript nextPut: (Character value: {o}).")
        else:
            cur.append(ch)
    if cur:
        stmts.append("Transcript show: '" + "".join(cur) + "'.")
    return stmts


def emit_tssmalltalk(raw):
    left, right = raw.split(D)
    stmts = []
    for c in _chunk(left, 16384):
        stmts.extend(_st_stmts(c))
    stmts.append(f"Transcript show: '{D}'.")
    for c in _chunk(right, 16384):
        stmts.extend(_st_stmts(c))
    return _make_source(raw, "\n".join(stmts) + "\n", "tssmalltalk66000")


wrap = {
    "blitzmax66000": emit_blitzmax,
    "niosii66000": emit_niosii,
    "lispkit66000": emit_lispkit,
    "bnrpascal66000": emit_bnrpascal,
    "refinedfortran66000": emit_refinedfortran,
    "extalgol66000": emit_extalgol,
    "tssmalltalk66000": emit_tssmalltalk,
}


SPECS = {
    "blitzmax66000": (
        "BlitzMax",
        "Statically-typed OOP BASIC-family compiled language (SuperStrict, Type/Field/Method, tilde escapes, WriteStdout/Print) / CPython WASI",
        "https://en.wikipedia.org/wiki/BlitzMax",
        [
            (
                "SuperStrict\n"
                "Type TCnt\n"
                "  Field total:Int\n"
                "  Method Add:Int(v:Int)\n"
                "    total = total + v\n"
                "    Return total\n"
                "  End Method\n"
                "End Type\n"
                "Local c:TCnt = New TCnt\n"
                "c.Add(10)\n"
                "WriteStdout(\"A:\" + String(c.Add(15)) + \"~n\")\n",
                "A:25\n",
            ),
            (
                "SuperStrict\n"
                "Function Fact:Int(n:Int)\n"
                "  If n <= 1 Then Return 1\n"
                "  Return n * Fact(n - 1)\n"
                "End Function\n"
                "Print \"7!=\" + String(Fact(7))\n",
                "7!=5040\n",
            ),
            (
                "SuperStrict\n"
                "Local sum:Int = 0\n"
                "For Local i:Int = 1 To 5\n"
                "  Select i Mod 2\n"
                "    Case 0\n"
                "      sum = sum + i * 10\n"
                "    Default\n"
                "      sum = sum + i\n"
                "  End Select\n"
                "Next\n"
                "Print \"sum=\" + String(sum)\n",
                "sum=69\n",
            ),
            (
                "SuperStrict\n"
                "Local arr:Int[] = [3, 6, 9]\n"
                "WriteStdout(\"q=~q\" + String(arr[1] + arr.Length) + \"~q\")\n",
                "q=\"9\"",
            ),
        ],
        "SuperStrict\nLocal x:Int = missing_var\nPrint x\n",
    ),
    "niosii66000": (
        "Nios II",
        "Altera/Intel 32-bit RISC soft-core processor ISA & assembly (.data/.text, movia/ldb/stwio JTAG UART, trap syscalls) / CPython WASI",
        "https://en.wikipedia.org/wiki/Nios_II",
        [
            (
                ".data\n"
                "msg: .asciz \"UART:OK\\n\"\n"
                ".text\n"
                ".global _start\n"
                "_start:\n"
                "  movia r4, 0x10001000\n"
                "  movia r5, msg\n"
                "loop:\n"
                "  ldbu r6, 0(r5)\n"
                "  beq r6, zero, done\n"
                "  stwio r6, 0(r4)\n"
                "  addi r5, r5, 1\n"
                "  br loop\n"
                "done:\n"
                "  break\n",
                "UART:OK\n",
            ),
            (
                ".data\n"
                "buf: .byte 66, 73, 84, 58, 49, 51, 10\n"
                "buf_end:\n"
                ".text\n"
                ".global _start\n"
                "_start:\n"
                "  movia r5, buf\n"
                "  movia r6, buf_end\n"
                "  sub r6, r6, r5\n"
                "  movi r4, 1\n"
                "  movi r2, 4\n"
                "  trap\n"
                "  break\n",
                "BIT:13\n",
            ),
            (
                ".text\n"
                ".global _start\n"
                "_start:\n"
                "  movia r4, 0x10001000\n"
                "  movi r8, 1\n"
                "  movi r9, 5\n"
                "sum_lp:\n"
                "  bgt r9, zero, cont\n"
                "  br emit\n"
                "cont:\n"
                "  add r8, r8, r9\n"
                "  subi r9, r9, 1\n"
                "  br sum_lp\n"
                "emit:\n"
                "  addi r8, r8, 48\n"
                "  # 1+5+4+3+2+1 = 16 -> ascii 'A'+... wait 16+48=64='@'\n"
                "  stwio r8, 0(r4)\n"
                "  break\n",
                "@",
            ),
            (
                ".text\n"
                ".global _start\n"
                "_start:\n"
                "  movia r4, 0x10001000\n"
                "  movi r5, 75\n"
                "  call putch\n"
                "  movi r5, 77\n"
                "  call putch\n"
                "  break\n"
                "putch:\n"
                "  stwio r5, 0(r4)\n"
                "  ret\n",
                "KM",
            ),
        ],
        ".text\n_start:\n  movia r4, missing_symbol\n  break\n",
    ),
    "lispkit66000": (
        "Lispkit Lisp",
        "Peter Henderson 1980 purely functional Lisp compiling to SECD machine bytecode (LET/LETREC/LAMBDA/IF/WRITE) / CPython WASI",
        "https://github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L5464",
        [
            (
                "(LETREC\n"
                "  (WRITELN (FACT 6))\n"
                "  (FACT . (LAMBDA (N)\n"
                "    (IF (EQ N 0) 1 (MUL N (FACT (SUB N 1)))))))\n",
                "720\n",
            ),
            (
                "(LET\n"
                "  (SEQ (WRITE \"K:\") (WRITE (ADD X (MUL Y 3))))\n"
                "  (X . 7)\n"
                "  (Y . 4))\n",
                "K:19",
            ),
            (
                "(LETREC\n"
                "  (WRITE (SUM '(10 20 30 5)))\n"
                "  (SUM . (LAMBDA (XS)\n"
                "    (IF (NULL XS) 0 (ADD (CAR XS) (SUM (CDR XS)))))))\n",
                "65",
            ),
            (
                "(LETREC\n"
                "  (WRITELN (FIB 8))\n"
                "  (FIB . (LAMBDA (N)\n"
                "    (IF (LEQ N 1) N (ADD (FIB (SUB N 1)) (FIB (SUB N 2)))))))\n",
                "21\n",
            ),
        ],
        "(LET (ADD X UNBOUND_SYM) (X . 5))\n",
    ),
    "bnrpascal66000": (
        "BNR Pascal",
        "Bell-Northern Research concurrent systems Pascal with Ada-style TASK/ENTRY/ACCEPT, QUEUE, DEFER/REENTER and Write / CPython WASI",
        "https://github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L1450",
        [
            (
                "PROGRAM DeferDemo;\n"
                "TASK Broker;\n"
                "  ENTRY Request(X: INTEGER);\n"
                "  ENTRY Release;\n"
                "END;\n"
                "TASK Controller;\n"
                "END;\n"
                "TASK BODY Broker;\n"
                "VAR Hold: QUEUE;\n"
                "    Ready: BOOLEAN;\n"
                "BEGIN\n"
                "  Ready := FALSE;\n"
                "  ACCEPT Request(X: INTEGER) DO\n"
                "    BEGIN\n"
                "      IF NOT Ready THEN\n"
                "        BEGIN\n"
                "          Write('D');\n"
                "          DEFER(Hold);\n"
                "        END;\n"
                "      Write('X', X);\n"
                "    END;\n"
                "  ACCEPT Release DO\n"
                "    BEGIN\n"
                "      Ready := TRUE;\n"
                "      Write('R');\n"
                "      REENTER(Hold);\n"
                "    END;\n"
                "  ACCEPT Request(X: INTEGER) DO\n"
                "    BEGIN\n"
                "      Write('F', X);\n"
                "    END;\n"
                "END;\n"
                "TASK BODY Controller;\n"
                "BEGIN\n"
                "  Broker.Release;\n"
                "END;\n"
                "BEGIN\n"
                "  Broker.Request(42);\n"
                "END.\n",
                "DRF42",
            ),
            (
                "PROGRAM FibTest;\n"
                "FUNCTION Fib(N: INTEGER): INTEGER;\n"
                "BEGIN\n"
                "  IF N <= 1 THEN Fib := N ELSE Fib := Fib(N - 1) + Fib(N - 2);\n"
                "END;\n"
                "BEGIN\n"
                "  WriteLn('FIB=', Fib(9));\n"
                "END.\n",
                "FIB=34\n",
            ),
            (
                "PROGRAM VarParam;\n"
                "VAR A, B: INTEGER;\n"
                "PROCEDURE Swap(VAR X, Y: INTEGER);\n"
                "VAR T: INTEGER;\n"
                "BEGIN\n"
                "  T := X; X := Y; Y := T;\n"
                "END;\n"
                "BEGIN\n"
                "  A := 3; B := 8;\n"
                "  Swap(A, B);\n"
                "  Write(A, ':', B);\n"
                "END.\n",
                "8:3",
            ),
            (
                "PROGRAM CaseDemo;\n"
                "VAR I: INTEGER;\n"
                "BEGIN\n"
                "  FOR I := 1 TO 3 DO\n"
                "    CASE I OF\n"
                "      1: Write('P');\n"
                "      2, 3: Write('Q');\n"
                "    END;\n"
                "END.\n",
                "PQQ",
            ),
        ],
        "PROGRAM BadEnd;\nBEGIN\n  Write('missing dot');\nEND\n",
    ),
    "refinedfortran66000": (
        "Refined Fortran (RF)",
        "Dietz & Klappholz parallel Fortran 77 with PARTITION disjointness verification, subroutines, DO loops and WRITE / CPython WASI",
        "https://github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L8383",
        [
            (
                "      PROGRAM PARTDEMO\n"
                "      INTEGER A(6), I, S1, S2\n"
                "      DO 10 I = 1, 6\n"
                "        A(I) = I * 2\n"
                "   10 CONTINUE\n"
                "      PARTITION A(1:3), A(4:6)\n"
                "      CALL SUMRANGE(A, 1, 3, S1)\n"
                "      CALL SUMRANGE(A, 4, 6, S2)\n"
                "      WRITE(*, '(A,$)') 'S='\n"
                "      PRINT *, S1 + S2\n"
                "      END\n"
                "      SUBROUTINE SUMRANGE(ARR, LO, HI, RES)\n"
                "      INTEGER ARR(6), LO, HI, RES, K\n"
                "      RES = 0\n"
                "      DO K = LO, HI\n"
                "        RES = RES + ARR(K)\n"
                "      ENDDO\n"
                "      RETURN\n"
                "      END\n",
                "S=42\n",
            ),
            (
                "      PROGRAM FACTFN\n"
                "      PRINT *, FACT(6)\n"
                "      END\n"
                "      FUNCTION FACT(N)\n"
                "      INTEGER FACT, N\n"
                "      IF (N .LE. 1) THEN\n"
                "        FACT = 1\n"
                "      ELSE\n"
                "        FACT = N * FACT(N - 1)\n"
                "      ENDIF\n"
                "      RETURN\n"
                "      END\n",
                "720\n",
            ),
            (
                "      PROGRAM STRJOIN\n"
                "      WRITE(*, '(A,$)') 'RF'//CHAR(58)//'OK'\n"
                "      END\n",
                "RF:OK",
            ),
            (
                "      PROGRAM BRANCHES\n"
                "      INTEGER K, ACC\n"
                "      ACC = 0\n"
                "      DO K = 1, 5\n"
                "        IF (MOD(K, 2) .EQ. 0) THEN\n"
                "          ACC = ACC + K * 10\n"
                "        ELSE\n"
                "          ACC = ACC + K\n"
                "        ENDIF\n"
                "      ENDDO\n"
                "      PRINT *, ACC\n"
                "      END\n",
                "69\n",
            ),
        ],
        "      PROGRAM OVERLAP\n      INTEGER A(10)\n      PARTITION A(1:5), A(4:10)\n      END\n",
    ),
    "extalgol66000": (
        "Extended ALGOL",
        "Burroughs B5500/B6700/MCP Extended ALGOL (DEFINE macros, EBCDIC ARRAY, REPLACE, CASE, .[hi:w] bit-slices, FILE WRITE) / CPython WASI",
        "https://github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L3540",
        [
            (
                "BEGIN\n"
                "  FILE OUT (KIND=REMOTE);\n"
                "  EBCDIC ARRAY BUF [0:15];\n"
                "  REPLACE BUF BY \"MCP-ALGOL\";\n"
                "  WRITE(OUT, *, BUF, CHAR(10));\n"
                "END.\n",
                "MCP-ALGOL\n",
            ),
            (
                "BEGIN\n"
                "  DEFINE SCALE(X) = ((X) * 3 + 1) #;\n"
                "  FILE OUT (KIND=REMOTE);\n"
                "  INTEGER W;\n"
                "  W := 255;\n"
                "  WRITE(OUT, *, \"SL=\", W.[7:4], \",SC=\", SCALE(4));\n"
                "END.\n",
                "SL=15,SC=13",
            ),
            (
                "BEGIN\n"
                "  FILE OUT (KIND=REMOTE);\n"
                "  INTEGER I, S;\n"
                "  S := 0;\n"
                "  FOR I := 0 STEP 1 UNTIL 2 DO\n"
                "    CASE I OF BEGIN\n"
                "      S := S + 10;\n"
                "      S := S + 20;\n"
                "      S := S + 33;\n"
                "    END;\n"
                "  WRITE(OUT, *, S);\n"
                "END.\n",
                "63",
            ),
            (
                "BEGIN\n"
                "  FILE OUT (KIND=REMOTE);\n"
                "  INTEGER PROCEDURE FIB(N);\n"
                "  INTEGER N;\n"
                "  BEGIN\n"
                "    IF N <= 1 THEN FIB := N ELSE FIB := FIB(N - 1) + FIB(N - 2);\n"
                "  END;\n"
                "  WRITELINE(OUT, \"F=\", FIB(8));\n"
                "END.\n",
                "F=21\n",
            ),
        ],
        "BEGIN\n  FILE OUT (KIND=REMOTE);\n  WRITE(MISSING_FILE, *, \"bad\");\nEND.\n",
    ),
    "tssmalltalk66000": (
        "Tuple Space Smalltalk",
        "Matsuoka & Kawai OOPSLA 1988 Smalltalk with Linda TupleSpace (out:, in:, rd:, rdp:, inp:, eval:), blocks and Transcript / CPython WASI",
        "https://github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L10221",
        [
            (
                "| ts |\n"
                "ts := TupleSpace new.\n"
                "ts out: #('job' 7 9).\n"
                "ts out: #('job' 3 4).\n"
                "ts in: #('job' 7 ?val).\n"
                "ts rd: #('job' 3 ?other).\n"
                "Transcript show: 'V=', (val + other) asString; cr.\n",
                "V=13\n",
            ),
            (
                "| ts acc |\n"
                "ts := TupleSpace new.\n"
                "ts eval: [ #('item' 15) ].\n"
                "acc := 0.\n"
                "(ts rdp: #('item' ?n)) ifTrue: [ acc := n * 2 ].\n"
                "(ts inp: #('missing' ?m)) ifFalse: [ acc := acc + 5 ].\n"
                "Transcript show: acc asString.\n",
                "35",
            ),
            (
                "| sum |\n"
                "sum := 0.\n"
                "1 to: 5 do: [ :i | sum := sum + (i * i) ].\n"
                "Transcript show: 'SQ=', sum asString.\n",
                "SQ=55",
            ),
            (
                "| blk |\n"
                "blk := [ :a :b | (a * 10) + b ].\n"
                "Transcript show: (blk value: 4 value: 8) asString.\n",
                "48",
            ),
        ],
        "| ts |\nts := TupleSpace new.\nts in: #('nothing' ?x).\n",
    ),
}


labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
bad = {k: v[4] for k, v in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp66000a.py", k], tests, ref)


def js_wrap(t):
    return (
        "const raw = " + json.dumps(str(t)) + ";\n"
        "if (typeof console !== 'undefined') console.log(raw.length);\n"
    )


def py_wrap(t):
    return "RAW = " + repr(str(t)) + "\n"

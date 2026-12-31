"""Builder module for Wave 650 Lane 00 (exp65000): 8 distinct languages."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_cstr(s):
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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_algol60(raw):
    left, right = raw.split(D)
    parts = ['begin\n']
    for c in _chunk(left):
        parts.append('  outstring(1, "' + _esc_cstr(c) + '");\n')
    parts.append('  outstring(1, "' + D + '");\n')
    for c in _chunk(right):
        parts.append('  outstring(1, "' + _esc_cstr(c) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'algol6065000')


def _pas_expr_parts(s):
    args = []
    i = 0
    n = len(s)
    while i < n:
        start = i
        while i < n and 32 <= ord(s[i]) <= 126 and (i - start) < 32768:
            i += 1
        if i > start:
            args.append("'" + s[start:i].replace("'", "''") + "'")
        while i < n and not (32 <= ord(s[i]) <= 126):
            args.append(f'chr({ord(s[i])})')
            i += 1
    return args


def emit_concpas(raw):
    left, right = raw.split(D)
    parts = ['program relay;\nbegin\n']
    for a in _pas_expr_parts(left):
        parts.append(f'  write({a});\n')
    parts.append(f"  write('{D}');\n")
    for a in _pas_expr_parts(right):
        parts.append(f'  write({a});\n')
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'concpas65000')


def emit_cmlisp(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('(write-string "' + _esc_cstr(c) + '")\n')
    parts.append('(write-string "' + D + '")\n')
    for c in _chunk(right):
        parts.append('(write-string "' + _esc_cstr(c) + '")\n')
    return _make_source(raw, ''.join(parts), 'cmlisp65000')


def _fortran_fmt_half(s, items):
    lines = s.split('\n')
    for idx, ln in enumerate(lines):
        if idx > 0:
            items.append('/')
        if ln:
            for c in _chunk(ln):
                items.append(f'{len(c)}H{c}')


def emit_fortran2(raw):
    noadv = not raw.endswith('\n')
    body = raw if noadv else raw[:-1]
    left, right = body.split(D)
    items = []
    _fortran_fmt_half(left, items)
    items.append(f"'{D}'")
    _fortran_fmt_half(right, items)
    if noadv:
        items.append('$')
    lines = ['      PRINT 10\n']
    if not items:
        lines.append('   10 FORMAT(0H)\n')
    else:
        lines.append(f'   10 FORMAT({items[0]}\n')
        for it in items[1:]:
            lines.append(f'     +,{it}\n')
        lines.append('     +)\n')
    lines.append('      END\n')
    return _make_source(raw, ''.join(lines), 'fortran265000')


def _miis_emit_half(s, lines):
    i = 0
    n = len(s)
    while i < n:
        start = i
        while i < n and 32 <= ord(s[i]) <= 126 and (i - start) < 32768:
            i += 1
        if i > start:
            lines.append(' W "' + s[start:i].replace('"', '""') + '"\n')
        while i < n and not (32 <= ord(s[i]) <= 126):
            if s[i] == '\n':
                lines.append(' W !\n')
            else:
                lines.append(f' W *{ord(s[i])}\n')
            i += 1


def emit_miis(raw):
    left, right = raw.split(D)
    lines = []
    _miis_emit_half(left, lines)
    lines.append(f' W "{D}"\n')
    _miis_emit_half(right, lines)
    lines.append(' Q\n')
    return _make_source(raw, ''.join(lines), 'miis65000')


def emit_mlscript(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('write("' + _esc_cstr(c) + '")\n')
    parts.append('write("' + D + '")\n')
    for c in _chunk(right):
        parts.append('write("' + _esc_cstr(c) + '")\n')
    return _make_source(raw, ''.join(parts), 'mlscript65000')


def _esc_squire(s):
    return _esc_cstr(s).replace('{', '\\{').replace('}', '\\}')


def emit_squire(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('proclaim("' + _esc_squire(c) + '");\n')
    parts.append('proclaim("' + D + '");\n')
    for c in _chunk(right):
        parts.append('proclaim("' + _esc_squire(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'squire65000')


def _asm_db_args(s):
    items = []
    i = 0
    n = len(s)
    while i < n:
        start = i
        while i < n and 32 <= ord(s[i]) <= 126 and s[i] != '"' and (i - start) < 32768:
            i += 1
        if i > start:
            items.append('"' + s[start:i] + '"')
        while i < n and (s[i] == '"' or not (32 <= ord(s[i]) <= 126)):
            items.append(str(ord(s[i])))
            i += 1
    return items


def emit_x86386(raw):
    left, right = raw.split(D)
    data_lines = ['section .data\n']
    syms = []
    idx = 0
    for c in _chunk(left, 32768):
        args = _asm_db_args(c)
        data_lines.append(f'  c{idx} db {", ".join(args)}\n')
        data_lines.append(f'  l{idx} equ $ - c{idx}\n')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1
    data_lines.append(f'  ctbl db "{D}"\n')
    data_lines.append('  ltbl equ $ - ctbl\n')
    syms.append(('ctbl', 'ltbl'))
    for c in _chunk(right, 32768):
        args = _asm_db_args(c)
        data_lines.append(f'  c{idx} db {", ".join(args)}\n')
        data_lines.append(f'  l{idx} equ $ - c{idx}\n')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1

    text_lines = ['section .text\n', '  global _start\n', '_start:\n']
    for cs, ls in syms:
        text_lines.append('  mov eax, 4\n')
        text_lines.append('  mov ebx, 1\n')
        text_lines.append(f'  mov ecx, {cs}\n')
        text_lines.append(f'  mov edx, {ls}\n')
        text_lines.append('  int 0x80\n')
    text_lines.append('  mov eax, 1\n')
    text_lines.append('  xor ebx, ebx\n')
    text_lines.append('  int 0x80\n')
    return _make_source(raw, ''.join(data_lines + text_lines), 'x8638665000')


wrap = {
    'algol6065000': emit_algol60,
    'concpas65000': emit_concpas,
    'cmlisp65000': emit_cmlisp,
    'fortran265000': emit_fortran2,
    'miis65000': emit_miis,
    'mlscript65000': emit_mlscript,
    'squire65000': emit_squire,
    'x8638665000': emit_x86386,
}


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'algol6065000': (
        'ALGOL 60',
        'Revised Report ALGOL 60 with call-by-name thunks (Jensen device), switches, arrays and for-step-until / CPython WASI',
        'https://en.wikipedia.org/wiki/ALGOL_60',
        [
            # 1. Call-by-name Jensen's device
            (
                'begin\n'
                '  integer i;\n'
                '  integer procedure sum(k, l, u, ak);\n'
                '    value l, u; integer k, l, u, ak;\n'
                '  begin\n'
                '    integer s;\n'
                '    s := 0;\n'
                '    for k := l step 1 until u do s := s + ak;\n'
                '    sum := s\n'
                '  end;\n'
                '  outinteger(1, sum(i, 1, 5, i * i));\n'
                '  outstring(1, "\\n")\n'
                'end\n',
                '55\n',
            ),
            # 2. Array, switch goto, and Boolean conditional
            (
                'begin\n'
                '  integer array a[1:4];\n'
                '  integer k;\n'
                '  Boolean ok;\n'
                '  switch sw := L1, L2;\n'
                '  for k := 1 step 1 until 4 do a[k] := k * 10;\n'
                '  ok := a[3] = 30;\n'
                '  if ok then goto sw[2] else goto sw[1];\n'
                'L1: outstring(1, "ERR");\n'
                '  goto Done;\n'
                'L2: outinteger(1, a[4] + 2);\n'
                'Done: outstring(1, "")\n'
                'end\n',
                '42',
            ),
            # 3. Recursive integer procedure
            (
                'begin\n'
                '  integer procedure fact(n);\n'
                '    value n; integer n;\n'
                '    fact := if n <= 1 then 1 else n * fact(n - 1);\n'
                '  outinteger(1, fact(5));\n'
                'end\n',
                '120',
            ),
            (
                emit_algol60('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'begin\n  integer x;\n  x = 1;\nend\n',
    ),
    'concpas65000': (
        'Concurrent Pascal',
        'Per Brinch Hansen Concurrent Pascal with monitors, classes, processes, queues, delay and continue / CPython WASI',
        'https://en.wikipedia.org/wiki/Concurrent_Pascal',
        [
            # 1. Monitor + 2 cooperative processes using queue, delay, continue
            (
                'program prodcons;\n'
                'type Buffer = monitor;\n'
                'var\n'
                '  val: integer;\n'
                '  full: boolean;\n'
                '  sender, receiver: queue;\n'
                'procedure entry put(x: integer);\n'
                'begin\n'
                '  if full then delay(sender);\n'
                '  val := x;\n'
                '  full := true;\n'
                '  continue(receiver);\n'
                'end;\n'
                'procedure entry get(var x: integer);\n'
                'begin\n'
                '  if not full then delay(receiver);\n'
                '  x := val;\n'
                '  full := false;\n'
                '  continue(sender);\n'
                'end;\n'
                'begin\n'
                '  full := false;\n'
                '  val := 0;\n'
                'end;\n'
                'type Producer = process(b: Buffer);\n'
                'var i: integer;\n'
                'begin\n'
                '  for i := 1 to 3 do b.put(i * 10);\n'
                'end;\n'
                'type Consumer = process(b: Buffer);\n'
                'var i, v: integer;\n'
                'begin\n'
                '  for i := 1 to 3 do\n'
                '  begin\n'
                '    b.get(v);\n'
                '    write(v, \' \');\n'
                '  end;\n'
                'end;\n'
                'var\n'
                '  buf: Buffer;\n'
                '  prod: Producer;\n'
                '  cons: Consumer;\n'
                'begin\n'
                '  init buf, prod(buf), cons(buf);\n'
                'end.\n',
                '10 20 30 ',
            ),
            # 2. Class + array + downto + repeat..until
            (
                'program cls;\n'
                'type Acc = class;\n'
                'var s: integer;\n'
                'procedure entry add(n: integer);\n'
                'begin s := s + n; end;\n'
                'procedure entry show;\n'
                'begin writeln(s); end;\n'
                'begin s := 0; end;\n'
                'var\n'
                '  a: Acc;\n'
                '  arr: array[1..3] of integer;\n'
                '  i: integer;\n'
                'begin\n'
                '  init a;\n'
                '  for i := 3 downto 1 do arr[i] := i * i;\n'
                '  i := 1;\n'
                '  repeat a.add(arr[i]); i := i + 1; until i > 3;\n'
                '  a.show;\n'
                'end.\n',
                '14\n',
            ),
            # 3. Recursive function + chr
            (
                'program rec;\n'
                'function fib(n: integer): integer;\n'
                'begin\n'
                '  if n <= 1 then fib := n else fib := fib(n - 1) + fib(n - 2);\n'
                'end;\n'
                'begin\n'
                '  write(fib(7), chr(10));\n'
                'end.\n',
                '13\n',
            ),
            (
                emit_concpas("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'program bad;\nbegin\n  x = 5;\nend.\n',
    ),
    'cmlisp65000': (
        'Connection Machine LISP',
        'Steele & Hillis Connection Machine LISP with xappings, xectors, alpha apply-to-all and beta reduction / CPython WASI',
        'https://pldb.io/concepts/connection-machine-lisp.html',
        [
            # 1. Xector + alpha dot-var apply-to-all + beta reduction
            (
                '(let ((v [1 2 3 4]))\n'
                '  (princ (beta + (alpha (* ^v ^v)))))\n',
                '30',
            ),
            # 2. Xapping literal, @ alpha shorthand, and 2-xapping beta combine
            (
                '(let ((dest {0 -> "A" 1 -> "B" 2 -> "A"})\n'
                '      (vals [10 20 35]))\n'
                '  (let ((comb (beta + dest @(+ ^vals 1))))\n'
                '    (format t "~A=~D ~A=~D~%" "A" (xref comb "A") "B" (xref comb "B"))))\n',
                'A=47 B=21\n',
            ),
            # 3. Recursive defun + xmap + xfilter
            (
                '(defun fact (n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(let ((xs (xfilter (lambda (x) (> x 5)) (xmap #\'fact [2 3 4]))))\n'
                '  (princ (beta + xs)))\n',
                '30',
            ),
            (
                emit_cmlisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'x = [1, 2, 3];\n',
    ),
    'fortran265000': (
        'FORTRAN II',
        'IBM 1958 fixed-form FORTRAN II with COMMON, DIMENSION, SUBROUTINE/FUNCTION, DO, arithmetic IF and Hollerith FORMAT / CPython WASI',
        'https://pldb.io/concepts/fortran-ii.html',
        [
            # 1. COMMON, SUBROUTINE, DO loop, arithmetic IF, Hollerith FORMAT
            (
                'C     FORTRAN II SUM AND ARITHMETIC IF\n'
                '      COMMON ISUM\n'
                '      ISUM = 0\n'
                '      DO 10 I = 1, 5\n'
                '      CALL ADDTO(I)\n'
                '   10 CONTINUE\n'
                '      IF (ISUM - 15) 20, 30, 20\n'
                '   20 PRINT 100\n'
                '      STOP\n'
                '   30 PRINT 200, ISUM\n'
                '  100 FORMAT(3HERR)\n'
                '  200 FORMAT(4HSUM=,I2)\n'
                '      END\n'
                '      SUBROUTINE ADDTO(K)\n'
                '      COMMON ISUM\n'
                '      ISUM = ISUM + K\n'
                '      RETURN\n'
                '      END\n',
                'SUM=15\n',
            ),
            # 2. FUNCTION, DIMENSION array, computed GO TO
            (
                '      DIMENSION IA(4)\n'
                '      DO 5 I = 1, 4\n'
                '      IA(I) = I * 3\n'
                '    5 CONTINUE\n'
                '      K = 2\n'
                '      GO TO (10, 20, 30), K\n'
                '   10 PRINT 50, IA(1)\n'
                '      STOP\n'
                '   20 IV = ISQ(IA(3))\n'
                '      PRINT 50, IV\n'
                '      STOP\n'
                '   30 PRINT 50, IA(4)\n'
                '   50 FORMAT(I2)\n'
                '      END\n'
                '      FUNCTION ISQ(N)\n'
                '      ISQ = N * N\n'
                '      RETURN\n'
                '      END\n',
                '81\n',
            ),
            # 3. Bottom-tested DO loop + non-advancing $ FORMAT
            (
                '      N = 0\n'
                '      DO 10 J = 5, 3\n'
                '      N = N + J\n'
                '   10 CONTINUE\n'
                '      PRINT 100, N\n'
                '  100 FORMAT(2HN=,I1,$)\n'
                '      END\n',
                'N=5',
            ),
            (
                emit_fortran2('a"b\'c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\'c\nd\nZ\n',
            ),
        ],
        'PRINT 10\nEND\n',
    ),
    'miis65000': (
        'MIIS',
        'Meditech Interpretive Information System (MUMPS dialect) with postconditionals, graceful nil undefs and $P/$E/$L/$F/$TR / CPython WASI',
        'https://en.wikipedia.org/wiki/MIIS_(programming_language)',
        [
            # 1. Patient record parsing with $P/$E/$L/$TR, postconditionals, and graceful nil undef
            (
                'CHECK ; Patient record\n'
                ' S REC="12345^DOE^JOHN"\n'
                ' S ID=$P(REC,"^",1),LNAME=$P(REC,"^",2)\n'
                ' I UNDEF="" W "NIL:"\n'
                ' W:LNAME="DOE" ID,":",$E($P(REC,"^",3),1,2),":",$TR(LNAME,"O","0"),!\n'
                ' Q\n',
                'NIL:12345:JO:D0E\n',
            ),
            # 2. DO subroutine + FOR + sparse array + indirection @
            (
                ' S PTR="ACC",@PTR=0\n'
                ' F I=1:1:4 D ADD\n'
                ' W ACC,"/",A(3)\n'
                ' Q\n'
                'ADD S A(I)=I*I,ACC=ACC+A(I) Q\n',
                '30/9',
            ),
            # 3. Strict left-to-right MUMPS/MIIS arithmetic, $S, $C, _ concat
            (
                ' S V=2+3*4\n'
                ' S TAG=$S(V=20:"L2R",1:"BAD")\n'
                ' W TAG_"="_V_$C(33)\n'
                ' Q\n',
                'L2R=20!',
            ),
            (
                emit_miis('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'print("not valid miis")\n',
    ),
    'mlscript65000': (
        'MLscript',
        'HKUST MLscript with union types, classes/modules, custom infix fun, let rec, of application and if..is / case..of / CPython WASI',
        'https://github.com/hkust-taco/mlscript/',
        [
            # 1. Canonical MLscript List[A] example with class, module, custom infix (::), let rec, if..is, of
            (
                'type List[A] = Cons[A] | Nil\n'
                'class Cons[out A](head: A, tail: List[A]) {\n'
                '  fun map: (A -> \'B) -> List[\'B]\n'
                '  map(f) = Cons of f(head), tail.map(f)\n'
                '}\n'
                'module Nil {\n'
                '  fun map(f) = Nil\n'
                '}\n'
                'fun (::) cons(x, xs) = Cons(x, xs)\n'
                'fun show(xs) =\n'
                '  let rec go(xs) = if xs is\n'
                '    Cons(h, Nil) then String(h)\n'
                '    Cons(h, t) then join(String(h), ", ", go(t))\n'
                '    Nil then ""\n'
                '  join("[", go(xs), "]")\n'
                'let xs = 1 :: 2 :: 3 :: Nil\n'
                'write(show(xs), ";", show(xs.map of x => x + 10))\n',
                '[1, 2, 3];[11, 12, 13]',
            ),
            # 2. case..of pattern function + recursion
            (
                'fun pow2(n) = (case 0 then 1, k then 2 * pow2(k - 1))(n)\n'
                'write(String(pow2(6)))\n',
                '64',
            ),
            # 3. Nested let..in + if..then..else + tuples
            (
                'let base = 7 in\n'
                'let sq = x => x * x in\n'
                'write(if base > 5 then String(sq(base)) else "0")\n',
                '49',
            ),
            (
                emit_mlscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'fun broken(x) = if x is\n',
    ),
    'squire65000': (
        'Squire',
        'sampersand/squire medieval language with Roman numerals, journey, nigh, renowned, whilst, alas and proclaim / CPython WASI',
        'https://github.com/sampersand/squire',
        [
            # 1. Roman numeral arithmetic & interpolation + recursive journey
            (
                'journey fact(n) {\n'
                '  if n <= I {\n'
                '    return I;\n'
                '  } alas {\n'
                '    return n * fact(n - I);\n'
                '  }\n'
                '}\n'
                'proclaim("twenty four is: {IV * VI}, fact(V)={fact(V)}\\n");\n',
                'twenty four is: XXIV, fact(V)=CXX\n',
            ),
            # 2. nigh, renowned, whilst, scroll/list indexing
            (
                'renowned total = 0;\n'
                'journey run() {\n'
                '  nigh scroll = [II, IV, VI];\n'
                '  nigh i = 0;\n'
                '  whilst i < 3 {\n'
                '    total += scroll[i];\n'
                '    i += 1;\n'
                '  }\n'
                '}\n'
                'run();\n'
                'proclaim("{total}");\n',
                'XII',
            ),
            # 3. Conditional branches & yea/nay booleans
            (
                'nigh ok = yea;\n'
                'if !ok {\n'
                '  proclaim("BAD");\n'
                '} alas if X - III == VII {\n'
                '  proclaim("SEVEN");\n'
                '}\n',
                'SEVEN',
            ),
            (
                emit_squire('a{b}c"d\\e\n__INSERT_TABLE__').replace(D, 'Z'),
                'a{b}c"d\\e\nZ',
            ),
        ],
        'journey broken( { proclaim("nope"); }\n',
    ),
    'x8638665000': (
        '80386 Assembly',
        '32-bit IA-32 Intel/NASM assembly with Linux int 0x80 syscall ABI (sys_write/sys_exit), stack and flags / CPython WASI',
        'https://rosettacode.org/wiki/Category:80386_Assembly',
        [
            # 1. Classic Linux int 0x80 + equ $ - msg + in-place .data uppercase transform using lodsb/stosb
            (
                'section .data\n'
                '  msg db "hello 386", 10\n'
                '  len equ $ - msg\n'
                'section .text\n'
                '  global _start\n'
                '_start:\n'
                '  mov esi, msg\n'
                '  mov edi, msg\n'
                '  mov ecx, 5\n'
                'up:\n'
                '  lodsb\n'
                '  sub al, 32\n'
                '  stosb\n'
                '  loop up\n'
                '  mov eax, 4\n'
                '  mov ebx, 1\n'
                '  mov ecx, msg\n'
                '  mov edx, len\n'
                '  int 0x80\n'
                '  mov eax, 1\n'
                '  xor ebx, ebx\n'
                '  int 0x80\n',
                'HELLO 386\n',
            ),
            # 2. Subroutine call/ret + stack push/pop + dd array + .bss digit output
            (
                'section .data\n'
                '  nums dd 10, 20, 12\n'
                'section .bss\n'
                '  outbuf resb 2\n'
                'section .text\n'
                '  global _start\n'
                'sum3:\n'
                '  xor eax, eax\n'
                '  xor ecx, ecx\n'
                'sum_lp:\n'
                '  add eax, [nums + ecx*4]\n'
                '  inc ecx\n'
                '  cmp ecx, 3\n'
                '  jl sum_lp\n'
                '  ret\n'
                '_start:\n'
                '  call sum3\n'
                '  ; eax = 42 -> emit ASCII "42"\n'
                '  mov byte [outbuf], 52\n'
                '  mov byte [outbuf + 1], 50\n'
                '  mov eax, 4\n'
                '  mov ebx, 1\n'
                '  mov ecx, outbuf\n'
                '  mov edx, 2\n'
                '  int 0x80\n'
                '  mov eax, 1\n'
                '  xor ebx, ebx\n'
                '  int 0x80\n',
                '42',
            ),
            # 3. Signed comparison jge/jl + lea + push/pop
            (
                'section .data\n'
                '  ok db "OK"\n'
                '  no db "NO"\n'
                'section .text\n'
                '  global _start\n'
                '_start:\n'
                '  mov eax, 5\n'
                '  push eax\n'
                '  pop ebx\n'
                '  imul ebx, ebx, 3\n'
                '  cmp ebx, 15\n'
                '  je good\n'
                '  mov ecx, no\n'
                '  jmp out\n'
                'good:\n'
                '  lea ecx, [ok]\n'
                'out:\n'
                '  mov eax, 4\n'
                '  mov ebx, 1\n'
                '  mov edx, 2\n'
                '  int 0x80\n'
                '  mov eax, 1\n'
                '  xor ebx, ebx\n'
                '  int 0x80\n',
                'OK',
            ),
            (
                emit_x86386('a"b\'c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\nd\nZ',
            ),
        ],
        'section .text\n  global _start\n_start:\n  bogusop eax, 1\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65000a.py', k], tests, ref)

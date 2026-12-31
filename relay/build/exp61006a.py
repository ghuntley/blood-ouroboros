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
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_filetab(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('WRITE "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'filetab61006')


def emit_itl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('format("%s", "' + _esc_dq(ch) + '")\n')
    parts.append('format("%s", "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('format("%s", "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ' ;\n'.join(parts) + '\n', 'itl61006')


def emit_glu(raw):
    left, right = raw.split(D)
    parts = ['function main() {\n']
    for ch in _chunk(left):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('  puts("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'glu61006')


def emit_exel(raw):
    left, right = raw.split(D)
    parts = ['PROGRAMME Emit\nDEBUT\n']
    for ch in _chunk(left):
        parts.append('  ecrire("' + _esc_dq(ch) + '") ;\n')
    parts.append('  ecrire("' + D + '") ;\n')
    for ch in _chunk(right):
        parts.append('  ecrire("' + _esc_dq(ch) + '") ;\n')
    parts.append('FIN\n')
    return _make_source(raw, ''.join(parts), 'exel61006')


def emit_forms3(raw):
    left, right = raw.split(D)
    parts = ['form Emit\n']
    idx = 0
    for ch in _chunk(left):
        parts.append(f'cell c{idx} = "{_esc_dq(ch)}"\noutput c{idx}\n')
        idx += 1
    parts.append(f'cell cd = "{D}"\noutput cd\n')
    for ch in _chunk(right):
        parts.append(f'cell c{idx} = "{_esc_dq(ch)}"\noutput c{idx}\n')
        idx += 1
    parts.append('end form\n')
    return _make_source(raw, ''.join(parts), 'forms361006')


def emit_hip(raw):
    left, right = raw.split(D)
    parts = ['#include <hip/hip_runtime.h>\n#include <stdio.h>\nint main() {\n']
    for ch in _chunk(left):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('  fputs("' + D + '", stdout);\n')
    for ch in _chunk(right):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'hip61006')


def emit_hytran(raw):
    left, right = raw.split(D)
    parts = ['PROBLEM "EMIT"\nCONTROL\n']
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('WRITE "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('END CONTROL\nEND\n')
    return _make_source(raw, ''.join(parts), 'hytran61006')


def dyn(d, k=None):
    assert d.isascii()
    return _esc_dq(d)


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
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
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'filetab61006': emit_filetab,
    'itl61006': emit_itl,
    'glu61006': emit_glu,
    'exel61006': emit_exel,
    'forms361006': emit_forms3,
    'hip61006': emit_hip,
    'hytran61006': emit_hytran,
}

SPECS = {
    'filetab61006': (
        'FILETAB',
        '1966 NCC decision-table & report language (*DETAB C/A rules, REPEAT/EXIT, PROC, WRITE/DISPLAY) / CPython WASI',
        'en.wikipedia.org/wiki/Filetab',
        [
            (
                "PROC AcceptOrder\n"
                "  DISPLAY \"ACCEPT\"\n"
                "  SET done TO TRUE\n"
                "ENDPROC\n"
                "PROC RejectCredit\n"
                "  DISPLAY \"CREDIT\"\n"
                "  SET done TO TRUE\n"
                "ENDPROC\n"
                "SET valid TO TRUE\n"
                "SET credit TO FALSE\n"
                "SET done TO FALSE\n"
                "*DETAB Process.Order\n"
                "C\n"
                "IF valid EQ TRUE    Y Y N .\n"
                "IF credit EQ TRUE   Y N . .\n"
                "IF done EQ TRUE     N N N Y\n"
                "A\n"
                "CALL AcceptOrder    X . . .\n"
                "CALL RejectCredit   . X . .\n"
                "DISPLAY \"BAD\"       . . X .\n"
                "REPEAT              X X X .\n"
                "EXIT                . . . X\n"
                "*ENDTAB\n",
                "CREDIT\n",
            ),
            (
                "SET n TO 4\n"
                "SET acc TO 1\n"
                "*DETAB Factorial\n"
                "C\n"
                "IF n GT 1           Y N\n"
                "A\n"
                "MULTIPLY acc BY n   X .\n"
                "SUBTRACT 1 FROM n   X .\n"
                "REPEAT              X .\n"
                "EXIT                . X\n"
                "*ENDTAB\n"
                "DISPLAY \"FAC=\", acc\n",
                "FAC=24\n",
            ),
            (
                "SET tier TO 2\n"
                "IF tier EQ 1 THEN\n"
                "  DISPLAY \"ONE\"\n"
                "ELSE\n"
                "  DISPLAY \"TWO\"\n"
                "ENDIF\n",
                "TWO\n",
            ),
            (
                emit_filetab('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "*DETAB Bad\nC\nIF x EQ 1 Y N\nA\nDISPLAY x X\n*ENDTAB\n",
            "ADD 1 TO missing_var\n",
            "IF 1 EQ 1 THEN\n  DISPLAY \"no_endif\"\n",
        ],
    ),
    'itl61006': (
        'ITL',
        'Interval Temporal Logic / executable Tempura discrete-time intervals, chop (;), halt, always, := / CPython WASI',
        'pldb.io/concepts/itl.html',
        [
            (
                "exists M, N : {\n"
                "  M = 4 and N = 1 and halt(M = 0) and\n"
                "  always (M := M - 1 and N := N * 2)\n"
                "} ;\n"
                "format(\"N=%d\\n\", N)\n",
                "N=16\n",
            ),
            (
                "define step_trace(K) = {\n"
                "  len(2) and always (format(\"%d \", K) and K := K + 1)\n"
                "}\n"
                "exists X : { X = 10 and step_trace(X) } ;\n"
                "format(\"end\\n\")\n",
                "10 11 12 end\n",
            ),
            (
                "exists S : {\n"
                "  S = 0 ;\n"
                "  while S < 3 do {\n"
                "    format(\"%d\", S) and skip and S := S + 1\n"
                "  } ;\n"
                "  format(\"!\\n\")\n"
                "}\n",
                "012!\n",
            ),
            (
                emit_itl('a"b%c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b%c\\d\nZ',
            ),
        ],
        [
            "format(\"%d\\n\", undefined_var)\n",
            "exists x : { len(2) and x := 1 / 0 }\n",
            "define bad(a) = { skip\n",
        ],
    ),
    'glu61006': (
        'GLU',
        'SRI Granular Lucid multidimensional intensional streams (fby, @, #) with C-like grain functions / CPython WASI',
        'pldb.io/concepts/glu.html',
        [
            (
                "function double_it(int x) {\n"
                "  return x * 2;\n"
                "}\n"
                "res where\n"
                "  dimension t;\n"
                "  seq = 1 fby (seq + 1);\n"
                "  val = double_it(seq);\n"
                "  res = val @ [t: 4];\n"
                "end\n",
                "10\n",
            ),
            (
                "res where\n"
                "  dimension k;\n"
                "  n = 0 fby (n + 1);\n"
                "  fact = 1 fby (fact * next n);\n"
                "  res = fact asa (n == 5);\n"
                "end\n",
                "120\n",
            ),
            (
                "function emit_pair(int a, int b) {\n"
                "  printf(\"%d,%d\\n\", a, b);\n"
                "}\n"
                "emit_pair(x @ [i: 2, j: 3], #i + 10) where\n"
                "  dimension i, j;\n"
                "  x = #i * 10 + #j;\n"
                "end\n",
                "23,10\n",
            ),
            (
                emit_glu('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "x where x = x + 1; end\n",
            "missing_var where dimension t; end\n",
            "function main() { return 1 / 0; }\n",
        ],
    ),
    'exel61006': (
        'EXEL',
        '1973 Arsac & Nolin goto-free structured algorithms (SI/ALORS/IS, TANT QUE, POUR, BOUCLE/SORTIR SI) / CPython WASI',
        'pldb.io/concepts/exel.html',
        [
            (
                "PROGRAMME Somme\n"
                "VARIABLES i, s : ENTIER ;\n"
                "DEBUT\n"
                "  s <- 0 ;\n"
                "  POUR i DE 1 A 5 FAIRE\n"
                "    SI (i MOD 2) = 1 ALORS\n"
                "      s <- s + i ;\n"
                "    IS ;\n"
                "  IS ;\n"
                "  ecrireln(\"S=\", s) ;\n"
                "FIN\n",
                "S=9\n",
            ),
            (
                "PROGRAMME Boucle\n"
                "VARIABLES k : ENTIER ;\n"
                "FONCTION triple(n : ENTIER) : ENTIER ;\n"
                "DEBUT\n"
                "  RETOURNER n * 3 ;\n"
                "FIN ;\n"
                "DEBUT\n"
                "  k <- 1 ;\n"
                "  BOUCLE\n"
                "    SORTIR SI k > 4 ;\n"
                "    ecrire(triple(k), \" \") ;\n"
                "    k <- k + 2 ;\n"
                "  IS ;\n"
                "  ecrireln(\"done\") ;\n"
                "FIN\n",
                "3 9 done\n",
            ),
            (
                "PROGRAMME TantQue\n"
                "VARIABLES x : ENTIER ;\n"
                "DEBUT\n"
                "  x <- 16 ;\n"
                "  TANT QUE x > 1 FAIRE\n"
                "    x <- x DIV 2 ;\n"
                "  IS ;\n"
                "  ecrireln(x) ;\n"
                "FIN\n",
                "1\n",
            ),
            (
                emit_exel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "PROGRAMME Err\nVARIABLES x : ENTIER ;\nDEBUT\n  y <- 1 ;\nFIN\n",
            "SI true ALORS ecrire(\"unclosed\") ;\n",
            "PROGRAMME Div0\nVARIABLES x : ENTIER ;\nDEBUT\n  x <- 5 DIV 0 ;\nFIN\n",
        ],
    ),
    'forms361006': (
        'FORMS/3',
        '1990 OSU spreadsheet declarative/temporal formulas (Form:Cell, dynamic grids I/J, @ prev) / CPython WASI',
        'pldb.io/concepts/forms-3.html',
        [
            (
                "form Params\n"
                "cell width = 6\n"
                "cell height = 7\n"
                "end form\n"
                "form Report\n"
                "cell area = Params:width * Params:height\n"
                "output \"AREA=\" & str(area) & \"\\n\"\n"
                "end form\n",
                "AREA=42\n",
            ),
            (
                "form Matrix\n"
                "grid mult [3, 3] { I * J }\n"
                "cell corner = mult[LASTROW][LASTCOL]\n"
                "cell total = sum(mult)\n"
                "output str(corner) & \"/\" & str(total) & \"\\n\"\n"
                "end form\n",
                "9/36\n",
            ),
            (
                "steps 4\n"
                "form Series\n"
                "cell val = if TIME = 0 then 1 else val @ prev * 2\n"
                "output str(val) & \",\"\n"
                "end form\n",
                "1,2,4,8,",
            ),
            (
                emit_forms3('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "form Cycle\ncell a = b + 1\ncell b = a + 1\noutput a\nend form\n",
            "form Empty\ncell a =\noutput a\nend form\n",
            "form Missing\ncell a = Unknown:x\noutput a\nend form\n",
        ],
    ),
    'hip61006': (
        'HIP',
        'AMD HIP heterogeneous GPU kernels (__global__, __shared__, __syncthreads, threadIdx, hipLaunchKernelGGL) / CPython WASI',
        'github.com/ROCm/HIP',
        [
            (
                "#include <hip/hip_runtime.h>\n"
                "#include <stdio.h>\n"
                "__global__ void reduceKernel(int* out) {\n"
                "  __shared__ int sdata[4];\n"
                "  int tx = threadIdx.x;\n"
                "  sdata[tx] = tx + 1;\n"
                "  __syncthreads();\n"
                "  if (tx == 0) {\n"
                "    int sum = 0;\n"
                "    for (int i = 0; i < 4; i++) sum += sdata[i];\n"
                "    out[blockIdx.x] = sum + blockIdx.x * 10;\n"
                "  }\n"
                "}\n"
                "int main() {\n"
                "  int h_out[2];\n"
                "  int* d_out;\n"
                "  hipMalloc(&d_out, 8);\n"
                "  hipLaunchKernelGGL(reduceKernel, dim3(2), dim3(4), 0, 0, d_out);\n"
                "  hipDeviceSynchronize();\n"
                "  hipMemcpy(h_out, d_out, 8, hipMemcpyDeviceToHost);\n"
                "  printf(\"%d,%d\\n\", h_out[0], h_out[1]);\n"
                "  hipFree(d_out);\n"
                "  return 0;\n"
                "}\n",
                "10,20\n",
            ),
            (
                "__global__ void scaleKernel(int* buf, int k) {\n"
                "  int idx = blockIdx.x * blockDim.x + threadIdx.x;\n"
                "  buf[idx] = buf[idx] * k;\n"
                "}\n"
                "int main() {\n"
                "  int a[4] = {1, 2, 3, 4};\n"
                "  int* d;\n"
                "  hipMalloc(&d, 16);\n"
                "  hipMemcpy(d, a, 16, hipMemcpyHostToDevice);\n"
                "  scaleKernel<<<dim3(2), dim3(2)>>>(d, 3);\n"
                "  hipMemcpy(a, d, 16, hipMemcpyDeviceToHost);\n"
                "  printf(\"%d-%d\\n\", a[0], a[3]);\n"
                "  return 0;\n"
                "}\n",
                "3-12\n",
            ),
            (
                "__device__ int sq(int x) { return x * x; }\n"
                "int main() {\n"
                "  printf(\"SQ=%d\\n\", sq(9));\n"
                "  return 0;\n"
                "}\n",
                "SQ=81\n",
            ),
            (
                emit_hip('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "int main() { __syncthreads(); return 0; }\n",
            "void notKernel() {}\nint main() { notKernel<<<1, 1>>>(); return 0; }\n",
            "int main() { return unknown_sym; }\n",
        ],
    ),
    'hytran61006': (
        'HYTRAN',
        '1963 EAI Hybrid Translation (PROBLEM, CONSTANT, DYNAMIC INTGRL RK4, ANALOG POT/AMP, CONTROL) / CPython WASI',
        'pldb.io/concepts/hytran.html',
        [
            (
                "C EXPONENTIAL DECAY ON HYBRID COMPUTER\n"
                "PROBLEM \"DECAY\"\n"
                "CONSTANT K = 2.0\n"
                "INITIAL X_IC = 1.0\n"
                "DYNAMIC\n"
                "XDOT = -K * X\n"
                "X = INTGRL(X_IC, XDOT)\n"
                "END DYNAMIC\n"
                "ANALOG\n"
                "POT 01 = K\n"
                "AMP 10 = X\n"
                "END ANALOG\n"
                "CONTROL\n"
                "DT = 0.25\n"
                "TMAX = 0.5\n"
                "RUN\n"
                "PRINT T, AMP10\n"
                "END CONTROL\n"
                "END\n",
                "0.5000 0.3682\n",
            ),
            (
                "PROBLEM \"SORTED_EQ\"\n"
                "CONSTANT A = 3.0\n"
                "DYNAMIC\n"
                "Y = Z + 2.0\n"
                "Z = A * 4.0\n"
                "END DYNAMIC\n"
                "CONTROL\n"
                "TMAX = 0.0\n"
                "RUN\n"
                "PRINT Y, Z\n"
                "END CONTROL\n"
                "END\n",
                "14.0000 12.0000\n",
            ),
            (
                "PROBLEM \"HARMONIC\"\n"
                "CONSTANT OMEGA = 1.0\n"
                "DYNAMIC\n"
                "ACC = -OMEGA * POS\n"
                "VEL = INTGRL(0.0, ACC)\n"
                "POS = INTGRL(1.0, VEL)\n"
                "END DYNAMIC\n"
                "CONTROL\n"
                "DT = 0.1\n"
                "TMAX = 1.0\n"
                "RUN\n"
                "PRINT POS\n"
                "END CONTROL\n"
                "END\n",
                "0.5403\n",
            ),
            (
                emit_hytran('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "DYNAMIC\nA = B + 1.0\nB = A + 1.0\nEND DYNAMIC\nEND\n",
            "CONTROL\nPRINT UNDEFINED_VAR\nEND CONTROL\nEND\n",
            "CONTROL\nDT = 0.0\nRUN\nEND CONTROL\nEND\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61006a.py', k], tests, ref)

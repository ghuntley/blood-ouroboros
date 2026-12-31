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


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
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


def dyn(d, k=None):
    return d


def emit_arend(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('  print "' + _esc_dq(ch) + '"')
    items.append('  print "' + D + '"')
    for ch in _chunk(right):
        items.append('  print "' + _esc_dq(ch) + '"')
    if len(items) == 1:
        code = '\\func main =>' + items[0][1:] + '\n'
    else:
        code = '\\func main => seq (\n' + ',\n'.join(items) + '\n)\n'
    return _make_source(raw, code, 'arend60048')


def emit_antha(raw):
    left, right = raw.split(D)
    parts = ['protocol Emit\nSteps {\n']
    for ch in _chunk(left):
        parts.append('  fmt.Print("' + _esc_dq(ch) + '")\n')
    parts.append('  fmt.Print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  fmt.Print("' + _esc_dq(ch) + '")\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'antha60048')


def emit_capcds(raw):
    left, right = raw.split(D)
    parts = ['service Emit {\n']
    for ch in _chunk(left):
        parts.append("  OUTPUT '" + _esc_sq(ch) + "';\n")
    parts.append("  OUTPUT '" + D + "';\n")
    for ch in _chunk(right):
        parts.append("  OUTPUT '" + _esc_sq(ch) + "';\n")
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'capcds60048')


def emit_biossim(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    parts.append('WRITE "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'biossim60048')


def emit_crefine(raw):
    left, right = raw.split(D)
    parts = ['/*` emit_payload `*/ {\n']
    for ch in _chunk(left):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('  fputs("' + D + '", stdout);\n')
    for ch in _chunk(right):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('}\nint main(void) {\n  /*` emit_payload `*/\n  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'crefine60048')


def emit_aimaco(raw):
    left, right = raw.split(D)
    parts = ['(0)\n']
    for ch in _chunk(left):
        parts.append('  PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('  PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('  STOP RUN;\n')
    return _make_source(raw, ''.join(parts), 'aimaco60048')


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
    'arend60048': emit_arend,
    'antha60048': emit_antha,
    'capcds60048': emit_capcds,
    'biossim60048': emit_biossim,
    'crefine60048': emit_crefine,
    'aimaco60048': emit_aimaco,
}

SPECS = {
    'arend60048': (
        'arend',
        'JetBrains Arend HoTT theorem prover: \\data inductive types, \\func, \\elim/\\case pattern matching, \\let, and print / CPython WASI',
        'https://arend-lang.github.io/',
        [
            (
                '\\data List (A : \\Type)\n'
                '  | nil\n'
                '  | cons A (List A)\n'
                '\\func length (l : List Nat) : Nat\n'
                '  | nil => 0\n'
                '  | cons _ xs => suc (length xs)\n'
                '\\func sum (l : List Nat) : Nat\n'
                '  \\elim l\n'
                '    | nil => 0\n'
                '    | cons x xs => x + sum xs\n'
                '\\func xs : List Nat => cons 10 (cons 20 (cons 12 nil))\n'
                '\\func main => seq (\n'
                '  print "len=",\n'
                '  println (length xs),\n'
                '  print "sum=",\n'
                '  println (sum xs)\n'
                ')\n',
                'len=3\nsum=42\n',
            ),
            (
                '\\data Bool | true | false\n'
                '\\func not (b : Bool) : Bool\n'
                '  | true => false\n'
                '  | false => true\n'
                '\\func fact (n : Nat) : Nat\n'
                '  | 0 => 1\n'
                '  | suc k => (suc k) * fact k\n'
                '\\func main => \\let f => fact 5 \\in\n'
                '  \\case not false \\with {\n'
                '    | true => f\n'
                '    | false => 0\n'
                '  }\n',
                '120\n',
            ),
            (
                '\\func \\infixl 6 +* (a b : Nat) : Nat => a * 10 + b\n'
                '\\func main => 4 +* 2\n',
                '42\n',
            ),
            (
                emit_arend('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '\\data Bool | true | false\n\\func main => \\case true \\with { | false => 1 }\n',
            '\\func broken : Nat => missingVar\n\\func main => broken\n',
        ],
    ),
    'antha60048': (
        'antha',
        'Synthace Antha biology protocol DSL: Parameters/Inputs/Setup/Steps, dimensional units, mixer.Sample, MixInto, and Incubate / CPython WASI',
        'https://github.com/antha-lang/antha',
        [
            (
                'protocol BradfordAssay\n'
                'Parameters {\n'
                '  var SampleVol Volume = 1.(mL)\n'
                '  var ReagentVol Volume = 500.(uL)\n'
                '  var Temp Temperature = 37.(Celsius)\n'
                '  var Hold Time = 30.(Minute)\n'
                '}\n'
                'Inputs {\n'
                '  var Protein Liquid\n'
                '  var Dye Liquid\n'
                '}\n'
                'Setup {\n'
                '  var OutPlate Plate\n'
                '}\n'
                'Steps {\n'
                '  s1 := mixer.Sample(Protein, SampleVol)\n'
                '  s2 := mixer.Sample(Dye, ReagentVol)\n'
                '  r := MixInto(OutPlate, "A1", s1, s2)\n'
                '  Incubate(r, Temp, Hold)\n'
                '  fmt.Println("VOL=" , VolumeOf(OutPlate, "A1"))\n'
                '  fmt.Println(PlateSummary(OutPlate, "A1"))\n'
                '}\n',
                'VOL= 1.50 mL\nOutPlate[A1](Protein:1 mL,Dye:500 uL)@37 Celsius,30 Minute\n',
            ),
            (
                'protocol SerialDilution\n'
                'Parameters {\n'
                '  var BaseVol Volume = 100.(uL)\n'
                '}\n'
                'Setup {\n'
                '  var P Plate\n'
                '}\n'
                'Steps {\n'
                '  total := 0.(uL)\n'
                '  for i := 1; i <= 3; i++ {\n'
                '    s := mixer.Sample("Buffer", BaseVol * i)\n'
                '    MixInto(P, "B1", s)\n'
                '    total = total + BaseVol * i\n'
                '  }\n'
                '  fmt.Println(total)\n'
                '}\n',
                '600 uL\n',
            ),
            (
                'protocol UnitCheck\n'
                'Steps {\n'
                '  a := 2.(mL)\n'
                '  b := 250.(uL)\n'
                '  if a > b {\n'
                '    fmt.Print("OK:", b + a)\n'
                '  } else {\n'
                '    fmt.Print("ERR")\n'
                '  }\n'
                '}\n',
                'OK:2250 uL',
            ),
            (
                emit_antha('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'protocol BadUnits\nSteps {\n  x := 10.(uL) + 37.(Celsius)\n}\n',
            'protocol NoSteps\nParameters {\n  var x = 1\n}\n',
        ],
    ),
    'capcds60048': (
        'CAP CDS',
        'SAP CAP Core Data Services: aspects, enums, entities, associations, service projections, and CQL INSERT/UPDATE/SELECT / CPython WASI',
        'https://cap.cloud.sap/docs/cds/cdl',
        [
            (
                'namespace my.bookshop;\n'
                'type Status : String enum { open; closed; };\n'
                'aspect managed { createdBy : String default \'sys\'; };\n'
                'entity Authors {\n'
                '  key ID : Integer;\n'
                '  name : String;\n'
                '}\n'
                'entity Books : managed {\n'
                '  key ID : Integer;\n'
                '  title : String;\n'
                '  stock : Integer;\n'
                '  status : Status default #open;\n'
                '  author : Association to Authors;\n'
                '}\n'
                'service CatalogService {\n'
                '  entity InStock as projection on Books {\n'
                '    ID, title, author.name as writer, stock\n'
                '  } where stock > 0 and status = #open;\n'
                '}\n'
                'INSERT INTO Authors (ID, name) VALUES (1, \'Ada\');\n'
                'INSERT INTO Authors (ID, name) VALUES (2, \'Bob\');\n'
                'INSERT INTO Books (ID, title, stock, status, author) VALUES (10, \'CAP\', 5, #open, 1);\n'
                'INSERT INTO Books (ID, title, stock, status, author) VALUES (11, \'Old\', 0, #open, 2);\n'
                'INSERT INTO Books (ID, title, stock, status, author) VALUES (12, \'Draft\', 8, #closed, 2);\n'
                'SELECT ID, title, writer, stock FROM CatalogService.InStock ORDER BY ID ASC;\n',
                '10 | CAP | Ada | 5\n',
            ),
            (
                'entity Orders {\n'
                '  key ID : Integer;\n'
                '  qty : Integer;\n'
                '}\n'
                'INSERT INTO Orders (ID, qty) VALUES (1, 10);\n'
                'INSERT INTO Orders (ID, qty) VALUES (2, 30);\n'
                'UPDATE Orders SET qty = qty + 5 WHERE ID = 1;\n'
                'DELETE FROM Orders WHERE qty < 20;\n'
                'SELECT ID, qty FROM Orders ORDER BY qty DESC;\n',
                '2 | 30\n',
            ),
            (
                'service S {\n'
                '  OUTPUT \'CDS\';\n'
                '  OUTPUT CHR(45), \'OK\';\n'
                '  OUTPUTLN \'\';\n'
                '}\n',
                'CDS-OK\n',
            ),
            (
                emit_capcds("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            'type Status : String enum { open; closed; };\nentity E { key ID : Integer; st : Status; };\nINSERT INTO E (ID, st) VALUES (1, #bad);\n',
            'SELECT missingCol FROM MissingEntity;\n',
        ],
    ),
    'biossim60048': (
        'BIOSSIM',
        'Garfinkel Biochemical Simulation Language: mass-action REACTION networks, CONC, TIME, RK4 ODE integration, PRINT, and WRITE / CPython WASI',
        'https://hopl.info/showlanguage.prx?exp=6673',
        [
            (
                '* Exponential first-order decay A -> B\n'
                'REACTION A -> B, K=1.0;\n'
                'CONC A=1.0, B=0.0;\n'
                'TIME TMAX=1.0, DT=0.01, PRINT=0.5;\n'
                'PRINT A, B;\n',
                'TIME A B\n'
                '0.0000 1.0000 0.0000\n'
                '0.5000 0.6065 0.3935\n'
                '1.0000 0.3679 0.6321\n',
            ),
            (
                'REACTION E + S <-> ES, KF=2.0, KR=1.0;\n'
                'REACTION ES -> E + P, K=1.0;\n'
                'CONC E=1.0, S=2.0, ES=0.0, P=0.0;\n'
                'TIME TMAX=1.0, DT=0.01, PRINT=1.0;\n'
                'PRINT E, ES, P;\n',
                'TIME E ES P\n'
                '0.0000 1.0000 0.0000 0.0000\n'
                '1.0000 0.4772 0.5228 0.4686\n',
            ),
            (
                'REACTION 2 X -> Y, K=0.5;\n'
                'CONC X=2.0, Y=0.0;\n'
                'TIME TMAX=1.0, DT=0.01, PRINT=1.0;\n'
                'WRITE "DIMER:\\n";\n'
                'PRINT X, Y;\n',
                'DIMER:\n'
                'TIME X Y\n'
                '0.0000 2.0000 0.0000\n'
                '1.0000 0.6667 0.6667\n',
            ),
            (
                emit_biossim('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'REACTION A -> B, K=-1.0;\n',
            'CONC A=1.0;\nPRINT UNKNOWN;\n',
        ],
    ),
    'crefine60048': (
        'C-Refine',
        'Prechelt C-Refine stepwise-refinement preprocessor (/*` name `*/` expansion + cycle check) and C-subset runtime / CPython WASI',
        'https://foldoc.org/C-Refine',
        [
            (
                'int fib(int n) {\n'
                '  /*` base_case `*/\n'
                '  return /*` recurse `*/;\n'
                '}\n'
                '/*` base_case `*/ {\n'
                '  if (n <= 1) return n;\n'
                '}\n'
                '/*` recurse `*/ (\n'
                '  fib(n - 1) + fib(n - 2)\n'
                ')\n'
                'int main(void) {\n'
                '  /*` print_fib `*/\n'
                '  return 0;\n'
                '}\n'
                '/*` print_fib `*/ {\n'
                '  printf("fib(7)=%d\\n", fib(7));\n'
                '}\n',
                'fib(7)=13\n',
            ),
            (
                'int main(void) {\n'
                '  int a[4];\n'
                '  int sum = 0;\n'
                '  /*` fill_and_sum `*/\n'
                '  printf("sum=%d\\n", sum);\n'
                '  return 0;\n'
                '}\n'
                'refine /*` fill_and_sum `*/ {\n'
                '  for (int i = 0; i < 4; i++) {\n'
                '    a[i] = (i + 1) * 3;\n'
                '    //` accumulate\n'
                '  }\n'
                '}\n'
                '/*` accumulate `*/ {\n'
                '  sum += a[i];\n'
                '}\n',
                'sum=30\n',
            ),
            (
                'int main(void) {\n'
                '  /*` greet `*/\n'
                '  return 0;\n'
                '}\n'
                '/*` greet `*/ {\n'
                '  puts("C-Refine");\n'
                '}\n',
                'C-Refine\n',
            ),
            (
                emit_crefine('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'int main(void) { /*` loop_a `*/ return 0; }\n/*` loop_a `*/ { /*` loop_b `*/ }\n/*` loop_b `*/ { /*` loop_a `*/ }\n',
            'int main(void) { /*` missing_ref `*/ return 0; }\n',
        ],
    ),
    'aimaco60048': (
        'AIMACO',
        'USAF 1958 AIMACO / FLOW-MATIC English-like data-processing compiler: FILE/RECORD, numbered operations, COMPARE/ON, TRANSFER, and arithmetic / CPython WASI',
        'https://en.wikipedia.org/wiki/AIMACO',
        [
            (
                'FILE INV-A;\n'
                'RECORD INV-A CODE=101, QTY=5;\n'
                'RECORD INV-A CODE=205, QTY=8;\n'
                'WORKING-STORAGE TARGET 205;\n'
                '(0) INPUT INV-A; OUTPUT OUT-B;\n'
                '(1) READ INV-A; AT END GO TO OPERATION 4;\n'
                '(2) COMPARE CODE(INV-A) WITH TARGET;\n'
                '    ON EQUIVALENT GO TO OPERATION 3;\n'
                '    OTHERWISE GO TO OPERATION 1;\n'
                '(3) TRANSFER RECORD(INV-A) TO OUT-B;\n'
                '    WRITE OUT-B;\n'
                '    GO TO OPERATION 1;\n'
                '(4) STOP RUN;\n',
                'CODE=205 QTY=8\n',
            ),
            (
                'WORKING-STORAGE ACC 1;\n'
                'WORKING-STORAGE I 1;\n'
                '(0) COMPARE I WITH 5;\n'
                '    ON GREATER GO TO OPERATION 2;\n'
                '    OTHERWISE GO TO OPERATION 1;\n'
                '(1) MULTIPLY ACC BY I;\n'
                '    ADD 1 TO I;\n'
                '    GO TO OPERATION 0;\n'
                '(2) DISPLAY "FACT=", ACC;\n'
                '    STOP RUN;\n',
                'FACT=120\n',
            ),
            (
                'WORKING-STORAGE X 50;\n'
                '(0) SUBTRACT 8 FROM X;\n'
                '    DIVIDE X BY 2;\n'
                '    PRINT "RES=", X;\n'
                '    PRINT-CHAR 10;\n'
                '    STOP RUN;\n',
                'RES=21\n',
            ),
            (
                emit_aimaco('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(0) GO TO OPERATION 99;\n    STOP RUN;\n',
            '(0) DISPLAY UNDEFINED_VAR;\n    STOP RUN;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60048a.py', k], tests, ref)

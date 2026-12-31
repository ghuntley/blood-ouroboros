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


def emit_algernon(raw):
    left, right = raw.split(D)
    parts = ['(progn\n']
    for ch in _chunk(left):
        parts.append('  (princ "' + _esc_dq(ch) + '")\n')
    parts.append('  (princ "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (princ "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'algernon60063')


def emit_adabtpl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'adabtpl60063')


def emit_bolin(raw):
    left, right = raw.split(D)
    parts = ['fn main() {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'bolin60063')


def _cif_text_cmds(s, parts):
    segs = s.split(';')
    for idx, seg in enumerate(segs):
        if seg:
            for ch in _chunk(seg):
                parts.append('9' + ch + ';\n')
        if idx < len(segs) - 1:
            parts.append('8;\n')


def emit_cif(raw):
    left, right = raw.split(D)
    parts = ['(CIF emitter);\n']
    _cif_text_cmds(left, parts)
    parts.append('9' + D + ';\n')
    _cif_text_cmds(right, parts)
    parts.append('E;\n')
    return _make_source(raw, ''.join(parts), 'cif60063')


def _cdif_text_nodes(s, parts, counter):
    segs = s.split(']#')
    for idx, seg in enumerate(segs):
        if seg:
            for ch in _chunk(seg):
                n = counter[0]
                counter[0] += 1
                parts.append(f'(TextData {n} (Content #[{ch}]#))\n')
        if idx < len(segs) - 1:
            n = counter[0]
            counter[0] += 1
            parts.append(f'(TextData {n} (Content "]#"))\n')


def emit_cdif(raw):
    left, right = raw.split(D)
    parts = [
        'CDIF,SYNTAX "SYNTAX.1" "2",ENCODING "ENCODING.1" "2".\n',
        '(:HEADER (:SUMMARY))\n',
        '(:META-MODEL (:SUBJECTAREAREFERENCE F))\n',
        '(:MODEL\n',
    ]
    counter = [1]
    _cdif_text_nodes(left, parts, counter)
    parts.append(f'(TextData 0 (Content #[{D}]#))\n')
    _cdif_text_nodes(right, parts, counter)
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'cdif60063')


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
    'algernon60063': emit_algernon,
    'adabtpl60063': emit_adabtpl,
    'bolin60063': emit_bolin,
    'cif60063': emit_cif,
    'cdif60063': emit_cdif,
}

SPECS = {
    'algernon60063': (
        'ALGERNON',
        'Access-Limited Logic frame KB with tell/ask, :taxonomy, forward/backward rules, and access paths / CPython WASI',
        'pldb.io/concepts/algernon.html',
        [
            (
                "(tell '((brother Tom Bob) (drives Bob Honda)))\n"
                "(dolist (row (ask '((brother Tom ?x) (drives ?x ?c)) :collect '(?x drives ?c)))\n"
                "  (princ row) (terpri))\n",
                '(Bob drives Honda)\n',
            ),
            (
                "(tell '((:taxonomy (Vehicle (Car (SportsCar fred-car))))\n"
                "        (speed fred-car Fast)\n"
                "        (owner-of fred-car Alice)\n"
                "        (city Alice Austin))\n"
                "  :rules '((-> (and (isa ?x Vehicle) (speed ?x Fast)) (expensive ?x true))))\n"
                "(princ (ask '((expensive fred-car ?e) (city (owner-of fred-car) ?ct)) :collect '(?e ?ct)))\n"
                "(terpri)\n",
                '((true Austin))\n',
            ),
            (
                "(tell '((parent Ann Bob) (parent Bob Cal))\n"
                "  :rules '((<- (grandparent ?a ?c) (and (parent ?a ?b) (parent ?b ?c)))))\n"
                "(princ (ask '((grandparent Ann ?g)) :collect '?g :retrieve t))\n"
                "(terpri)\n"
                "(princ (ask '((grandparent Ann ?g)) :collect '?g))\n"
                "(terpri)\n",
                'NIL\n(Cal)\n',
            ),
            (
                emit_algernon('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(tell \'((color x\n',
            '(ask)\n',
            '(undefined-op 1 2)\n',
        ],
    ),
    'adabtpl60063': (
        'ADABTPL',
        'Functional algebraic database types, set_reduce/choose/rest, lambdas, and safety-checked transactions / CPython WASI',
        'pldb.io/concepts/adabtpl.html',
        [
            (
                'struct item [ id: int, qty: int ];\n'
                'val inv = set(mk_item(1, 10), mk_item(2, 25), mk_item(3, 7));\n'
                'val total = set_reduce(inv, [a, b] -> a + b, [it] -> it.qty, 0);\n'
                'println(total);\n',
                '42\n',
            ),
            (
                'function(alpha) sum_set(s: set(alpha)): int =\n'
                '  if s = emptyset then 0 else choose(s) + sum_set(rest(s));\n'
                'val xs = insert(9, insert(4, set(1, 2)));\n'
                'println(sum_set(xs), ",", member(4, xs), ",", size(xs));\n',
                '16,true,4\n',
            ),
            (
                'state balance: int = 100;\n'
                'invariant nonneg: balance >= 0;\n'
                'transaction withdraw(amt: int)\n'
                '  precondition: amt > 0\n'
                '  effect: balance := balance - amt;\n'
                'withdraw(35);\n'
                'println(balance);\n',
                '65\n',
            ),
            (
                emit_adabtpl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'val x = choose(emptyset);\n',
            'state balance: int = 10;\ninvariant nonneg: balance >= 0;\ntransaction withdraw(amt: int) precondition: amt > 0 effect: balance := balance - amt;\nwithdraw(25);\n',
            'function broken(x = ;\n',
        ],
    ),
    'bolin60063': (
        'Bolin',
        'Modern systems language with structs, bounds-checked slices, and on break / on complete loop clauses / CPython WASI',
        'bolinlang.com',
        [
            (
                'struct Point {\n'
                '  int x\n'
                '  int y\n'
                '}\n'
                'fn sum_pair(Point p) int {\n'
                '  return p.x + p.y\n'
                '}\n'
                'fn main() {\n'
                '  p = Point{x: 19, y: 23}\n'
                '  println(sum_pair(p))\n'
                '}\n',
                '42\n',
            ),
            (
                'fn find_val(arr, target) {\n'
                '  for x in arr {\n'
                '    if x == target {\n'
                '      print("FOUND:")\n'
                '      break\n'
                '    }\n'
                '  } on break {\n'
                '    println(target)\n'
                '  } on complete {\n'
                '    println("MISS")\n'
                '  }\n'
                '}\n'
                'fn main() {\n'
                '  nums = [3, 7, 11]\n'
                '  find_val(nums, 7)\n'
                '  find_val(nums, 9)\n'
                '}\n',
                'FOUND:7\nMISS\n',
            ),
            (
                'fn main() {\n'
                '  total = 0\n'
                '  for i in 1..6 {\n'
                '    total += i\n'
                '  } on complete {\n'
                '    println("SUM=", total)\n'
                '  }\n'
                '}\n',
                'SUM=15\n',
            ),
            (
                emit_bolin('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'fn main() { xs = [1, 2]; println(xs[5]) }\n',
            'fn main() { print("unclosed"\n',
            'fn main() { missing_fn() }\n',
        ],
    ),
    'cif60063': (
        'Caltech Intermediate Form',
        'Caltech TR-2686 VLSI IC layout format with DS/DF/C affine transforms, layers, primitives, and 0-9 user extensions / CPython WASI',
        'en.wikipedia.org/wiki/Caltech_Intermediate_Form',
        [
            (
                '(Two-layer inverter cell);\n'
                'DS 1 1 1;\n'
                '  L NP;\n'
                '  B 20 10 0 0;\n'
                '  L NM;\n'
                '  R 10 20 0;\n'
                'DF;\n'
                'C 1 T 100 200;\n'
                'C 1 M X T 100 200;\n'
                'E;\n',
                'LAYER NM: 2 shapes bbox=[75,195..125,205]\n'
                'LAYER NP: 2 shapes bbox=[90,195..110,205]\n',
            ),
            (
                'DS 2 2 1;\n'
                '  L ND;\n'
                '  P 0,0 10,0 10,5 0,5;\n'
                '  W 4 0,0 20,0;\n'
                'DF;\n'
                'C 2 R 0 1 T 10 0;\n'
                'E;\n',
                'LAYER ND: 2 shapes bbox=[0,-4..14,44]\n',
            ),
            (
                'L C;\n'
                'B 8 8 0 0;\n'
                'DS 9 1 1; L C; B 2 2 0 0; DF;\n'
                'DD 9;\n'
                'E;\n',
                'LAYER C: 1 shapes bbox=[-4,-4..4,4]\n',
            ),
            (
                emit_cif('a;b(c)\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a;b(c)\nd\nZ',
            ),
        ],
        [
            'L NM; B 10 10 0 0;\n',
            'DS 1 1 1; L C; B 10 10 0 0; DF; DD 1; C 1; E;\n',
            'DS 1 1 1; L C; B 10 10 0 0; E;\n',
        ],
    ),
    'cdif60063': (
        'CDIF',
        'EIA/IS-109 SYNTAX.1 / ENCODING.1 CASE Data Interchange Format with :HEADER, :META-MODEL, :MODEL, and #[...]# text / CPython WASI',
        'en.wikipedia.org/wiki/CASE_Data_Interchange_Format',
        [
            (
                'CDIF,SYNTAX "SYNTAX.1" "02.00.00",ENCODING "ENCODING.1" "02.00.00".\n'
                '#| Sample ERM model |#\n'
                '(:HEADER\n'
                '  (:SUMMARY\n'
                '    (ExporterName "ACAT")\n'
                '  )\n'
                ')\n'
                '(:META-MODEL\n'
                '  (:SUBJECTAREAREFERENCE Foundation)\n'
                '  (SubjectArea SA_1 (Name *Bare_Bone_ERM*))\n'
                ')\n'
                '(:MODEL\n'
                '  (Class 001 (Name "Student"))\n'
                '  (Class 002 (Name "Course"))\n'
                '  (Relationship 003 (Source 001) (Target 002))\n'
                ')\n',
                'EXPORTER: ACAT\n'
                'SUBJECT_AREAS: Foundation, Bare_Bone_ERM\n'
                'Class 001: Student\n'
                'Class 002: Course\n'
                'REL 003 (Relationship): Student -> Course\n',
            ),
            (
                'CDIF,SYNTAX "SYNTAX.1" "02.00.00",ENCODING "ENCODING.1" "02.00.00".\n'
                '(:HEADER (:SUMMARY (ExporterName "CaseTool")))\n'
                '(:META-MODEL (:SUBJECTAREAREFERENCE DataModeling))\n'
                '(:MODEL\n'
                '  (Entity E1 (Name "Order") (Description #[Customer order]#))\n'
                ')\n',
                'EXPORTER: CaseTool\n'
                'SUBJECT_AREAS: DataModeling\n'
                'Entity E1: Order [Description=Customer order]\n',
            ),
            (
                'CDIF,SYNTAX "SYNTAX.1" "02.00.00",ENCODING "ENCODING.1" "02.00.00".\n'
                '(:HEADER (:SUMMARY (ExporterName "Verifier")))\n'
                '(:META-MODEL (:SUBJECTAREAREFERENCE Common))\n'
                '(:MODEL\n'
                '  (TextData T1 (Content #[Hello ]#))\n'
                '  (TextData T2 (Content "CDIF\n"))\n'
                ')\n',
                'Hello CDIF\n',
            ),
            (
                emit_cdif('a]#b"c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a]#b"c\nd\nZ',
            ),
        ],
        [
            '(:HEADER (:SUMMARY)) (:META-MODEL) (:MODEL)\n',
            'CDIF,SYNTAX "SYNTAX.1" "02.00.00",ENCODING "ENCODING.1" "02.00.00".\n(:HEADER) (:META-MODEL) (:MODEL (Relationship R1 (Source 999) (Target 001)))\n',
            'CDIF,SYNTAX "SYNTAX.1" "02.00.00",ENCODING "ENCODING.1" "02.00.00".\n(:HEADER) (:MODEL)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60063a.py', k], tests, ref)

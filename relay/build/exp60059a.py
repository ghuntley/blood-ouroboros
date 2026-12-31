D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_c(s):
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


def _lisp_emit_stmts(s, indent='  '):
    if not s:
        return ''
    return ''.join(f'{indent}(princ "{_esc_c(ch)}")\n' for ch in _chunk(s))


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


def emit_abcl1(raw):
    left, right = raw.split(D)
    parts = ['[object E (script (=> [:e]\n']
    parts.append(_lisp_emit_stmts(left, ''))
    parts.append('(princ "' + D + '")\n')
    parts.append(_lisp_emit_stmts(right, ''))
    parts.append('))]\n[E <= [:e]]\n')
    return _make_source(raw, ''.join(parts), 'abcl160059')


def emit_act2(raw):
    left, right = raw.split(D)
    parts = ['(define (E) (Is-communication :e do\n']
    parts.append(_lisp_emit_stmts(left, ''))
    parts.append('(princ "' + D + '")\n')
    parts.append(_lisp_emit_stmts(right, ''))
    parts.append('))\n(send (new E) :e)\n')
    return _make_source(raw, ''.join(parts), 'act260059')


def emit_babylon(raw):
    left, right = raw.split(D)
    parts = ['(defframe E)(defbehavior(E :e)()\n']
    parts.append(_lisp_emit_stmts(left, ''))
    parts.append('(princ "' + D + '")\n')
    parts.append(_lisp_emit_stmts(right, ''))
    parts.append(')(definstance e of E)(send e :e)\n')
    return _make_source(raw, ''.join(parts), 'babylon60059')


def emit_begl(raw):
    left, right = raw.split(D)
    parts = ['NONTERMINAL prog;\nTERMINAL root;\nRULE prog -> root COST 1 : {\n']
    for ch in _chunk(left):
        parts.append('  fputs("' + _esc_c(ch) + '", stdout);\n')
    parts.append('  fputs("' + D + '", stdout);\n')
    for ch in _chunk(right):
        parts.append('  fputs("' + _esc_c(ch) + '", stdout);\n')
    parts.append('};\nTREE root;\n')
    return _make_source(raw, ''.join(parts), 'begl60059')


def emit_bsp(raw):
    left, right = raw.split(D)
    parts = ['#include <stdio.h>\n#include <bsp.h>\nint main(void) {\n  bsp_begin(1);\n  if (bsp_pid() == 0) {\n']
    for ch in _chunk(left):
        parts.append('    fputs("' + _esc_c(ch) + '", stdout);\n')
    parts.append('    fputs("' + D + '", stdout);\n')
    for ch in _chunk(right):
        parts.append('    fputs("' + _esc_c(ch) + '", stdout);\n')
    parts.append('  }\n  bsp_end();\n  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'bsp60059')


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
    'abcl160059': emit_abcl1,
    'act260059': emit_act2,
    'babylon60059': emit_babylon,
    'begl60059': emit_begl,
    'bsp60059': emit_bsp,
}

SPECS = {
    'abcl160059': (
        'ABCL/1',
        'Yonezawa concurrent object-based language with state slots, script pattern matching, past <=, now <==, and future $reply / CPython WASI',
        'en.wikipedia.org/wiki/ABCL/1',
        [
            (
                '[object Cell\n'
                '  (state [contents := 0])\n'
                '  (script\n'
                '    (=> [:put x]\n'
                '      [contents := x])\n'
                '    (=> [:get] @From\n'
                '      [From <= contents]))]\n'
                '[object Driver\n'
                '  (script\n'
                '    (=> [:go]\n'
                '      [Cell <= [:put 42]]\n'
                '      (format t "val=~A~%" [Cell <== [:get]])))]\n'
                '[Driver <= [:go]]\n',
                'val=42\n',
            ),
            (
                '[object MathActor\n'
                '  (script\n'
                '    (=> [:fact n] @Reply\n'
                '      (let ((acc 1) (k 2))\n'
                '        (while (<= k n)\n'
                '          (setf acc (* acc k))\n'
                '          (setf k (+ k 1)))\n'
                '        [Reply <= acc])))]\n'
                '[object Main\n'
                '  (script\n'
                '    (=> [:run]\n'
                '      [MathActor <= [:fact 6] $f]\n'
                '      (format t "6!=~A~%" $f)))]\n'
                '[Main <= [:run]]\n',
                '6!=720\n',
            ),
            (
                '[object Filter\n'
                '  (state [sum := 0])\n'
                '  (script\n'
                '    (=> [:add n] where (> n 0)\n'
                '      [sum := (+ sum n)])\n'
                '    (=> [:add n]\n'
                '      nil)\n'
                '    (=> [:total] @From\n'
                '      [From <= sum]))]\n'
                '[object Run\n'
                '  (script\n'
                '    (=> [:start]\n'
                '      [Filter <= [:add 10]]\n'
                '      [Filter <= [:add -5]]\n'
                '      [Filter <= [:add 15]]\n'
                '      (format t "sum=~A~%" [Filter <== [:total]])))]\n'
                '[Run <= [:start]]\n',
                'sum=25\n',
            ),
            (
                emit_abcl1('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '[object Broken (script (=> [:go] [Missing <== :ping]))]\n[Broken <= :go]\n',
    ),
    'act260059': (
        'Act2',
        'Theriault MIT TR-728 functional actor language with with-acquaintances, Is-communication/Is-Request, become, send, and reply / CPython WASI',
        'dspace.mit.edu/handle/1721.1/6350',
        [
            (
                '(define (Counter (with total))\n'
                '  (Is-communication (:inc n) do\n'
                '    (become (Counter (+ total n))))\n'
                '  (Is-Request :get do\n'
                '    (reply total)))\n'
                '(define c (new Counter 10))\n'
                '(send c (list :inc 7))\n'
                '(send c (list :inc 5))\n'
                '(format t "count=~A~%" (ask c :get))\n',
                'count=22\n',
            ),
            (
                '(define (Printer)\n'
                '  (Is-communication x do\n'
                '    (format t "fact=~A~%" x)))\n'
                '(define (FactHelper (with n) (with cust))\n'
                '  (Is-communication val do\n'
                '    (send cust (* n val))))\n'
                '(define (Fact)\n'
                '  (Is-communication (n cust) do\n'
                '    (if (<= n 1)\n'
                '      (send cust 1)\n'
                '      (let ((h (new FactHelper n cust)))\n'
                '        (send (self) (list (- n 1) h))))))\n'
                '(send (new Fact) (list 5 (new Printer)))\n',
                'fact=120\n',
            ),
            (
                '(define (Toggle (with flag))\n'
                '  (Is-communication :step do\n'
                '    (if (= flag 0)\n'
                '      (seq (princ "A") (become (Toggle 1)))\n'
                '      (seq (princ "B") (become (Toggle 0)))))\n'
                '  (Is-Request :done do\n'
                '    (reply flag)))\n'
                '(define t1 (new Toggle 0))\n'
                '(send t1 :step)\n'
                '(send t1 :step)\n'
                '(send t1 :step)\n'
                '(format t ":~A~%" (ask t1 :done))\n',
                'ABA:1\n',
            ),
            (
                emit_act2('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(define (A) (Is-communication :go do (become (Missing 1))))\n(send (new A) :go)\n',
    ),
    'babylon60059': (
        'BABYLON',
        'GMD hybrid AI expert system language with defframe inheritance, defbehavior methods, and forward-chaining defrule inference / CPython WASI',
        'foldoc.org/BABYLON',
        [
            (
                '(defframe VEHICLE (slots (wheels 4) (kind "vehicle")))\n'
                '(defframe CAR (supers VEHICLE) (slots (seats 5) (cylinders 4)))\n'
                '(defframe SPORTS-CAR (supers CAR) (slots (cylinders 8)))\n'
                '(defbehavior (CAR :describe) ()\n'
                '  (format t "~A:w=~A,s=~A,c=~A~%" (get-slot self kind) (get-slot self wheels) (get-slot self seats) (get-slot self cylinders)))\n'
                '(definstance roadster of SPORTS-CAR (kind "roadster"))\n'
                '(send roadster :describe)\n',
                'roadster:w=4,s=5,c=8\n',
            ),
            (
                '(defframe SENSOR (slots (temp 0) (status "normal")))\n'
                '(definstance s1 of SENSOR (temp 95))\n'
                '(definstance s2 of SENSOR (temp 60))\n'
                '(defrule overheat\n'
                '  (?s (is-instance-of SENSOR) (temp ?t) (-> (>= ?t 90)))\n'
                '  =>\n'
                '  (put-slot ?s status "alarm")\n'
                '  (format t "~A=~A~%" ?s (get-slot ?s status)))\n'
                '(run-rules)\n',
                's1=alarm\n',
            ),
            (
                '(defframe ITEM (slots (price 0)))\n'
                '(definstance book of ITEM (price 25))\n'
                '(defrule tag-item\n'
                '  (?it (is-instance-of ITEM) (price ?p) (-> (> ?p 20)))\n'
                '  =>\n'
                '  (assert (discount ?it 5)))\n'
                '(defrule apply-discount\n'
                '  (discount ?it ?d)\n'
                '  =>\n'
                '  (format t "~A:~A~%" ?it (- (get-slot ?it price) ?d)))\n'
                '(run-rules)\n',
                'book:20\n',
            ),
            (
                emit_babylon('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(defframe Broken (supers NonExistent))\n',
    ),
    'begl60059': (
        'BEGL',
        'Emmelmann Back End Generator Language with NONTERMINAL/TERMINAL tree patterns, COST/COND BURS DP selection, and semantic actions / CPython WASI',
        'dl.acm.org/doi/10.1145/74818.74838',
        [
            (
                'NONTERMINAL stmt, reg, imm;\n'
                'TERMINAL seq(2), add(2), cnst(0);\n'
                'RULE imm -> cnst COST 1 : { $$ = $0; };\n'
                'RULE reg -> imm COST 2 : { printf("LDI %d\\n", $1); $$ = $1; };\n'
                'RULE reg -> add(a:reg, b:reg) COST 3 : { $$ = a + b; printf("ADD=%d\\n", $$); };\n'
                'RULE reg -> add(a:imm, b:imm) COST 1 : { $$ = a + b; printf("FOLD=%d\\n", $$); };\n'
                'RULE stmt -> reg COST 0;\n'
                'TREE add(cnst(4), cnst(5));\n',
                'FOLD=9\n',
            ),
            (
                'NONTERMINAL stmt, reg, imm;\n'
                'TERMINAL add(2), cnst(0);\n'
                'RULE imm -> cnst COST 1 : { $$ = $0; };\n'
                'RULE reg -> imm COST 1 : { $$ = $1; };\n'
                'RULE reg -> add(a:reg, b:imm) COND (b == 1) COST 1 : { $$ = a + 1; printf("INC=%d\\n", $$); };\n'
                'RULE reg -> add(a:reg, b:reg) COST 5 : { $$ = a + b; printf("ADD=%d\\n", $$); };\n'
                'RULE stmt -> reg COST 0;\n'
                'TREE add(cnst(41), cnst(1));\n',
                'INC=42\n',
            ),
            (
                'NONTERMINAL expr;\n'
                'TERMINAL mul(2), sub(2), cnst(0);\n'
                'RULE expr -> cnst COST 1 : { $$ = $0; };\n'
                'RULE expr -> sub(a:expr, b:expr) COST 1 : { $$ = a - b; };\n'
                'RULE expr -> mul(a:expr, b:expr) COST 1 : { $$ = a * b; printf("RES=%d\\n", $$); };\n'
                'TREE mul(sub(cnst(10), cnst(3)), cnst(6));\n',
                'RES=42\n',
            ),
            (
                emit_begl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'NONTERMINAL reg;\nTERMINAL add(2), cnst(0);\nRULE reg -> cnst COST 1;\nTREE add(cnst(1), cnst(2));\n',
    ),
    'bsp60059': (
        'BSP',
        'Oxford/Queen\'s BSPlib Bulk Synchronous Parallel SPMD supersteps, bsp_push_reg, bsp_put/bsp_get DRMA and bsp_sync barriers / CPython WASI',
        'en.wikipedia.org/wiki/Bulk_synchronous_parallel',
        [
            (
                '#include <stdio.h>\n'
                '#include <bsp.h>\n'
                'void bsp_main(void) {\n'
                '  bsp_begin(4);\n'
                '  int pid = bsp_pid();\n'
                '  int n = bsp_nprocs();\n'
                '  int send_v = pid * 10 + 1;\n'
                '  int recv_v = -1;\n'
                '  bsp_push_reg(&recv_v, sizeof(int));\n'
                '  bsp_sync();\n'
                '  bsp_put((pid + 1) % n, &send_v, &recv_v, 0, sizeof(int));\n'
                '  bsp_sync();\n'
                '  if (pid == 0) printf("p0_got=%d\\n", recv_v);\n'
                '  bsp_pop_reg(&recv_v);\n'
                '  bsp_end();\n'
                '}\n'
                'int main(void) { bsp_main(); return 0; }\n',
                'p0_got=31\n',
            ),
            (
                '#include <stdio.h>\n'
                '#include <bsp.h>\n'
                'int main(void) {\n'
                '  bsp_begin(4);\n'
                '  int pid = bsp_pid();\n'
                '  int local_val = (pid + 1) * (pid + 1);\n'
                '  int gathered[4];\n'
                '  bsp_push_reg(&local_val, sizeof(int));\n'
                '  bsp_sync();\n'
                '  if (pid == 0) {\n'
                '    int i;\n'
                '    for (i = 0; i < 4; i++) {\n'
                '      bsp_get(i, &local_val, 0, &gathered[i], sizeof(int));\n'
                '    }\n'
                '  }\n'
                '  bsp_sync();\n'
                '  if (pid == 0) {\n'
                '    int sum = 0;\n'
                '    for (int i = 0; i < 4; i++) sum += gathered[i];\n'
                '    printf("sum_sq=%d\\n", sum);\n'
                '  }\n'
                '  bsp_pop_reg(&local_val);\n'
                '  bsp_end();\n'
                '  return 0;\n'
                '}\n',
                'sum_sq=30\n',
            ),
            (
                '#include <stdio.h>\n'
                '#include <bsp.h>\n'
                'int main(void) {\n'
                '  bsp_begin(3);\n'
                '  int pid = bsp_pid();\n'
                '  int acc = pid + 1;\n'
                '  int tmp = 0;\n'
                '  bsp_push_reg(&acc, sizeof(int));\n'
                '  bsp_sync();\n'
                '  for (int step = 0; step < 2; step++) {\n'
                '    if (pid > 0) bsp_get(pid - 1, &acc, 0, &tmp, sizeof(int));\n'
                '    bsp_sync();\n'
                '    if (pid > 0) acc += tmp;\n'
                '    bsp_sync();\n'
                '  }\n'
                '  if (pid == 2) printf("prefix=%d\\n", acc);\n'
                '  bsp_pop_reg(&acc);\n'
                '  bsp_end();\n'
                '  return 0;\n'
                '}\n',
                'prefix=8\n',
            ),
            (
                emit_bsp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '#include <bsp.h>\nint main(void) { bsp_begin(2); if (bsp_pid() == 0) bsp_sync(); bsp_end(); return 0; }\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60059a.py', k], tests, ref)

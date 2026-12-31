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
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_lowstar(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('  C.String.print (C.String.of_literal "' + _esc_dq(ch) + '")')
    stmts.append('  C.String.print (C.String.of_literal "' + D + '")')
    for ch in _chunk(right):
        stmts.append('  C.String.print (C.String.of_literal "' + _esc_dq(ch) + '")')
    text = 'module E\nlet main () =\n' + ';\n'.join(stmts) + '\n'
    return _make_source(raw, text, 'lowstar62008')


def emit_me10macro(raw):
    left, right = raw.split(D)
    parts = ['DEFINE E\n']
    for ch in _chunk(left):
        parts.append('  DISPLAY_NO_WAIT "' + _esc_dq(ch) + '"\n')
    parts.append('  DISPLAY_NO_WAIT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  DISPLAY_NO_WAIT "' + _esc_dq(ch) + '"\n')
    parts.append('END_DEFINE\nE\n')
    return _make_source(raw, ''.join(parts), 'me10macro62008')


def emit_napier(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('writeString("' + _esc_dq(ch) + '")\n')
    parts.append('writeString("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('writeString("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'napier62008')


def emit_paris(raw):
    left, right = raw.split(D)
    parts = ['int main(void) {\n']
    for ch in _chunk(left):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('  fputs("' + D + '", stdout);\n')
    for ch in _chunk(right):
        parts.append('  fputs("' + _esc_dq(ch) + '", stdout);\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'paris62008')


def emit_pepsy(raw):
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append("write('" + _esc_sq(ch) + "')")
    calls.append("write('" + D + "')")
    for ch in _chunk(right):
        calls.append("write('" + _esc_sq(ch) + "')")
    return _make_source(raw, ':- (' + ', '.join(calls) + ').\n', 'pepsy62008')


def emit_ponder(raw):
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append('putStr "' + _esc_dq(ch) + '"')
    calls.append('putStr "' + D + '"')
    for ch in _chunk(right):
        calls.append('putStr "' + _esc_dq(ch) + '"')
    expr = calls[-1]
    for c in reversed(calls[:-1]):
        expr = f'seq ({c}) ({expr})'
    return _make_source(raw, expr + '\n', 'ponder62008')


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
    'lowstar62008': emit_lowstar,
    'me10macro62008': emit_me10macro,
    'napier62008': emit_napier,
    'paris62008': emit_paris,
    'pepsy62008': emit_pepsy,
    'ponder62008': emit_ponder,
}

SPECS = {
    'lowstar62008': (
        'Low*',
        'Verified C-extractable F* HyperStack subset with push_frame/pop_frame, Buffer.alloca, UInt32 ops, and C.String / CPython WASI',
        'fstarlang.github.io/lowstar/html/LowStar.html',
        [
            (
                'module StackTest\n'
                'open FStar.HyperStack.ST\n'
                'let main () : Stack UInt32.t (fun _ -> True) (fun _ _ _ -> True) =\n'
                '  push_frame ();\n'
                '  let b = Buffer.alloca 0ul 4ul in\n'
                '  b.(0ul) <- 10ul;\n'
                '  b.(1ul) <- b.(0ul) +^ 32ul;\n'
                '  LowStar.Printf.printf "sum=%ul\\n" b.(1ul);\n'
                '  pop_frame ();\n'
                '  0ul\n',
                'sum=42\n',
            ),
            (
                'module LoopSum\n'
                'let main () =\n'
                '  push_frame ();\n'
                '  let acc = Buffer.alloca 0ul 1ul in\n'
                '  for i = 1ul to 5ul do\n'
                '    acc.(0ul) <- acc.(0ul) +^ (i *^ i)\n'
                '  done;\n'
                '  LowStar.Printf.printf "sq=%ul\\n" acc.(0ul);\n'
                '  pop_frame ()\n',
                'sq=55\n',
            ),
            (
                'module FibMod\n'
                'let rec fib (n: UInt32.t) : UInt32.t =\n'
                '  if n <=^ 1ul then n else (fib (n -^ 1ul)) +^ (fib (n -^ 2ul))\n'
                'let main () =\n'
                '  LowStar.Printf.printf "fib(7)=%ul\\n" (fib 7ul)\n',
                'fib(7)=13\n',
            ),
            (
                emit_lowstar('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'module Bad\nlet main () =\n  push_frame ();\n  let b = Buffer.alloca 7ul 2ul in\n  pop_frame ();\n  LowStar.Printf.printf "%ul\\n" b.(0ul)\n',
    ),
    'me10macro62008': (
        'ME10 macro',
        'HP/CoCreate ME10 2D CAD macro language with DEFINE/END_DEFINE, LOCAL, IF/ELSE/END_IF, LOOP/EXIT_IF, and DISPLAY_NO_WAIT / CPython WASI',
        'rosettacode.org/wiki/Category:ME10_macro',
        [
            (
                'DEFINE Fact n\n'
                '  LOCAL acc, k\n'
                '  LET acc 1\n'
                '  LET k 2\n'
                '  LOOP\n'
                '    EXIT_IF (k > n)\n'
                '    LET acc (acc * k)\n'
                '    LET k (k + 1)\n'
                '  END_LOOP\n'
                '  DISPLAY ("fact=" + (STR acc))\n'
                'END_DEFINE\n'
                'Fact 6\n',
                'fact=720\n',
            ),
            (
                'DEFINE Classify score\n'
                '  IF (score >= 90)\n'
                '    DISPLAY "grade=A"\n'
                '  ELSE\n'
                '    IF (score >= 70)\n'
                '      DISPLAY "grade=B"\n'
                '    ELSE\n'
                '      DISPLAY "grade=C"\n'
                '    END_IF\n'
                '  END_IF\n'
                'END_DEFINE\n'
                'Classify 78\n',
                'grade=B\n',
            ),
            (
                'OPEN_OUTFILE 1 "log.txt"\n'
                'WRITE_FILE 1 "ok"\n'
                'CLOSE_FILE 1\n'
                'DISPLAY_NO_WAIT ("A=" + (STR (3 + 4 * 5)) + "\\n")\n',
                'A=23\n',
            ),
            (
                emit_me10macro('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'DEFINE Unclosed\n  DISPLAY "x"\n',
    ),
    'napier62008': (
        'Napier',
        'St Andrews Napier88 orthogonally persistent language with structure types, proc closures, PS() persistent store, and writeString / CPython WASI',
        'en.wikipedia.org/wiki/Napier88',
        [
            (
                'type Person is structure (constant name : string ; age : int)\n'
                'let ron = Person("Ron", 42)\n'
                'ron(age) := ron(age) + 1\n'
                'writeString(ron(name) ++ ":")\n'
                'writeInt(ron(age))\n'
                'writeString("\\n")\n',
                'Ron:43\n',
            ),
            (
                'let store = PS()\n'
                'in store let counter := 10\n'
                'let inc = proc(step : int) -> int ; begin counter := counter + step ; return counter end\n'
                'writeInt(inc(5))\n'
                'writeString(",")\n'
                'writeInt(inc(7))\n'
                'writeString("\\n")\n',
                '15,22\n',
            ),
            (
                'let sum := 0\n'
                'for i = 1 to 6 do\n'
                '  if (i rem 2) = 0 do sum := sum + i\n'
                'writeString("even=")\n'
                'writeInt(sum)\n'
                'writeString("\\n")\n',
                'even=12\n',
            ),
            (
                emit_napier('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'let x = 5\nx := 6\n',
    ),
    'paris62008': (
        'Paris',
        'Thinking Machines Connection Machine SIMD PARallel Instruction Set with VP fields, context masks, CM_s_add/CM_s_lt, and CM_send / CPython WASI',
        'en.wikipedia.org/wiki/Connection_Machine',
        [
            (
                '#include <stdio.h>\n'
                'int main(void) {\n'
                '  CM_init();\n'
                '  CM_set_number_of_processors(4);\n'
                '  int pid = CM_allocate_field(32);\n'
                '  int ten = CM_allocate_field(32);\n'
                '  int out = CM_allocate_field(32);\n'
                '  CM_load_vp_id(pid, 32);\n'
                '  CM_s_move_constant(ten, 10, 32);\n'
                '  CM_s_add(out, pid, ten, 32);\n'
                '  printf("vp2=%d,sum=%d\\n", CM_read_from_processor(2, out, 32), CM_sum_field(out));\n'
                '  return 0;\n'
                '}\n',
                'vp2=12,sum=46\n',
            ),
            (
                '#include <stdio.h>\n'
                'int main(void) {\n'
                '  CM_init();\n'
                '  CM_set_number_of_processors(6);\n'
                '  int pid = CM_allocate_field(32);\n'
                '  int thr = CM_allocate_field(32);\n'
                '  int mask = CM_allocate_field(1);\n'
                '  int acc = CM_allocate_field(32);\n'
                '  CM_load_vp_id(pid, 32);\n'
                '  CM_s_move_constant(thr, 3, 32);\n'
                '  CM_s_lt(mask, pid, thr, 32);\n'
                '  CM_s_move_constant(acc, 100, 32);\n'
                '  CM_load_context(mask);\n'
                '  CM_s_move_constant(acc, 5, 32);\n'
                '  CM_set_context();\n'
                '  printf("masked_sum=%d\\n", CM_sum_field(acc));\n'
                '  return 0;\n'
                '}\n',
                'masked_sum=315\n',
            ),
            (
                '#include <stdio.h>\n'
                'int main(void) {\n'
                '  CM_init();\n'
                '  CM_set_number_of_processors(4);\n'
                '  int pid = CM_allocate_field(32);\n'
                '  int one = CM_allocate_field(32);\n'
                '  int four = CM_allocate_field(32);\n'
                '  int dst_vp = CM_allocate_field(32);\n'
                '  int dst = CM_allocate_field(32);\n'
                '  CM_load_vp_id(pid, 32);\n'
                '  CM_s_move_constant(one, 1, 32);\n'
                '  CM_s_move_constant(four, 3, 32);\n'
                '  CM_s_sub(dst_vp, four, pid, 32);\n'
                '  CM_s_add(one, pid, one, 32);\n'
                '  CM_send(dst, dst_vp, one, 32);\n'
                '  printf("rev0=%d,rev3=%d\\n", CM_read_from_processor(0, dst, 32), CM_read_from_processor(3, dst, 32));\n'
                '  return 0;\n'
                '}\n',
                'rev0=4,rev3=1\n',
            ),
            (
                emit_paris('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'int main(void) { int f = CM_allocate_field(32); return 0; }\n',
    ),
    'pepsy62008': (
        'PEPsy',
        'Parallel ECRC Prolog System with -properties annotations, # AND-parallel combinator, unification, and backtracking / CPython WASI',
        'dl.acm.org/doi/10.5555/645646.663413',
        [
            (
                '-properties([all, unordered, eager]).\n'
                ':- parallel edge/2.\n'
                'edge(a, b).\n'
                'edge(b, c).\n'
                'edge(a, d).\n'
                'path(X, Y) :- edge(X, Y).\n'
                'path(X, Z) :- edge(X, Y) # path(Y, Z).\n'
                ':- initialization((findall(T, path(a, T), L), write(L), nl)).\n',
                '[b,d,c]\n',
            ),
            (
                'fact(0, 1) :- !.\n'
                'fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                'fib(0, 0) :- !.\n'
                'fib(1, 1) :- !.\n'
                'fib(N, R) :- N > 1, A is N - 1, B is N - 2, fib(A, RA) # fib(B, RB), R is RA + RB.\n'
                ':- (fact(5, F) # fib(6, G), write(F), write(\':\'), writeln(G)).\n',
                '120:8\n',
            ),
            (
                'append_l([], Y, Y).\n'
                'append_l([H|T], Y, [H|R]) :- append_l(T, Y, R).\n'
                ':- (append_l([1, 2], [3, 4], R), writeln(R)).\n',
                '[1,2,3,4]\n',
            ),
            (
                emit_pepsy("a'b\"c\\d\ne\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\"c\\d\ne\nZ",
            ),
        ],
        ':- unknown_pred(1).\n',
    ),
    'ponder62008': (
        'Ponder',
        'Cambridge non-strict (lazy) polymorphic functional language with rectype recursive types, letrec infinite streams, and lambdas / CPython WASI',
        'cl.cam.ac.uk/techreports/UCAM-CL-TR-31.html',
        [
            (
                'type Pair[A, B] = A;\n'
                'rectype Stream[A] = Pair[A, Stream[A]];\n'
                'letrec natsFrom = \\n -> cons n (natsFrom (n + 1)) in\n'
                'let first5 = take 5 (natsFrom 10) in\n'
                'print first5\n',
                '[10,11,12,13,14]\n',
            ),
            (
                'letrec fact = \\n -> if n <= 1 then 1 else n * fact (n - 1) in\n'
                'let square = \\x -> x * x in\n'
                'let xs = cons 2 (cons 3 (cons 4 nil)) in\n'
                'let sum = foldr (\\a b -> a + b) 0 (map square xs) in\n'
                'seq (putStr "res=") (print (sum + fact 4))\n',
                'res=53\n',
            ),
            (
                'let fst = \\a b -> a in\n'
                'letrec loop = loop in\n'
                'print (fst 99 loop)\n',
                '99\n',
            ),
            (
                emit_ponder('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'rectype Bad[A, B] = Bad[B, A];\nprint 1\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62008a.py', k], tests, ref)

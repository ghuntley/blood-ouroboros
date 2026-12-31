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


def emit_turingol(raw):
    left, right = raw.split(D)
    parts = ['tape alphabet is blank;\n']
    for ch in _chunk(left):
        parts.append('write "' + _esc_dq(ch) + '";\n')
    parts.append('write "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('write "' + _esc_dq(ch) + '";\n')
    parts.append('.\n')
    return _make_source(raw, ''.join(parts), 'turingol63015')


def emit_templog(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append("write('" + _esc_sq(ch) + "')")
    items.append("write('" + D + "')")
    for ch in _chunk(right):
        items.append("write('" + _esc_sq(ch) + "')")
    return _make_source(raw, '?- ' + ', '.join(items) + '.\n', 'templog63015')


def emit_torontoeuclid(raw):
    left, right = raw.split(D)
    parts = ['module Emit\nbegin\n']
    for ch in _chunk(left):
        parts.append("  put '" + _esc_sq(ch) + "';\n")
    parts.append("  put '" + D + "';\n")
    for ch in _chunk(right):
        parts.append("  put '" + _esc_sq(ch) + "';\n")
    parts.append('end\nend Emit\n')
    return _make_source(raw, ''.join(parts), 'torontoeuclid63015')


def emit_slimpl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('put("' + _esc_dq(ch) + '");\n')
    parts.append('put("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('put("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'slimpl63015')


def emit_sylvan(raw):
    left, right = raw.split(D)
    parts = ['pub def main() -{ OS }> () {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'sylvan63015')


def emit_statebox(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit "' + _esc_dq(ch) + '";\n')
    parts.append('emit "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('emit "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'statebox63015')


def emit_xsim(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    parts.append('WRITE "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'xsim63015')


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
    'turingol63015': emit_turingol,
    'templog63015': emit_templog,
    'torontoeuclid63015': emit_torontoeuclid,
    'slimpl63015': emit_slimpl,
    'sylvan63015': emit_sylvan,
    'statebox63015': emit_statebox,
    'xsim63015': emit_xsim,
}

SPECS = {
    'turingol63015': (
        'Turingol',
        'Knuth 1968 Turingol Turing machine language: tape alphabet is, move left/right one square, if the tape symbol is, go to / CPython WASI',
        'https://doi.org/10.1007/bf01692511',
        [
            (
                '%@tape one zero one [one]\n'
                'tape alphabet is blank, one, zero, point;\n'
                'move right one square;\n'
                'print "point";\n'
                'go to carry;\n'
                'test: if the tape symbol is "one" then\n'
                '  {\n'
                '    print "zero";\n'
                '    carry: move left one square;\n'
                '    go to test\n'
                '  };\n'
                'print "one";\n'
                'realign: move right one square;\n'
                'if the tape symbol is "zero" then go to realign\n'
                '.\n',
                'one one zero zero point\n',
            ),
            (
                'tape alphabet is blank, a, b;\n'
                'print "a";\n'
                'move right one square;\n'
                'print "b";\n'
                'move right one square;\n'
                'print "a"\n'
                '.\n',
                'a b a\n',
            ),
            (
                '%@tape [a] b a\n'
                'tape alphabet is blank, a, b, x;\n'
                'loop: if the tape symbol is "blank" then go to done;\n'
                'if the tape symbol is "a" then print "x";\n'
                'move right one square;\n'
                'go to loop;\n'
                'done: move left one square\n'
                '.\n',
                'x b x\n',
            ),
            (
                emit_turingol('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'tape alphabet is blank, one;\nprint "undeclared";\n.\n',
            'tape alphabet is blank;\ngo to missing_lbl;\n.\n',
        ],
    ),
    'templog63015': (
        'TempLog',
        'Abadi-Manna-Baudinet TempLog: linear-time temporal Horn clauses with always(), next(), eventually(), and TSLD resolution / CPython WASI',
        'https://doi.org/10.1145/75277.75304',
        [
            (
                'state(0).\n'
                'always(next state(Y) :- state(X), Y is X + 1).\n'
                '?- state(V), write(\'T4=\'), write(V), nl at 4.\n',
                'T4=4\n',
            ),
            (
                'init(1).\n'
                'next next goal(ok).\n'
                '?- eventually goal(R), write(R), nl at 0.\n',
                'ok\n',
            ),
            (
                'tick(a, 0).\n'
                'always(next tick(b, 1) :- tick(a, 0)).\n'
                'always(next tick(c, 2) :- tick(b, 1)).\n'
                '?- tick(S, N), write(S), write(\':\'), write(N), nl at 2.\n',
                'c:2\n',
            ),
            (
                emit_templog("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            'p(1).\n?- next p(1) at 0.\n',
            'next q(a).\n?- q(a) at 0.\n',
        ],
    ),
    'torontoeuclid63015': (
        'Toronto Euclid',
        'Lampson-Horning Toronto Euclid: modules with imports(var/nonvar), invariant, pre/post contracts, initially/finally, and loop exit when / CPython WASI',
        'https://dblp.org/rec/journals/sigplan/LampsonHLMP77',
        [
            (
                'module Counter\n'
                'invariant count >= 0\n'
                'var count : Integer := 0\n'
                'initially post count = 10\n'
                'begin\n'
                '  count := 10\n'
                'end\n'
                'procedure Inc(delta : Integer)\n'
                'imports (var count)\n'
                'pre delta > 0\n'
                'post count > 0\n'
                'begin\n'
                '  count := count + delta\n'
                'end Inc\n'
                'finally pre count = 42\n'
                'begin\n'
                '  putln \'FINAL=\', count\n'
                'end\n'
                'begin\n'
                '  Inc(32)\n'
                'end\n'
                'end Counter\n',
                'FINAL=42\n',
            ),
            (
                'module SwapMod\n'
                'var a : Integer := 10\n'
                'var b : Integer := 42\n'
                'procedure Swap(var x : Integer, var y : Integer)\n'
                'var tmp : Integer := 0\n'
                'begin\n'
                '  tmp := x; x := y; y := tmp\n'
                'end Swap\n'
                'begin\n'
                '  Swap(a, b);\n'
                '  putln a, \':\', b\n'
                'end\n'
                'end SwapMod\n',
                '42:10\n',
            ),
            (
                'module LoopMod\n'
                'var i : Integer := 1\n'
                'var s : Integer := 0\n'
                'begin\n'
                '  loop\n'
                '    s := s + i;\n'
                '    i := i + 1;\n'
                '    exit when i > 5\n'
                '  end loop;\n'
                '  putln s\n'
                'end\n'
                'end LoopMod\n',
                '15\n',
            ),
            (
                emit_torontoeuclid("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            'module BadImp\nvar secret : Integer := 1\nprocedure Touch()\nimports (nonvar secret)\nbegin\n  secret := 2\nend Touch\nbegin\n  Touch()\nend\nend BadImp\n',
            'module BadInv\ninvariant x >= 0\nvar x : Integer := 5\nprocedure Sub(d : Integer)\nimports (var x)\nbegin\n  x := x - d\nend Sub\nbegin\n  Sub(9)\nend\nend BadInv\n',
        ],
    ),
    'slimpl63015': (
        'slim-pl',
        'Herman Venter slim-pl (SETL cousin): sets, lists, mkmap, set comprehensions, union/inter/diff, forall, with:=, and proc / CPython WASI',
        'https://setl.org/slim/',
        [
            (
                's1 := {1, 2, 3, 4};\n'
                's2 := {3, 4, 5};\n'
                'evens := {x * 10 : x in (s1 union s2) | x = 2 or x = 4};\n'
                'inter_set := s1 inter s2;\n'
                'print(evens, #inter_set);\n',
                '{20, 40} 2\n',
            ),
            (
                'm := mkmap({[1, "one"], [2, "two"]});\n'
                'res := {};\n'
                'forall k in [1, 2, 3] do\n'
                '  if k in {1, 2} then\n'
                '    res with:= m(k);\n'
                '  elsif k = 3 then\n'
                '    res with:= "three";\n'
                '  endi;\n'
                'end forall;\n'
                'print(res);\n',
                '{one, three, two}\n',
            ),
            (
                'proc fact(n);\n'
                '  if n <= 1 then return 1; endi;\n'
                '  return n * fact(n - 1);\n'
                'end proc;\n'
                'print(fact(5));\n',
                '120\n',
            ),
            (
                emit_slimpl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'x := 5;\nx with:= 1;\n',
            'print(undefined_var);\n',
        ],
    ),
    'sylvan63015': (
        'Sylvan',
        'Sylvan functional language: data ADTs, attr synthesized attribute grammars over ASTs, pattern matching, and managed -{ OS }> effects / CPython WASI',
        'https://sylvan-lang.org/',
        [
            (
                'data Expr {\n'
                '  Lit(n),\n'
                '  Add(l, r),\n'
                '  Mul(l, r)\n'
                '}\n'
                'attr eval {\n'
                '  | Lit(n) => n\n'
                '  | Add(l, r) => l.eval + r.eval\n'
                '  | Mul(l, r) => l.eval * r.eval\n'
                '}\n'
                'pub def main() -{ OS }> () {\n'
                '  let tree = Add(Lit(2), Mul(Lit(5), Lit(8)));\n'
                '  println("EVAL=", tree.eval);\n'
                '}\n',
                'EVAL=42\n',
            ),
            (
                'data Nat { Zero, Suc(p) }\n'
                'def toInt(n) => match n {\n'
                '  | Zero => 0\n'
                '  | Suc(p) => 1 + toInt(p)\n'
                '}\n'
                'pub def main() -{ OS }> () {\n'
                '  println(toInt(Suc(Suc(Suc(Zero)))));\n'
                '}\n',
                '3\n',
            ),
            (
                'def fact(n) {\n'
                '  if n <= 1 { return 1 }\n'
                '  return n * fact(n - 1)\n'
                '}\n'
                'pub def main() -{ OS }> () {\n'
                '  println("FACT=", fact(5));\n'
                '}\n',
                'FACT=120\n',
            ),
            (
                emit_sylvan('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'def pure_bad() { println("leak"); }\npub def main() -{ OS }> () { pure_bad(); }\n',
            'pub def main() -{ OS }> () { println(missing); }\n',
        ],
    ),
    'statebox63015': (
        'statebox',
        'Statebox category-theoretic Petri net language: place token markings, weighted transitions, fire/trace execution, and assert_marking / CPython WASI',
        'https://statebox.org/',
        [
            (
                'place idle = 2;\n'
                'place active = 0;\n'
                'place done = 0;\n'
                'transition start : [idle] -> [active];\n'
                'transition finish : [active] -> [done];\n'
                'trace [start, finish, start];\n'
                'assert_marking idle = 0, active = 1, done = 1;\n'
                'marking;\n',
                'idle=0 active=1 done=1\n',
            ),
            (
                'place raw = 4;\n'
                'place pair = 0;\n'
                'transition combine : [2*raw] -> [pair];\n'
                'fire combine;\n'
                'fire combine;\n'
                'marking;\n',
                'raw=0 pair=2\n',
            ),
            (
                'place a = 1;\n'
                'place b = 0;\n'
                'transition step : [a] -> [b];\n'
                'fire step;\n'
                'emitln "FIRED";\n'
                'marking;\n',
                'FIRED\na=0 b=1\n',
            ),
            (
                emit_statebox('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'place p = 0;\ntransition t : [p] -> [p];\nfire t;\n',
            'place p = 1;\nassert_marking p = 9;\n',
        ],
    ),
    'xsim63015': (
        'XSIM',
        '1977 XSIM econometric & financial modeling language: TIME horizons, SERIES, lag indexing [-1], FOR recurrence, SUM, MEAN, NPV, OLS / CPython WASI',
        'https://semanticscholar.org/paper/3490eeb9eaa20a3fc18b925827acba96039677e2',
        [
            (
                'TIME 1 TO 4;\n'
                'SERIES REV = [100, 110, 121, 133.1];\n'
                'SERIES COST = [60, 65, 70, 75];\n'
                'SERIES PROFIT = REV - COST;\n'
                'PRINT "SUM=", SUM(PROFIT), "MEAN=", MEAN(PROFIT);\n',
                'SUM= 194.10 MEAN= 48.52\n',
            ),
            (
                'TIME 1 TO 4;\n'
                'SERIES POP = [10, 0, 0, 0];\n'
                'FOR t = 2 TO 4 DO\n'
                '  POP[t] = POP[-1] * 2;\n'
                'END;\n'
                'PRINT POP;\n',
                '[10, 20, 40, 80]\n',
            ),
            (
                'TIME 1 TO 3;\n'
                'SERIES X = [1, 2, 3];\n'
                'SERIES Y = [3, 5, 7];\n'
                'PRINT OLS(Y, X);\n',
                'a=1.00,b=2.00\n',
            ),
            (
                emit_xsim('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'TIME 1 TO 3;\nSERIES A = [1, 2];\n',
            'TIME 5 TO 2;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63015a.py', k], tests, ref)

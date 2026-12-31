"""Build contract for exp620 lane 06 (Python WASI): Lorel, MICRODARE, Nail, Nqthm, PolyP."""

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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_lorel(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'lorel62006')


def emit_microdare(raw):
    left, right = raw.split(D)
    parts = []
    ln = 10
    for ch in _chunk(left):
        parts.append(f'{ln} PRINT "' + _esc_dq(ch) + '";\n')
        ln += 10
    parts.append(f'{ln} PRINT "{D}";\n')
    ln += 10
    for ch in _chunk(right):
        parts.append(f'{ln} PRINT "' + _esc_dq(ch) + '";\n')
        ln += 10
    parts.append(f'{ln} END\n')
    return _make_source(raw, ''.join(parts), 'microdare62006')


def emit_nail(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '").\n')
    parts.append('print("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'nail62006')


def emit_nqthm(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(princ "' + _esc_dq(ch) + '")\n')
    parts.append('(princ "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(princ "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'nqthm62006')


def emit_polyp(raw):
    left, right = raw.split(D)
    parts = ['main = do\n']
    for ch in _chunk(left):
        parts.append('  putStr "' + _esc_dq(ch) + '";\n')
    parts.append('  putStr "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  putStr "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'polyp62006')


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
    return f"std.out.puts({expr});\n"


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
    return f"print(({expr}), end='')\n"


wrap = {
    'lorel62006': emit_lorel,
    'microdare62006': emit_microdare,
    'nail62006': emit_nail,
    'nqthm62006': emit_nqthm,
    'polyp62006': emit_polyp,
}

SPECS = {
    'lorel62006': (
        'Lorel',
        'Stanford Lore OEM semistructured graph query language: path expressions, # wildcard, optional edges and coercion / CPython WASI',
        'pldb.io/concepts/lorel.html',
        [
            (
                'OEM DBGroup = {\n'
                '  Member: { Name: "Smith", Office: "Gates-401" },\n'
                '  Member: { Name: "Jones", Office: "Gates-402" }\n'
                '};\n'
                'select m.Office\n'
                'from DBGroup.Member m\n'
                'where m.Name = "Smith";\n',
                'Gates-401\n',
            ),
            (
                'OEM MyReport = {\n'
                '  title: "Overview",\n'
                '  Section: {\n'
                '    title: "Syntax",\n'
                '    Sub: { title: "Wildcards" }\n'
                '  }\n'
                '};\n'
                'select t\n'
                'from MyReport.#.title t\n'
                'where t grep "Wild|Syn";\n',
                'Syntax\nWildcards\n',
            ),
            (
                'OEM Guide = {\n'
                '  restaurant: { name: "Bistro", price: "cheap", address: { zipcode: 94301 } },\n'
                '  restaurant: { name: "Cafe", price: "cheap" },\n'
                '  restaurant: { name: "Gala", price: "high", address: { zipcode: 94305 } }\n'
                '};\n'
                'select r.name, count(r.name)\n'
                'from Guide.restaurant r\n'
                'where r.price = "cheap";\n',
                'Bistro,Cafe 2\n',
            ),
            (
                emit_lorel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'select x from DB.y x where "unclosed',
    ),
    'microdare62006': (
        'MICRODARE',
        'Granino A. Korn direct-executing continuous simulation BLOCK/INT/OUT with RK4 integration and BASIC monitor / CPython WASI',
        'pldb.io/concepts/microdare.html',
        [
            (
                '10 K = 2.0\n'
                '20 X = 1.0\n'
                '30 TMAX = 1.0\n'
                '40 DT = 0.25\n'
                '50 PRDEL = 0.5\n'
                'block\n'
                '  INT X, -K * X\n'
                '  OUT X\n'
                'end\n'
                '60 RUN\n'
                '70 END\n',
                'T X\n0.0000 1.0000\n0.5000 0.3682\n1.0000 0.1355\n',
            ),
            (
                '10 S = 0\n'
                '20 FOR I = 1 TO 5\n'
                '30 S = S + I * I\n'
                '40 NEXT I\n'
                '50 PRINT "SUM=", S\n'
                '60 END\n',
                'SUM= 55\n',
            ),
            (
                '10 X = 1.0\n'
                '20 V = 0.0\n'
                '30 TMAX = 0.5\n'
                '40 DT = 0.25\n'
                'block\n'
                '  INT X, V, -X\n'
                'end\n'
                '50 RUN\n'
                '60 PRINT "X=", X\n'
                '70 END\n',
                'X= 0.8776\n',
            ),
            (
                emit_microdare('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '10 RUN\n20 END\n',
    ),
    'nail62006': (
        'Nail',
        'Stanford NAIL! deductive database stratified Datalog with range-restriction safety and bottom-up fixpoint / CPython WASI',
        'pldb.io/concepts/nail.html',
        [
            (
                'parent(john, mary).\n'
                'parent(mary, bob).\n'
                'parent(bob, alice).\n'
                'ancestor(X, Y) :- parent(X, Y).\n'
                'ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).\n'
                '?- ancestor(john, W).\n',
                'W=alice\nW=bob\nW=mary\n',
            ),
            (
                'person(alice). person(bob). person(carol).\n'
                'banned(bob).\n'
                'eligible(X) :- person(X), not banned(X).\n'
                '?- eligible(X).\n',
                'X=alice\nX=carol\n',
            ),
            (
                'edge(1, 2). edge(2, 3). edge(3, 1).\n'
                'reach(X, Y) :- edge(X, Y).\n'
                'reach(X, Y) :- edge(X, Z), reach(Z, Y).\n'
                '?- reach(1, Y), Y != 1.\n',
                'Y=2\nY=3\n',
            ),
            (
                emit_nail('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'unsafe(X) :- base(Y).\n',
            'p(X) :- q(X), not p(X).\n',
        ],
    ),
    'nqthm62006': (
        'Nqthm',
        'Boyer-Moore quantifier-free Pure Lisp logic: DEFN recursive functions, PROVE-LEMMA induction/rewriting and EVAL / CPython WASI',
        'en.wikipedia.org/wiki/Nqthm',
        [
            (
                '(defn plus (x y)\n'
                '  (if (zerop x)\n'
                '      y\n'
                '      (add1 (plus (sub1 x) y))))\n'
                '(defn times (x y)\n'
                '  (if (zerop x)\n'
                '      0\n'
                '      (plus y (times (sub1 x) y))))\n'
                '(prove-lemma plus-zero-right (rewrite)\n'
                '  (equal (plus x 0) x))\n'
                '(eval (times 6 7))\n',
                'PROVED PLUS-ZERO-RIGHT\n42\n',
            ),
            (
                '(defn app (x y)\n'
                '  (if (listp x)\n'
                '      (cons (car x) (app (cdr x) y))\n'
                '      y))\n'
                '(eval (app (cons 1 (cons 2 nil)) (cons 3 nil)))\n',
                '(1 2 3)\n',
            ),
            (
                '(defn fact (n)\n'
                '  (if (zerop n) 1 (times n (fact (sub1 n)))))\n'
                '(defn plus (x y) (if (zerop x) y (add1 (plus (sub1 x) y))))\n'
                '(defn times (x y) (if (zerop x) 0 (plus y (times (sub1 x) y))))\n'
                '(eval (fact 5))\n',
                '120\n',
            ),
            (
                emit_nqthm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(defn plus (x y) (if (zerop x) y (add1 (plus (sub1 x) y))))\n(prove-lemma false-thm (rewrite) (equal (plus x 1) x))\n',
    ),
    'polyp62006': (
        'PolyP',
        'Jansson & Jeuring 1997 polytypic Haskell extension: regular functor case f of, -+-/-*- combinators and structural recursion / CPython WASI',
        'pldb.io/concepts/polyp.html',
        [
            (
                'data Tree a = Leaf a | Node (Tree a) (Tree a)\n'
                'polytypic pmap :: (a -> b) -> f a -> f b\n'
                '  = \\p -> case f of\n'
                '      g + h -> pmap p -+- pmap p;\n'
                '      g * h -> pmap p -*- pmap p;\n'
                '      () -> id;\n'
                '      Const t -> id;\n'
                '      Par -> p;\n'
                '      Rec -> pmap p\n'
                't1 = Node (Leaf 2) (Node (Leaf 3) (Leaf 5))\n'
                'main = print (pmap (\\x -> x * 10) t1)\n',
                '(Node (Leaf 20) (Node (Leaf 30) (Leaf 50)))\n',
            ),
            (
                'data MyList a = MyNil | MyCons a (MyList a)\n'
                'polytypic psum :: f Int -> Int\n'
                '  = \\ -> case f of\n'
                '      g + h -> either psum psum;\n'
                '      g * h -> (\\pr -> psum (fst pr) + psum (snd pr));\n'
                '      () -> (\\u -> 0);\n'
                '      Const t -> (\\c -> 0);\n'
                '      Par -> id;\n'
                '      Rec -> psum\n'
                'xs = MyCons 4 (MyCons 9 (MyCons 12 MyNil))\n'
                'main = print (psum xs)\n',
                '25\n',
            ),
            (
                'data Box a = Empty | Box a\n'
                'polytypic psize :: f a -> Int\n'
                '  = \\ -> case f of\n'
                '      g + h -> either psize psize;\n'
                '      g * h -> (\\pr -> psize (fst pr) + psize (snd pr));\n'
                '      () -> (\\u -> 0);\n'
                '      Const t -> (\\c -> 0);\n'
                '      Par -> (\\x -> 1);\n'
                '      Rec -> psize\n'
                'main = do putStrLn (show (psize (Box 99))); print (psize Empty)\n',
                '1\n0\n',
            ),
            (
                emit_polyp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'data Tree a = Leaf a | Node (Tree a) (Tree a)\nmain = print UnknownCon\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62006a.py', k], tests, ref)

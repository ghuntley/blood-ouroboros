import json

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


def emit_abcl(raw):
    left, right = raw.split(D)
    parts = ['(begin\n']
    for ch in _chunk(left):
        parts.append('  (princ "' + _esc_dq(ch) + '")\n')
    parts.append('  (princ "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (princ "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'abcl60061')


def emit_abclr(raw):
    left, right = raw.split(D)
    parts = ['(begin\n']
    for ch in _chunk(left):
        parts.append('  (write-str "' + _esc_dq(ch) + '")\n')
    parts.append('  (write-str "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (write-str "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'abclr60061')


def _appla_emit_str(s):
    out = []
    buf = []

    def flush():
        if buf:
            out.append('  Put("' + ''.join(buf).replace('"', '""') + '");\n')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            out.append(f'  Put_Char({o});\n')
        else:
            buf.append(ch)
    flush()
    return ''.join(out)


def emit_appla(raw):
    left, right = raw.split(D)
    parts = ['procedure Emit is\nbegin\n']
    for ch in _chunk(left):
        parts.append(_appla_emit_str(ch))
    parts.append('  Put("' + D + '");\n')
    for ch in _chunk(right):
        parts.append(_appla_emit_str(ch))
    parts.append('end Emit;\n')
    return _make_source(raw, ''.join(parts), 'appla60061')


def emit_caliban(raw):
    left, right = raw.split(D)
    actions = []
    for ch in _chunk(left):
        actions.append('putStr "' + _esc_dq(ch) + '"')
    actions.append('putStr "' + D + '"')
    for ch in _chunk(right):
        actions.append('putStr "' + _esc_dq(ch) + '"')
    return _make_source(raw, 'main = seq [\n  ' + ',\n  '.join(actions) + '\n]\n', 'caliban60061')


def emit_chi(raw):
    left, right = raw.split(D)
    parts = ['begin\n']
    for ch in _chunk(left):
        parts.append('  writes("' + _esc_dq(ch) + '");\n')
    parts.append('  writes("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  writes("' + _esc_dq(ch) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'chi60061')


def dyn(d, k=None):
    return d


def _slot(t):
    m = '@@EXP60061_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


wrap = {
    'abcl60061': emit_abcl,
    'abclr60061': emit_abclr,
    'appla60061': emit_appla,
    'caliban60061': emit_caliban,
    'chi60061': emit_chi,
}

SPECS = {
    'abcl60061': (
        'Actor-Based Concurrent Language',
        'ABCL/1 concurrent actors with state/script, where guards, past (<=), now (<==) and future (@) messaging / CPython WASI',
        'https://en.wikipedia.org/wiki/Actor-Based_Concurrent_Language',
        [
            (
                '[object printer\n'
                '  (script\n'
                '    (=> v (print v)))]\n'
                '[object counter\n'
                '  (state (count 0))\n'
                '  (script\n'
                '    (=> [:inc n] (setq count (+ count n)))\n'
                '    (=> [:dec] where (> count 0) (setq count (- count 1)))\n'
                '    (=> [:get r] [r <= count]))]\n'
                '[object main\n'
                '  (script\n'
                '    (=> :start\n'
                '      [counter <= [:inc 5]]\n'
                '      [counter <= [:dec]]\n'
                '      [counter <= [:get printer]]))]\n'
                '[main <= :start]\n',
                '4\n',
            ),
            (
                '[object math\n'
                '  (script\n'
                '    (=> [:fact 0] (reply 1))\n'
                '    (=> [:fact n] (reply (* n [math <== [:fact (- n 1)]]))))]\n'
                '(print [math <== [:fact 6]])\n',
                '720\n',
            ),
            (
                '[object relay\n'
                '  (state (acc 10))\n'
                '  (script\n'
                '    (=> [:add x] (setq acc (+ acc x)) (reply acc)))]\n'
                '[relay <= [:add 7] @ f1]\n'
                '[relay <= [:add 5] @ f2]\n'
                '(print (+ (next-value f1) (next-value f2)))\n',
                '39\n',
            ),
            (
                emit_abcl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '[object x (state (a 1)) (script (=> :ping (reply 1)))]\n[x <== :pong]\n',
            '[object loop (script (=> :wait (let ((f (next-value (create (script (=> :x 1)))))) f)))]\n[loop <== :wait]\n',
            '(princ "unterminated)\n',
        ],
    ),
    'abclr60061': (
        'ABCL/R',
        'Reflective concurrent actor language with 1-to-1 meta-objects, :message interception, call-next-method and dynamic script acquisition / CPython WASI',
        'https://dl.acm.org/doi/10.1145/62083.62111',
        [
            (
                '(def-metaobject monitor-meta\n'
                '  (state (hits 0))\n'
                '  (script\n'
                '    (=> [:message msg reply sender]\n'
                '      (setq hits (+ hits 1))\n'
                '      (call-next-method))\n'
                '    (=> :hits hits)))\n'
                '[object box :meta monitor-meta\n'
                '  (state (val 10))\n'
                '  (script\n'
                '    (=> [:add x] (setq val (+ val x)) (reply val)))]\n'
                '(writeln [box <== [:add 5]])\n'
                '(writeln [box <== [:add 3]])\n'
                '(writeln [(meta-of box) <== :hits])\n',
                '15\n18\n2\n',
            ),
            (
                '[object dyn-actor\n'
                '  (state (base 20))\n'
                '  (script\n'
                '    (=> :read (reply base)))]\n'
                "[(meta-of dyn-actor) <== [:add-script '[:mul k] '(reply (* base k))]]\n"
                '(writeln [dyn-actor <== [:mul 3]])\n'
                "(writeln [(meta-of dyn-actor) <== [:get-state 'base]])\n",
                '60\n20\n',
            ),
            (
                '(def-metaobject guard-meta\n'
                '  (script\n'
                '    (=> [:eval-message [:secret x] reply sender]\n'
                '      [reply <= (* x 10)])\n'
                '    (=> [:eval-message msg reply sender]\n'
                '      (call-next-method))))\n'
                '[object vault :meta guard-meta\n'
                '  (script\n'
                '    (=> [:pub v] (reply (+ v 1))))]\n'
                '(writeln [vault <== [:secret 7]])\n'
                '(writeln [vault <== [:pub 7]])\n',
                '70\n8\n',
            ),
            (
                emit_abclr('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '[object bad :meta missing-meta (script (=> :x (reply 1)))]\n',
            '[object a (script (=> :ok (reply 1)))]\n[(meta-of a) <== :unknown-protocol]\n',
            '(def-metaobject m (script (=> :x (call-next-method))))\n[object o :meta m]\n[(meta-of o) <== :x]\n',
        ],
    ),
    'appla60061': (
        'APPL/A',
        'Ada-based software process language with persistent relations, upon triggers, predicate/enforce invariants and quantified loops / CPython WASI',
        'https://dl.acm.org/doi/10.1145/214013.214017',
        [
            (
                'relation Task is\n'
                '  type Task_Rec is record\n'
                '    Id : Integer;\n'
                '    Status : String;\n'
                '  end record;\n'
                'end Task;\n'
                'relation Audit is\n'
                '  type Audit_Rec is record\n'
                '    Task_Id : Integer;\n'
                '  end record;\n'
                'end Audit;\n'
                'upon Task.insert(T) invoke\n'
                '  insert(Audit, (T.Id));\n'
                'end upon;\n'
                'procedure Main is\n'
                'begin\n'
                '  insert(Task, (101, "open"));\n'
                '  insert(Task, (102, "done"));\n'
                '  update(Task, (101, "open"), (101, "closed"));\n'
                '  for some R in Task where R.Status = "closed" loop\n'
                '    Put_Line(R.Id & ":" & R.Status);\n'
                '  end loop;\n'
                '  Put_Line("audit=" & Count(Audit));\n'
                'end Main;\n',
                '101:closed\naudit=2\n',
            ),
            (
                'relation Budget is\n'
                '  type Row is record\n'
                '    Cost : Integer;\n'
                '  end record;\n'
                'end Budget;\n'
                'predicate Under_Cap is not (for some R in Budget : R.Cost > 100);\n'
                'enforce Under_Cap;\n'
                'procedure Check is\n'
                '  Total : Integer := 0;\n'
                'begin\n'
                '  insert(Budget, (40));\n'
                '  insert(Budget, (55));\n'
                '  for some X in Budget loop\n'
                '    Total := Total + X.Cost;\n'
                '  end loop;\n'
                '  Put_Line(Total);\n'
                'end Check;\n',
                '95\n',
            ),
            (
                'procedure Fact is\n'
                '  Acc : Integer := 1;\n'
                'begin\n'
                '  for I in 2 .. 6 loop\n'
                '    Acc := Acc * I;\n'
                '  end loop;\n'
                '  Put(Acc);\n'
                '  New_Line;\n'
                'end Fact;\n',
                '720\n',
            ),
            (
                emit_appla('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'relation B (V : Integer);\npredicate Positive is not (for some X in B : X.V <= 0);\nenforce Positive;\nbegin\n  insert(B, (-5));\nend;\n',
            'procedure Broken is begin Missing_Proc(1); end Broken;\n',
            'begin Put_Line(1 / 0); end;\n',
        ],
    ),
    'caliban60061': (
        'Caliban',
        'Lazy functional language with pattern matching, where/let bindings and moreover/@/arc/chain process-network coordination / CPython WASI',
        'https://dl.acm.org/doi/10.5555/79298',
        [
            (
                'pipeline fs x = result\n'
                '  where\n'
                '    result = (foldr (.) id fs) x\n'
                '  moreover\n'
                '    chain arc (map (@) fs) /\\ arc @(last fs) x /\\ arc @(head fs) result\n'
                'inc x = x + 1\n'
                'dbl x = x * 2\n'
                'main = print (pipeline [inc, dbl, inc] 5)\n',
                '13\n',
            ),
            (
                'fact 0 = 1\n'
                'fact n = n * fact (n - 1)\n'
                'squares = map (\\x -> x * x) [1..5]\n'
                'main = seq [\n'
                '  print (fact 5),\n'
                '  print (sum squares)\n'
                ']\n',
                '120\n55\n',
            ),
            (
                'myFilter p [] = []\n'
                'myFilter p (x:xs) = if p x then x : myFilter p xs else myFilter p xs\n'
                'isEven n = n mod 2 == 0\n'
                'main = print (myFilter isEven [1..8])\n',
                '[2,4,6,8]\n',
            ),
            (
                emit_caliban('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'bad x = x moreover bogusCoord x\nmain = print (bad 1)\n',
            'onlyZero 0 = 1\nmain = print (onlyZero 2)\n',
            'x = 1 / 0\nmain = print x\n',
        ],
    ),
    'chi60061': (
        'CHI',
        'Kestrel Institute wide-spectrum specification & synthesis language with set comprehensions, quantifiers, transform rules and refinement / CPython WASI',
        'https://dl.acm.org/doi/10.1109/TSE.1985.231879',
        [
            (
                'spec PrimeSpec\n'
                '  define is_prime(n : integer) : boolean =\n'
                '    n > 1 and (forall d in [2 .. n - 1], not (n mod d = 0))\n'
                '  define primes(limit : integer) : set(integer) =\n'
                '    { p | p in [2 .. limit] and is_prime(p) }\n'
                '  print(primes(20))\n'
                'end-spec\n',
                '{2, 3, 5, 7, 11, 13, 17, 19}\n',
            ),
            (
                'transform simplify(add(x, 0)) => x;\n'
                'transform simplify(mul(x, 1)) => x;\n'
                'transform simplify(mul(x, 0)) => 0;\n'
                'define expr = term("add", term("mul", 7, 1), term("mul", 9, 0));\n'
                'print(apply(simplify, expr));\n',
                '7\n',
            ),
            (
                'begin\n'
                '  let m = map() in begin\n'
                '    m["a"] := 10;\n'
                '    m["b"] := 20;\n'
                '    writes("sum=");\n'
                '    print(m["a"] + m["b"]);\n'
                '  end\n'
                'end\n',
                'sum=30\n',
            ),
            (
                emit_chi('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'spec Unclosed\n  print(1)\n',
            'print(apply(missing_transform, 5))\n',
            'print(1 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60061a.py', k], tests, ref)

import json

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


def emit_absys(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('write("' + _esc_cstr(c) + '");\n')
    parts.append('write("' + D + '");\n')
    for c in _chunk(right):
        parts.append('write("' + _esc_cstr(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'absys60065')


def emit_andf(raw):
    left, right = raw.split(D)
    stmts = []
    for c in _chunk(left):
        stmts.append('apply_proc(obtain_tag(write_str), (string_lit("' + _esc_cstr(c) + '")))')
    stmts.append('apply_proc(obtain_tag(write_str), (string_lit("' + D + '")))')
    for c in _chunk(right):
        stmts.append('apply_proc(obtain_tag(write_str), (string_lit("' + _esc_cstr(c) + '")))')
    text = (
        'make_proc(C_integer, (), no_var,\n'
        '  sequence((\n    '
        + ',\n    '.join(stmts)
        + '\n  ), make_int(C_integer, 0))\n)\n'
    )
    return _make_source(raw, text, 'andf60065')


def emit_autopromt(raw):
    left, right = raw.split(D)
    parts = ['PARTNO / EMIT\n']
    for c in _chunk(left):
        parts.append('PPRINT / RAW, "' + _esc_cstr(c) + '"\n')
    parts.append('PPRINT / RAW, "' + D + '"\n')
    for c in _chunk(right):
        parts.append('PPRINT / RAW, "' + _esc_cstr(c) + '"\n')
    parts.append('FINI\n')
    return _make_source(raw, ''.join(parts), 'autopromt60065')


def _baml_escape_jinja(s):
    if not s:
        return ''
    # Safe against any '{{', '{%', '{#', or raw-string closing delimiters
    return (
        s.replace('{{', '{{"{{"}}')
        .replace('{%', '{{"{%"}}')
        .replace('{#', '{{"{#"}}')
    )


def emit_baml(raw):
    left, right = raw.split(D)
    hashes = '#'
    while ('"' + hashes) in left or ('"' + hashes) in right:
        hashes += '#'
    # Escape hashes inside raw string if needed by splitting via Jinja expr
    baml_left = _baml_escape_jinja(left)
    baml_right = _baml_escape_jinja(right)
    text = (
        'client<llm> Local {\n'
        '  provider openai\n'
        '  options { model "gpt-4o" }\n'
        '}\n'
        'function Emit() -> string {\n'
        '  client Local\n'
        f'  prompt {hashes}"{baml_left}{D}{baml_right}"{hashes}\n'
        '}\n'
        'test Run {\n'
        '  functions [Emit]\n'
        '  args {}\n'
        '}\n'
    )
    return _make_source(raw, text, 'baml60065')


def emit_cameligo(raw):
    left, right = raw.split(D)
    parts = ['"' + _esc_cstr(left) + D + _esc_cstr(right) + '"\n']
    return _make_source(raw, ''.join(parts), 'cameligo60065')


wrap = {
    'absys60065': emit_absys,
    'andf60065': emit_andf,
    'autopromt60065': emit_autopromt,
    'baml60065': emit_baml,
    'cameligo60065': emit_cameligo,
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
    'absys60065': (
        'ABSYS 1',
        '1969 Aberdeen assertional logic/constraint language with invertible relations and data-driven solving / CPython WASI',
        'https://en.wikipedia.org/wiki/ABSYS',
        [
            # Out-of-order data-driven propagation + invertible arithmetic
            (
                'assert times(X, 4, Y);\n'
                'assert plus(2, 3, X);\n'
                'writeln("X=", X, ",Y=", Y);\n',
                'X=5,Y=20\n',
            ),
            # Invertible relation + user-defined rel with backtracking
            (
                'rel pair(A, B) := member(A, [1, 2, 3]), plus(A, 10, B);\n'
                'assert pair(K, 12);\n'
                'assert append(Head, [3], [1, K, 3]);\n'
                'writeln("K=", K, ",Head=", Head);\n',
                'K=2,Head=[1, 2]\n',
            ),
            # Lambda + apply
            (
                'assert apply(lambda(n) -> n * n + 1, 6, R);\n'
                'writeln(R);\n',
                '37\n',
            ),
            (
                emit_absys('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'assert plus(2, 3, 6);\n',
    ),
    'andf60065': (
        'ANDF',
        'OSF/TenDRA Distribution Format (TDF tnc text notation) tree IR with make_proc, sequence and tags / CPython WASI',
        'https://en.wikipedia.org/wiki/Architecture_Neutral_Distribution_Format',
        [
            (
                'tagdef(add_mul, proc, make_proc(C_integer, (a, b), no_var,\n'
                '  return(mult(errhandle, plus(errhandle, obtain_tag(a), make_int(C_integer, 3)), obtain_tag(b)))\n'
                '));\n'
                'tagdef(main, proc, make_proc(C_integer, (), no_var,\n'
                '  sequence((\n'
                '    apply_proc(obtain_tag(printf), (string_lit("R=%d\\n"), apply_proc(obtain_tag(add_mul), (make_int(C_integer, 4), make_int(C_integer, 6)))))\n'
                '  ), make_int(C_integer, 0))\n'
                '));\n',
                'R=42\n',
            ),
            (
                'make_proc(C_integer, (), no_var,\n'
                '  variable(i, make_int(C_integer, 1),\n'
                '    variable(acc, make_int(C_integer, 0),\n'
                '      sequence((\n'
                '        repeat(\n'
                '          integer_test(le, contents(C_integer, obtain_tag(i)), make_int(C_integer, 5)),\n'
                '          sequence((\n'
                '            assign(obtain_tag(acc), plus(errhandle, contents(C_integer, obtain_tag(acc)), contents(C_integer, obtain_tag(i)))),\n'
                '            assign(obtain_tag(i), plus(errhandle, contents(C_integer, obtain_tag(i)), make_int(C_integer, 1)))\n'
                '          ), make_int(C_integer, 0))\n'
                '        ),\n'
                '        apply_proc(obtain_tag(printf), (string_lit("SUM=%d\\n"), contents(C_integer, obtain_tag(acc))))\n'
                '      ), make_int(C_integer, 0))\n'
                '    )\n'
                '  )\n'
                ')\n',
                'SUM=15\n',
            ),
            (
                'make_proc(C_integer, (), no_var,\n'
                '  sequence((\n'
                '    conditional(integer_test(gt, make_int(C_integer, 9), make_int(C_integer, 2)),\n'
                '      apply_proc(obtain_tag(puts), (string_lit("OK"))),\n'
                '      apply_proc(obtain_tag(puts), (string_lit("NO")))\n'
                '    )\n'
                '  ), make_int(C_integer, 0))\n'
                ')\n',
                'OK\n',
            ),
            (
                emit_andf('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'make_proc(C_integer, (), no_var, obtain_tag(missing_tag))\n',
    ),
    'autopromt60065': (
        'AUTOmatic PROgramming of Machine Tools',
        '1961 IBM/United Aircraft AUTOPROMT 3D NC machining language with geometry, GO/GOTO and PPRINT/PRINT / CPython WASI',
        'https://pldb.io/concepts/autopromt.html',
        [
            (
                'PARTNO / TEST-1\n'
                'P1 = POINT / 0.0, 0.0, 0.0\n'
                'L1 = LINE / P1, PARLEL, ZAXIS\n'
                'PL1 = PLANE / PARLEL, XYPLAN, ZTO, 2.5\n'
                'CY1 = CYLIN / RADIUS, 1.5, AXIS, L1\n'
                'SPINDL / 1500, RPM\n'
                'FEDRAT / 10.0, IPM\n'
                'GO / TO, CY1, ON, PL1\n'
                'PRINT / 3, TOOL\n'
                'FINI\n',
                '(1.5, 0.0, 2.5)\n',
            ),
            (
                'PARTNO / LOOP-TEST\n'
                'SUM = 0\n'
                'DO / L10, I = 1, 4\n'
                'L10) SUM = SUM + I * 2\n'
                'PRINT / 3, SUM\n'
                'FINI\n',
                '20.0\n',
            ),
            (
                'PARTNO / BRANCH\n'
                'X = SQRT(81.0)\n'
                'IF (X - 9.0) LNEG, LZERO, LPOS\n'
                'LNEG) PPRINT / NEG\n'
                'JUMPTO / DONE\n'
                'LZERO) PPRINT / EXACT-9\n'
                'JUMPTO / DONE\n'
                'LPOS) PPRINT / POS\n'
                'DONE) FINI\n',
                'EXACT-9\n',
            ),
            (
                emit_autopromt('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'PARTNO / BAD\nGOTO / UNDEFINED_PT\nFINI\n',
    ),
    'baml60065': (
        'BAML',
        'BoundaryML typed AI schema and Jinja2 prompt template language with @assert/@@assert and test blocks / CPython WASI',
        'https://github.com/boundaryml/baml',
        [
            (
                'enum Priority {\n'
                '  HIGH\n'
                '  LOW\n'
                '}\n'
                'class Task {\n'
                '  title string @assert(nonempty, {{ this|length > 0 }})\n'
                '  priority Priority\n'
                '}\n'
                'client<llm> GPT4 {\n'
                '  provider openai\n'
                '  options { model "gpt-4o" }\n'
                '}\n'
                'function Summarize(tasks: Task[]) -> Task {\n'
                '  client GPT4\n'
                '  prompt #"\n'
                '{% for t in tasks %}{{ loop.index }}. {{ t.title|upper }} [{{ t.priority }}]\n{% endfor %}'
                '"#\n'
                '}\n'
                'test T1 {\n'
                '  functions [Summarize]\n'
                '  args {\n'
                '    tasks [\n'
                '      { title: "ship", priority: "HIGH" },\n'
                '      { title: "docs", priority: "LOW" }\n'
                '    ]\n'
                '  }\n'
                '}\n',
                '\n1. SHIP [HIGH]\n2. DOCS [LOW]\n',
            ),
            (
                'class Out {\n'
                '  score int\n'
                '}\n'
                'client<llm> Fast {\n'
                '  provider anthropic\n'
                '}\n'
                'function Grade(val: int) -> Out {\n'
                '  client Fast\n'
                '  prompt #"val={{ val }} schema={{ ctx.output_format }}"#\n'
                '}\n'
                'test T2 {\n'
                '  functions [Grade]\n'
                '  args { val 42 }\n'
                '  @@assert({{ "42" in this }})\n'
                '}\n',
                'val=42 schema={\n  "score": int\n}',
            ),
            (
                'client<llm> C {\n'
                '  provider openai\n'
                '}\n'
                'function Greet(flag: bool, name: string) -> string {\n'
                '  client C\n'
                '  prompt #"{% if flag %}HI {{ name }}{% else %}BYE{% endif %}"#\n'
                '}\n'
                'test T3 {\n'
                '  functions [Greet]\n'
                '  args { flag true, name "BAML" }\n'
                '}\n',
                'HI BAML',
            ),
            (
                emit_baml('a"b\\c{{x}}{% if %}\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c{{x}}{% if %}\nd\nZ',
            ),
        ],
        'class C { n int @assert(pos, {{ this > 0 }}) }\n'
        'client<llm> K { provider openai }\n'
        'function F(c: C) -> string { client K prompt #"{{ c.n }}"# }\n'
        'test Bad { functions [F] args { c { n: -5 } } }\n',
    ),
    'cameligo60065': (
        'CameLIGO',
        'Tezos LIGO OCaml-syntax smart contract functional language with variants, pattern matching and Test.log / CPython WASI',
        'https://ligolang.org/',
        [
            (
                'type action = Increment of int | Reset\n'
                'type storage = int\n'
                '[@entry]\n'
                'let main (act : action) (store : storage) : operation list * storage =\n'
                '  let next =\n'
                '    match act with\n'
                '    | Increment n -> store + n\n'
                '    | Reset -> 0\n'
                '  in\n'
                '  ([], next)\n'
                'let (_, s1) = main (Increment 42) 0\n'
                'let _ = Test.log s1\n',
                '42\n',
            ),
            (
                'let rec fact (n : int) : int =\n'
                '  if n <= 1 then 1 else n * fact (n - 1)\n'
                'let xs : int list = List.map (fun (x : int) -> x * 2) [1; 2; 3]\n'
                'let total : int = List.fold (fun ((acc, v) : int * int) -> acc + v) xs 0\n'
                'let _ = Test.log (fact 5, total)\n',
                '(120, 12)\n',
            ),
            (
                'let s : string = String.sub 2n 4n "CameLIGO"\n'
                'let b : bytes = Bytes.pack 7n\n'
                'let _ = Test.log (s, b)\n',
                '("meLI", 0x376e)\n',
            ),
            (
                emit_cameligo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'let _ = failwith "boom"\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60065a.py', k], tests, ref)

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


def emit_lego(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Write "' + _esc_dq(ch) + '";\n')
    parts.append('Write "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('Write "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'lego62030')


def emit_lola(raw):
    left, right = raw.split(D)
    parts = ['MODULE E;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('END E.\n')
    return _make_source(raw, ''.join(parts), 'lola62030')


def emit_macroml(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('"' + _esc_dq(ch) + '"')
    items.append('"' + D + '"')
    for ch in _chunk(right):
        items.append('"' + _esc_dq(ch) + '"')
    return _make_source(raw, 'concat([\n' + ',\n'.join(items) + '\n])\n', 'macroml62030')


def emit_occampi(raw):
    left, right = raw.split(D)
    parts = ['SEQ\n']
    for ch in _chunk(left):
        parts.append('  out ! "' + _esc_dq(ch) + '"\n')
    parts.append('  out ! "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  out ! "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'occampi62030')


def emit_openspice(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'openspice62030')


def emit_paracl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'paracl62030')


def emit_rascript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    parts.append('write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'rascript62030')


def emit_scat(raw):
    left, right = raw.split(D)
    parts = ['ORG 0\n']
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('WRITE "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('HALT\nEND\n')
    return _make_source(raw, ''.join(parts), 'scat62030')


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
    'lego62030': emit_lego,
    'lola62030': emit_lola,
    'macroml62030': emit_macroml,
    'occampi62030': emit_occampi,
    'openspice62030': emit_openspice,
    'paracl62030': emit_paracl,
    'rascript62030': emit_rascript,
    'scat62030': emit_scat,
}

SPECS = {
    'lego62030': (
        'LEGO',
        'Randy Pollack dependent type theory proof assistant (ECC) with Goal/Intros/Refine/Exact/Save and beta-normalizer / CPython WASI',
        'en.wikipedia.org/wiki/LEGO_(proof_assistant)',
        [
            (
                'Goal id_thm : {A:Prop}{x:A}A;\n'
                'Intros A x;\n'
                'Exact x;\n'
                'Save id_thm;\n',
                'Saved id_thm\n',
            ),
            (
                '[Nat : Type];\n'
                '[z : Nat];\n'
                '[s : Nat -> Nat];\n'
                '[two : Nat = s (s z)];\n'
                '[plus2 : Nat -> Nat = [n:Nat] s (s n)];\n'
                'Normal plus2 two;\n',
                's (s (s (s z)))\n',
            ),
            (
                '[A : Prop];\n'
                '[B : Prop];\n'
                '[impl_elim : (A -> B) -> A -> B];\n'
                'Goal mp : (A -> B) -> A -> B;\n'
                'Intros f a;\n'
                'Refine impl_elim;\n'
                'Exact f;\n'
                'Exact a;\n'
                'Save mp;\n'
                'Check mp;\n',
                'Saved mp\n'
                'mp : (A -> B) -> A -> B\n',
            ),
            (emit_lego('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'Goal bad : {A:Prop}{B:Prop}A;\nIntros A B;\nExact B;\n',
    ),
    'lola62030': (
        'Lola-2',
        'Niklaus Wirth Lola-2 digital hardware description language with combinational logic, clocked REG and MUX / CPython WASI',
        'inf.ethz.ch/personal/wirth/Lola/Lola2.pdf',
        [
            (
                '// @cycles x=0; x=1; x=1; x=0;\n'
                'MODULE M;\n'
                '  IN x: BIT;\n'
                '  OUT y: BIT;\n'
                '  REG z: BIT;\n'
                'BEGIN\n'
                '  z := x;\n'
                '  y := z;\n'
                'END M.\n',
                'c0: y=0\nc1: y=0\nc2: y=1\nc3: y=1\n',
            ),
            (
                '// @cycles a=1,b=1,cin=0; a=1,b=0,cin=1;\n'
                'MODULE FullAdder;\n'
                '  IN a, b, cin: BIT;\n'
                '  OUT sum, cout: BIT;\n'
                '  VAR p: BIT;\n'
                'BEGIN\n'
                '  p := a ^ b;\n'
                '  sum := p ^ cin;\n'
                '  cout := (a & b) | (p & cin);\n'
                'END FullAdder.\n',
                'c0: sum=0 cout=1\nc1: sum=0 cout=1\n',
            ),
            (
                '// @cycles s=0,d0=1,d1=0; s=1,d0=1,d1=0;\n'
                'MODULE Mux2;\n'
                '  IN s, d0, d1: BIT;\n'
                '  OUT q: BIT;\n'
                'BEGIN\n'
                '  q := MUX(s, d0, d1);\n'
                'END Mux2.\n',
                'c0: q=1\nc1: q=0\n',
            ),
            (emit_lola('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'MODULE Bad;\n  IN x: BIT;\nBEGIN\n  missing := x;\nEND Bad.\n',
    ),
    'macroml62030': (
        'MacroML',
        'Ganz, Sabry & Taha multi-stage MacroML with code quotations <|...|>, stage-0 splice ~ and letmac / CPython WASI',
        'en.wikipedia.org/wiki/MacroML',
        [
            (
                'letmac twice(e) = <| ~e + ~e |> in\n'
                'let x = 21 in\n'
                '  twice(x)\n',
                '42\n',
            ),
            (
                'letmac power3(x) = <| ~x * (~x * ~x) |> in\n'
                'fun cubePlus(n) = power3(n) + 1 in\n'
                '  cubePlus(4)\n',
                '65\n',
            ),
            (
                'let code = <| if 3 < 5 then "yes" else "no" |> in\n'
                '  print(run(code))\n',
                'yes\n',
            ),
            (emit_macroml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        '~42\n',
    ),
    'occampi62030': (
        'occam-π',
        'CSP concurrent channel language with off-side indentation, PROC, PAR rendezvous, ALT and SEQ / CPython WASI',
        'en.wikipedia.org/wiki/Occam-%CF%80',
        [
            (
                'PROC square(VAL INT x, CHAN OF INT res)\n'
                '  INT r:\n'
                '  SEQ\n'
                '    r := x * x\n'
                '    res ! r\n'
                ':\n'
                'CHAN OF INT c:\n'
                'INT ans:\n'
                'SEQ\n'
                '  PAR\n'
                '    square(6, c)\n'
                '    c ? ans\n'
                '  out ! ans\n',
                '36',
            ),
            (
                'CHAN OF INT c1, c2:\n'
                'INT v:\n'
                'SEQ\n'
                '  PAR\n'
                '    c2 ! 42\n'
                '    ALT\n'
                '      c1 ? v\n'
                '        out ! "A"\n'
                '      c2 ? v\n'
                '        out ! v\n',
                '42',
            ),
            (
                'INT i, acc:\n'
                'SEQ\n'
                '  i := 1\n'
                '  acc := 0\n'
                '  WHILE i <= 5\n'
                '    SEQ\n'
                '      acc := acc + i\n'
                '      i := i + 1\n'
                '  out ! acc\n',
                '15',
            ),
            (emit_occampi('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'CHAN OF INT c:\nINT x:\nPAR\n  c ? x\n',
    ),
    'openspice62030': (
        'OpenSpice',
        'Stephen Leach OpenSpice functional language with native first-class XML elements, lists and closures / CPython WASI',
        'hopl.info/showlanguage.prx?exp=8619',
        [
            (
                'val doc = <book id="42"><title>"Spice"</title><pages>300</pages></book>;\n'
                'print(doc.tag, ":", doc.id, ":", doc.children[0].text);\n',
                'book:42:Spice\n',
            ),
            (
                'define fact(n)\n'
                '  if n <= 1 then\n'
                '    return 1;\n'
                '  else\n'
                '    return n * fact(n - 1);\n'
                '  endif\n'
                'enddefine\n'
                'print(fact(6));\n',
                '720\n',
            ),
            (
                'val acc = 0;\n'
                'define sumList(xs) => xs[0] + xs[1] + xs[2];\n'
                'print(sumList([10, 20, 12]));\n',
                '42\n',
            ),
            (emit_openspice('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'val doc = <open><other></close>;\n',
    ),
    'paracl62030': (
        'ParaCL',
        'Rosetta Code ParaCL scripting language with named recursive func(x) : self closures and implicit return / CPython WASI',
        'rosettacode.org/wiki/Category:ParaCL',
        [
            (
                'fib = func(x) : fibb {\n'
                '  res = 1;\n'
                '  if (x > 2)\n'
                '    res = fibb(x - 1) + fibb(x - 2);\n'
                '  res;\n'
                '};\n'
                'print(fib(7));\n',
                '13\n',
            ),
            (
                'makeAdder = func(k) : mk {\n'
                '  func(y) : inner { k + y; };\n'
                '};\n'
                'add10 = makeAdder(10);\n'
                'print(add10(32));\n',
                '42\n',
            ),
            (
                'i = 1;\n'
                's = 0;\n'
                'while (i <= 5) {\n'
                '  s = s + i;\n'
                '  i = i + 1;\n'
                '}\n'
                'print(s);\n',
                '15\n',
            ),
            (emit_paracl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'print(missing_var);\n',
    ),
    'rascript62030': (
        'RAScript',
        'RetroAchievements DSL with console memory inspectors (byte/word/bit/prev), achievement triggers and rich presence / CPython WASI',
        'github.com/RetroAchievements/RAScript',
        [
            (
                'function completed_level(lvl) {\n'
                '  return byte(0x5000) == lvl && byte(0x5001) == 1;\n'
                '}\n'
                'poke(0x5000, 3)\n'
                'poke(0x5001, 1)\n'
                'poke(0x3000, 0)\n'
                'frame()\n'
                'poke(0x3000, 1)\n'
                'achievement(\n'
                '  title = "Boss 3",\n'
                '  description = "Clear stage 3",\n'
                '  points = 10,\n'
                '  trigger = completed_level(3) && prev(byte(0x3000)) == 0 && byte(0x3000) == 1\n'
                ')\n',
                '[UNLOCKED] Boss 3 (10p)\n',
            ),
            (
                'ZoneLookup = {0x00: "Title", 0x01: "Green Hill"}\n'
                'poke(0x1000, 1)\n'
                'poke(0x1004, 0x39)\n'
                'poke(0x1005, 0x05)\n'
                'rich_presence_lookup("Zone", byte(0x1000), ZoneLookup)\n'
                'rich_presence_value("Score", word(0x1004))\n'
                'rich_presence_display("{0} | {1}", rich_presence_macro("Zone"), rich_presence_macro("Score"))\n',
                'Green Hill | 1337\n',
            ),
            (
                'sum = 0\n'
                'for i in range(1, 6) {\n'
                '  sum = sum + i\n'
                '}\n'
                'print(sum)\n',
                '15\n',
            ),
            (emit_rascript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'print(unknown_ident)\n',
    ),
    'scat62030': (
        'SCAT',
        '1957 SHARE Compiler-Assembler-Translator for IBM 709/7090 with MACRO/ENDMAC, 36-bit AC/MQ and TIX index loops / CPython WASI',
        'hopl.info/showlanguage.prx?exp=3197',
        [
            (
                'MACRO SUM2 X, Y\n'
                '  CLA X\n'
                '  ADD Y\n'
                'ENDMAC\n'
                'MAIN: ORG 0\n'
                '  SUM2 A, B\n'
                '  PRINTAC\n'
                '  HALT\n'
                'A: DEC 19\n'
                'B: DEC 23\n'
                '  END MAIN\n',
                '42\n',
            ),
            (
                'ORG 0\n'
                '  AXT 5, 1\n'
                '  CLA =0\n'
                'LOOP: ADD =3\n'
                '  TIX LOOP, 1, 1\n'
                '  PRINTAC\n'
                '  HALT\n'
                'END\n',
                '15\n',
            ),
            (
                'ORG 0\n'
                '  LDQ =O7\n'
                '  MPY =6\n'
                '  PRINTAC\n'
                '  HALT\n'
                'END\n',
                '42\n',
            ),
            (emit_scat('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'ORG 0\n  CLA UNDEF_CELL\nEND\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62030a.py', k], tests, ref)

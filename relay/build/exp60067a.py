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
        elif ch == '\x00':
            out.append('\\x00')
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


def emit_alm(raw):
    left, right = raw.split(D)
    code = ['          name      emit_seg\n']
    data = []
    idx = 0
    for ch in _chunk(left):
        lbl = f's{idx}'
        idx += 1
        code.append(f'          prtn      {lbl},{len(ch)}\n')
        data.append(f'{lbl}:      aci       "{_esc_dq(ch)}"\n')
    dt_lbl = f's{idx}'
    idx += 1
    code.append(f'          prtz      {dt_lbl}\n')
    data.append(f'{dt_lbl}:   aci       "{D}"\n')
    for ch in _chunk(right):
        lbl = f's{idx}'
        idx += 1
        code.append(f'          prtn      {lbl},{len(ch)}\n')
        data.append(f'{lbl}:      aci       "{_esc_dq(ch)}"\n')
    code.append('          hlt\n')
    data.append('          end\n')
    return _make_source(raw, ''.join(code + data), 'alm60067')


def emit_astlog(raw):
    left, right = raw.split(D)
    parts = ['?-\n']
    writes = []
    for ch in _chunk(left):
        writes.append('  write("' + _esc_dq(ch) + '")')
    writes.append('  write("' + D + '")')
    for ch in _chunk(right):
        writes.append('  write("' + _esc_dq(ch) + '")')
    parts.append(',\n'.join(writes) + ';\n')
    return _make_source(raw, ''.join(parts), 'astlog60067')


def emit_bioscript(raw):
    left, right = raw.split(D)
    parts = ['manifest water\ninstructions:\n']
    for ch in _chunk(left):
        parts.append('_ = print("' + _esc_dq(ch) + '")\n')
    parts.append('_ = print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('_ = print("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'bioscript60067')


def emit_borneo(raw):
    left, right = raw.split(D)
    parts = ['class Emit {\n  public static void main(String[] args) {\n']
    for ch in _chunk(left):
        parts.append('    System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('    System.out.print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'borneo60067')


def emit_candle(raw):
    left, right = raw.split(D)
    parts = ['<?csp1.0?>\nmethod main() {\n']
    for ch in _chunk(left):
        parts.append('  put("' + _esc_dq(ch) + '");\n')
    parts.append('  put("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  put("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'candle60067')


def emit_chocs(raw):
    left, right = raw.split(D)
    parts = ['def Emit() =\n']
    for ch in _chunk(left):
        parts.append('  stdout!<"' + _esc_dq(ch) + '">.\n')
    parts.append('  stdout!<"' + D + '">.\n')
    for ch in _chunk(right):
        parts.append('  stdout!<"' + _esc_dq(ch) + '">.\n')
    parts.append('  0;\nEmit()\n')
    return _make_source(raw, ''.join(parts), 'chocs60067')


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
    'alm60067': emit_alm,
    'astlog60067': emit_astlog,
    'bioscript60067': emit_bioscript,
    'borneo60067': emit_borneo,
    'candle60067': emit_candle,
    'chocs60067': emit_chocs,
}

SPECS = {
    'alm60067': (
        'ALM',
        'Assembly Language for Multics (GE-645 / Honeywell 6180 36-bit VM, aci/acc, index tags, ioa_) / CPython WASI',
        'multicians.org/mga.html#alm',
        [
            (
                '          name      sum_loop\n'
                '          segdef    sum_loop\n'
                '          eax0      5\n'
                '          ldq       0,dl\n'
                'loop:     adq       1,dl\n'
                '          adx0      -1\n'
                '          tnz       loop\n'
                '          mpy       =d6,dl\n'
                '          call      ioa_("Sum*6=^d^/", q)\n'
                '          hlt\n'
                '          end\n',
                'Sum*6=30\n',
            ),
            (
                '          name      greet_alm\n'
                '          segdef    greet_alm\n'
                '          ldq       =o52,dl\n'
                '          call      ioa_("^a:^o^/", msg, q)\n'
                '          hlt\n'
                'msg:      aci       "MULTICS"\n'
                '          end\n',
                'MULTICS:52\n',
            ),
            (
                '          name      subr_test\n'
                '          lda       19,dl\n'
                '          tsx2      add_23\n'
                '          call      ioa_("^d", a)\n'
                '          hlt\n'
                'add_23:   ada       val\n'
                '          tra       0,2\n'
                'val:      dec       23\n'
                '          end\n',
                '42\n'.strip(),
            ),
            (
                emit_alm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '          lda       1,dl\n          div       0,dl\n          end\n',
            '          lda       1,dl\n',
        ],
    ),
    'astlog60067': (
        'ASTLOG',
        'ASTLOG implicit-current-node AST Prolog (<- rules, op, kid, with, and/or/not/if, unification) / CPython WASI',
        'pldb.io/concepts/astlog.html',
        [
            (
                '/*@ast #FUNC(main, #BODY(#ASSIGN(x, 10), #RETURN(#ADD(x, 32)))) */\n'
                'find_add(N) <- op(#ADD), cur(N);\n'
                'find_add(N) <- kid(find_add(N));\n'
                'sametree(Node) <-\n'
                '  op(NodeOp),\n'
                '  with(Node, op(NodeOp)),\n'
                '  not(and(with(Node, kid(I, NKid)), kid(I, not(sametree(NKid)))));\n'
                '?- find_add(A), with(A, and(sametree(A), kid(0, op(L)), kid(1, op(R)))),\n'
                '   write(L), write("+"), writeln(R);\n',
                'x+32\n',
            ),
            (
                '// @ast #LIST(#ITEM(alpha), #ITEM(beta), #ITEM(gamma))\n'
                'emit_item <- op(#ITEM), kid(0, op(V)), write(V), write(";");\n'
                '?- forall(kid(emit_item), true), nl;\n',
                'alpha;beta;gamma;\n',
            ),
            (
                '/*@ast #IF(#EQ(a, b), #ASSIGN(z, 1), #ASSIGN(z, 2)) */\n'
                'branch_tag(T) <- if(op(#IF), kid(1, op(T)), op(#NONE));\n'
                '?- branch_tag(X), writeln(X);\n',
                '#ASSIGN\n',
            ),
            (
                emit_astlog('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '/*@ast #NUM(5) */\n?- op(#STR);\n',
            '?- missing_pred(1);\n',
        ],
    ),
    'bioscript60067': (
        'bioscript',
        'UCR BioScript microfluidic DSL (manifest/dispense/mix/split/heat/detect, chemical hazard & affine droplet checks) / CPython WASI',
        'pldb.io/concepts/bioscript.html',
        [
            (
                'module fluor\n'
                '[71] manifest buffer\n'
                '[69] manifest dye\n'
                'functions:\n'
                'function scale(x) {\n'
                '  y = x * 2\n'
                '  return y\n'
                '}\n'
                'instructions:\n'
                'd1 = dispense 5 units of buffer\n'
                'd2 = dispense 5 units of dye\n'
                'm = mix d1 with d2 for 3s\n'
                'heat m at 37c for 10s\n'
                'reading = detect fluor on m for 2s\n'
                'scaled = scale(reading)\n'
                '_ = println("R=" + scaled)\n'
                'dispose m\n',
                'R=274\n',
            ),
            (
                '[71] manifest water\n'
                'instructions:\n'
                's = dispense 12 units of water\n'
                'parts = split s into 3\n'
                'heat parts[0] at 50c\n'
                'heat parts[1] at 60c\n'
                'dispose parts[0]\n'
                'dispose parts[1]\n'
                'dispose parts[2]\n'
                'acc = 1\n'
                'repeat 4 times {\n'
                '  acc = acc * 2\n'
                '}\n'
                '_ = println(acc)\n',
                '16\n',
            ),
            (
                '[71] manifest sample\n'
                'instructions:\n'
                'x = 3\n'
                'if (x > 2) {\n'
                '  _ = print("HI")\n'
                '} else {\n'
                '  _ = print("LO")\n'
                '}\n'
                'while (x > 0) {\n'
                '  _ = print(x)\n'
                '  x = x - 1\n'
                '}\n'
                '_ = println("")\n',
                'HI321\n',
            ),
            (
                emit_bioscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            # Incompatible chemical mixing hazard: strong acid [1] + cyanide [11]
            '[1] manifest hcl\n[11] manifest nacn\ninstructions:\na = dispense hcl\nb = dispense nacn\nc = mix a with b\n',
            # Affine linear droplet reuse violation
            '[71] manifest w\ninstructions:\na = dispense w\nb = dispense w\nc = mix a with b\ndispose a\n',
        ],
    ),
    'borneo60067': (
        'Borneo',
        'Borneo IEEE-754 Java dialect (lexically-scoped rounding blocks, indigenous 80-bit extended type, sticky flags) / CPython WASI',
        'pldb.io/concepts/borneo.html',
        [
            (
                'class RoundDemo {\n'
                '  public static void main(String[] args) {\n'
                '    double dn = 0.0;\n'
                '    double up = 0.0;\n'
                '    rounding (Math.ROUND_DOWN) {\n'
                '      dn = 1.0 / 3.0;\n'
                '    }\n'
                '    rounding (Math.ROUND_UP) {\n'
                '      up = 1.0 / 3.0;\n'
                '    }\n'
                '    System.out.println((dn < up) + ":" + Math.getRound());\n'
                '  }\n'
                '}\n',
                'true:0\n',
            ),
            (
                'class IndDemo {\n'
                '  public static void main(String[] args) {\n'
                '    double d = (1.0e16 + 1.0) - 1.0e16;\n'
                '    indigenous e = (1.0e16ind + 1.0ind) - 1.0e16ind;\n'
                '    System.out.println(d + "|" + e);\n'
                '  }\n'
                '}\n',
                '0.0|1.0\n',
            ),
            (
                'class Fact {\n'
                '  static int fact(int n) {\n'
                '    if (n <= 1) return 1;\n'
                '    return n * fact(n - 1);\n'
                '  }\n'
                '  public static void main(String[] args) {\n'
                '    System.out.println(fact(5));\n'
                '  }\n'
                '}\n',
                '120\n',
            ),
            (
                emit_borneo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'class Bad { public static void main(String[] args) { rounding (99) { double x = 1.0; } } }\n',
            'class Bad2 { }\n',
        ],
    ),
    'candle60067': (
        'Candle',
        'CandleScript hierarchical markup & pure-function vs side-effecting-method scripting language / CPython WASI',
        'sourceforge.net/projects/candleapp/',
        [
            (
                '<?csp1.0?>\n'
                'function double-val(n as int) as int {\n'
                '  return n * 2;\n'
                '}\n'
                'method main() {\n'
                '  let catalog = <catalog><book id="b1"><title>"Spec"</title><price>25</price></book>'
                '<book id="b2"><title>"Tiny"</title><price>10</price></book></catalog>;\n'
                '  let hits = catalog/book[price > 20]/title;\n'
                '  put(text(hits), ":", double-val(21), "\\n");\n'
                '}\n',
                'Spec:42\n',
            ),
            (
                '<?csp1.0?>\n'
                'method main() {\n'
                '  let root = <list><item>"A"</item></list>;\n'
                '  insert <item>"B"</item> into root;\n'
                '  for (el in root/item) {\n'
                '    put("[", text(el), "]");\n'
                '  }\n'
                '  putln("");\n'
                '}\n',
                '[A][B]\n',
            ),
            (
                '<?csp1.0?>\n'
                'function add-values(a as int, b as int) as int {\n'
                '  return a + b;\n'
                '}\n'
                'method main() {\n'
                '  putln(upper-case("candle"), "-", add-values(3, 4));\n'
                '}\n',
                'CANDLE-7\n',
            ),
            (
                emit_candle('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            # Purity violation: pure function calling side-effecting put()
            '<?csp1.0?>\nfunction bad() { put("nope"); return 1; }\nmethod main() { let x = bad(); }\n',
            # Unquoted text node inside markup element
            '<?csp1.0?>\nmethod main() { let x = <tag>unquoted</tag>; }\n',
        ],
    ),
    'chocs60067': (
        'CHOCS',
        'Bent Thomsen Higher-Order Communicating Systems process calculus (process passing, |, +, restriction) / CPython WASI',
        'dl.acm.org/doi/10.1145/75277.75290',
        [
            (
                'def Server(svc, ack) = svc(task).(task | ack!<0>.0);\n'
                'def Client(svc, ack) = svc!<stdout!<"RUN:">.0>.ack(done).stdout!<"ACK\\n">.0;\n'
                'Server(ch, ok) | Client(ch, ok)\n',
                'RUN:ACK\n',
            ),
            (
                'def Forward(src, dst) = src(p).dst!<p>.0;\n'
                'def Exec(ch) = ch(q).q;\n'
                '(a!<stdout!<"MIGRATED\\n">.0>.0 | Forward(a, b) | Exec(b))\n',
                'MIGRATED\n',
            ),
            (
                'def Inner() = new s in (s!<stdout!<"PRIV\\n">.0>.0 | s(x).x);\n'
                '(s(y).stdout!<"LEAK">.0 | Inner())\n',
                'PRIV\n',
            ),
            (
                emit_chocs('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'UndefinedProc(1)\n',
            'a!<stdout!<"unclosed">.0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60067a.py', k], tests, ref)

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


def emit_b3ir(raw):
    left, right = raw.split(D)
    parts = ['b0:\n']
    for ch in _chunk(left):
        parts.append(f'  PutStr "{_esc_dq(ch)}"\n')
    parts.append(f'  PutStr "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  PutStr "{_esc_dq(ch)}"\n')
    parts.append('  Return()\n')
    return _make_source(raw, ''.join(parts), 'b3ir67006')


def emit_coffeepp(raw):
    left, right = raw.split(D)
    parts = ['include iostream\nint main():\n']
    for ch in _chunk(left):
        parts.append(f'    std::cout << "{_esc_dq(ch)}"\n')
    parts.append(f'    std::cout << "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'    std::cout << "{_esc_dq(ch)}"\n')
    return _make_source(raw, ''.join(parts), 'coffeepp67006')


def emit_ohaskell(raw):
    left, right = raw.split(D)
    parts = ['main = do\n']
    for ch in _chunk(left):
        parts.append(f'  putStr "{_esc_dq(ch)}"\n')
    parts.append(f'  putStr "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  putStr "{_esc_dq(ch)}"\n')
    return _make_source(raw, ''.join(parts), 'ohaskell67006')


def _emit_seqpascal_text(parts, s):
    buf = []
    blen = 0
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            if buf:
                parts.append(f"  WRITE('{''.join(buf)}');\n")
                buf.clear()
                blen = 0
            parts.append(f'  WRITE(CHR({o}));\n')
        elif ch == "'":
            if blen + 2 > 65536:
                parts.append(f"  WRITE('{''.join(buf)}');\n")
                buf.clear()
                blen = 0
            buf.append("''")
            blen += 2
        else:
            if blen + 1 > 65536:
                parts.append(f"  WRITE('{''.join(buf)}');\n")
                buf.clear()
                blen = 0
            buf.append(ch)
            blen += 1
    if buf:
        parts.append(f"  WRITE('{''.join(buf)}');\n")


def emit_seqpascal(raw):
    left, right = raw.split(D)
    parts = ['PROGRAM TblWrap;\nBEGIN\n']
    _emit_seqpascal_text(parts, left)
    parts.append(f"  WRITE('{D}');\n")
    _emit_seqpascal_text(parts, right)
    parts.append('END.\n')
    return _make_source(raw, ''.join(parts), 'seqpascal67006')


def _emit_aplgpss_text(parts, s):
    buf = []
    blen = 0
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            if buf:
                parts.append(f"OUT '{''.join(buf)}'\n")
                buf.clear()
                blen = 0
            parts.append(f'OUT CHAR {o}\n')
        elif ch == "'":
            if blen + 2 > 65536:
                parts.append(f"OUT '{''.join(buf)}'\n")
                buf.clear()
                blen = 0
            buf.append("''")
            blen += 2
        else:
            if blen + 1 > 65536:
                parts.append(f"OUT '{''.join(buf)}'\n")
                buf.clear()
                blen = 0
            buf.append(ch)
            blen += 1
    if buf:
        parts.append(f"OUT '{''.join(buf)}'\n")


def emit_aplgpss(raw):
    left, right = raw.split(D)
    parts = []
    _emit_aplgpss_text(parts, left)
    parts.append(f"OUT '{D}'\n")
    _emit_aplgpss_text(parts, right)
    return _make_source(raw, ''.join(parts), 'aplgpss67006')


def emit_devicetree(raw):
    left, right = raw.split(D)
    items = [f'"{_esc_dq(ch)}"' for ch in _chunk(left)]
    items.append(f'"{D}"')
    items.extend(f'"{_esc_dq(ch)}"' for ch in _chunk(right))
    body = ',\n      '.join(items)
    text = (
        '/dts-v1/;\n'
        '/ {\n'
        '  chosen {\n'
        '    stdout-data =\n'
        f'      {body};\n'
        '  };\n'
        '};\n'
    )
    return _make_source(raw, text, 'devicetree67006')


wrap = {
    'b3ir67006': emit_b3ir,
    'coffeepp67006': emit_coffeepp,
    'ohaskell67006': emit_ohaskell,
    'seqpascal67006': emit_seqpascal,
    'aplgpss67006': emit_aplgpss,
    'devicetree67006': emit_devicetree,
}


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
    assert res.count('\n') == 1 and res.count(D) == 1
    return res


SPECS = {
    'b3ir67006': (
        'B3 IR',
        'Apple WebKit Bare Bones Backend SSA IR with typed blocks, Upsilon/Phi, Branch/Jump, and CCall',
        'https://pldb.io/concepts/b3-ir.html',
        [
            (
                'b0:\n'
                '  @n = Const32(5)\n'
                '  @acc0 = Const32(1)\n'
                '  Jump(b1(@n, @acc0))\n'
                'b1(Int32 %k, Int32 %acc):\n'
                '  @done = LessEqual(%k, 1)\n'
                '  Branch(@done, b2, b3)\n'
                'b3:\n'
                '  @next_k = Sub(%k, 1)\n'
                '  @next_acc = Mul(%acc, %k)\n'
                '  Jump(b1(@next_k, @next_acc))\n'
                'b2:\n'
                '  CCall(Void, @print_ln, %acc)\n'
                '  Return()\n',
                '120\n',
            ),
            (
                'b0:\n'
                '  @x = Const32(10)\n'
                '  @y = Const32(25)\n'
                '  @cond = LessThan(@x, @y)\n'
                '  Branch(@cond, b_then, b_else)\n'
                'b_then:\n'
                '  @t1 = Add(@x, @y)\n'
                '  Upsilon(@t1, ^@phi)\n'
                '  Jump(b_join)\n'
                'b_else:\n'
                '  @e1 = Sub(@x, @y)\n'
                '  Upsilon(@e1, ^@phi)\n'
                '  Jump(b_join)\n'
                'b_join:\n'
                '  @phi = Phi()\n'
                '  CCall(Void, @print_i32, @phi)\n'
                '  Return()\n',
                '35',
            ),
            (
                'b0:\n'
                '  @s = SlotBase(4)\n'
                '  @v = Const32(77)\n'
                '  Store(@v, @s)\n'
                '  @r = Load(@s)\n'
                '  @w = BitXor(@r, 15)\n'
                '  CCall(Void, @print_ln, @w)\n'
                '  Return()\n',
                '66\n',
            ),
            (
                emit_b3ir('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'b0:\n  @x = Const32(1)\n  Jump(b_missing)\n',
            'b0:\n  @x = Div(10, 0)\n  Return()\n',
        ],
    ),
    'coffeepp67006': (
        'coffeepp',
        'Coffee++ indentation-sensitive language compiling to C++ with := inference, classes, and for..in',
        'https://pldb.io/concepts/coffeepp.html',
        [
            (
                'include iostream\n'
                'class Dog:\n'
                '    public Dog(int age):\n'
                '        this->age := age\n'
                '    public void bark():\n'
                '        std::cout << "Woof:" << this->age << std::endl\n'
                '    private int age\n'
                'int main():\n'
                '    age := 5\n'
                '    dog := Dog(age)\n'
                '    if age != 7:\n'
                '        dog.bark()\n',
                'Woof:5\n',
            ),
            (
                'include iostream\n'
                'int main():\n'
                '    sum := 0\n'
                '    nums := [2, 4, 6]\n'
                '    for int& n in nums:\n'
                '        sum += n\n'
                '    for i := 0; i < 3; ++i:\n'
                '        sum += i\n'
                '    std::cout << sum\n',
                '15',
            ),
            (
                'include iostream\n'
                'int fib(int n):\n'
                '    if n <= 1:\n'
                '        return n\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                'int main():\n'
                '    std::cout << fib(7) << std::endl\n',
                '13\n',
            ),
            (
                emit_coffeepp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'include iostream\nvoid helper():\n    x := 1\n',
            'include iostream\nint main():\n    x := 1\n   y := 2\n',
        ],
    ),
    'ohaskell67006': (
        "O'Haskell",
        'Nordlander reactive OOP Haskell with template objects, mutable state (:=), action/request, and structs',
        'https://pldb.io/concepts/ohaskell.html',
        [
            (
                'counter initVal =\n'
                '  template\n'
                '    val := initVal\n'
                '  in struct\n'
                '    inc = action val := val + 1\n'
                '    add n = action val := val + n\n'
                '    get = request return val\n'
                'main = do\n'
                '  c <- counter 10\n'
                '  c.inc\n'
                '  c.add 5\n'
                '  v <- c.get\n'
                '  putStrLn ("CNT=" ++ show v)\n',
                'CNT=16\n',
            ),
            (
                'fact 0 = 1\n'
                'fact n = n * fact (n - 1)\n'
                'main = do\n'
                '  print (fact 6)\n',
                '720\n',
            ),
            (
                'struct Point =\n'
                '  x :: Int\n'
                '  y :: Int\n'
                'main = do\n'
                '  let p = Point { x = 3, y = 4 }\n'
                '  putStr (show (p.x + p.y))\n',
                '7',
            ),
            (
                emit_ohaskell('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'x = 1 + undefinedVar\nmain = print x\n',
            'bad = template\n  x := 1\n',
        ],
    ),
    'seqpascal67006': (
        'Sequential Pascal',
        'Brinch Hansen 1975 systems Pascal with CLASS/ENTRY encapsulation, UNIV params, CYCLE/EXIT, and RECORD',
        'https://pldb.io/concepts/sequential-pascal.html',
        [
            (
                'PROGRAM ClassTest;\n'
                'CLASS Accum(SEED: INTEGER);\n'
                'VAR TOTAL: INTEGER;\n'
                'PROCEDURE ENTRY ADD(X: INTEGER);\n'
                'BEGIN\n'
                '  TOTAL := TOTAL + X\n'
                'END;\n'
                'FUNCTION ENTRY GET: INTEGER;\n'
                'BEGIN\n'
                '  GET := TOTAL\n'
                'END;\n'
                'BEGIN\n'
                '  TOTAL := SEED\n'
                'END;\n'
                'VAR A: Accum;\n'
                'BEGIN\n'
                '  INIT A(10);\n'
                '  A.ADD(32);\n'
                '  WRITELN(A.GET)\n'
                'END.\n',
                '42\n',
            ),
            (
                'PROGRAM CycleDemo;\n'
                'VAR I, S: INTEGER;\n'
                'BEGIN\n'
                '  I := 1; S := 0;\n'
                '  CYCLE\n'
                '    IF I > 5 THEN EXIT;\n'
                '    S := S + I;\n'
                '    I := I + 1\n'
                '  END;\n'
                '  WRITE(S)\n'
                'END.\n',
                '15',
            ),
            (
                'PROGRAM UnivRec;\n'
                'TYPE PAIR = RECORD A, B: INTEGER END;\n'
                'VAR P: PAIR;\n'
                'FUNCTION PICK(UNIV X: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  PICK := X\n'
                'END;\n'
                'BEGIN\n'
                '  WITH P DO BEGIN A := 9; B := 3 END;\n'
                '  WRITELN(PICK(P.A) * P.B)\n'
                'END.\n',
                '27\n',
            ),
            (
                emit_seqpascal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'PROGRAM BadEncap;\n'
            'CLASS C;\n'
            'PROCEDURE SECRET; BEGIN END;\n'
            'BEGIN END;\n'
            'VAR O: C;\n'
            'BEGIN INIT O; O.SECRET END.\n',
            'PROGRAM BadType;\nVAR X: INTEGER;\nBEGIN X := \'NO\' END.\n',
        ],
    ),
    'aplgpss67006': (
        'APL-GPSS',
        '1988 simulation-oriented APL+GPSS hybrid combining APL array operators with discrete-event GPSS blocks',
        'https://pldb.io/concepts/apl-gpss.html',
        [
            (
                'SIMULATE\n'
                'GENERATE 5, 0\n'
                'QUEUE LINE\n'
                'SEIZE CPU\n'
                'DEPART LINE\n'
                'ADVANCE 3, 0\n'
                'RELEASE CPU\n'
                'TERMINATE 1\n'
                'START 4\n'
                "OUT 'THRU='\n"
                'QUAD <- THRU\n'
                "OUT 'CLOCK='\n"
                'QUAD <- CLOCK\n',
                'THRU=4\nCLOCK=23\n',
            ),
            (
                'V <- IOTA 5\n'
                'S <- +/ V * 2\n'
                'QUAD <- S\n',
                '30\n',
            ),
            (
                'A <- 1 2 3\n'
                'B <- A + 10\n'
                'OUT B[2]\n',
                '12',
            ),
            (
                emit_aplgpss('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'SIMULATE\nGENERATE 5, 0\n',
            'QUAD <- UNDEFINED_VAR\n',
        ],
    ),
    'devicetree67006': (
        'Devicetree',
        'Devicetree Source (DTS) hardware tree language with phandles, overlays, /delete-node/, and cell arithmetic',
        'https://pldb.io/concepts/devicetree.html',
        [
            (
                '/dts-v1/;\n'
                '/ {\n'
                '  soc {\n'
                '    uart0: serial@4600 {\n'
                '      compatible = "ns16550";\n'
                '      reg = <0x4600 (0x80 + 0x80)>;\n'
                '    };\n'
                '  };\n'
                '  aliases {\n'
                '    serial0 = &uart0;\n'
                '  };\n'
                '};\n'
                '&uart0 {\n'
                '  status = "okay";\n'
                '};\n',
                '/aliases/serial0 = <0x1>\n'
                '/soc/serial@4600/compatible = ns16550\n'
                '/soc/serial@4600/reg = <0x4600 0x100>\n'
                '/soc/serial@4600/status = okay\n',
            ),
            (
                '/dts-v1/;\n'
                '/ {\n'
                '  keep = "yes";\n'
                '  drop = "no";\n'
                '  /delete-property/ drop;\n'
                '  dead { x = <1>; };\n'
                '  /delete-node/ dead;\n'
                '};\n',
                '/keep = yes\n',
            ),
            (
                '/dts-v1/;\n'
                '/ {\n'
                '  chosen {\n'
                '    stdout-data = "BOOT", ":OK";\n'
                '  };\n'
                '};\n',
                'BOOT:OK',
            ),
            (
                emit_devicetree('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '/ { missing_header = "fail"; };\n',
            '/dts-v1/;\n/ { bad = &unresolved_label; };\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67006a.py', k], tests, ref)

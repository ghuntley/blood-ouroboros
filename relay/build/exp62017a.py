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


def emit_belllil(raw):
    left, right = raw.split(D)
    parts = ['main() {\n']
    for c in _chunk(left):
        parts.append('  write("' + _esc_cstr(c) + '");\n')
    parts.append('  write("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  write("' + _esc_cstr(c) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'belllil62017')


def emit_mltt(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('print "' + _esc_cstr(c) + '";\n')
    parts.append('print "' + D + '";\n')
    for c in _chunk(right):
        parts.append('print "' + _esc_cstr(c) + '";\n')
    return _make_source(raw, ''.join(parts), 'mltt62017')


def emit_netbasic(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('PRINT ("' + _esc_cstr(c) + '")\n')
    parts.append('PRINT ("' + D + '")\n')
    for c in _chunk(right):
        parts.append('PRINT ("' + _esc_cstr(c) + '")\n')
    parts.append('EXIT\n')
    return _make_source(raw, ''.join(parts), 'netbasic62017')


def emit_onig(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('print("' + _esc_cstr(c) + '");\n')
    parts.append('print("' + D + '");\n')
    for c in _chunk(right):
        parts.append('print("' + _esc_cstr(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'onig62017')


def emit_pic(raw):
    left, right = raw.split(D)
    parts = [
        '    movlw upper MyData\n'
        '    movwf TBLPTRU\n'
        '    movlw high MyData\n'
        '    movwf TBLPTRH\n'
        '    movlw low MyData\n'
        '    movwf TBLPTRL\n'
        'SendLoop:\n'
        '    tblrd*+\n'
        '    movf TABLAT, W\n'
        '    bz Done\n'
        'WaitTx:\n'
        '    btfss TXSTA1, TRMT\n'
        '    bra WaitTx\n'
        '    movwf TXREG\n'
        '    bra SendLoop\n'
        'Done:\n'
        '    end\n'
        'MyData:\n'
    ]
    for c in _chunk(left):
        parts.append('    db "' + _esc_cstr(c) + '"\n')
    parts.append('    db "' + D + '"\n')
    for c in _chunk(right):
        parts.append('    db "' + _esc_cstr(c) + '"\n')
    parts.append('    db 0\n')
    return _make_source(raw, ''.join(parts), 'pic62017')


def emit_popcorn(raw):
    left, right = raw.split(D)
    parts = [
        'extern void print_string(string s);\n'
        'int main(int argc, string[] argv) {\n'
    ]
    for c in _chunk(left):
        parts.append('  print_string("' + _esc_cstr(c) + '");\n')
    parts.append('  print_string("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  print_string("' + _esc_cstr(c) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'popcorn62017')


def emit_psl(raw):
    left, right = raw.split(D)
    parts = ['vunit emit(top) {\n']
    for c in _chunk(left):
        parts.append('  cover { true } report "' + _esc_cstr(c) + '";\n')
    parts.append('  cover { true } report "' + D + '";\n')
    for c in _chunk(right):
        parts.append('  cover { true } report "' + _esc_cstr(c) + '";\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'psl62017')


wrap = {
    'belllil62017': emit_belllil,
    'mltt62017': emit_mltt,
    'netbasic62017': emit_netbasic,
    'onig62017': emit_onig,
    'pic62017': emit_pic,
    'popcorn62017': emit_popcorn,
    'psl62017': emit_psl,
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
    'belllil62017': (
        'Little Implementation Language',
        '1974 Bell Labs PDP-11 LIL with left-to-right evaluation, registers, flags and compile-time constants / CPython WASI',
        'https://en.wikipedia.org/wiki/LIL_(programming_language)',
        [
            # Strictly left-to-right evaluation: 2 + 3 * 4 == (2 + 3) * 4 == 20
            (
                '#define b 10\n'
                'main() {\n'
                '  int x = 2, y = 3, z = 4;\n'
                '  r0 = x + y * z;\n'
                '  "b + 2" -> r1;\n'
                '  printf("%d,%d\\n", r0, r1);\n'
                '}\n',
                '20,12\n',
            ),
            # Hardware condition flags (<, ~oflow) and =- negate
            (
                'main() {\n'
                '  int z;\n'
                '  r0 = 5 - 12;\n'
                '  if (<)\n'
                '    r0 =- r0;\n'
                '  if (~oflow)\n'
                '    z = r0;\n'
                '  else\n'
                '    z = 32767;\n'
                '  printf("ABS=%d\\n", z);\n'
                '}\n',
                'ABS=7\n',
            ),
            # Subroutine + while loop
            (
                'subr fact(int n) {\n'
                '  int acc = 1;\n'
                '  while (n > 1) {\n'
                '    acc = acc * n;\n'
                '    n = n - 1;\n'
                '  }\n'
                '  return acc;\n'
                '}\n'
                'main() {\n'
                '  printf("%d\\n", fact(5));\n'
                '}\n',
                '120\n',
            ),
            (
                emit_belllil('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'main() { r0 = missing_var; }\n',
    ),
    'mltt62017': (
        'Martin-Lof Type Theory',
        'Intuitionistic type theory with U, Pi, Sigma, Id/refl/J, inductive Nat/natRec and bidirectional NbE / CPython WASI',
        'https://en.wikipedia.org/wiki/Intuitionistic_type_theory',
        [
            # Primitive recursion on Nat via natRec + dependent Pi
            (
                'let add : Nat -> Nat -> Nat =\n'
                '  lam (a : Nat) => lam (b : Nat) =>\n'
                '    natRec (lam (_ : Nat) => Nat) b (lam (_ : Nat) => lam (rec : Nat) => succ rec) a;\n'
                '#eval add 3 4;\n',
                '7\n',
            ),
            # Dependent Sigma pair + Id/refl/J path eliminator
            (
                'let dep : Sigma (n : Nat) * Id Nat n n = (2, refl 2);\n'
                'let sym : Pi (A : U) -> Pi (x : A) -> Pi (y : A) -> Id A x y -> Id A y x =\n'
                '  lam (A : U) => lam (x : A) => lam (y : A) => lam (p : Id A x y) =>\n'
                '    J A (lam (u : A) => lam (v : A) => lam (_ : Id A u v) => Id A v u)\n'
                '      (lam (z : A) => refl z) x y p;\n'
                '#eval fst dep;\n'
                '#eval sym Nat 5 5 (refl 5);\n',
                '2\nrefl(5)\n',
            ),
            # Polymorphic identity function + Bool conditional
            (
                'let id : Pi (A : U) -> A -> A = lam (A : U) => lam (x : A) => x;\n'
                'let pick : String = if true then id String "MLTT" else "NO";\n'
                'print (strCat pick "\\n");\n',
                'MLTT\n',
            ),
            (
                emit_mltt('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'let bad : Nat = "not_a_nat";\n',
    ),
    'netbasic62017': (
        'NetBasic',
        'Novell NetWare NetBasic scripting with SYS:/CON:/STR: namespaces, PRINT(...) and structured loops / CPython WASI',
        'https://pldb.io/concepts/netbasic.html',
        [
            (
                'ServerName = SYS:GetServerName()\n'
                'PRINT (ServerName + ":" + SYS:GetNetWareVersion() + "\\n")\n'
                'EXIT\n',
                'NETWARE-FS1:4.11\n',
            ),
            (
                'Sum = 0\n'
                'FOR i = 1 TO 5\n'
                '  Sum = Sum + i\n'
                'NEXT i\n'
                'IF Sum = 15 THEN\n'
                '  CON:WriteLn("SUM=" + Sum)\n'
                'ELSE\n'
                '  CON:WriteLn("ERR")\n'
                'END IF\n'
                'EXIT\n',
                'SUM=15\n',
            ),
            (
                'FUNCTION Double(x)\n'
                '  RETURN x * 2\n'
                'END FUNCTION\n'
                'SYS:SetVar("k", Double(21))\n'
                'PRINT (STR:Upper("ok") + "=" + SYS:GetVar("k") + "\\n")\n'
                'EXIT\n',
                'OK=42\n',
            ),
            (
                emit_netbasic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'PRINT (UndefinedVar)\n',
    ),
    'onig62017': (
        'oniguruma',
        'Oniguruma regex engine with named captures (?<name>...), \\k<name>, recursive \\g<name> and callouts / CPython WASI',
        'https://github.com/kkos/oniguruma',
        [
            # Named captures + backreference
            (
                'match /(?<tag>[a-z]+)=\\k<tag>/ on "xx abc=abc yy" -> m;\n'
                'println(m["tag"], ":", m["match"]);\n',
                'abc:abc=abc\n',
            ),
            # Recursive subexpression call \g<p> matching nested parentheses
            (
                'match /(?<p>\\((?:[^()]|\\g<p>)*\\))/ on "lead (a(bc)d) tail" -> m;\n'
                'println(m["p"]);\n',
                '(a(bc)d)\n',
            ),
            # Name callout (*log{...}) + gsub
            (
                'callout log(tag) { print("[", tag, "@", pos, "]"); }\n'
                'gsub /foo(*log{hit})bar/ with "OK" on "1-foobar-2" -> out;\n'
                'println(" ", out);\n',
                '[hit@5] 1-OK-2\n',
            ),
            (
                emit_onig('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'match /(?<unclosed/ on "abc" -> m;\n',
    ),
    'pic62017': (
        'PIC microcontroller',
        'Microchip PIC16/PIC18 RISC assembly with WREG, RETLW lookup tables, DB/TBLRD*+ and TXREG UART / C17 WASI',
        'https://en.wikipedia.org/wiki/PIC_microcontroller',
        [
            # Classic PIC16 RETLW lookup table using ADDWF PCL, F -> TXREG
            (
                'COUNT EQU 0x20\n'
                '    clrf COUNT\n'
                'Loop:\n'
                '    movf COUNT, W\n'
                '    call Table\n'
                '    iorlw 0\n'
                '    bz Done\n'
                '    movwf TXREG\n'
                '    incf COUNT, F\n'
                '    goto Loop\n'
                'Table:\n'
                '    addwf PCL, F\n'
                '    retlw \'P\'\n'
                '    retlw \'I\'\n'
                '    retlw \'C\'\n'
                '    retlw 0x0A\n'
                '    retlw 0\n'
                'Done:\n'
                '    end\n',
                'PIC\n',
            ),
            # Arithmetic + BTFSC conditional skip
            (
                'VAL EQU 0x21\n'
                '    movlw 40\n'
                '    movwf VAL\n'
                '    movlw 2\n'
                '    addwf VAL, W\n'
                '    sublw 42\n'
                '    btfsc STATUS, Z\n'
                '    goto IsEq\n'
                '    movlw \'N\'\n'
                '    movwf TXREG\n'
                '    goto Fin\n'
                'IsEq:\n'
                '    movlw \'Y\'\n'
                '    movwf TXREG\n'
                'Fin:\n'
                '    end\n',
                'Y',
            ),
            # PIC18 DB + TBLPTR + TBLRD*+ loop
            (
                '    movlw upper Msg\n'
                '    movwf TBLPTRU\n'
                '    movlw high Msg\n'
                '    movwf TBLPTRH\n'
                '    movlw low Msg\n'
                '    movwf TBLPTRL\n'
                'Lp:\n'
                '    tblrd*+\n'
                '    movf TABLAT, W\n'
                '    bz Over\n'
                '    movwf TXREG\n'
                '    bra Lp\n'
                'Over:\n'
                '    end\n'
                'Msg:\n'
                '    db "UART\\n", 0\n',
                'UART\n',
            ),
            (
                emit_pic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '    goto MissingLabel\n    end\n',
    ),
    'popcorn62017': (
        'POPCORN',
        'Cornell TAL front-end safe C-like language with ML unions, switch, *(...) tuples and exceptions / CPython WASI',
        'https://www.cs.cornell.edu/talc/',
        [
            # Union + tuple + recursive tree sum (from Cornell POPCORN docs)
            (
                'extern void print_int(int n);\n'
                'extern void print_string(string s);\n'
                'union tree { void Leaf; int Numleaf; *(tree, tree) Node; };\n'
                'int sum(tree e) {\n'
                '  switch e {\n'
                '    case Leaf: return 0;\n'
                '    case Numleaf(x): return x;\n'
                '    case Node(p): return sum(p.1) + sum(p.2);\n'
                '  }\n'
                '}\n'
                'int main(int argc, string[] argv) {\n'
                '  tree t = Node(^(Numleaf(19), Node(^(Numleaf(23), Leaf))));\n'
                '  print_int(sum(t));\n'
                '  print_string("\\n");\n'
                '  return 0;\n'
                '}\n',
                '42\n',
            ),
            # Nullable ?struct + try/throw/catch
            (
                'extern void print_string(string s);\n'
                'struct Box { int v; };\n'
                'int main(int argc, string[] argv) {\n'
                '  try {\n'
                '    ?Box b = null;\n'
                '    if (b == null) throw "NULL_SAFE";\n'
                '  } catch (string msg) {\n'
                '    print_string(msg);\n'
                '  }\n'
                '  return 0;\n'
                '}\n',
                'NULL_SAFE',
            ),
            # For loop + arithmetic
            (
                'extern void print_int(int n);\n'
                'int main(int argc, string[] argv) {\n'
                '  int s = 0;\n'
                '  for (int i = 1; i <= 5; i++) s = s + i;\n'
                '  print_int(s);\n'
                '  return 0;\n'
                '}\n',
                '15',
            ),
            (
                emit_popcorn('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'struct B { int x; };\nint main(int a, string[] b) { ?B p = null; return p.x; }\n',
    ),
    'psl62017': (
        'Property Specification Language',
        'IEEE 1850 PSL temporal assertions (always, next, until, |->, rose/fell) and SERE cover report / CPython WASI',
        'https://en.wikipedia.org/wiki/Property_Specification_Language',
        [
            # Classic IEEE 1850 PSL handshake assertion + SERE cover report
            (
                'vunit handshake(ctrl) {\n'
                '  signal req = [0, 1, 0, 0, 1, 0];\n'
                '  signal ack = [0, 0, 1, 0, 0, 1];\n'
                '  assert always (ack -> next (!ack until req)) report "second ack before req";\n'
                '  h_cov : cover { req; ack } report "HANDSHAKE_OK\\n";\n'
                '}\n',
                'HANDSHAKE_OK\n',
            ),
            # Suffix implication |=> and rose()/eventually!
            (
                'signal go   = [0, 1, 0, 0];\n'
                'signal done = [0, 0, 0, 1];\n'
                'assert always ({ rose(go) } |=> eventually! done);\n'
                'cover { go; (!done)[*1..2]; done } report "DONE_COV";\n',
                'DONE_COV',
            ),
            # Bounded SERE sequence match + never
            (
                'signal err = [0, 0, 0];\n'
                'signal ok  = [1, 1, 1];\n'
                'assert never err;\n'
                'cover { ok[*3] } report "ALL_OK";\n',
                'ALL_OK',
            ),
            (
                emit_psl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'signal req = [0, 0, 0];\n'
        'signal ack = [0, 1, 1];\n'
        'assert always (ack -> next (!ack until req)) report "second ack before req";\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        if k == 'pic62017':
            reg(k, 'exp62017b', [], tests, ref)
        else:
            reg(k, 'python', ['-B', '/tools/exp62017a.py', k], tests, ref)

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


def _esc_xml_attr(s):
    return (
        s.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
        .replace('\n', '&#10;')
        .replace('\r', '&#13;')
        .replace('\t', '&#9;')
    )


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


def emit_ck(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('"' + _esc_dq(ch) + '" write\n')
    parts.append('"' + D + '" write\n')
    for ch in _chunk(right):
        parts.append('"' + _esc_dq(ch) + '" write\n')
    return _make_source(raw, ''.join(parts), 'ck61009')


def emit_dexterity(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write "' + _esc_dq(ch) + '";\n')
    parts.append('write "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('write "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'dexterity61009')


def emit_flagship(raw):
    left, right = raw.split(D)
    parts = ['PROCEDURE Main()\n']
    for ch in _chunk(left):
        parts.append('  ?? "' + _esc_dq(ch) + '"\n')
    parts.append('  ?? "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  ?? "' + _esc_dq(ch) + '"\n')
    parts.append('RETURN\n')
    return _make_source(raw, ''.join(parts), 'flagship61009')


def emit_forsythe(raw):
    left, right = raw.split(D)
    parts = ['begin\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'forsythe61009')


def emit_gaussfit(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('printf("%s", "' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'gaussfit61009')


def emit_gmap(raw):
    left, right = raw.split(D)
    parts = ['START 0\n']
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('WRITE "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '"\n')
    parts.append('QUIT\nEND\n')
    return _make_source(raw, ''.join(parts), 'gmap61009')


def emit_hascript(raw):
    left, right = raw.split(D)
    parts = ['<HAScript name="E"><screen name="S" entryscreen="true" exitscreen="true"><actions>']
    for ch in _chunk(left):
        parts.append('<trace value="' + _esc_xml_attr(ch) + '"/>')
    parts.append('<trace value="' + D + '"/>')
    for ch in _chunk(right):
        parts.append('<trace value="' + _esc_xml_attr(ch) + '"/>')
    parts.append('</actions></screen></HAScript>\n')
    return _make_source(raw, ''.join(parts), 'hascript61009')


def emit_iplv(raw):
    left, right = raw.split(D)
    parts = ['ROUTINE Emit\n']
    for ch in _chunk(left):
        parts.append('1 0 "' + _esc_dq(ch) + '"\n0 0 J160\n')
    parts.append('1 0 "' + D + '"\n0 0 J160\n')
    for ch in _chunk(right):
        parts.append('1 0 "' + _esc_dq(ch) + '"\n0 0 J160\n')
    parts.append('0 0 J0 0\n')
    return _make_source(raw, ''.join(parts), 'iplv61009')


def emit_izibasic(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'izibasic61009')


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
    'ck61009': emit_ck,
    'dexterity61009': emit_dexterity,
    'flagship61009': emit_flagship,
    'forsythe61009': emit_forsythe,
    'gaussfit61009': emit_gaussfit,
    'gmap61009': emit_gmap,
    'hascript61009': emit_hascript,
    'iplv61009': emit_iplv,
    'izibasic61009': emit_izibasic,
}

SPECS = {
    'ck61009': (
        'cK',
        'Apter Joy-style concatenative syntactic overlay for K with monadic/commuted verbs, adverbs and combinators / CPython WASI',
        'nsl.com/papers/ck.htm',
        [
            ('10 20 30 [[`x`y`z] x y + z -] let\n', '0\n'),
            ('5 !: [dup *] map +/\n', '30\n'),
            ('2 10 -. 1 5 [dup 1 =] [pop] [dup 1 -] [*] linrec +\n', '128\n'),
            (emit_ck('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        '10 20 unknown_word\n',
    ),
    'dexterity61009': (
        'Dexterity',
        'Microsoft Dynamics GP / Great Plains sanScript procedural table, record-buffer and control-flow language / CPython WASI',
        'en.wikipedia.org/wiki/Dexterity_programming_language',
        [
            (
                "local string ls_id;\n"
                "local integer l_bal;\n"
                "clear 'RM_MSTR';\n"
                "'CustID' of table 'RM_MSTR' = \"C100\";\n"
                "'Balance' of table 'RM_MSTR' = 420;\n"
                "save table 'RM_MSTR';\n"
                "clear 'RM_MSTR';\n"
                "'CustID' of table 'RM_MSTR' = \"C100\";\n"
                "if get('RM_MSTR') = 0 then\n"
                "  l_bal = 'Balance' of table 'RM_MSTR';\n"
                "  print str(l_bal);\n"
                "end if;\n",
                '420\n',
            ),
            (
                "local integer i;\n"
                "local integer sum = 0;\n"
                "for i = 1 to 5 do\n"
                "  sum = sum + i;\n"
                "end for;\n"
                "case sum\n"
                "  in [15] print \"ok\";\n"
                "  else print \"bad\";\n"
                "end case;\n",
                'ok\n',
            ),
            (
                "local string s = \"\";\n"
                "if empty(s) then\n"
                "  warning \"empty\";\n"
                "  abort;\n"
                "end if;\n"
                "print \"never\";\n",
                'WARNING: empty\n',
            ),
            (emit_dexterity('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'local integer x;\ny = 10;\n',
    ),
    'flagship61009': (
        'flagship',
        'Multisoft FlagShip / CA-Clipper xBase procedures, strong typing extensions, loops and ?/?? console output / CPython WASI',
        'pldb.io/concepts/flagship.html',
        [
            (
                'PROCEDURE Main()\n'
                '  LOCAL cName AS CHARACTER := "  FlagShip  "\n'
                '  LOCAL nVal AS NUMERIC := 21\n'
                '  ?? ALLTRIM(cName) + ":" + ALLTRIM(STR(nVal * 2))\n'
                'RETURN\n',
                'FlagShip:42',
            ),
            (
                'FUNCTION Fact(n)\n'
                '  LOCAL i, acc := 1\n'
                '  FOR i := 2 TO n\n'
                '    acc := acc * i\n'
                '  NEXT\n'
                'RETURN acc\n'
                'PROCEDURE Main()\n'
                '  ?? Fact(5)\n'
                '  ? "done"\n'
                'RETURN\n',
                '120\ndone',
            ),
            (
                'PROCEDURE Main()\n'
                '  LOCAL k := 1, s := 0\n'
                '  DO WHILE k <= 4\n'
                '    s := s + k\n'
                '    k := k + 1\n'
                '  ENDDO\n'
                '  IF s = 10\n'
                '    ?? "ten"\n'
                '  ELSE\n'
                '    ?? "other"\n'
                '  ENDIF\n'
                'RETURN\n',
                'ten',
            ),
            (emit_flagship('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'PROCEDURE Main()\n  ?? missing_var\nRETURN\n',
    ),
    'forsythe61009': (
        'Forsythe',
        'John C. Reynolds Algol-like language with intersection types, ,, merge overloading and imperative commands / CPython WASI',
        'foldoc.org/Forsythe',
        [
            (
                'val f = (fn (x: int) => x * 2) ,, (fn (s: string) => s + "!");\n'
                'begin\n'
                '  write(f(21), ":", f("hi"));\n'
                'end\n',
                '42:hi!',
            ),
            (
                'val rec = { item = "book" } ,, { price = 15 };\n'
                'begin\n'
                '  var total: int;\n'
                '  total := rec.price * 3;\n'
                '  print(rec.item, "=", total);\n'
                'end\n',
                'book=45\n',
            ),
            (
                'let val sq = fn (n: int) => n * n in\n'
                '  begin\n'
                '    var acc: int;\n'
                '    var i: int;\n'
                '    acc := 0; i := 1;\n'
                '    while i <= 4 do begin acc := acc + sq(i); i := i + 1 end;\n'
                '    print(acc)\n'
                '  end\n'
                'end\n',
                '30\n',
            ),
            (emit_forsythe('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'begin var x: int; x := "bad"; end\n',
    ),
    'gaussfit61009': (
        'GaussFit',
        'UT Austin / HST GaussFit nonlinear least-squares model equations, constraints and Gauss-Newton solver / CPython WASI',
        'hopl.info/showlanguage.prx?exp=1302',
        [
            (
                'parameter double m = 0.0, b = 0.0;\n'
                'observation x, y;\n'
                'data {\n'
                '  1.0 5.0;\n'
                '  2.0 7.0;\n'
                '  3.0 9.0;\n'
                '  4.0 11.0;\n'
                '}\n'
                'y = m * x + b;\n'
                'solve;\n'
                'printf("m=%.2f b=%.2f\\n", m, b);\n',
                'm=2.00 b=3.00\n',
            ),
            (
                'parameter double a = 1.0, b = 0.0;\n'
                'observation x, y;\n'
                'data {\n'
                '  0.0 1.0;\n'
                '  1.0 2.0;\n'
                '  2.0 5.0;\n'
                '  3.0 10.0;\n'
                '}\n'
                'y = a * x^2 + b;\n'
                'solve;\n'
                'printf("a=%.2f b=%.2f\\n", a, b);\n',
                'a=1.00 b=1.00\n',
            ),
            (
                'parameter double x = 0.0, y = 0.0;\n'
                'observation t, z;\n'
                'data {\n'
                '  1.0 10.0;\n'
                '  2.0 10.0;\n'
                '}\n'
                'z = x + y;\n'
                'constraint x - y = 2.0;\n'
                'solve;\n'
                'printf("x=%.1f y=%.1f\\n", x, y);\n',
                'x=6.0 y=4.0\n',
            ),
            (emit_gaussfit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'parameter double a;\nsolve;\n',
    ),
    'gmap61009': (
        'GMAP',
        'GE-600 / Honeywell 6000 GCOS Macro Assembly Program with MACRO/ENDMAC, 36-bit A/Q arithmetic and branching / CPython WASI',
        'foldoc.org/GMAP',
        [
            (
                'MACRO ADDVAL VAL\n'
                '  ADA VAL\n'
                'ENDMAC\n'
                'MAIN: START 0\n'
                '  LDA BASE\n'
                '  ADDVAL =12\n'
                '  PRINTA\n'
                '  QUIT\n'
                'BASE: DEC 30\n'
                '  END MAIN\n',
                '42\n',
            ),
            (
                'START 0\n'
                '  LDA =5\n'
                'LOOP: STA CNT\n'
                '  LDA SUM\n'
                '  ADA CNT\n'
                '  STA SUM\n'
                '  LDA CNT\n'
                '  SBA =1\n'
                '  TNZ LOOP\n'
                '  LDA SUM\n'
                '  PRINTA\n'
                '  QUIT\n'
                'CNT: BSS 1\n'
                'SUM: DEC 0\n'
                'END\n',
                '15\n',
            ),
            (
                'START 0\n'
                '  LDQ =O10\n'
                '  MPY =6\n'
                '  PRINTA\n'
                '  QUIT\n'
                'END\n',
                '48\n',
            ),
            (emit_gmap('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'START 0\n  LDA MISSING_SYM\nEND\n',
    ),
    'hascript61009': (
        'IBM HAScript',
        'IBM Host Access Script XML state-machine terminal macro with screen descriptions, extract, vars and conditional actions / CPython WASI',
        'en.wikipedia.org/wiki/IBM_HAScript',
        [
            (
                '<HAScript name="Logon">\n'
                '  <vars><create name="acct" type="string" value=""/></vars>\n'
                '  <hostscreen text="IBM HOST READY|ACCT: 9042"/>\n'
                '  <screen name="S1" entryscreen="true">\n'
                '    <description><screentext row="1" col="1" text="IBM HOST"/></description>\n'
                '    <actions>\n'
                '      <extract row="2" col="7" len="4" assigntovar="acct"/>\n'
                '      <input value="GO\'[enter]\'"/>\n'
                '    </actions>\n'
                '    <nextscreens><nextscreen name="S2"/></nextscreens>\n'
                '  </screen>\n'
                '  <screen name="S2" exitscreen="true">\n'
                '    <description><screentext row="3" col="1" text="GO"/></description>\n'
                '    <actions>\n'
                '      <if condition="$acct$ == \'9042\'">\n'
                '        <actions><trace value="OK:$acct$&#10;" subst="true"/></actions>\n'
                '      </if>\n'
                '    </actions>\n'
                '  </screen>\n'
                '</HAScript>\n',
                'OK:9042\n',
            ),
            (
                '<HAScript name="Vars">\n'
                '  <vars><create name="n" type="integer" value="6"/></vars>\n'
                '  <screen name="Main" entryscreen="true" exitscreen="true">\n'
                '    <actions>\n'
                '      <varupdate name="n" value="$n$ + 36"/>\n'
                '      <trace value="n=$n$" subst="true"/>\n'
                '    </actions>\n'
                '  </screen>\n'
                '</HAScript>\n',
                'n=42',
            ),
            (
                '<HAScript name="Branch">\n'
                '  <vars><create name="flag" type="boolean" value="false"/></vars>\n'
                '  <screen name="S" entryscreen="true" exitscreen="true">\n'
                '    <actions>\n'
                '      <if condition="$flag$ == true">\n'
                '        <actions><message value="YES"/></actions>\n'
                '        <else><actions><message value="NO"/></actions></else>\n'
                '      </if>\n'
                '    </actions>\n'
                '  </screen>\n'
                '</HAScript>\n',
                'NO',
            ),
            (emit_hascript('a"b\\c&<>\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c&<>\nd\nZ'),
        ],
        '<HAScript name="Bad"><screen name="S1"><actions/></screen></HAScript>',
    ),
    'iplv61009': (
        'Information Processing Language',
        'Newell, Shaw & Simon IPL-V list-processing assembly with P/Q/SYMB/LINK cells, H0 stack, H5 flag and J-routines / CPython WASI',
        'en.wikipedia.org/wiki/Information_Processing_Language',
        [
            (
                'DATA A 6\n'
                'DATA B 7\n'
                'ROUTINE Main\n'
                '1 1 A\n'
                '1 1 B\n'
                '0 0 J112\n'
                '0 0 J151 0\n',
                '42\n',
            ),
            (
                'DATA PTR X\n'
                'DATA X 10\n'
                'ROUTINE Main\n'
                '1 2 PTR\n'
                '1 0 5\n'
                '0 0 J110\n'
                '2 0 W0\n'
                '1 1 W0\n'
                '1 0 15\n'
                '0 0 J2\n'
                '7 0 EQ\n'
                '1 0 "NO"\n'
                '0 0 J151 0\n'
                'EQ: 1 0 "EQ15"\n'
                '0 0 J151 0\n',
                'EQ15\n',
            ),
            (
                'DATA C 100\n'
                'ROUTINE Main\n'
                '4 0 C\n'
                '1 0 999\n'
                '2 0 C\n'
                '3 0 C\n'
                '1 1 C\n'
                '0 0 J151 0\n',
                '100\n',
            ),
            (emit_iplv('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        '1 0 5\n0 0 J999 0\n',
    ),
    'izibasic61009': (
        'Izibasic',
        'Laurent Duveau Palm OS compiled BASIC with DIM, string/numeric typing, FOR/NEXT, GOSUB/RETURN and PRINT / CPython WASI',
        'en.wikipedia.org/wiki/Izibasic',
        [
            (
                'DIM n, s\n'
                's = 0\n'
                'FOR n = 1 TO 5\n'
                '  s = s + n\n'
                'NEXT n\n'
                'PRINT "sum="; STR$(s)\n',
                'sum=15\n',
            ),
            (
                'DIM msg$\n'
                'msg$ = "PalmOS"\n'
                'GOSUB show\n'
                'GOTO done\n'
                'show:\n'
                'PRINT LEFT$(msg$, 4); ":"; LEN(msg$)\n'
                'RETURN\n'
                'done:\n',
                'Palm:6\n',
            ),
            (
                'DIM x\n'
                'x = 7\n'
                'IF x > 5 THEN\n'
                '  PRINT "hi";\n'
                'ELSE\n'
                '  PRINT "lo";\n'
                'END IF\n',
                'hi',
            ),
            (emit_izibasic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'DIM a$\na$ = 42\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61009a.py', k], tests, ref)

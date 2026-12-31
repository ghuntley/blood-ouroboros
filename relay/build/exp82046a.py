D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_sgm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    def esc(s):
        return (
            s.replace('\\', '\\\\')
            .replace('"', '\\"')
            .replace('\n', '\\n')
            .replace('\t', '\\t')
            .replace('\r', '\\r')
            .replace('\x00', '\\0')
        )

    code = f'showMeYourGoods("{esc(left)}{D}{esc(right)}");\n'
    return _make_source(raw, code, 'sgm82046')


def emit_defeat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    def esc(s):
        return (
            s.replace('\\', '\\\\')
            .replace('$', '\\$')
            .replace('[', '\\[')
            .replace(']', '\\]')
            .replace(';', '\\;')
        )

    return _make_source(raw, esc(left) + D + esc(right), 'defeat82046')


def _llb_line_expr(line):
    if not line:
        return '""'
    parts = []
    buf = []
    for ch in line:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append('""' if ch == '"' else ch)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'Chr({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return ' & '.join(parts)


def emit_llb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    lines = ['Module Main', '    Public Sub MainEntry()']
    if raw.endswith('\n'):
        for ln in raw[:-1].split('\n'):
            lines.append('        PrintLine ' + _llb_line_expr(ln))
    else:
        parts = raw.split('\n')
        for ln in parts[:-1]:
            lines.append('        PrintLine ' + _llb_line_expr(ln))
        lines.append('        Print ' + _llb_line_expr(parts[-1]))
    lines.extend(['    End Sub', 'End Module', ''])
    return _make_source(raw, '\n'.join(lines), 'llb82046')


def emit_bashgenn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bashgenn wrapper requires trailing LF')
    if '\r' in raw:
        raise ValueError('bashgenn wrapper cannot encode CR')
    lines = [
        '_OPT ireq true',
        'PROG_INIT',
        'DECLARE _e',
        'DECLARE _v',
    ]
    for i, ln in enumerate(raw[:-1].split('\n')):
        if ln == '':
            lines.append('ECHO _e')
        else:
            lines.append(f'CONST_SET c{i} {ln}')
            lines.append(f'CONST_WRITE c{i} _v')
            lines.append('ECHO _v')
    return _make_source(raw, '\n'.join(lines) + '\n', 'bashgenn82046')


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
    'sgm82046': emit_sgm,
    'defeat82046': emit_defeat,
    'llb82046': emit_llb,
    'bashgenn82046': emit_bashgenn,
}

# ---- Positive controls ----

_SGM_CTRL1 = (
    '# Even/odd loop from spec\n'
    'mrINTernational x = 0;\n'
    'youSpinMeRound(x < 6)\n'
    '{\n'
    '  showMeYourGoods(x);\n'
    '  doItIf((x % 2) == 0)\n'
    '  {\n'
    '    showMeYourGoods(" is even");\n'
    '  }\n'
    '  showMeYourGoods("\\n");\n'
    '  x = x + 1;\n'
    '}\n'
)

_SGM_CTRL2 = (
    'mrINTernational a = 7;\n'
    'mrINTernational b = 3;\n'
    'boatWhichFloat ratio = 7.0 / 2.0;\n'
    'bool ok = !(a < b) && (a - b == 4 || False);\n'
    'doItIf(ok && ratio >= 3.5)\n'
    '{\n'
    '  showMeYourGoods("sum="); showMeYourGoods(a * b + 1);\n'
    '  showMeYourGoods(" ratio="); showMeYourGoods(ratio);\n'
    '}\n'
    'else\n'
    '{\n'
    '  showMeYourGoods("FAIL");\n'
    '}\n'
)

_SGM_CTRL3 = (
    'stringiBoi prefix = "sgm";\n'
    'mrINTernational i = 1;\n'
    'mrINTernational fact = 1;\n'
    'youSpinMeRound(i <= 5)\n'
    '{\n'
    '  fact = fact * i;\n'
    '  i = i + 1;\n'
    '}\n'
    'showMeYourGoods(prefix + ":" + "5!="); showMeYourGoods(fact); showMeYourGoods("\\n");\n'
)

_DF_CTRL1 = (
    '$let[name;Alice]Hi $get[name] | '
    '$if[$get[n] == 3 && 2 > 1;three;other] | '
    '$if["a b" == "a b";same;different] | '
    '$math[2 * (3 + 4)]'
)

_DF_CTRL2 = (
    '$loop[4;$get[i] ;i]| '
    '$try[$jsonParse[nope];failed: $get[err];err] | '
    '$let[u;$jsonParse[{"user":{"name":"Ada"}}]]'
    '$toUpperCase[$get[u].user.name]'
)

_DF_CTRL3 = (
    '$let[xs;$arrayCreate[1.50;007;1.5;2;007]]'
    '$let[ux;$arrayUnique[$get[xs]]]'
    '$arrayJoin[$get[ux];,];'
    '$arrayIncludes[$get[ux];7];'
    '$let[i;0]$let[acc;0]'
    '$while[$get[i] < 4;$let[i;$sum[$get[i];1]]$let[acc;$sum[$get[acc];$get[i]]]]'
    '$get[acc]'
)

_LLB_CTRL1 = (
    "Module Main\n"
    "    Public Sub MainEntry()\n"
    "        Dim answer As Int32 = 42\n"
    "        Dim status As String = \"Ready\"\n"
    "        PrintLine \"System status: \" & status & \", Code: \" & answer\n"
    "        Dim i As Int32\n"
    "        For i = 1 To 3\n"
    "            Select Case i\n"
    "                Case 1\n"
    "                    PrintLine \"one\"\n"
    "                Case 2, 3\n"
    "                    PrintLine \"two-or-three\"\n"
    "            End Select\n"
    "        Next i\n"
    "    End Sub\n"
    "End Module\n"
)

_LLB_CTRL2 = (
    "Module Main\n"
    "    Public Function Fib(ByVal n As Int32) As Int32\n"
    "        If n <= 1 Then\n"
    "            Return n\n"
    "        End If\n"
    "        Return Fib(n - 1) + Fib(n - 2)\n"
    "    End Function\n"
    "    Public Sub MainEntry()\n"
    "        Dim isEven As Pointer\n"
    "        isEven = Function(x As Int32) As Boolean => (x Mod 2) = 0\n"
    "        Dim nums(4) As Int32\n"
    "        nums(0) = 10 : nums(1) = 15 : nums(2) = 20 : nums(3) = 25 : nums(4) = 30\n"
    "        Dim i As Int32\n"
    "        For i = 0 To UBound(nums)\n"
    "            If isEven(nums(i)) Then\n"
    "                PrintLine \"Even: \" & nums(i)\n"
    "            End If\n"
    "        Next i\n"
    "        PrintLine \"Fib(7)=\" & Fib(7)\n"
    "    End Sub\n"
    "End Module\n"
)

_LLB_CTRL3 = (
    "Module Main\n"
    "    Public Sub ExecuteTask(ByVal taskId As Int32)\n"
    "        Try\n"
    "            If taskId < 0 Then\n"
    "                Err.Raise 1001, \"TaskScheduler\", \"Invalid ID\"\n"
    "            End If\n"
    "            PrintLine \"OK #\" & taskId\n"
    "        Catch\n"
    "            PrintLine \"ERR \" & Err.Number & \" \" & Err.Source & \": \" & Err.Description\n"
    "            Err.Clear\n"
    "        Finally\n"
    "            PrintLine \"DONE\"\n"
    "        End Try\n"
    "    End Sub\n"
    "    Public Sub MainEntry()\n"
    "        ExecuteTask(-1)\n"
    "        ExecuteTask(5)\n"
    "    End Sub\n"
    "End Module\n"
)

_BG_CTRL1 = (
    "_OPT ireq true\n"
    "PROG_INIT\n"
    "- Const and repeat test\n"
    "DECLARE v\n"
    "CONST_SET c Hello, World!\n"
    "CONST_WRITE c v\n"
    "REPEAT 3\n"
    "  ECHO v\n"
    "DONE\n"
)

_BG_CTRL2 = (
    "_OPT ireq true\n"
    "PROG_INIT\n"
    "- String reversal via STRGET / STORELAST / STRCAT\n"
    "DECLARE last\n"
    "DECLARE input\n"
    "DECLARE result\n"
    "CONST_SET src abcde\n"
    "CONST_WRITE src input\n"
    "STRGET input\n"
    "  STORELAST input last\n"
    "  STRCAT last result\n"
    "DONE\n"
    "ECHO result\n"
)

_BG_CTRL3 = (
    "_OPT ireq true\n"
    "PROG_INIT\n"
    "DECLARE a\n"
    "DECLARE b\n"
    "CONST_SET c1 first\n"
    "CONST_SET c2 second\n"
    "CONST_WRITE c1 a\n"
    "CONST_WRITE c2 b\n"
    "STRCAT a b\n"
    "ECHO b\n"
)

SPECS = {
    'sgm82046': (
        'sgm-lang',
        'Typed imperative language (mrINTernational/boatWhichFloat/stringiBoi/bool, doItIf, youSpinMeRound, showMeYourGoods) / CPython WASI',
        'https://github.com/GrzegorzNieuzyla/sgm-lang',
        [
            (
                _SGM_CTRL1,
                '0 is even\n1\n2 is even\n3\n4 is even\n5\n',
            ),
            (_SGM_CTRL2, 'sum=22 ratio=3.5'),
            (_SGM_CTRL3, 'sgm:5!=120\n'),
            (emit_sgm('a"b\\c\n\t__INSERT_TABLE__\nZ').replace(D, 'OK'), 'a"b\\c\n\tOK\nZ'),
        ],
        [
            'mrINTernational x = "bad";',
            'x = 5;',
            'mrINTernational x = 1 / 0;',
            'doItIf (True) { showMeYourGoods(1);',
        ],
    ),
    'defeat82046': (
        'DefeatScript',
        'Bracket-call scripting language ($fn[a;b], ahead-of-time checks, $let/$get, $math, $if/$loop/$while/$try, $jsonParse) / CPython WASI',
        'https://github.com/bydefeat/DefeatScript',
        [
            (_DF_CTRL1, 'Hi Alice | other | same | 14'),
            (_DF_CTRL2, '4 3 2 1 | failed: Invalid JSON | ADA'),
            (_DF_CTRL3, '1.50,007,2;true;10'),
            (emit_defeat('a$b[c];d\\e\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a$b[c];d\\e\nZ\n'),
        ],
        [
            '$unknownFunc[1]',
            '$if[1 == 1]',
            '$let[a;1',
            '$jsonParse[{bad]',
        ],
    ),
    'llb82046': (
        'LLB',
        'Low-Level Basic (Module/Sub/Function/Dim/Const/arrays/PrintLine/If/For/Select/Try-Catch/lambdas =>) / CPython WASI',
        'https://github.com/karunci/LLB',
        [
            (_LLB_CTRL1, 'System status: Ready, Code: 42\none\ntwo-or-three\ntwo-or-three\n'),
            (_LLB_CTRL2, 'Even: 10\nEven: 20\nEven: 30\nFib(7)=13\n'),
            (_LLB_CTRL3, 'ERR 1001 TaskScheduler: Invalid ID\nDONE\nOK #5\nDONE\n'),
            (emit_llb('a"b\t__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\tZ\n'),
        ],
        [
            'Module Main\nPublic Sub MainEntry()\nPrintLine 1\nEnd Sub\n',
            'Module Main\nPublic Sub Helper()\nPrintLine 1\nEnd Sub\nEnd Module\n',
            'Module Main\nPublic Sub MainEntry()\nx = 5\nEnd Sub\nEnd Module\n',
            'Module Main\nPublic Sub MainEntry()\nPrintLine 1 / 0\nEnd Sub\nEnd Module\n',
        ],
    ),
    'bashgenn82046': (
        'bashgenn',
        'Line-oriented UPPERCASE text-manipulation language (_OPT ireq true, PROG_INIT, DECLARE, CONST_SET/WRITE, REPEAT, STRGET/STORELAST/STRCAT, ECHO) / CPython WASI',
        'https://github.com/romw314/bashgenn',
        [
            (_BG_CTRL1, 'Hello, World!\nHello, World!\nHello, World!\n'),
            (_BG_CTRL2, 'edcba\n'),
            (_BG_CTRL3, 'secondfirst\n'),
            (emit_bashgenn('a\n\t__INSERT_TABLE__\n\nb\n').replace(D, 'Z'), 'a\n\tZ\n\nb\n'),
        ],
        [
            'PROG_INIT\nDECLARE v\nCONST_SET c hi\nCONST_WRITE c v\nECHO v\n',
            'DECLARE v\nECHO v\n',
            'PROG_INIT\nECHO undeclared\n',
            'PROG_INIT\nREPEAT 2\nDECLARE x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82046a.py', k], tests, ref)

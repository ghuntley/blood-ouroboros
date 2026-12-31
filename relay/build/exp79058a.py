"""Builder module for Wave 790 Lane 58 (exp79058): Aphid, kobol, vbx."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _make_source(raw, code):
    assert isinstance(code, str) and code.isascii() and code.count(D) == 1
    res = Source(code)
    res.raw = raw
    return res


def _esc_aphid_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append(f'\\x{o:02x}')
        else: out.append(c)
    return ''.join(out)


def emit_aphid(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['using System;']
    if left:
        lines.append(f"Console.Write('{_esc_aphid_sq(left)}');")
    lines.append(f"Console.Write('{D}');")
    if right:
        lines.append(f"Console.Write('{_esc_aphid_sq(right)}');")
    return _make_source(raw, '\n'.join(lines) + '\n')


def _esc_kobol_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '{': out.append('\\{')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append(f'\\x{o:02x}')
        else: out.append(c)
    return ''.join(out)


def emit_kobol(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    if left:
        lines.append(f'DISPLAY "{_esc_kobol_dq(left)}" WITH NO ADVANCING')
    if right.endswith('\n'):
        lines.append(f'DISPLAY "{D}" WITH NO ADVANCING')
        lines.append(f'DISPLAY "{_esc_kobol_dq(right[:-1])}"')
    else:
        lines.append(f'DISPLAY "{D}" WITH NO ADVANCING')
        if right:
            lines.append(f'DISPLAY "{_esc_kobol_dq(right)}" WITH NO ADVANCING')
    return _make_source(raw, '\n'.join(lines) + '\n')


def _vbx_str_expr(s):
    if not s:
        return '""'
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if o < 32 or o == 127:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf.clear()
            parts.append(f'Chr({o})')
        elif c == '"':
            buf.append('""')
        else:
            buf.append(c)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return ' & '.join(parts)


def emit_vbx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    if left:
        lines.append(f'Print {_vbx_str_expr(left)};')
    lines.append(f'Print "{D}";')
    if right:
        lines.append(f'Print {_vbx_str_expr(right)};')
    return _make_source(raw, '\n'.join(lines) + '\n')


SPECS = {
    'aphid79058': (
        'Aphid',
        'John Leitch Aphid multiparadigm language (#\'Std\', using System, @() lambdas, |> pipe, ?. safe nav, @where/@select) / CPython WASI',
        'https://github.com/John-Leitch/Aphid',
        emit_aphid,
        [
            # 1. Hello world + Boxelder-style query pipeline & string join
            (
                "#'Std';\n"
                "print('Hello, world');\n"
                "var items = range(0, 10) @where(@(x) x % 2 == 0) @select(@(x) x * x) @take(4);\n"
                "items |> addAll |> print;\n"
                "['foo', 'ba', 'r'] |> addAll |> print;\n",
                'Hello, world\n56\nfoobar\n',
            ),
            # 2. Safe navigation ?., objects, ternary, hex/shift formatting
            (
                "#'Std';\n"
                "var foo = { bar: { x: 10 } };\n"
                "foo?.bar?.x |> print;\n"
                "foo.bar = null;\n"
                "foo?.bar?.x |> print;\n"
                "foo = null;\n"
                "foo?.bar?.x |> print;\n"
                "'0x%x' % (0x10 << 4) |> print;\n",
                '10\nnull\nnull\n0x100\n',
            ),
            # 3. using System, Console.WriteLine, closures & for loop
            (
                "using System;\n"
                "var sq = @(x) x * x;\n"
                "var sum = 0;\n"
                "for (var i = 1; i <= 5; i = i + 1) {\n"
                "    sum = sum + sq(i);\n"
                "}\n"
                "Console.WriteLine(sum);\n",
                '55\n',
            ),
            # 4. Wrap round-trip with special characters
            (emit_aphid('a\'b\\c"d\n__INSERT_TABLE__\te!\n').replace(D, 'Z'), 'a\'b\\c"d\nZ\te!\n'),
        ],
        "#'Std';\nvar x = ;\nprint(x);\n",
    ),
    'kobol79058': (
        'kobol',
        'Kobol COBOL-inspired JVM language (PROGRAM, RECORD, DATA, DEFINE, PROCEDURE, LET, MOVE, ADD, FOR EACH, DISPLAY) / CPython WASI',
        'https://github.com/kobol-lang/kobol',
        emit_kobol,
        [
            # 1. Script mode with LET and DISPLAY interpolation
            (
                '-- hello.kbl\n'
                'LET name = "World"\n'
                'DISPLAY "Hello, {name}!"\n',
                'Hello, World!\n',
            ),
            # 2. Full PROGRAM mode with RECORD, DATA, DEFINE, PROCEDURE, FOR EACH, IF, ADD, MOVE
            (
                'PROGRAM InvoiceProcessor\n'
                '  VERSION "1.0"\n'
                'RECORD Invoice:\n'
                '  invoice-id : INTEGER\n'
                '  amount : MONEY(12.2)\n'
                '  paid : BOOLEAN\n'
                'DATA:\n'
                '  current-invoice : Invoice\n'
                '  total-invoiced : MONEY(14.2) = 0\n'
                '  invoice-count : INTEGER = 0\n'
                '  invoices : LIST = [{invoice-id: 1, amount: 100, paid: FALSE}, {invoice-id: 2, amount: 50, paid: TRUE}, {invoice-id: 3, amount: 200, paid: FALSE}]\n'
                'DEFINE TAX-RATE : DECIMAL = 10\n'
                'PROCEDURE Main:\n'
                '  DO ProcessInvoices\n'
                '  DISPLAY "Processed {invoice-count} invoices — total: {total-invoiced}"\n'
                'END-PROCEDURE\n'
                'PROCEDURE ProcessInvoices:\n'
                '  FOR EACH inv IN invoices:\n'
                '    MOVE inv TO current-invoice\n'
                '    IF NOT current-invoice.paid:\n'
                '      DO ApplyTax\n'
                '      ADD 1 TO invoice-count\n'
                '    END-IF\n'
                '  END-FOR\n'
                'END-PROCEDURE\n'
                'PROCEDURE ApplyTax:\n'
                '  LET tax = current-invoice.amount * TAX-RATE / 100\n'
                '  ADD tax TO current-invoice.amount\n'
                '  ADD current-invoice.amount TO total-invoiced\n'
                'END-PROCEDURE\n',
                'Processed 2 invoices — total: 330\n',
            ),
            # 3. Exact Decimal arithmetic & ELSE branch
            (
                'LET a = 0.1\n'
                'LET b = 0.2\n'
                'LET sum = a + b\n'
                'IF sum = 0.3:\n'
                '  DISPLAY "exact:{sum}"\n'
                'ELSE:\n'
                '  DISPLAY "inexact"\n'
                'END-IF\n',
                'exact:0.3\n',
            ),
            # 4. Wrap round-trip with special characters
            (emit_kobol('a\'b\\c"d\n__INSERT_TABLE__\te!\n').replace(D, '{}Z'), 'a\'b\\c"d\n{}Z\te!\n'),
        ],
        'PROGRAM Broken\nPROCEDURE Main:\n  DISPLAY "unterminated\nEND-PROCEDURE\n',
    ),
    'vbx79058': (
        'vbx',
        'Visual Basic X VB6-inspired compiled language (Dim, Sub, Function, If/ElseIf, While/Wend, For/Next, Len/UCase/Mid, Print) / CPython WASI',
        'https://github.com/M5Devs/vbx',
        emit_vbx,
        [
            # 1. String builtins & While..Wend & ElseIf
            (
                "' Control flow and string functions\n"
                'Dim msg = "Visual Basic X"\n'
                'Print "Length: " & Len(msg)\n'
                'Print "Upper: " & UCase(msg)\n'
                'Print "Sub: " & Mid(msg, 1, 6)\n'
                'Dim count = 3\n'
                'While count > 0\n'
                '    Print "Countdown: " & count\n'
                '    count = count - 1\n'
                'Wend\n'
                'Dim score = 85\n'
                'If score >= 90 Then\n'
                '    Print "Grade: A"\n'
                'ElseIf score >= 80 Then\n'
                '    Print "Grade: B"\n'
                'Else\n'
                '    Print "Grade: C"\n'
                'End If\n',
                'Length: 14\nUpper: VISUAL BASIC X\nSub: Visual\nCountdown: 3\nCountdown: 2\nCountdown: 1\nGrade: B\n',
            ),
            # 2. Sub, Function, Return
            (
                'Sub Greet(name)\n'
                '    Print "Welcome to VBX, " & name\n'
                'End Sub\n'
                'Function CalculateTotal(price, taxRate)\n'
                '    Return price + (price * taxRate)\n'
                'End Function\n'
                'Greet "Developer"\n'
                'Dim total = CalculateTotal(100.0, 0.14)\n'
                'Print "Total: " & total\n',
                'Welcome to VBX, Developer\nTotal: 114\n',
            ),
            # 3. 1D Arrays and For..To..Next
            (
                'Dim arr(4)\n'
                'Dim i = 0\n'
                'For i = 1 To 4\n'
                '    arr(i) = i * i\n'
                'Next\n'
                'Dim s = 0\n'
                'For i = 1 To 4\n'
                '    s = s + arr(i)\n'
                'Next\n'
                'Print s\n',
                '30\n',
            ),
            # 4. Wrap round-trip with special characters
            (emit_vbx('a\'b\\c"d\n__INSERT_TABLE__\te!\n').replace(D, 'Z'), 'a\'b\\c"d\nZ\te!\n'),
        ],
        'Dim x = 1\nIf x > 0 Then\n    Print x\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp79058a.py', k], tests, ref)

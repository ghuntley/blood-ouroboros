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


def _escape_wxbasic_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = []
    if left:
        lines.append('Print "' + _escape_wxbasic_str(left) + '";')
    lines.append('Print "' + D + '";')
    if right:
        lines.append('Print "' + _escape_wxbasic_str(right) + '";')
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'wxbasic77018': ['wxBasic', 'David Cuny wxBasic interpreter (Dim, Sub/Function, If/For/While/Select, arrays, & concat, Print;) / QuickJS WASI'],
}

wrap = {'wxbasic77018': emit}

tests = {
    'wxbasic77018': [
        (
            "' Hello World with Dim, Sub, and & concatenation\n"
            'Dim greeting = "Hello"\n'
            'Sub ShowMsg(who)\n'
            '    Print greeting & ", " & who & "!\\n";\n'
            'End Sub\n'
            'ShowMsg("wxBasic")\n',
            'Hello, wxBasic!\n',
        ),
        (
            'Function Fib(n)\n'
            '    If n <= 1 Then\n'
            '        Return n\n'
            '    Else\n'
            '        Return Fib(n - 1) + Fib(n - 2)\n'
            '    End If\n'
            'End Function\n'
            'Dim i\n'
            'For i = 0 To 7\n'
            '    If i > 0 Then\n'
            '        Print ",";\n'
            '    End If\n'
            '    Print Fib(i);\n'
            'Next i\n'
            'Print ""\n',
            '0,1,1,2,3,5,8,13\n',
        ),
        (
            'Dim vals[5]\n'
            'Dim k = 1\n'
            'While k <= 5\n'
            '    vals[k] = k * k\n'
            '    k = k + 1\n'
            'End While\n'
            'Dim s = "wxBasic"\n'
            'Dim sum = 0\n'
            'For k = 1 To 5\n'
            '    Select Case vals[k] Mod 2\n'
            '        Case 1\n'
            '            sum = sum + vals[k]\n'
            '        Case Else\n'
            '            sum = sum - vals[k]\n'
            '    End Select\n'
            'Next k\n'
            'Print UCase$(Mid$(s, 1, 2)) & ":" & sum & ":" & Len(s)\n',
            'WX:15:7\n',
        ),
        (
            'Function JoinPair(a,\n'
            '                  b)\n'
            '    JoinPair = a & "=" & b\n'
            'End Function\n'
            'Dim out = ""\n'
            'Dim n\n'
            'For n = 67 To 65 Step -2\n'
            '    out = out & JoinPair(Chr$(n), Asc(Chr$(n)) + 1) & "\\t"\n'
            'Next n\n'
            'Print out;\n',
            'C=68\tA=66\t',
        ),
    ],
}

bad = {
    'wxbasic77018': 'If 1 Then\nPrint "unclosed block"\n',
}


def register(reg):
    reg(
        'wxbasic77018',
        'qjs',
        ['--std', '--script', '/tools/exp77018a_wxbasic77018.js'],
        tests['wxbasic77018'],
        'en.wikipedia.org/wiki/WxBasic',
    )

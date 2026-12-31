D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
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


def _valo_expr_parts(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if o < 32 or o == 127:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'Chr({o})')
        elif ch == '"':
            buf.append('""')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_valo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = _valo_expr_parts(left) + ['"' + D + '"'] + _valo_expr_parts(right)
    expr = ' & '.join(parts)
    prog = (
        "Module Program\n"
        "    Sub Main()\n"
        f"        Console.Write({expr})\n"
        "    End Sub\n"
        "End Module\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def _apollo_cmds(s):
    cmds = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            buf.append('\\\\')
        elif ch == '"':
            buf.append('\\"')
        elif ch == '\n':
            buf.append('\\n')
        elif ch == '\r':
            buf.append('\\r')
        elif ch == '\t':
            buf.append('\\t')
        elif o < 32 or o == 127:
            if buf:
                cmds.append('OUTPUT "' + ''.join(buf) + '";')
                buf = []
            cmds.append(f'WRITE {o};')
        else:
            buf.append(ch)
    if buf:
        cmds.append('OUTPUT "' + ''.join(buf) + '";')
    return ''.join(cmds)


def emit_apollo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = _apollo_cmds(left) + 'OUTPUT "' + D + '";' + _apollo_cmds(right) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'valo79017': ['valo', 'Valo VB.NET-inspired systems language (Module, Sub, Structure, ByRef/ByVal, For Each, Console.Write) / QuickJS WASI'],
    'apollopstf79017': ['Apollo (PSTF)', 'PSTF Apollo tape/register/stack Brainfuck derivative (FORWD, INCRS, PUSH/POP, WHILE/BEGIN/END, DO/RUN, OUTPUT/WRITE) / QuickJS WASI'],
}

wrap = {
    'valo79017': emit_valo,
    'apollopstf79017': emit_apollo,
}

tests = {
    'valo79017': [
        (
            "Module Program\n"
            "    Sub Main()\n"
            "        Dim Numbers = Array(1, 2, 3, 4, 5)\n"
            "        Dim Number As Integer\n"
            "        For Each Number In Numbers\n"
            "            Console.WriteLine(Number * Number)\n"
            "        Next\n"
            "    End Sub\n"
            "End Module\n",
            "1\n4\n9\n16\n25\n",
        ),
        (
            "Structure Vec3\n"
            "    Public X As Float32\n"
            "    Public Y As Float32\n"
            "    Public Z As Float32\n"
            "End Structure\n\n"
            "Sub Translate(ByRef Position As Vec3, ByVal Delta As Vec3)\n"
            "    Position.X += Delta.X\n"
            "    Position.Y += Delta.Y\n"
            "    Position.Z += Delta.Z\n"
            "End Sub\n\n"
            "Module App\n"
            "    Sub Main()\n"
            "        Dim P As Vec3\n"
            "        Dim D As Vec3\n"
            "        P.X = 1 : P.Y = 2 : P.Z = 3\n"
            "        D.X = 4 : D.Y = 5 : D.Z = 6\n"
            "        Translate(P, D)\n"
            "        Console.WriteLine(P.X & \",\" & P.Y & \",\" & P.Z)\n"
            "    End Sub\n"
            "End Module\n",
            "5,7,9\n",
        ),
        (
            "Function Fact(ByVal N As Integer) As Integer\n"
            "    If N <= 1 Then\n"
            "        Return 1\n"
            "    Else\n"
            "        Return N * Fact(N - 1)\n"
            "    End If\n"
            "End Function\n\n"
            "Module MathDemo\n"
            "    Sub Main()\n"
            "        Dim I As Integer = 1\n"
            "        Dim Sum As Integer = 0\n"
            "        While I <= 5\n"
            "            Sum += Fact(I)\n"
            "            I += 1\n"
            "        End While\n"
            "        Console.Write(Sum)\n"
            "    End Sub\n"
            "End Module\n",
            "153",
        ),
    ],
    'apollopstf79017': [
        (
            "ASSGN CELL 65; WRITE CELL; FORWD 1; ASSGN CELL 66; INCRS CELL; WRITE CELL; WRITE 10;\n",
            "AC\n",
        ),
        (
            "DECLR N INT 5; ASSGN ACC 0;\n"
            "WHILE N > 0 BEGIN\n"
            "    PUSH N;\n"
            "    ASSGN ACC ACC + STTOP;\n"
            "    DECRS N;\n"
            "END\n"
            "SPEAK ACC; OUTPUT \":\";\n"
            "POP AX; SPEAK AX; WRITE 10;\n",
            "15:1\n",
        ),
        (
            "DO ADDPTS A B\n"
            "    DECLR T INT -7;\n"
            "    ABS T;\n"
            "    ASSGN RG01 A + B + T;\n"
            "    SPEAK RG01;\n"
            "END\n"
            "RUN ADDPTS 10 25 END\n"
            "OUTPUT \" ok\"; WRITE 10;\n",
            "42 ok\n",
        ),
    ],
}

bad = {
    'valo79017': (
        "Module Bad\n"
        "    Sub Main()\n"
        "        Console.WriteLine(DoesNotExist)\n"
        "    End Sub\n"
        "End Module\n"
    ),
    'apollopstf79017': (
        "DECLR X INT 1;\n"
        "WHILE X > 0 BEGIN\n"
        "    DECRS X;\n"
    ),
}


def register(reg):
    reg(
        'valo79017',
        'qjs',
        ['--std', '--script', '/tools/exp79017a_valo79017.js'],
        tests['valo79017'],
        'https://github.com/valolang/valo',
    )
    reg(
        'apollopstf79017',
        'qjs',
        ['--std', '--script', '/tools/exp79017a_apollopstf79017.js'],
        tests['apollopstf79017'],
        'https://esolangs.org/wiki/Apollo_(PSTF)',
    )

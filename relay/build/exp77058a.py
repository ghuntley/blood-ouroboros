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


def _escape_neura_str(s):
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


def emit_neura(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        fn = 'println'
        right = right[:-1]
    else:
        fn = 'print'
    expr = f'"{_escape_neura_str(left)}" + "{D}" + "{_escape_neura_str(right)}"'
    prog = (
        'import Std.Io.Console as console;\n'
        'import Std.Program as program;\n\n'
        'let Relay = module:program.Entry (\n'
        '  export override let main = func(args: string[]) -> program.ExitCode {\n'
        f'    console.{fn}({expr});\n'
        '    return program.ExitCode.Ok;\n'
        '  };\n'
        ');\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _pascal_args(s):
    args = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126:
            buf.append("''" if c == "'" else c)
            if len(buf) >= 4096:
                args.append("'" + ''.join(buf) + "'")
                buf = []
        else:
            if buf:
                args.append("'" + ''.join(buf) + "'")
                buf = []
            args.append(f'CHR({o})')
    if buf:
        args.append("'" + ''.join(buf) + "'")
    return args


def emit_ucsd_pascal(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    largs = _pascal_args(left)
    if largs:
        stmts.append('  WRITE(' + ', '.join(largs) + ');')
    stmts.append(f"  WRITE('{D}');")
    rargs = _pascal_args(right)
    if rargs:
        stmts.append('  WRITE(' + ', '.join(rargs) + ');')
    prog = 'PROGRAM Relay;\nBEGIN\n' + '\n'.join(stmts) + '\nEND.\n'
    res = Source(prog)
    res.raw = raw
    return res


def _voidptr_stream_items(s):
    items = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            buf.append(c)
            if len(buf) >= 65536:
                items.append('"' + ''.join(buf) + '"')
                buf = []
        else:
            if buf:
                items.append('"' + ''.join(buf) + '"')
                buf = []
            items.append(f'${o}')
    if buf:
        items.append('"' + ''.join(buf) + '"')
    return items


def emit_voidptr(raw):
    assert raw.count(D) == 1 and raw.isascii() and '\x00' not in raw
    left, right = raw.split(D)
    items = _voidptr_stream_items(left) + [f'"{D}"'] + _voidptr_stream_items(right) + ['$0']
    prog = (
        '#stream 16 ' + ' '.join(items) + ' #end\n'
        '$16 -> 12\n'
        '$0 -> 13\n'
        '$0 -> 14\n'
        '$0 -> 15\n'
        '_loop\n'
        '$12 -> 1\n'
        '$6 -> 0\n'
        '1 -> 4\n'
        "? 4 '_done\n"
        '_emit\n'
        '$4 -> 1\n'
        '$2 -> 0\n'
        '$1 -> 5\n'
        '_i0\n'
        '12 & 5 -> 7\n'
        '12 ^ 5 -> 12\n'
        '7 < $1 -> 5\n'
        "? 5 '_c0\n"
        "'_i0\n"
        '_c0\n'
        "? 12 '_inc1\n"
        "'_loop\n"
        '_inc1\n'
        '$1 -> 5\n'
        '_i1\n'
        '13 & 5 -> 7\n'
        '13 ^ 5 -> 13\n'
        '7 < $1 -> 5\n'
        "? 5 '_c1\n"
        "'_i1\n"
        '_c1\n'
        "? 13 '_inc2\n"
        "'_loop\n"
        '_inc2\n'
        '$1 -> 5\n'
        '_i2\n'
        '14 & 5 -> 7\n'
        '14 ^ 5 -> 14\n'
        '7 < $1 -> 5\n'
        "? 5 '_c2\n"
        "'_i2\n"
        '_c2\n'
        "? 14 '_inc3\n"
        "'_loop\n"
        '_inc3\n'
        '$1 -> 5\n'
        '_i3\n'
        '15 & 5 -> 7\n'
        '15 ^ 5 -> 15\n'
        '7 < $1 -> 5\n'
        "? 5 '_c3\n"
        "'_i3\n"
        '_c3\n'
        "'_loop\n"
        '_done\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'neura77058': ['Neura', 'Koyak 2026 statically typed neuron-circuit language (import, module:program.Entry, func, match, range) / QuickJS WASI'],
    'ucsdpascal77058': ['UCSD Pascal', '1977 UCSD p-System Pascal dialect (UNIT, INTERFACE, IMPLEMENTATION, USES, STRING, WRITE/EXIT) / QuickJS WASI'],
    'voidptr77058': ['VoidPtr', 'VoidPtr v1.2.0 byte-addressed bitwise/macro esolang (->, &, |, ^, <, >, !, ?, #def, #stream, syscalls) / QuickJS WASI'],
}

wrap = {
    'neura77058': emit_neura,
    'ucsdpascal77058': emit_ucsd_pascal,
    'voidptr77058': emit_voidptr,
}

tests = {
    'neura77058': [
        (
            'import Std.Io.Console as console;\n'
            'import Std.Program as program;\n\n'
            'let HelloWorld = module:program.Entry (\n'
            '  export override let main = func(args: string[]) -> program.ExitCode {\n'
            '    console.println("Hello, World!");\n'
            '    return program.ExitCode.Ok;\n'
            '  };\n'
            ');\n',
            'Hello, World!\n',
        ),
        (
            'import Std.Io.Console as console;\n'
            'import Std.Program as program;\n\n'
            'export const make_adder = func(offset: int) -> func(int) -> int {\n'
            '  return new func(value: int) -> int {\n'
            '    return value + offset;\n'
            '  };\n'
            '};\n\n'
            'let RangeDemo = module:program.Entry (\n'
            '  export override let main = func(args: string[]) -> program.ExitCode {\n'
            '    let add10 = make_adder(10);\n'
            '    let total = 0;\n'
            '    for (let v in 1 ..= 4) {\n'
            '      total += add10(v);\n'
            '    }\n'
            '    console.println($"total={total}");\n'
            '    return program.ExitCode.Ok;\n'
            '  };\n'
            ');\n',
            'total=50\n',
        ),
        (
            'import Std.Io.Console as console;\n'
            'import Std.Program as program;\n\n'
            'export const Status = enum (Ok, Fail);\n'
            'export const Point = record (x: int, y: int);\n\n'
            'let MatchDemo = module:program.Entry (\n'
            '  export override let main = func(args: string[]) -> program.ExitCode {\n'
            '    let p = Point(3, 4);\n'
            '    let st = Status.Ok;\n'
            '    let msg = match (st) {\n'
            '      Status.Ok => $"pt=({p.x},{p.y})",\n'
            '      Status.Fail => "err",\n'
            '    };\n'
            '    console.println(msg);\n'
            '    return program.ExitCode.Ok;\n'
            '  };\n'
            ');\n',
            'pt=(3,4)\n',
        ),
    ],
    'ucsdpascal77058': [
        (
            'PROGRAM StrDemo;\n'
            'VAR S, T: STRING[80];\n'
            'BEGIN\n'
            "  S := CONCAT('UCSD', '-', 'Pascal');\n"
            "  T := COPY(S, 6, 6);\n"
            "  WRITELN(T, ':', LENGTH(S), ':', POS('-', S));\n"
            'END.\n',
            'Pascal:11:5\n',
        ),
        (
            'UNIT MathUtil;\n'
            'INTERFACE\n'
            '  FUNCTION Fact(N: INTEGER): INTEGER;\n'
            'IMPLEMENTATION\n'
            '  FUNCTION Fact(N: INTEGER): INTEGER;\n'
            '  BEGIN\n'
            '    IF N <= 1 THEN Fact := 1\n'
            '    ELSE Fact := N * Fact(N - 1);\n'
            '  END;\n'
            'END.\n'
            'PROGRAM UseUnit;\n'
            'USES MathUtil;\n'
            'VAR I, ACC: INTEGER;\n'
            'BEGIN\n'
            '  ACC := 0;\n'
            '  FOR I := 1 TO 4 DO ACC := ACC + Fact(I);\n'
            '  WRITE(ACC);\n'
            'END.\n',
            '33',
        ),
        (
            'PROGRAM LoopAndExit;\n'
            'PROCEDURE Show(N: INTEGER);\n'
            'VAR K: INTEGER;\n'
            'BEGIN\n'
            '  K := 0;\n'
            '  REPEAT\n'
            '    K := K + 1;\n'
            '    IF K = 3 THEN EXIT(Show);\n'
            "    WRITE(K, ',');\n"
            '  UNTIL K > N;\n'
            'END;\n'
            'BEGIN\n'
            '  Show(5);\n'
            "  WRITE('done');\n"
            'END.\n',
            '1,2,done',
        ),
    ],
    'voidptr77058': [
        (
            '#def result 4 #end\n'
            '#def carry 5 #end\n'
            '#def byte_a 2 #end\n'
            '#def byte_b 3 #end\n'
            '$6 -> byte_a\n'
            '$7 -> byte_b\n'
            '_add_loop\n'
            "? byte_b '_end\n"
            'byte_a & byte_b -> carry\n'
            'byte_a ^ byte_b -> result\n'
            'carry < $1 -> byte_b\n'
            'result -> byte_a\n'
            "'_add_loop\n"
            '_end\n'
            '$result -> 1\n'
            '$1 -> 0\n',
            '13',
        ),
        (
            '#stream 10 "Hi!" $10 $0 #end\n'
            '#def counter 3 #end\n'
            '#def data 4 #end\n'
            '#def bit 5 #end\n'
            '#def tmp 6 #end\n'
            '$10 -> counter\n'
            '_loop\n'
            '[counter] -> data\n'
            "? data '_exit\n"
            '_print\n'
            '$data -> 1\n'
            '$2 -> 0\n'
            '$1 -> bit\n'
            '_add\n'
            'counter & bit -> tmp\n'
            'counter ^ bit -> counter\n'
            'tmp < $1 -> bit\n'
            "? bit '_done\n"
            "'_add\n"
            '_done\n'
            "'_loop\n"
            '_exit\n',
            'Hi!\n',
        ),
        (
            '$65 -> 2\n'
            '! 2 -> 3\n'
            '3 & $15 -> 4\n'
            '$4 -> 1\n'
            '$1 -> 0\n',
            '14',
        ),
    ],
}

bad = {
    'neura77058': [
        'import Std.Io.Console as console;\nimport Std.Program as program;\nlet Bad = module:program.Entry ( export override let main = func(args: string[]) -> program.ExitCode { let a = [1, 2]; console.println(a[5]); return program.ExitCode.Ok; }; );\n',
        'let MissingMain = module ();\n',
    ],
    'ucsdpascal77058': [
        'PROGRAM Bad;\nBEGIN\n  WRITE(MISSING_VAR);\nEND.\n',
        'PROGRAM Unclosed;\nBEGIN\n  WRITE(1)\n',
    ],
    'voidptr77058': [
        "'_missing_label\n",
        '$1 -> $2\n',
    ],
}

refs = {
    'neura77058': 'github.com/libneura/neura',
    'ucsdpascal77058': 'en.wikipedia.org/wiki/UCSD_Pascal',
    'voidptr77058': 'esolangs.org/wiki/VoidPtr',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp77058a_{k}.js'], tests[k], refs[k])

"""Wave 640 Lane 20 language stages (8 distinct languages from part20.csv)."""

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
            out.append(f'\\u{o:04x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_zoem(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '{':
            out.append('\\{')
        elif ch == '}':
            out.append('\\}')
        elif ch == '\r':
            out.append('\\x0d')
        elif o < 32 and ch not in ('\n', '\t'):
            out.append(f'\\x{o:02x}')
        elif o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_avail(s):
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
            out.append(f'\\({o:02x})')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_dq_hex(s):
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


def _al_expr(s):
    # Encode AL single-quoted literal chunks + Char(code) for control bytes < 32 (except newline/tab)
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            buf.append("''")
        elif o < 32 and ch not in ('\n', '\t'):
            if buf:
                parts.append("'" + ''.join(buf) + "'")
                buf = []
            parts.append(f'c{o}')
        else:
            buf.append(ch)
    if buf or not parts:
        parts.append("'" + ''.join(buf) + "'")
    return '+'.join(parts)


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


def emit_scala(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('print("' + _esc_dq(ch) + '")')
    stmts.append('print("' + D + '")')
    for ch in _chunk(right):
        stmts.append('print("' + _esc_dq(ch) + '")')
    text = 'object Main{def main(a:Array[String]):Unit={' + ';'.join(stmts) + '}}\n'
    return _make_source(raw, text, 'scala64020')


def emit_zoem(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('\\write{-}{txt}{' + _esc_zoem(ch) + '}')
    parts.append('\\write{-}{txt}{' + D + '}')
    for ch in _chunk(right):
        parts.append('\\write{-}{txt}{' + _esc_zoem(ch) + '}')
    return _make_source(raw, ''.join(parts) + '\n', 'zoem64020')


def emit_al(raw):
    left, right = raw.split(D)
    ctrls = sorted({ord(c) for c in left + right if ord(c) < 32 and c not in ('\n', '\t')})
    var_blk = ''
    init_blk = ''
    if ctrls:
        var_blk = 'var ' + ''.join(f'c{o}:Char;' for o in ctrls)
        init_blk = ''.join(f'c{o}:={o};' for o in ctrls)
    calls = []
    for ch in _chunk(left):
        calls.append("Message('%1'," + _al_expr(ch) + ');')
    calls.append("Message('%1','" + D + "');")
    for ch in _chunk(right):
        calls.append("Message('%1'," + _al_expr(ch) + ');')
    text = f'codeunit 50100 T{{trigger OnRun(){var_blk}begin {init_blk}' + ''.join(calls) + 'end;}\n'
    return _make_source(raw, text, 'al64020')


def emit_avail(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('Print: "' + _esc_avail(ch) + '";')
    stmts.append('Print: "' + D + '";')
    for ch in _chunk(right):
        stmts.append('Print: "' + _esc_avail(ch) + '";')
    text = 'Module "T" uses Avail entries "M" Body Method "M" is [' + ''.join(stmts) + '];\n'
    return _make_source(raw, text, 'avail64020')


def emit_hyperscript(raw):
    left, right = raw.split(D)
    cmds = []
    for ch in _chunk(left):
        cmds.append('put "' + _esc_dq_hex(ch) + '" into stdout')
    cmds.append('put "' + D + '" into stdout')
    for ch in _chunk(right):
        cmds.append('put "' + _esc_dq_hex(ch) + '" into stdout')
    text = 'init\n  ' + '\n  '.join(cmds) + '\nend\n'
    return _make_source(raw, text, 'hyperscript64020')


def emit_ussr(raw):
    left, right = raw.split(D)
    cmds = []
    for ch in _chunk(left):
        cmds.append('print(_): "' + _esc_dq_hex(ch) + '"\n')
    cmds.append('print(_): "' + D + '"\n')
    for ch in _chunk(right):
        cmds.append('print(_): "' + _esc_dq_hex(ch) + '"\n')
    return _make_source(raw, ''.join(cmds), 'ussr64020')


def emit_austral(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('print("' + _esc_dq_hex(ch) + '");')
    stmts.append('print("' + D + '");')
    for ch in _chunk(right):
        stmts.append('print("' + _esc_dq_hex(ch) + '");')
    stmts.append('return ExitSuccess();')
    text = 'module body T is function main():ExitCode is ' + ''.join(stmts) + 'end;end module body.\n'
    return _make_source(raw, text, 'austral64020')


def emit_caramel(raw):
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append('Io.format "~s" ["' + _esc_dq_hex(ch) + '"]')
    calls.append('Io.format "~s" ["' + D + '"]')
    for ch in _chunk(right):
        calls.append('Io.format "~s" ["' + _esc_dq_hex(ch) + '"]')
    text = 'let main _ = ' + '; '.join(calls) + '\n'
    return _make_source(raw, text, 'caramel64020')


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
    'scala64020': emit_scala,
    'zoem64020': emit_zoem,
    'al64020': emit_al,
    'avail64020': emit_avail,
    'hyperscript64020': emit_hyperscript,
    'ussr64020': emit_ussr,
    'austral64020': emit_austral,
    'caramel64020': emit_caramel,
}

SPECS = {
    'scala64020': (
        'Scala',
        'Scala 2/3 object/@main, case class, match, HOFs and string interpolation / CPython WASI',
        'https://www.scala-lang.org/',
        [
            (
                'case class Box(n: Int, tag: String)\n'
                '@main def run(): Unit =\n'
                '  val items = List(Box(3, "a"), Box(7, "b"))\n'
                '  val msg = items.head match {\n'
                '    case Box(v, t) if v > 2 => s"$t:${v * 2}"\n'
                '    case _ => "miss"\n'
                '  }\n'
                '  println(msg)\n',
                'a:6\n',
            ),
            (
                'object Calc extends App {\n'
                '  def fact(n: Int): Int = if (n <= 1) 1 else n * fact(n - 1)\n'
                '  val xs = (1 to 4).map(x => x * x).mkString(",")\n'
                '  println(s"${fact(5)}|$xs")\n'
                '}\n',
                '120|1,4,9,16\n',
            ),
            (
                'object Raw {\n'
                '  def main(args: Array[String]): Unit = {\n'
                '    val p = raw"C:\\dir\\file"\n'
                '    val q = """line1\nline2"""\n'
                '    print(p + "|" + q)\n'
                '  }\n'
                '}\n',
                'C:\\dir\\file|line1\nline2',
            ),
        ],
        [
            'object Bad extends App { val x = 1; x = 2 }',
            'object Bad2 extends App { val y = 9 match { case 1 => 2 } }',
        ],
    ),
    'zoem64020': (
        'Zoem',
        'Stijn van Dongen Zoem macro processor (\\def, \\set/\\setx, \\push/\\pop, \\let, \\while, \\write) / CPython WASI',
        'https://micans.org/zoem/',
        [
            (
                '\\: Zoem Fibonacci sequence\n'
                '\\def{fib#1}{\n'
                '  \\push{fibonacci}\n'
                '  \\set{a}{1}\\set{b}{1}\\set{c}{0}\n'
                '  \\while{\\let{\\\\a <= \\1}}{\n'
                '    \\setx{c}{\\a}\n'
                '    \\setx{a}{\\let{\\\\a + \\\\b}}\n'
                '    \\write{-}{txt}{\\c\\s}\n'
                '    \\setx{b}{\\c}\n'
                '  }\n'
                '  \\pop{fibonacci}\n'
                '}\n'
                '\\fib{10}\\write{-}{txt}{\\N}\n',
                '1 2 3 5 8 \n',
            ),
            (
                '\\set{x}{6}\\setx{y}{\\let{\\x * 7}}\n'
                '\\if{\\let{\\y == 42}}{\\write{-}{txt}{ok:\\y}}{\\write{-}{txt}{no}}\n',
                'ok:42',
            ),
            (
                '\\write{-}{txt}{a\\\\b\\{c\\}\\x21\\N}\n',
                'a\\b{c}!\n',
            ),
        ],
        [
            '\\unknownmacro{1}',
            '\\write{-}{txt}{unclosed',
        ],
    ),
    'al64020': (
        'AL',
        'Microsoft Dynamics 365 Business Central AL (codeunit, procedure, Label, TextBuilder, Message) / CPython WASI',
        'https://github.com/microsoft/AL',
        [
            (
                'codeunit 50100 Demo\n'
                '{\n'
                '    trigger OnRun()\n'
                '    var\n'
                "        CustomerName: Text[50];\n"
                "        Tpl: Label 'Customer: %1\\Bal: %2';\n"
                '    begin\n'
                "        CustomerName := 'Contoso';\n"
                '        Message(Tpl, CustomerName, 7 * 6);\n'
                '    end;\n'
                '}\n',
                'Customer: Contoso\nBal: 42',
            ),
            (
                'codeunit 50101 Loops\n'
                '{\n'
                '    procedure Fact(n: Integer): Integer\n'
                '    begin\n'
                '        if n <= 1 then\n'
                '            exit(1);\n'
                '        exit(n * Fact(n - 1));\n'
                '    end;\n'
                '    trigger OnRun()\n'
                '    var\n'
                '        tb: TextBuilder;\n'
                '    begin\n'
                "        tb.Append('f5=');\n"
                '        tb.AppendLine(Format(Fact(5)));\n'
                "        Message('%1', tb.ToText());\n"
                '    end;\n'
                '}\n',
                'f5=120\n',
            ),
            (
                'codeunit 50102 Quot\n'
                '{\n'
                '    trigger OnRun()\n'
                '    var\n'
                '        s: Text;\n'
                '        i: Integer;\n'
                '    begin\n'
                "        s := StrSubstNo('%2-%1', 'A', 'B');\n"
                '        for i := 1 to 3 do\n'
                "            Message('%1', s + ':' + Format(i) + ';');\n"
                '    end;\n'
                '}\n',
                'B-A:1;B-A:2;B-A:3;',
            ),
        ],
        [
            'codeunit 50100 Missing { }',
            "codeunit 50100 Bad { trigger OnRun() begin Message('%1', UndefinedVar); end; }",
        ],
    ),
    'avail64020': (
        'Avail',
        'Avail multi-method mixfix language (Module/entries/Body, Method_is_, Print:_) / CPython WASI',
        'https://www.availlang.org/',
        [
            (
                'Module "Mixfix"\n'
                'uses\n'
                '    Avail\n'
                'entries\n'
                '    "Main"\n'
                'Body\n'
                'Method "Double _" is [\n'
                '    n : integer |\n'
                '    n * 2\n'
                '];\n'
                'Method "Sum _ and _" is [\n'
                '    a : integer, b : integer |\n'
                '    a + b\n'
                '];\n'
                'Method "Main" is [\n'
                '    x := Sum (Double 10) and 22;\n'
                '    Print: "ans=" + x + "\\n";\n'
                '];\n',
                'ans=42\n',
            ),
            (
                'Module "Loop"\nuses Avail\nentries "Run"\nBody\n'
                'Method "Run" is [\n'
                '    i := 1;\n'
                '    acc := 0;\n'
                '    While [i < 5] do [\n'
                '        acc := acc + i;\n'
                '        i := i + 1;\n'
                '    ];\n'
                '    If acc = 10 then [ Print: "ten"; ] else [ Print: "other"; ];\n'
                '];\n',
                'ten',
            ),
            (
                'Module "Esc"\nuses Avail\nentries "Greet"\nBody\n'
                'Method "Greet" is [\n'
                '    Print: "hi \\"avail\\" \\(21)\\n";\n'
                '];\n',
                'hi "avail" !\n',
            ),
        ],
        [
            'Module "NoBody" uses Avail',
            'Module "Bad" uses Avail entries "Missing" Body Method "Other" is [ Print: "x"; ];',
        ],
    ),
    'hyperscript64020': (
        'Hyperscript',
        'bigskysoftware _hyperscript (init, def, on/trigger, set/put, repeat, log) / CPython WASI',
        'https://hyperscript.org/',
        [
            (
                'def square(n)\n'
                '  return n * n\n'
                'end\n'
                'init\n'
                '  set total to 0\n'
                '  repeat for x in [1, 2, 3, 4]\n'
                '    call square(x)\n'
                '    increment total by it\n'
                '  end\n'
                '  log "sum:", total\n'
                'end\n',
                'sum: 30\n',
            ),
            (
                'on greet\n'
                '  put "hello " at end of #msg\n'
                '  put "world" at end of #msg\n'
                'end\n'
                'init\n'
                '  trigger greet\n'
                "  put #msg's innerHTML into stdout\n"
                'end\n',
                'hello world',
            ),
            (
                'init\n'
                '  set lang to "_hs"\n'
                '  if lang is "_hs" then\n'
                '    put `ok:${lang.toUpperCase()}` into stdout\n'
                '  else\n'
                '    put "bad" into stdout\n'
                '  end\n'
                'end\n',
                'ok:_HS',
            ),
        ],
        [
            'init\n  log "unclosed"\n',
            'init\n  log missingVar\nend\n',
        ],
    ),
    'ussr64020': (
        'USSR',
        'Unified Shell Script REPL command-oriented language (cmd(ret): args, {}, if/elif/else, while, procs) / CPython WASI',
        'https://rosettacode.org/wiki/Category:USSR',
        [
            (
                'gcd(out): a b [\n'
                '  if(_): {b != 0} [\n'
                '    gcd(c): b {a % b}\n'
                '    return(_): c\n'
                '  ]\n'
                '  return(_): a\n'
                ']\n'
                'gcd(ans): 48 18\n'
                'println(_): "gcd=" ans\n',
                'gcd=6\n',
            ),
            (
                'set(i): 0\n'
                'set(s): "abcdef"\n'
                'while(_): {i < 3} [\n'
                '  slice(ch): s {i * 2} 1\n'
                '  print(_): ch\n'
                '  set(i): {i + 1}\n'
                ']\n',
                'ace',
            ),
            (
                'set(a): 150\n'
                'if(_): {a > 200} [\n'
                '  print(_): "high"\n'
                ']\n'
                'elif(_): {a > 100} [\n'
                '  print(_): "mid"\n'
                ']\n'
                'else(_): [\n'
                '  print(_): "low"\n'
                ']\n',
                'mid',
            ),
        ],
        [
            'bad_syntax_no_parens',
            'set(x): {1 / 0}',
        ],
    ),
    'austral64020': (
        'Austral',
        'Fernando Borretti Austral linear-type systems language (module body, record/union, ! linearity, borrow, case) / CPython WASI',
        'https://austral-lang.org/',
        [
            (
                'module body LinearDemo is\n'
                '    record Handle: Linear is\n'
                '        id: Int32;\n'
                '    end;\n'
                '    function closeHandle(h: Handle!): Int32 is\n'
                '        borrow h as r in\n'
                '            print("closed:");\n'
                '        end;\n'
                '        let dummy: Handle! := h;\n'
                '        -- Consume by returning numeric id via field\n'
                '        return dummy.id;\n'
                '    end;\n'
                '    function main(): ExitCode is\n'
                '        let f: Handle! := Handle(7);\n'
                '        let code: Int32 := closeHandle(f);\n'
                '        printLn(code);\n'
                '        return ExitSuccess();\n'
                '    end;\n'
                'end module body.\n',
                'closed:7\n',
            ),
            (
                'module body Unions is\n'
                '    union Box: Free is\n'
                '        case Empty;\n'
                '        case Full is val: Int32;\n'
                '    end;\n'
                '    function main(): ExitCode is\n'
                '        let b: Box := Full(21);\n'
                '        case b of\n'
                '            when Empty do\n'
                '                print("empty");\n'
                '            when Full(val as x) do\n'
                '                printLn(x * 2);\n'
                '        end case;\n'
                '        return ExitSuccess();\n'
                '    end;\n'
                'end module body.\n',
                '42\n',
            ),
            (
                'module body Loops is\n'
                '    function main(): ExitCode is\n'
                '        for i from 1 to 4 do\n'
                '            if i % 2 = 0 then\n'
                '                print("E");\n'
                '            else\n'
                '                print("O");\n'
                '            end if;\n'
                '        end for;\n'
                '        return ExitSuccess();\n'
                '    end;\n'
                'end module body.\n',
                'OEOE',
            ),
        ],
        [
            # Linear double-use (use-after-consume)
            'module body Leak is\n'
            '    record R: Linear is x: Int32; end;\n'
            '    function sink(r: R!): ExitCode is return r.x; end;\n'
            '    function main(): ExitCode is\n'
            '        let r: R! := R(1);\n'
            '        sink(r);\n'
            '        sink(r);\n'
            '        return ExitSuccess();\n'
            '    end;\n'
            'end module body.\n',
            # Unconsumed linear variable leak
            'module body Drop is\n'
            '    record R: Linear is x: Int32; end;\n'
            '    function main(): ExitCode is\n'
            '        let r: R! := R(1);\n'
            '        return ExitSuccess();\n'
            '    end;\n'
            'end module body.\n',
        ],
    ),
    'caramel64020': (
        'Caramel',
        'AbstractMachinesLab Caramel OCaml-to-BEAM language (let rec, ADTs, match, |>, Io.format) / CPython WASI',
        'https://caramel.run/',
        [
            (
                'type expr = Num of int | Add of expr * expr\n'
                'let rec eval e =\n'
                '  match e with\n'
                '  | Num n -> n\n'
                '  | Add (a, b) -> eval a + eval b\n'
                'let main _ =\n'
                '  let v = eval (Add (Num 19, Num 23)) in\n'
                '  Io.format "val=~d~n" [v]\n',
                'val=42\n',
            ),
            (
                'let main _ =\n'
                '  let xs = [1; 2; 3; 4] in\n'
                '  let ys = xs |> Lists.map (fun x -> x * 10) in\n'
                '  let total = ys |> Lists.foldl (fun x acc -> x + acc) 0 in\n'
                '  Io.format "~s:~d" ["sum"; total]\n',
                'sum:100',
            ),
            (
                'let main _ =\n'
                '  let rec fact n = if n <= 1 then 1 else n * fact (n - 1) in\n'
                '  print_endline ("5!=" ^ string_of_int (fact 5))\n',
                '5!=120\n',
            ),
        ],
        [
            'let main _ = unknown_ident 1',
            'let main _ = match 5 with | 1 -> 10',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64020a.py', k], tests, ref)

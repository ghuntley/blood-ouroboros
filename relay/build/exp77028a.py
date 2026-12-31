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


def _escape_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\a': out.append('\\a')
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


def _make_source(raw, prog):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    res = Source(prog)
    assert res.isascii() and res.count(D) == 1
    res.raw = raw
    return res


def emit_shnap(raw):
    left, right = raw.split(D)
    prog = (
        f'print("{_escape_dq(left)}")\n'
        f'print("{D}")\n'
        f'print("{_escape_dq(right)}")\n'
    )
    return _make_source(raw, prog)


def emit_sisal(raw):
    left, right = raw.split(D)
    prog = (
        'define main\n'
        'type string = array[character];\n'
        'function main(returns string)\n'
        f'  "{_escape_dq(left)}" || "{D}" || "{_escape_dq(right)}"\n'
        'end function\n'
    )
    return _make_source(raw, prog)


def emit_gnue(raw):
    left, right = raw.split(D)
    prog = (
        '#include <stdio.h>\n'
        'persistent dbint gnue_ok = 1;\n'
        'int main() {\n'
        f'  fputs("{_escape_dq(left)}", stdout);\n'
        f'  fputs("{D}", stdout);\n'
        f'  fputs("{_escape_dq(right)}", stdout);\n'
        '  return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog)


def emit_pith(raw):
    left, right = raw.split(D)
    lines = [
        f"stdout.write('{_escape_py_str(left)}')",
        f"stdout.write('{D}')",
    ]
    if right.endswith('\n'):
        lines.append(f"print '{_escape_py_str(right[:-1])}'")
    else:
        lines.append(f"stdout.write('{_escape_py_str(right)}')")
    return _make_source(raw, '\n'.join(lines) + '\n')


def emit_colascript(raw):
    left, right = raw.split(D)
    prog = (
        'process.stdout'
        f'..write("{_escape_dq(left)}")'
        f'..write("{D}")'
        f'..write("{_escape_dq(right)}");\n'
    )
    return _make_source(raw, prog)


def _df_expr_parts(s):
    if not s:
        return ['""']
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o == 127:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'(Character({o}))')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_dataflex(raw):
    left, right = raw.split(D)
    l_args = ' '.join(_df_expr_parts(left))
    r_args = ' '.join(_df_expr_parts(right))
    prog = (
        'Procedure Main\n'
        f'    Show {l_args}\n'
        f'    Show "{D}"\n'
        f'    Show {r_args}\n'
        'End_Procedure\n'
        'Main\n'
    )
    return _make_source(raw, prog)


labels = {
    'shnap77028': ['Shnap', 'Dynamically typed classless expression-oriented scripting language ($fn return:{}, for..in, range, println) / Python WASI'],
    'sisal77028': ['Sisal', 'Single-assignment functional dataflow language (define/function, let..in, for..returns array/sum, array_fill, ||) / Python WASI'],
    'gnue77028': ['GNU E', 'EXODUS persistent C++ extension (dbint/dbchar/dbstruct/dbclass, persistent storage, methods, fputs/printf) / Python WASI'],
    'pith77028': ['Pith', 'Gabriel Sroka Python-syntax-to-JS scripting language (def, indentation blocks, print, for..in range) / Python WASI'],
    'colascript77028': ['ColaScript', 'TrigenSoftware compile-to-JS language (func, =>, .. cascade operator, var, process.stdout) / Python WASI'],
    'dataflex77028': ['Dataflex', 'DataFlex 4GL business language (Procedure/Function, Move..To, Show/Showln, If..Begin..End, For..From..To..Loop) / Python WASI'],
}

wrap = {
    'shnap77028': emit_shnap,
    'sisal77028': emit_sisal,
    'gnue77028': emit_gnue,
    'pith77028': emit_pith,
    'colascript77028': emit_colascript,
    'dataflex77028': emit_dataflex,
}

tests = {
    'shnap77028': [
        (
            'println("Hello, World!")\n',
            'Hello, World!\n',
        ),
        (
            'sum_div = $n return: {\n'
            '    s = 0\n'
            '    for d : 1..n\n'
            '        if n % d < 1\n'
            '            s += d\n'
            '    s\n'
            '}\n'
            'println(sum_div(12))\n',
            '28\n',
        ),
        (
            'for c : \'A\'..\'D\'\n'
            '    print("" + c + (c + 1) + " ")\n',
            'A66 B67 C68 D69 ',
        ),
    ],
    'sisal77028': [
        (
            'define main\n'
            'type string = array[character];\n'
            'function main(returns string)\n'
            '  "Hello world!"\n'
            'end function\n',
            'Hello world!',
        ),
        (
            'define main\n'
            'function sq_sum(n: integer returns integer)\n'
            '  for i in 1, n\n'
            '    sq := i * i;\n'
            '  returns value of sum sq\n'
            '  end for\n'
            'end function\n'
            'function main(returns integer)\n'
            '  let a := sq_sum(4); b := sq_sum(3) in a + b end let\n'
            'end function\n',
            '44',
        ),
        (
            'define main\n'
            'function main(returns array[integer])\n'
            '  let\n'
            '    base := array_fill(1, 4, 5);\n'
            '    upd := base[2: 99];\n'
            '  in\n'
            '    upd || array[1: 7, 8]\n'
            '  end let\n'
            'end function\n',
            '[5, 99, 5, 5, 7, 8]',
        ),
    ],
    'gnue77028': [
        (
            '#include <stdio.h>\n'
            'dbclass Counter {\n'
            '  dbint val;\n'
            'public:\n'
            '  void init(dbint v) { val = v; }\n'
            '  dbint add(dbint d) { val += d; return val; }\n'
            '};\n'
            'persistent Counter g_cnt;\n'
            'int main() {\n'
            '  g_cnt.init(10);\n'
            '  printf("sum=%d\\n", g_cnt.add(32));\n'
            '  return 0;\n'
            '}\n',
            'sum=42\n',
        ),
        (
            '#include <stdio.h>\n'
            'dbstruct Pair { dbint a; dbint b; };\n'
            'int main() {\n'
            '  Pair p;\n'
            '  p.a = 3;\n'
            '  p.b = 7;\n'
            '  for (int i = 0; i < 3; i++) {\n'
            '    p.a += p.b;\n'
            '  }\n'
            '  printf("%d,%d", p.a, p.b);\n'
            '  return 0;\n'
            '}\n',
            '24,7',
        ),
        (
            '#include <stdio.h>\n'
            'int main() {\n'
            '  fputs("Hello " "GNU E!", stdout);\n'
            '  return 0;\n'
            '}\n',
            'Hello GNU E!',
        ),
    ],
    'pith77028': [
        (
            "print 'Hello, World!'\n",
            'Hello, World!\n',
        ),
        (
            'def fib(n)\n'
            '    if n <= 1\n'
            '        return n\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            'out = []\n'
            'for i in range(7)\n'
            '    out.push(fib(i))\n'
            "print out.join('-')\n",
            '0-1-1-2-3-5-8\n',
        ),
        (
            'async def greet(who)\n'
            '    msg = "hi " + who\n'
            '    return msg\n'
            's = greet("pith")\n'
            'stdout.write(s + "!")\n',
            'hi pith!',
        ),
    ],
    'colascript77028': [
        (
            'console.log("Hello from ColaScript!");\n',
            'Hello from ColaScript!\n',
        ),
        (
            'var box = { a: 1, b: 2 };\n'
            'func bump(o, d) { o.a += d; }\n'
            'var acc = { x: 10, add: (n) => { acc.x += n; } };\n'
            'acc..add(5)..add(7);\n'
            'bump(box, acc.x);\n'
            'process.stdout..write("a=" + box.a)..write(",x=" + acc.x);\n',
            'a=23,x=22',
        ),
        (
            'var nums = [1, 2, 3, 4, 5];\n'
            'var evens = nums.filter(x => x % 2 == 0).map(x => x * 10);\n'
            'console.log(evens.join(":"));\n',
            '20:40\n',
        ),
    ],
    'dataflex77028': [
        (
            'Use AllConstants.pkg\n'
            'Procedure Main\n'
            '    Showln "Hello World!"\n'
            'End_Procedure\n'
            'Main\n',
            'Hello World!\n',
        ),
        (
            'Function AddNums Global Integer iA Integer iB Returns Integer\n'
            '    Integer iRes\n'
            '    Move (iA + iB) To iRes\n'
            '    Function_Return iRes\n'
            'End_Function\n'
            'Integer iSum\n'
            'Get AddNums 15 27 To iSum\n'
            'If (iSum = 42) Begin\n'
            '    Show "ok:" iSum\n'
            'End\n'
            'Else Begin\n'
            '    Show "bad"\n'
            'End\n',
            'ok:42',
        ),
        (
            'Procedure LoopDemo Integer iN\n'
            '    Integer i\n'
            '    For i From 1 To iN\n'
            '        Show i\n'
            '        If (i < iN) Show ","\n'
            '    Loop\n'
            'End_Procedure\n'
            'Send LoopDemo 4\n',
            '1,2,3,4',
        ),
    ],
}

bad = {
    'shnap77028': 'println("unterminated\n',
    'sisal77028': 'define main\nfunction main(returns integer)\n  let x := 1; x := 2 in x end let\nend function\n',
    'gnue77028': 'dbclass Bad { int non_db_field; };\nint main() { return 0; }\n',
    'pith77028': 'def f()\nprint 1\n',
    'colascript77028': 'var x = [1, 2;\n',
    'dataflex77028': 'Procedure Main\n    Move 5 To undeclared_var\nEnd_Procedure\nMain\n',
}


def register(reg):
    refs = {
        'shnap77028': 'tio.run/#shnap',
        'sisal77028': 'rosettacode.org/wiki/Category:Sisal',
        'gnue77028': 'pldb.io/concepts/gnu-e.html',
        'pith77028': 'pldb.io/concepts/pith.html',
        'colascript77028': 'pldb.io/concepts/colascript.html',
        'dataflex77028': 'pldb.io/concepts/dataflex.html',
    }
    for k, ref in refs.items():
        reg(k, 'python', ['-B', '/tools/exp77028a.py', k], tests[k], ref)

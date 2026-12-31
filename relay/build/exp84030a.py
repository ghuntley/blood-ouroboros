D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(ch)
    return ''.join(out)


def emit_ashes(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    code = (
        'import Ashes.IO as io\n\n'
        f'io.write("{_escape_c_double(raw)}")\n'
    )
    return _make_source(raw, code, 'ashes84030')


def emit_slice(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('slice wrapper requires trailing LF')
    parts = [f'puts "{_escape_c_double(line)}"\n' for line in raw[:-1].split('\n')]
    return _make_source(raw, ''.join(parts), 'slice84030')


def _sts_encode_chunk(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch in ('\\', '"', '\n', '\r', '\t', '$') or o < 32 or o == 127:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf.clear()
            parts.append(f'(asc {o})')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_sts(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _sts_encode_chunk(left)
    parts.append(f'"{D}"')
    parts.extend(_sts_encode_chunk(right))
    code = 'stdout-write ' + ' '.join(parts) + '\n'
    return _make_source(raw, code, 'sts84030')


def emit_moyu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    code = (
        'import io;\n'
        f'io.print("{_escape_c_double(raw)}");\n'
    )
    return _make_source(raw, code, 'moyu84030')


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
    'ashes84030': emit_ashes,
    'slice84030': emit_slice,
    'sts84030': emit_sts,
    'moyu84030': emit_moyu,
}

# --- Positive & negative test suites ---

_ASHES_ADT_REC = (
    "import Ashes.IO as io\n"
    "import Ashes.Collection.List as list\n"
    "import Ashes.Text as text\n"
    "import Ashes.Number.Math as math\n\n"
    "type Drink =\n"
    "    | Espresso\n"
    "    | Latte\n"
    "    | Drip\n\n"
    "type Line =\n"
    "    | drink: Drink\n"
    "    | qty: Int\n\n"
    "capability Priced(a) =\n"
    "    | cost : a -> Float\n\n"
    "provide Priced(Drink) =\n"
    "    | cost =\n"
    "        given (d) ->\n"
    "            match d with\n"
    "                | Espresso -> 2.50\n"
    "                | Latte -> 3.00\n"
    "                | Drip -> 1.50\n\n"
    "let add a b = a + b\n"
    "let lineCount line =\n"
    "    match line with\n"
    "        | Line { qty = qty } -> qty\n\n"
    "let recursive priceAll lines acc =\n"
    "    match lines with\n"
    "        | [] -> acc\n"
    "        | Line { drink = drink, qty = qty } :: rest -> priceAll rest (Priced.cost(drink) * math.toFloat(qty) + acc)\n\n"
    "let count lines =\n"
    "    lines\n"
    "    |> list.map lineCount\n"
    "    |> list.foldLeft add 0\n\n"
    "let order = [\n"
    "    Line(drink = Espresso, qty = 2),\n"
    "    Line(drink = Latte, qty = 1),\n"
    "    Line(drink = Drip, qty = 3)\n"
    "]\n\n"
    "io.print(\"Price: \" + text.formatFloat(priceAll order 0.0)(2) + \", Count: \" + text.fromInt(count order))\n"
)

_ASHES_PIPE_RESULT = (
    "import Ashes.Core.Result as result\n"
    "import Ashes.Text as text\n"
    "import Ashes.IO as io\n\n"
    "\"42\"\n"
    "|> text.parseInt\n"
    "|> result.map(given (n) -> n + 1)\n"
    "|> result.default(0)\n"
    "|> io.print\n"
)

_ASHES_CAP_HANDLE = (
    "capability Clock =\n"
    "    | now : Unit -> Int\n\n"
    "capability Log =\n"
    "    | log : Str -> Unit\n\n"
    "let stamped msg =\n"
    "    let _ = Log.log(msg)\n"
    "    in Clock.now(Unit)\n\n"
    "let res =\n"
    "    handle stamped(\"checkout\") with\n"
    "        | Clock.now(_) -> resume(1720000000)\n"
    "        | Log.log(m) ->\n"
    "            let _ = Ashes.IO.writeLine(\"[log] \" + m)\n"
    "            in resume(Unit)\n"
    "        | return(r) -> r\n\n"
    "Ashes.IO.print(res)\n"
)

_SLICE_MULTI_FN = (
    "fn favorite_bread(\"white\"):\n"
    "    puts \"A bland basic choice\"\n"
    "end\n\n"
    "fn favorite_bread(\"rye\"):\n"
    "    puts \"A good bread for a tuna melt\"\n"
    "end\n\n"
    "fn favorite_bread(_):\n"
    "    puts \"Really? That's your favorite?\"\n"
    "end\n\n"
    "favorite_bread \"rye\"\n"
    "favorite_bread(\"sourdough\")\n"
)

_SLICE_PAT_PIN = (
    "let awesome: bool = True\n"
    "let [1, 2, | tl] = [1, 2, 3, 4]\n"
    "let {\"language\": lang, \"is_awesome\": ^awesome} = {\"language\": \"Slice\", \"is_awesome\": True}\n"
    "let arr = [/10, 20, 30/]\n"
    "puts (lang + \":\" + string_of_int(arr[1] + len(tl)))\n"
)

_SLICE_PIPE_REC = (
    "fn fact(0) -> int:\n"
    "    1\n"
    "end\n\n"
    "fn fact(n: int) -> int:\n"
    "    if n <= 1:\n"
    "        return 1\n"
    "    else:\n"
    "        return n * fact(n - 1)\n"
    "    end\n"
    "end\n\n"
    "let base: int = \"5\" -> int_of_string\n"
    "puts (string_of_int(fact(base)))\n"
)

_STS_LOOP = (
    "global i 0\n"
    "global sum 0\n"
    "loop(< $i 6) {\n"
    "    += sum $i\n"
    "    ++ $i\n"
    "}\n"
    "print total $sum\n"
)

_STS_FN_COND = (
    "function classify (n) {\n"
    "    if (< $n 0) {\n"
    "        pass neg\n"
    "    }\n"
    "    elseif (== $n 0) {\n"
    "        pass zero\n"
    "    }\n"
    "    else {\n"
    "        pass pos\n"
    "    }\n"
    "}\n"
    "print (call $classify -3) (call $classify 0) (call $classify 7)\n"
)

_STS_ARRAY_STR = (
    "global xs (array 10 20 30)\n"
    "insert $xs 1 15\n"
    "remove $xs 3\n"
    "stdout-write (get $xs 1) \":\" (sizeof $xs) \":\" (asc 65) \"\\n\"\n"
)

_MOYU_BASIC = (
    "import io;\n\n"
    "let a : i32 = 10;\n"
    "fn add(x : i32, y : i32) : i32 { return x + y; }\n"
    "io.println(add(a, 2));\n\n"
    "let s : string = \"hello\";\n"
    "io.println(s.size());\n"
)

_MOYU_STRUCT_METHOD = (
    "import io;\n\n"
    "struct Rect {\n"
    "    w : i32,\n"
    "    h : i32\n"
    "}\n\n"
    "@method\n"
    "fn area(self : Rect) : i32 {\n"
    "    return self.w * self.h;\n"
    "}\n\n"
    "let r = Rect { w: 6, h: 7 };\n"
    "io.println(r.area());\n"
)

_MOYU_CTRL_COLL = (
    "import io;\n\n"
    "let nums : list = [1, 2, 3];\n"
    "nums.push(4);\n"
    "let acc : i32 = 0;\n"
    "for n in nums {\n"
    "    switch n {\n"
    "        case 2:\n"
    "            acc = acc + 20;\n"
    "            break;\n"
    "        default:\n"
    "            acc = acc + n;\n"
    "    }\n"
    "}\n"
    "let m : map = {\"sum\": acc};\n"
    "if (m.contains(\"sum\") && nums.size() == 4) {\n"
    "    io.println(m.get(\"sum\"));\n"
    "}\n"
)

SPECS = {
    'ashes84030': (
        'Ashes',
        'Pure functional ML-family language with ADTs, match, pipelines, and capabilities / CPython WASI',
        'https://github.com/MattiasHognas/Ashes',
        [
            (_ASHES_ADT_REC, 'Price: 12.50, Count: 6\n'),
            (_ASHES_PIPE_RESULT, '43\n'),
            (_ASHES_CAP_HANDLE, '[log] checkout\n1720000000\n'),
            (emit_ashes('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'if 0 then 1 else 2\n',
            'import Ashes.IO as io\nio.print(unknown_name)\n',
            'import Ashes.IO as io\nio.print(10 / 0)\n',
        ],
    ),
    'slice84030': (
        'slice',
        'Hybrid functional/imperative scripting language with typed let, pattern matching, pipes, and puts / CPython WASI',
        'https://github.com/brettkolodny/slice',
        [
            (_SLICE_MULTI_FN, "A good bread for a tuna melt\nReally? That's your favorite?\n"),
            (_SLICE_PAT_PIN, 'Slice:22\n'),
            (_SLICE_PIPE_REC, '120\n'),
            (emit_slice('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'let x: string = "hi"\nx = True\n',
            'let awesome: bool = True\nlet {"ok": ^awesome} = {"ok": False}\n',
            'puts (10 / 0)\n',
        ],
    ),
    'sts84030': (
        'SimpleTinyScript',
        'Prefix scripting language with global/local/const, function/pass/call, loop, and stdout-write / CPython WASI',
        'https://github.com/zeroxthreef/SimpleTinyScript',
        [
            (_STS_LOOP, 'total 15\n'),
            (_STS_FN_COND, 'neg zero pos\n'),
            (_STS_ARRAY_STR, '15:3:A\n'),
            (emit_sts('a"b\\c$d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c$d\nZ\n'),
        ],
        [
            'global c 10\nconst c\nset c 20\n',
            'print $missing_var\n',
            'print (/ 5 0)\n',
        ],
    ),
    'moyu84030': (
        'MoYu-lang',
        'Statically type-checked scripting language with let, fn, switch, loops, struct/@method, and io / CPython WASI',
        'https://github.com/Breamit/MoYu-lang',
        [
            (_MOYU_BASIC, '12\n5\n'),
            (_MOYU_STRUCT_METHOD, '42\n'),
            (_MOYU_CTRL_COLL, '28\n'),
            (emit_moyu('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'import io;\nlet x : i32 = "wrong";\n',
            'io.println("missing import");\n',
            'import io;\nio.println(10 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84030a.py', k], tests, ref)

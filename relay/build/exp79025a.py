"""Builder module for Wave 790 Lane 25 (exp79025): Paraphrase, Spectator, Qwertz, Beforge, Streamix."""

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


def _escape_c_str(s):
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


def emit_paraphrase(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '( "%s" , "' + _escape_c_str(left) + D + _escape_c_str(right) + '" , ) printf\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_spectator(raw):
    assert raw.count(D) == 1 and raw.isascii()
    assert raw.endswith('\n'), 'Spectator Trace always emits a trailing newline'
    left, right = raw.split(D)
    prog = 'Trace("' + _escape_c_str(left) + D + _escape_c_str(right[:-1]) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_qwertz(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_str(left) + D + _escape_c_str(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def _bef_push(b):
    if b <= 9:
        return str(b)
    if b <= 81:
        q, r = divmod(b, 9)
        return f'{q}9*' + (f'{r}+' if r else '')
    if b <= 162:
        rem = b - 81
        return '99*' + (_bef_push(rem) + '+' if rem else '')
    rem = b - 162
    return '99*2*' + (_bef_push(rem) + '+' if rem else '')


def _bef_emit_bytes(s):
    return ''.join(_bef_push(ord(c)) + ',' for c in s)


def emit_beforge(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    left_code = _bef_emit_bytes(left)
    right_code = _bef_emit_bytes(right)
    b_col = len(left_code) + 2
    row0 = 'S' + left_code + '0v'
    row1 = ' ' * b_col + '>:3g:v'
    row2 = ' ' * b_col + '^+1 ,_$$' + right_code + '@'
    row3 = D
    prog = f'{row0}\n{row1}\n{row2}\n{row3}\n'
    res = Source(prog)
    res.raw = raw
    return res


def _streamix_emit_seg(seg):
    if '"' not in seg:
        return f'o"{seg}"' if seg else ''
    # Emit '"' (ASCII 34 = 6^2 - 2) via cell 1 -> FIFO queue -> cell 0 (stdout)
    q_quote = 'nziiiiiiisddqpa'.replace('iiiiiii', 'iiiiii')  # 6*6 - 2 = 34
    parts = seg.split('"')
    out = []
    for idx, p in enumerate(parts):
        if p:
            out.append(f'o"{p}"')
        if idx + 1 < len(parts):
            out.append(q_quote)
    return ''.join(out)


def emit_streamix(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    q_quote = 'nziiiiiisddqpa'  # cell1=0 -> +6 -> ^2(36) -> -2(34) -> queue -> cell0 -> raw byte
    parts = []
    if '"' not in left:
        parts.append(f'o"{left}{D}')
    else:
        lp = left.split('"')
        for p in lp[:-1]:
            if p:
                parts.append(f'o"{p}"')
            parts.append(q_quote)
        parts.append(f'o"{lp[-1]}{D}')

    if '"' not in right:
        parts.append(f'{right}"')
    else:
        rp = right.split('"')
        parts.append(f'{rp[0]}"')
        for p in rp[1:]:
            parts.append(q_quote)
            if p:
                parts.append(f'o"{p}"')
    prog = ''.join(parts)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'paraphrase79025': [
        'Paraphrase',
        'Multi-core Forth-like concatenative language (`name : ... ;`, switch/case/dispatch, for+/step/next, pipes, {{ }} printf) / QuickJS WASI',
    ],
    'spectator79025': [
        'Spectator',
        'Go-hosted scripting language (`let`, `-->` concat, f-strings, lists/maps, `loop`/`each`/`match`, closures, `try/catch`, `Trace`) / QuickJS WASI',
    ],
    'qwertz79025': [
        'Qwertz',
        'Multilingual EN/RO/DE/RU imperative language (`print`/`afiseaza`/`drucke`, `YOLO`, string `*`, colon `for`, `do-while`, `fun`) / QuickJS WASI',
    ],
    'beforge79025': [
        'Beforge',
        '2D Befunge + Brainfuck hybrid (`S` mode toggle, `g`/`p` grid, BF tape/loops, signal `s`/`x`/`z`, `J`/`V`/`n`/`I`/`G` ops) / QuickJS WASI',
    ],
    'streamix79025': [
        'Streamix',
        'Stream & FIFO-queue 16-bit-cell Brainfuck derivative (`i`/`d`/`s`/`z`, `p`/`n`, `b`/`e`, `o"..."`, `q`/`u`/`a`/`x`/`r`/`l`) / QuickJS WASI',
    ],
}

wrap = {
    'paraphrase79025': emit_paraphrase,
    'spectator79025': emit_spectator,
    'qwertz79025': emit_qwertz,
    'beforge79025': emit_beforge,
    'streamix79025': emit_streamix,
}

tests = {
    'paraphrase79025': [
        (
            '`prime? :\n'
            '    switch\n'
            '        case 1 == -> false\n'
            '        case 2 == -> true\n'
            '        case 2 % 0? -> false\n'
            '        default ->> dup sqrt ceil >int 1+ 3 swap\n'
            '                    for+\n'
            '                        dup i % 0? if drop false return then 2 step\n'
            '                    next\n'
            '                    drop true\n'
            '    dispatch\n'
            ';\n'
            'reset-pipes\n'
            '[ 2 20 for+ i >pipe next ]>>\n'
            '>>[[ while-pipe dup prime? if >pipe else drop then repeat ]]>\n'
            '() while-pipe @append repeat { < } sort\n'
            '( "n=%d (%d..%d)\\n" {{ @size }}, {{ @car }}, {{ last }}, ) printf\n',
            'n=8 (2..19)\n',
        ),
        (
            '`fact : dup 1 <= if drop 1 else dup 1- fact * then ;\n'
            '( "fact(6)=%d\\n" {{ 6 fact }}, ) printf\n',
            'fact(6)=720\n',
        ),
        (
            '// comment test\n'
            '/* block comment */\n'
            '( "%s:%d" , "ok" , {{ 10 20 + }} , ) printf\n',
            'ok:30',
        ),
    ],
    'spectator79025': [
        (
            '## Functions, recursion, lists, and f-strings\n'
            'func fib(n) {\n'
            '  if n <= 1 { return n }\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'nums = []\n'
            'loop 7 {\n'
            '  nums = append(nums, fib(_i))\n'
            '}\n'
            'let label = "fib"\n'
            'Trace(f"{label}=" --> join(nums, ","))\n',
            'fib=0,1,1,2,3,5,8\n',
        ),
        (
            '## Maps, each, match, and closures\n'
            'info = {"host": "alpha", "port": 443}\n'
            'info.proto = "https"\n'
            'double = func(x) { return x * 2 }\n'
            'match info.proto {\n'
            '  "http"  => { Trace("plain") }\n'
            '  "https" => { Trace(info.host --> ":" --> str(double(info.port))) }\n'
            '  _       => { Trace("other") }\n'
            '}\n',
            'alpha:886\n',
        ),
        (
            '## Try/catch and string helpers\n'
            'try {\n'
            '  throw("boom")\n'
            '} catch err {\n'
            '  Trace(upper(rot13("uryyb")) --> ":" --> err)\n'
            '}\n',
            'HELLO:boom\n',
        ),
    ],
    'qwertz79025': [
        (
            'fun sum(a, b) {\n'
            '  a = a + 4\n'
            '  fancyPrint(a, b, "\\n")\n'
            '  return a + b\n'
            '}\n'
            'a = 1\n'
            'print sum(a, 2)\n'
            'print "\\n"\n'
            'print a + YOLO\n',
            '5.0 2.0 \n7.0\n43.0',
        ),
        (
            '/* Multilingual keywords and loops */\n'
            's = "yo" * 3\n'
            'falls (10 > 20) || (5 != 6) {\n'
            '  afișează s + "\\n"\n'
            '} иначе {\n'
            '  drücke "no"\n'
            '}\n'
            'for (i = 0 : i < 10 : i = i + 2) {\n'
            '  print i\n'
            '  if i == 4\n'
            '    стопэ\n'
            '  print ","\n'
            '}\n',
            'yoyoyo\n0.0,2.0,4.0',
        ),
        (
            'arr = [1, "ok", 2 + 3]\n'
            'arr[0] = arr[0] + 10\n'
            'print arr\n',
            '[11.0, ok, 5.0]',
        ),
    ],
    'beforge79025': [
        (
            'S"!dlroW olleH">:#,_@',
            'Hello World!',
        ),
        (
            '2s000000000+65xz.',
            'A',
        ),
        (
            '++++++[>++++++++++<-]>+++++.@',
            'A',
        ),
        (
            'S55+J.39*7+V.4n.@',
            '141',
        ),
    ],
    'streamix79025': [
        (
            'o"Hello, Streamix!"',
            'Hello, Streamix!',
        ),
        (
            'nziiiiiisddqpa nziiiqpr o":" nziissqpx o":" nziiiiqpl',
            '"3:10:0100',
        ),
        (
            'nziiiiiiiisiiiiiiiiqpa nziiiiibdniiiiiiipe nqpr',
            'H35',
        ),
    ],
}

bad = {
    'paraphrase79025': '( "unterminated',
    'spectator79025': 'if true { Trace("missing brace")',
    'qwertz79025': 'print undefined_var',
    'beforge79025': '[unclosed bf bracket',
    'streamix79025': 'b unmatched_bracket',
}


def register(reg):
    meta = {
        'paraphrase79025': 'https://github.com/iigura/Paraphrase',
        'spectator79025': 'https://github.com/CzaxStudio/Spectator',
        'qwertz79025': 'https://github.com/viorelyo/Qwertz',
        'beforge79025': 'https://esolangs.org/wiki/Beforge',
        'streamix79025': 'https://esolangs.org/wiki/Streamix',
    }
    for k, ref in meta.items():
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79025a_{k}.js'],
            tests[k],
            ref,
        )

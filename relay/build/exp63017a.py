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


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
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


def emit_slog(raw):
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append("write('" + _esc_sq(ch) + "')")
    calls.append("write('" + D + "')")
    for ch in _chunk(right):
        calls.append("write('" + _esc_sq(ch) + "')")
    return _make_source(raw, ':- (' + ', '.join(calls) + ').\n', 'slog63017')


def _emit_sqs_half(text, out):
    n = len(text)
    i = 0
    while i < n:
        o = ord(text[i])
        if 32 <= o <= 126:
            j = i
            while j < n and 32 <= ord(text[j]) <= 126:
                j += 1
            for ch in _chunk(text[i:j], 32768):
                out.append('hint "' + ch.replace('"', '""') + '"\n')
            i = j
        else:
            j = i
            while j < n and not (32 <= ord(text[j]) <= 126):
                j += 1
            for ch in _chunk(text[i:j], 4096):
                codes = ','.join(str(ord(c)) for c in ch)
                out.append(f'hint toString [{codes}]\n')
            i = j


def emit_sqs(raw):
    left, right = raw.split(D)
    out = []
    _emit_sqs_half(left, out)
    out.append('hint "' + D + '"\n')
    _emit_sqs_half(right, out)
    out.append('exit\n')
    return _make_source(raw, ''.join(out), 'sqs63017')


def emit_xul(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        lit = _esc_dq(ch).replace(']]>', ']]\\x3e')
        stmts.append('dump("' + lit + '");')
    stmts.append('dump("' + D + '");')
    for ch in _chunk(right):
        lit = _esc_dq(ch).replace(']]>', ']]\\x3e')
        stmts.append('dump("' + lit + '");')
    text = (
        '<?xml version="1.0"?>\n'
        '<window xmlns="http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul">\n'
        '<script><![CDATA[\n'
        + '\n'.join(stmts)
        + '\n]]></script>\n</window>\n'
    )
    return _make_source(raw, text, 'xul63017')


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
    'slog63017': emit_slog,
    'sqs63017': emit_sqs,
    'xul63017': emit_xul,
}


SPECS = {
    'slog63017': (
        'SLOG',
        'Fribourg 1985 equational logic programming language via clausal superposition & innermost narrowing / CPython WASI',
        'https://dblp.org/rec/conf/slp/Fribourg85',
        [
            (
                '% Peano arithmetic via oriented equations (->) and narrowing\n'
                'add(0, Y) -> Y.\n'
                'add(s(X), Y) -> s(add(X, Y)).\n'
                'mul(0, _) -> 0.\n'
                'mul(s(X), Y) -> add(Y, mul(X, Y)).\n'
                '?- (mul(s(s(0)), s(s(s(0)))) = P,\n'
                '    add(X, s(s(0))) = s(s(s(s(s(0))))),\n'
                '    write(P), write(\':\'), writeln(X)).\n',
                's(s(s(s(s(s(0)))))):s(s(s(0)))\n',
            ),
            (
                '% Conditional rewrite clauses (LHS -> RHS :- Cond)\n'
                'abs_diff(X, Y) -> Z :- X >= Y, Z is X - Y.\n'
                'abs_diff(X, Y) -> Z :- X < Y, Z is Y - X.\n'
                'fact(0) -> 1.\n'
                'fact(N) -> R :- N > 0, N1 is N - 1, fact(N1) = F, R is N * F.\n'
                '?- (fact(5) = F, abs_diff(3, 10) = D, write(F), write(\',\'), writeln(D)).\n',
                '120,7\n',
            ),
            (
                '% Equational list append/reverse rules\n'
                'app([], Y) -> Y.\n'
                'app([H|T], Y) -> [H|app(T, Y)].\n'
                'rev([]) -> [].\n'
                'rev([H|T]) -> app(rev(T), [H]).\n'
                '?- (rev([a, b, c]) = R, writeln(R)).\n',
                '[c,b,a]\n',
            ),
            (
                emit_slog("a'b\"c\\d\ne\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\"c\\d\ne\nZ",
            ),
        ],
        'bad_rule(X) -> (\n',
    ),
    'sqs63017': (
        'status-quo-script',
        'Bohemia Interactive OFP/Arma Status Quo Script (SQS) with #labels, goto, ? conditionals, ~delay, @wait, arrays / CPython WASI',
        'https://community.bistudio.com/wiki/SQS_syntax',
        [
            (
                '; Fibonacci sequence using #label, ? conditional, ~delay, goto\n'
                '_a = 0\n'
                '_b = 1\n'
                '_n = 10\n'
                '#loop\n'
                '? (_n <= 0) : goto "done"\n'
                '_next = _a + _b\n'
                '_a = _b\n'
                '_b = _next\n'
                '_n = _n - 1\n'
                '~0.01\n'
                'goto "loop"\n'
                '#done\n'
                'diag_log format ["fib=%1", _a]\n'
                'exit\n'
                'diag_log "unreachable"\n',
                'fib=55\n',
            ),
            (
                '; Array traversal, select, count, set\n'
                '_nums = [3, 7, 2, 9, 4]\n'
                '_nums set [2, 11]\n'
                '_sum = 0\n'
                '_best = 0\n'
                '_i = 0\n'
                '#scan\n'
                '? (_i >= count _nums) : goto "finish"\n'
                '_v = _nums select _i\n'
                '_sum = _sum + _v\n'
                '? (_v > _best) : _best = _v\n'
                '_i = _i + 1\n'
                'goto "scan"\n'
                '#finish\n'
                'hint format ["sum=%1 max=%2", _sum, _best]\n'
                'exit\n',
                'sum=34 max=11',
            ),
            (
                '; Wait guard @cond, toString, boolean logic\n'
                '_ready = true\n'
                '_locked = false\n'
                '@ (_ready && !(_locked))\n'
                '_tag = toString [83, 81, 83]\n'
                'diag_log (_tag + ":ok")\n'
                'exit\n',
                'SQS:ok\n',
            ),
            (
                emit_sqs('a"b\'c\\d\ne\t__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\tZ',
            ),
        ],
        'goto "missing_label"\n',
    ),
    'xul63017': (
        'XUL',
        'Mozilla XML User Interface Language with DOM widgets, oncommand dispatch, and CDATA JavaScript / CPython WASI',
        'https://en.wikipedia.org/wiki/XUL',
        [
            (
                '<?xml version="1.0"?>\n'
                '<window id="main" xmlns="http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul">\n'
                '  <vbox>\n'
                '    <label id="status" value="init"/>\n'
                '    <textbox id="inp" value="21"/>\n'
                '    <button id="go" label="Double" oncommand="compute()"/>\n'
                '  </vbox>\n'
                '  <script><![CDATA[\n'
                '    function compute() {\n'
                '      var inp = document.getElementById("inp");\n'
                '      var st = document.getElementById("status");\n'
                '      var n = parseInt(inp.value, 10);\n'
                '      st.setAttribute("value", String(n * 2));\n'
                '    }\n'
                '    document.getElementById("go").click();\n'
                '    dump(document.getElementById("status").getAttribute("value") + "\\n");\n'
                '  ]]></script>\n'
                '</window>\n',
                '42\n',
            ),
            (
                '<?xml version="1.0"?>\n'
                '<dialog id="listdlg" xmlns="http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul">\n'
                '  <listbox id="items">\n'
                '    <listitem label="alpha" value="10"/>\n'
                '    <listitem label="beta" value="15"/>\n'
                '    <listitem label="gamma" value="20"/>\n'
                '  </listbox>\n'
                '  <hbox id="outbox"/>\n'
                '  <script><![CDATA[\n'
                '    var items = document.getElementsByTagName("listitem");\n'
                '    var labels = [];\n'
                '    var total = 0;\n'
                '    for (var i = 0; i < items.length; i++) {\n'
                '      labels.push(items[i].getAttribute("label"));\n'
                '      total += parseInt(items[i].value, 10);\n'
                '    }\n'
                '    var desc = document.createElement("description");\n'
                '    desc.textContent = labels.join("+") + "=" + total;\n'
                '    document.getElementById("outbox").appendChild(desc);\n'
                '    dump(document.getElementsByTagName("description")[0].textContent + "\\n");\n'
                '  ]]></script>\n'
                '</dialog>\n',
                'alpha+beta+gamma=45\n',
            ),
            (
                '<?xml version="1.0"?>\n'
                '<window xmlns="http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul">\n'
                '  <checkbox id="chk" label="Flag" checked="false"/>\n'
                '  <script><![CDATA[\n'
                '    function gcd(a, b) { return b === 0 ? a : gcd(b, a % b); }\n'
                '    function fact(n) { var r = 1; while (n > 1) { r *= n; n--; } return r; }\n'
                '    var c = document.getElementById("chk");\n'
                '    c.setAttribute("checked", "true");\n'
                '    dump(c.getAttribute("checked") + ":" + gcd(48, 18) + ":" + fact(6) + "\\n");\n'
                '  ]]></script>\n'
                '</window>\n',
                'true:6:720\n',
            ),
            (
                emit_xul('a"b\'c\\d]]>\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d]]>\ne\nZ',
            ),
        ],
        '<html><body><script>dump("bad")</script></body></html>\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp63017a.py', k], tests, ref)

"""Builder module for Wave 660 Lane 20 (exp66020): 7 distinct languages."""

import json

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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _esc_json_inner(s):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and s.isprintable()
    ):
        return s
    return json.dumps(s, ensure_ascii=True)[1:-1]


def _esc_jsonurl(s):
    if (
        '%' not in s
        and "'" not in s
        and all(32 <= ord(c) <= 126 for c in s)
    ):
        return s
    out = []
    for ch in s:
        o = ord(ch)
        if ch in ("%", "'") or o < 32 or o >= 127:
            out.append(f'%{o:02X}')
        else:
            out.append(ch)
    return ''.join(out)


def _pas_expr_parts(s):
    args = []
    i = 0
    n = len(s)
    while i < n:
        start = i
        while i < n and 32 <= ord(s[i]) <= 126 and (i - start) < 32768:
            i += 1
        if i > start:
            args.append("'" + s[start:i].replace("'", "''") + "'")
        while i < n and not (32 <= ord(s[i]) <= 126):
            args.append(f'chr({ord(s[i])})')
            i += 1
    return args


def _esc_xml(s):
    if (
        '&' not in s
        and '<' not in s
        and '>' not in s
        and '\r' not in s
        and all((32 <= ord(c) <= 126) or c in '\n\t' for c in s)
    ):
        return s
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '&':
            out.append('&amp;')
        elif ch == '<':
            out.append('&lt;')
        elif ch == '>':
            out.append('&gt;')
        elif ch == '\r':
            out.append('&#13;')
        elif o < 32 and ch not in ('\n', '\t') or o >= 127:
            out.append(f'&#{o};')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_rtf(s):
    if (
        '\\' not in s
        and '{' not in s
        and '}' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and s.isprintable()
    ):
        return s
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '{':
            out.append('\\{')
        elif ch == '}':
            out.append('\\}')
        elif o < 32 or o >= 127:
            out.append(f"\\'{o:02x}")
        else:
            out.append(ch)
    return ''.join(out)


def _asm_db_args(s):
    if '"' not in s and all(32 <= ord(c) <= 126 for c in s):
        return ['"' + s + '"']
    items = []
    i = 0
    n = len(s)
    while i < n:
        start = i
        while i < n and 32 <= ord(s[i]) <= 126 and s[i] != '"' and (i - start) < 32768:
            i += 1
        if i > start:
            items.append('"' + s[start:i] + '"')
        while i < n and (s[i] == '"' or not (32 <= ord(s[i]) <= 126)):
            items.append(str(ord(s[i])))
            i += 1
    return items


def emit_mathjson(raw):
    left, right = raw.split(D, 1)
    text = '{"str":"' + _esc_json_inner(left) + D + _esc_json_inner(right) + '"}'
    return _make_source(raw, text, 'mathjson66020')


def emit_jsonurl(raw):
    left, right = raw.split(D, 1)
    text = "'" + _esc_jsonurl(left) + D + _esc_jsonurl(right) + "'"
    return _make_source(raw, text, 'jsonurl66020')


def emit_pascalr(raw):
    left, right = raw.split(D, 1)
    lines = ['program relay;', 'begin']
    for a in _pas_expr_parts(left):
        lines.append(f'  write({a});')
    lines.append(f"  write('{D}');")
    for a in _pas_expr_parts(right):
        lines.append(f'  write({a});')
    lines.append('end.')
    return _make_source(raw, '\n'.join(lines) + '\n', 'pascalr66020')


def emit_ssml(raw):
    left, right = raw.split(D, 1)
    text = (
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">'
        + _esc_xml(left)
        + D
        + _esc_xml(right)
        + '</speak>'
    )
    return _make_source(raw, text, 'ssml66020')


def emit_rtf(raw):
    left, right = raw.split(D, 1)
    text = '{\\rtf1\\ansi ' + _esc_rtf(left) + D + _esc_rtf(right) + '}'
    return _make_source(raw, text, 'rtf66020')


def emit_ofx(raw):
    left, right = raw.split(D, 1)
    text = (
        '<?xml version="1.0" encoding="US-ASCII"?>'
        '<?OFX OFXHEADER="200" VERSION="220" SECURITY="NONE" OLDFILEUID="NONE" NEWFILEUID="NONE"?>'
        '<OFX><SIGNONMSGSRSV1><SONRS><STATUS><CODE>0</CODE><SEVERITY>INFO</SEVERITY>'
        '<MESSAGE>'
        + _esc_xml(left)
        + D
        + _esc_xml(right)
        + '</MESSAGE></STATUS><DTSERVER>20260101</DTSERVER><LANGUAGE>ENG</LANGUAGE>'
        '</SONRS></SIGNONMSGSRSV1></OFX>'
    )
    return _make_source(raw, text, 'ofx66020')


def emit_mmx(raw):
    left, right = raw.split(D, 1)
    data_lines = ['section .data']
    syms = []
    idx = 0
    for c in _chunk(left, 65536):
        args = _asm_db_args(c)
        data_lines.append(f'  c{idx} db {", ".join(args)}')
        data_lines.append(f'  l{idx} equ $ - c{idx}')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1
    data_lines.append(f'  ctbl db "{D}"')
    data_lines.append('  ltbl equ $ - ctbl')
    syms.append(('ctbl', 'ltbl'))
    for c in _chunk(right, 65536):
        args = _asm_db_args(c)
        data_lines.append(f'  c{idx} db {", ".join(args)}')
        data_lines.append(f'  l{idx} equ $ - c{idx}')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1

    text_lines = ['section .text', '  global _start', '_start:']
    for cs, ls in syms:
        text_lines.append('  mov eax, 4')
        text_lines.append('  mov ebx, 1')
        text_lines.append(f'  mov ecx, {cs}')
        text_lines.append(f'  mov edx, {ls}')
        text_lines.append('  int 0x80')
    text_lines.append('  mov eax, 1')
    text_lines.append('  xor ebx, ebx')
    text_lines.append('  int 0x80')
    return _make_source(raw, '\n'.join(data_lines + text_lines) + '\n', 'mmx66020')


wrap = {
    'mathjson66020': emit_mathjson,
    'jsonurl66020': emit_jsonurl,
    'pascalr66020': emit_pascalr,
    'ssml66020': emit_ssml,
    'rtf66020': emit_rtf,
    'ofx66020': emit_ofx,
    'mmx66020': emit_mmx,
}


def _pick_marker(s, base):
    m = base
    while m in s:
        m = '_' + m + '_'
    return m


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    m = _pick_marker(s, '__JS_EXP66020__')
    return (
        'const d = '
        + json.dumps(D)
        + ';\nstd.out.puts('
        + json.dumps(s.replace(D, m))
        + '.split('
        + json.dumps(m)
        + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    m = _pick_marker(s, '__PY_EXP66020__')
    return (
        'd = '
        + json.dumps(D)
        + '\nprint('
        + json.dumps(s.replace(D, m))
        + '.replace('
        + json.dumps(m)
        + ", d), end='')\n"
    )


SPECS = {
    'mathjson66020': (
        'MathJSON',
        'CortexJS MathJSON symbolic/numeric JSON expression language (Block, Function, Apply, Sum, Limits, Map, StringJoin) / CPython WASI',
        'https://github.com/cortex-js/compute-engine',
        [
            (
                '["Sum", ["Power", "i", 2], ["Limits", "i", 1, 5]]',
                '55',
            ),
            (
                '["Block", '
                '["Assign", "fact", ["Function", '
                '["If", ["LessEqual", "n", 1], 1, '
                '["Multiply", "n", ["Apply", "fact", ["List", ["Subtract", "n", 1]]]]], "n"]], '
                '["Apply", "fact", ["List", 6]]]',
                '720',
            ),
            (
                '["StringJoin", '
                '{"str": "pi="}, ["String", ["Round", ["Multiply", "Pi", 100]]], '
                '{"str": ";"}, '
                '["String", ["Map", ["Function", ["Add", "x", 10], "x"], ["Range", 1, 3]]]]',
                'pi=314;[11, 12, 13]',
            ),
            (
                emit_mathjson('a"b\\c\nd\n' + D).replace(D, 'MJ'),
                'a"b\\c\nd\nMJ',
            ),
        ],
        [
            '["Add", 1,',
            '["Divide", 1, 0]',
            '{"badkey": 42}',
        ],
    ),
    'jsonurl66020': (
        'json->url',
        'JSON->URL (jsonurl.org) URL-safe JSON serialization language (composites (), keyed objects, percent-encoding) / CPython WASI',
        'https://github.com/jsonurl/jsonurl-js',
        [
            (
                "(user:(name:'Ada%20Lovelace',scores:(10,20,30),active:true,meta:null,empty:()))",
                '{"user":{"name":"Ada Lovelace","scores":[10,20,30],"active":true,"meta":null,"empty":{}}}',
            ),
            (
                '(hello+world,42,-3.5,false,(nested:ok))',
                '["hello world",42,-3.5,false,{"nested":"ok"}]',
            ),
            (
                "(a:(k%3A1:'v%271',flag:true),b:(1,2,3))",
                '{"a":{"k:1":"v\'1","flag":true},"b":[1,2,3]}',
            ),
            (
                emit_jsonurl("a'b%c\nd\n" + D).replace(D, 'JU'),
                "a'b%c\nd\nJU",
            ),
        ],
        [
            '(a:1,2)',
            '(unclosed:1',
            "'bad%ZZescape'",
        ],
    ),
    'pascalr66020': (
        'Pascal/R',
        'Joachim Schmidt 1977 ACM TODS relational database Pascal (relation <key>, :+, :-, :&, [each..in..:], some/all) / CPython WASI',
        'https://dl.acm.org/doi/10.1145/320557.320568',
        [
            (
                'program dept;\n'
                'type\n'
                '  emp = record id: integer; name: string; pay: integer; end;\n'
                '  emprel = relation <id> of emp;\n'
                'var\n'
                '  staff, hi: emprel;\n'
                '  e: emp;\n'
                'begin\n'
                "  staff := [emp(2, 'Bob', 40), emp(1, 'Ada', 90), emp(3, 'Cy', 75)];\n"
                '  hi := [each e in staff : e.pay >= 75];\n'
                "  write('n=', card(hi), ':');\n"
                '  for each e in hi do write(e.name, \',\');\n'
                'end.\n',
                'n=2:Ada,Cy,',
            ),
            (
                'program algebra;\n'
                'type\n'
                '  item = record k: integer; v: integer; end;\n'
                '  irel = relation <k> of item;\n'
                'var\n'
                '  a, b, u, d, n: irel;\n'
                '  x: item;\n'
                'begin\n'
                '  a := [item(1, 10), item(2, 20)];\n'
                '  b := [item(2, 20), item(3, 30)];\n'
                '  u := a :+ b;\n'
                '  d := u :- [item(2, 20)];\n'
                '  n := a :& b;\n'
                '  write(card(u), \':\', card(d), \':\', card(n), \':\');\n'
                '  write(some x in u (x.v = 30), \':\', all x in n (x.v = 20));\n'
                'end.\n',
                '3:2:1:TRUE:TRUE',
            ),
            (
                'program recfn;\n'
                'function fib(n: integer): integer;\n'
                'begin\n'
                '  if n <= 1 then fib := n else fib := fib(n - 1) + fib(n - 2);\n'
                'end;\n'
                'var i: integer;\n'
                'begin\n'
                '  for i := 5 to 7 do write(fib(i), \' \');\n'
                'end.\n',
                '5 8 13 ',
            ),
            (
                emit_pascalr("a'b\nc\t" + D).replace(D, 'PR'),
                "a'b\nc\tPR",
            ),
        ],
        [
            'program dupkey;\ntype r = record k: integer; v: integer; end;\nvar rel: relation <k> of r;\nbegin\n  rel := [r(1, 10), r(1, 20)];\nend.\n',
            'program bad; begin write(missing_var); end.',
            'program syntax; begin if 1 then end.',
        ],
    ),
    'ssml66020': (
        'Speech Synthesis Markup Language',
        'W3C SSML 1.0/1.1 XML speech synthesis markup (<speak>, <sub>, <say-as>, <break>, <emphasis>, <prosody>) / CPython WASI',
        'https://www.w3.org/TR/speech-synthesis11/',
        [
            (
                '<speak version="1.0" xml:lang="en-US">'
                '<sub alias="World Wide Web Consortium">W3C</sub> published '
                '<say-as interpret-as="characters">SSML</say-as> '
                '<say-as interpret-as="cardinal">101</say-as>'
                '<break time="250ms"/>'
                '</speak>',
                'World Wide Web Consortium published S S M L one hundred one[pause:250ms]',
            ),
            (
                '<speak>'
                'Call <say-as interpret-as="digits">409</say-as> on the '
                '<say-as interpret-as="ordinal">21</say-as> floor '
                '<emphasis level="strong">now</emphasis>!'
                '</speak>',
                'Call four zero nine on the twenty-first floor *now*!',
            ),
            (
                '<speak>'
                '<voice name="Aria"><prosody rate="fast">Hello</prosody></voice>'
                '<break strength="strong"/>'
                '<phoneme alphabet="x-sampa" ph="baI">bye</phoneme>'
                '</speak>',
                'Hello[pause:strong]bye[/baI/]',
            ),
            (
                emit_ssml('a<b&c>d\n' + D).replace(D, 'SS'),
                'a<b&c>d\nSS',
            ),
        ],
        [
            '<div/>',
            '<speak><break strength="bogus"/></speak>',
            '<speak><emphasis level="extreme">hi</emphasis></speak>',
        ],
    ),
    'rtf66020': (
        'RTF',
        'Microsoft Rich Text Format (RTF 1.x) stateful group parser, destination filter, hex & \\uN/\\ucN decoder / CPython WASI',
        'https://pldb.io/concepts/rtf.html',
        [
            (
                '{\\rtf1\\ansi\\deff0'
                '{\\fonttbl{\\f0 Courier;}}'
                '{\\*\\generator Demo;}'
                '{\\b Hello}\\tab {\\i World}\\par}',
                'Hello\tWorld\n',
            ),
            (
                '{\\rtf1\\ansi\\uc1 '
                '\\u65?\\u66? '
                '{\\uc2 \\u67??}'
                '\\u68?}',
                'AB CD',
            ),
            (
                '{\\rtf1\\ansi '
                "\\lquote A\\'26B\\rquote \\emdash \\{x\\}\\par}",
                "'A&B'--{x}\n",
            ),
            (
                emit_rtf('a\\b{c}d\n\t' + D).replace(D, 'RF'),
                'a\\b{c}d\n\tRF',
            ),
        ],
        [
            '{\\notrtf hello}',
            '{\\rtf1\\ansi {unclosed}',
            "{\\rtf1\\ansi \\'ZZ}",
        ],
    ),
    'ofx66020': (
        'Open Financial Exchange',
        'OFX 1.x SGML & 2.x XML financial statement parser & ledger analyzer (OFXHEADER, STMTTRN, LEDGERBAL) / CPython WASI',
        'https://pldb.io/concepts/ofx.html',
        [
            (
                'OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\n\n'
                '<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS>'
                '<CURDEF>USD'
                '<BANKACCTFROM><BANKID>111<ACCTID>4201<ACCTTYPE>CHECKING</BANKACCTFROM>'
                '<BANKTRANLIST>'
                '<STMTTRN><TRNTYPE>CREDIT<TRNAMT>1000.00<NAME>Payroll</STMTTRN>'
                '<STMTTRN><TRNTYPE>DEBIT<TRNAMT>-42.50<NAME>Coffee</STMTTRN>'
                '<STMTTRN><TRNTYPE>DEBIT<TRNAMT>-100.00<NAME>Rent</STMTTRN>'
                '</BANKTRANLIST>'
                '<LEDGERBAL><BALAMT>857.50</LEDGERBAL>'
                '</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>',
                'CUR=USD ACCT=4201 TX=3 CREDITS=1000.00 DEBITS=-142.50 NET=857.50 LEDGER=857.50\n',
            ),
            (
                '<?xml version="1.0" encoding="US-ASCII"?>'
                '<?OFX OFXHEADER="200" VERSION="220" SECURITY="NONE"?>'
                '<OFX><CREDITCARDMSGSRSV1><CCSTMTTRNRS><CCSTMTRS>'
                '<CURDEF>EUR</CURDEF>'
                '<CCACCTFROM><ACCTID>9900</ACCTID></CCACCTFROM>'
                '<BANKTRANLIST>'
                '<STMTTRN><TRNTYPE>DEBIT</TRNTYPE><TRNAMT>-19.25</TRNAMT></STMTTRN>'
                '<STMTTRN><TRNTYPE>CREDIT</TRNTYPE><TRNAMT>50.00</TRNAMT></STMTTRN>'
                '</BANKTRANLIST>'
                '<LEDGERBAL><BALAMT>30.75</BALAMT></LEDGERBAL>'
                '</CCSTMTRS></CCSTMTTRNRS></CREDITCARDMSGSRSV1></OFX>',
                'CUR=EUR ACCT=9900 TX=2 CREDITS=50.00 DEBITS=-19.25 NET=30.75 LEDGER=30.75\n',
            ),
            (
                'OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\n\n'
                '<OFX><SIGNONMSGSRSV1><SONRS><STATUS>'
                '<CODE>0<SEVERITY>INFO<MESSAGE>Ready'
                '</STATUS></SONRS></SIGNONMSGSRSV1></OFX>',
                'Ready',
            ),
            (
                emit_ofx('a<b&c>d\n' + D).replace(D, 'OX'),
                'a<b&c>d\nOX',
            ),
        ],
        [
            'OFXHEADER:100\nDATA:OFXSGML\n\n<BAD></BAD>',
            'OFXHEADER:100\n\n<OFX><SIGNONMSGSRSV1><SONRS></OFX>',
            'OFXHEADER:100\n\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS><BANKTRANLIST><STMTTRN><TRNAMT>nan_bad</STMTTRN></BANKTRANLIST></STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>',
        ],
    ),
    'mmx66020': (
        'MMX instruction set',
        'Intel IA-32 MMX 64-bit SIMD assembly ISA (MM0-MM7, PADDB/PADDUSB/PMADDWD/PCMPEQB/PACKUSWB/EMMS, Linux int 0x80) / CPython WASI',
        'https://pldb.io/concepts/mmx.html',
        [
            (
                'section .data\n'
                '  a db 200, 100, 50, 10, 60, 70, 80, 90\n'
                '  b db 100, 50, 220, 5, 5, 5, 5, 5\n'
                'section .bss\n'
                '  outbuf resb 2\n'
                'section .text\n'
                '  global _start\n'
                '_start:\n'
                '  movq mm0, [a]\n'
                '  movq mm1, [b]\n'
                '  paddusb mm0, mm1\n'
                '  movd eax, mm0\n'
                '  ; byte 0 = sat(200+100)=255, byte 1 = 150 -> check low byte\n'
                '  and eax, 255\n'
                '  cmp eax, 255\n'
                '  jne fail\n'
                '  emms\n'
                '  mov byte [outbuf], 79\n'
                '  mov byte [outbuf + 1], 75\n'
                '  jmp print\n'
                'fail:\n'
                '  mov byte [outbuf], 78\n'
                '  mov byte [outbuf + 1], 79\n'
                'print:\n'
                '  mov eax, 4\n'
                '  mov ebx, 1\n'
                '  mov ecx, outbuf\n'
                '  mov edx, 2\n'
                '  int 0x80\n'
                '  mov eax, 1\n'
                '  xor ebx, ebx\n'
                '  int 0x80\n',
                'OK',
            ),
            (
                'section .data\n'
                '  w1 dw 2, 3, 4, 5\n'
                '  w2 dw 10, 20, 5, 2\n'
                'section .bss\n'
                '  digits resb 2\n'
                'section .text\n'
                '  global _start\n'
                '_start:\n'
                '  movq mm0, [w1]\n'
                '  movq mm1, [w2]\n'
                '  pmaddwd mm0, mm1\n'
                '  ; low dword = 2*10 + 3*20 = 80\n'
                '  movd eax, mm0\n'
                '  emms\n'
                '  add eax, 0\n'
                '  cmp eax, 80\n'
                '  jne bad\n'
                '  mov byte [digits], 56\n'
                '  mov byte [digits + 1], 48\n'
                '  mov eax, 4\n'
                '  mov ebx, 1\n'
                '  mov ecx, digits\n'
                '  mov edx, 2\n'
                '  int 0x80\n'
                'bad:\n'
                '  mov eax, 1\n'
                '  xor ebx, ebx\n'
                '  int 0x80\n',
                '80',
            ),
            (
                'section .data\n'
                '  msg db "mmx!"\n'
                '  len equ $ - msg\n'
                '  mask dq 0xDFDFDFDFDFDFDFDF\n'
                'section .text\n'
                '  global _start\n'
                '_start:\n'
                '  movq mm0, [msg]\n'
                '  movq mm1, [mask]\n'
                '  pand mm0, mm1\n'
                '  movq [msg], mm0\n'
                '  emms\n'
                '  mov byte [msg + 3], 33\n'
                '  mov eax, 4\n'
                '  mov ebx, 1\n'
                '  mov ecx, msg\n'
                '  mov edx, len\n'
                '  int 0x80\n'
                '  mov eax, 1\n'
                '  xor ebx, ebx\n'
                '  int 0x80\n',
                'MMX!',
            ),
            (
                emit_mmx('a"b\'c\nd\n' + D).replace(D, 'MX'),
                'a"b\'c\nd\nMX',
            ),
        ],
        [
            'section .text\n  global _start\n_start:\n  pmagick mm0, mm1\n',
            'section .text\n  global _start\n_start:\n  paddb eax, ebx\n',
            'section .text\n  global _start\n_start:\n  jmp nowhere\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp66020a.py', k], tests, ref)

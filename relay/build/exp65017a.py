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


def _esc_xml(s):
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
            out.append('&#x0d;')
        elif o < 32 and ch not in ('\n', '\t'):
            out.append(f'&#x{o:02x};')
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


def emit_nasal(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('printf("%s", "' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'nasal65017')


def emit_lfe(raw):
    left, right = raw.split(D)
    parts = ['(defmodule wrap (export (main 0)))\n(defun main ()\n']
    for ch in _chunk(left):
        parts.append('  (io:format "~s" (list "' + _esc_dq(ch) + '"))\n')
    parts.append('  (io:format "~s" (list "' + D + '"))\n')
    for ch in _chunk(right):
        parts.append('  (io:format "~s" (list "' + _esc_dq(ch) + '"))\n')
    parts.append('  \'ok)\n')
    return _make_source(raw, ''.join(parts), 'lfe65017')


def emit_hla(raw):
    left, right = raw.split(D)
    parts = ['program Wrap;\nbegin Wrap;\n']
    for ch in _chunk(left):
        parts.append('  stdout.put( "' + _esc_dq(ch) + '" );\n')
    parts.append('  stdout.put( "' + D + '" );\n')
    for ch in _chunk(right):
        parts.append('  stdout.put( "' + _esc_dq(ch) + '" );\n')
    parts.append('end Wrap;\n')
    return _make_source(raw, ''.join(parts), 'hla65017')


def emit_forklang(raw):
    left, right = raw.split(D)
    parts = ['func main()\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '")\n')
    parts.append('  print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '")\n')
    parts.append('/func\n')
    return _make_source(raw, ''.join(parts), 'forklang65017')


def emit_swallow(raw):
    left, right = raw.split(D)
    parts = ['def main() -> int:\n']
    for ch in _chunk(left):
        parts.append('    printf("%s", "' + _esc_dq(ch) + '")\n')
    parts.append('    printf("%s", "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('    printf("%s", "' + _esc_dq(ch) + '")\n')
    parts.append('    return 0\n')
    return _make_source(raw, ''.join(parts), 'swallow65017')


def emit_hakaru(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('putStr("' + _esc_dq(ch) + '");\n')
    parts.append('putStr("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('putStr("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'hakaru65017')


def emit_opencomal(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'opencomal65017')


def emit_bml(raw):
    left, right = raw.split(D)
    parts = ['<bml id="w"><speech id="s0"><text>']
    parts.append(_esc_xml(left))
    parts.append(D)
    parts.append(_esc_xml(right))
    parts.append('</text></speech></bml>')
    return _make_source(raw, ''.join(parts), 'bml65017')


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
    'nasal65017': emit_nasal,
    'lfe65017': emit_lfe,
    'hla65017': emit_hla,
    'forklang65017': emit_forklang,
    'swallow65017': emit_swallow,
    'hakaru65017': emit_hakaru,
    'opencomal65017': emit_opencomal,
    'bml65017': emit_bml,
}

SPECS = {
    'nasal65017': (
        'Nasal',
        'FlightGear dynamic scripting with func closures, hashes with me, foreach and ~ / CPython WASI',
        'wiki.flightgear.org/Nasal_scripting_language',
        [
            (
                'var avionics = {\n'
                '    com1: 118,\n'
                '    label: "COM",\n'
                '    status: func() { return me.label ~ ":" ~ me.com1; }\n'
                '};\n'
                'print(avionics.status());\n',
                'COM:118\n',
            ),
            (
                'var nums = [2, 4, 6, 8];\n'
                'var acc = 0;\n'
                'foreach(var x; nums) {\n'
                '    if (x > 3) { acc += x; }\n'
                '}\n'
                'print(acc);\n',
                '18\n',
            ),
            (
                'var fact = func(n) {\n'
                '    if (n <= 1) { return 1; }\n'
                '    return n * fact(n - 1);\n'
                '};\n'
                'print(fact(5));\n',
                '120\n',
            ),
            (
                emit_nasal('a"b\\c%s\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c%s\nd\nZ',
            ),
        ],
        'var x = unknown_var;\nprint(x);\n',
    ),
    'lfe65017': (
        'LFE',
        'Lisp Flavored Erlang with defmodule, multi-clause defun pattern matching, case/when and tuples / CPython WASI',
        'lfe.io/',
        [
            (
                '(defmodule calc (export (fact 1)))\n'
                '(defun fact\n'
                '  ([0] 1)\n'
                '  ([n] (* n (fact (- n 1)))))\n'
                '(io:format "~p~n" (list (fact 5)))\n',
                '120\n',
            ),
            (
                '(defun eval-msg\n'
                '  ([#(\'double x)] (* x 2))\n'
                '  ([#(\'square x)] (* x x)))\n'
                '(let ((#(a b) #(10 5)))\n'
                '  (io:format "~p,~p~n" (list (eval-msg #(\'double a)) (eval-msg #(\'square b)))))\n',
                '20,25\n',
            ),
            (
                '(defun classify (n)\n'
                '  (case n\n'
                '    [0 \'zero]\n'
                '    [(when (> n 0)) \'pos]\n'
                '    [_ \'neg]))\n'
                '(io:format "~p:~p~n" (list (classify 7) (classify -2)))\n',
                'pos:neg\n',
            ),
            (
                emit_lfe('a"b\\c~n\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c~n\nd\nZ',
            ),
        ],
        '(case 9 (1 \'one) (2 \'two))\n',
    ),
    'hla65017': (
        'High Level Assembly',
        'Randall Hyde HLA with static/var int32, mov/add, procedures and stdout.put / CPython WASI',
        'en.wikipedia.org/wiki/High_Level_Assembly',
        [
            (
                'program Calc;\n'
                '#include( "stdlib.hhf" )\n'
                'static\n'
                '    total: int32 := 10;\n'
                'begin Calc;\n'
                '    mov( 32, eax );\n'
                '    add( total, eax );\n'
                '    stdout.put( "Sum=", eax, nl );\n'
                'end Calc;\n',
                'Sum=42\n',
            ),
            (
                'program Loops;\n'
                'static\n'
                '    s: int32 := 0;\n'
                '    i: int32 := 1;\n'
                'begin Loops;\n'
                '    for( mov(1, i); i <= 5; inc(i) ) do\n'
                '        add( i, s );\n'
                '    endfor;\n'
                '    stdout.put( s, nl );\n'
                'end Loops;\n',
                '15\n',
            ),
            (
                'program Branch;\n'
                'static\n'
                '    x: int32 := 7;\n'
                'begin Branch;\n'
                '    if( x > 5 ) then\n'
                '        stdout.put( "BIG", nl );\n'
                '    else\n'
                '        stdout.put( "SMALL", nl );\n'
                '    endif;\n'
                'end Branch;\n',
                'BIG\n',
            ),
            (
                emit_hla('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'program Bad; begin Other; end Bad;\n',
    ),
    'forklang65017': (
        'fork-lang',
        'Marco Cilloni fork systems language with <kw> /<kw> blocks, ternary =>/||, ?? and structs / CPython WASI',
        'github.com/mcilloni/fork',
        [
            (
                'func fact(n int) int\n'
                '  if n <= 1 then\n'
                '    return 1\n'
                '  /if\n'
                '  return n * fact(n - 1)\n'
                '/func\n'
                'func main()\n'
                '  puti(fact(5))\n'
                '/func\n',
                '120\n',
            ),
            (
                'struct Vec\n'
                '  x int\n'
                '  y int\n'
                '/struct\n'
                'func main()\n'
                '  mut v = Vec(3, 4)\n'
                '  mut s = v\'x ** 2 + v\'y ** 2\n'
                '  mut tag = s > 20 => "HIGH" || "LOW"\n'
                '  puts(tag)\n'
                '/func\n',
                'HIGH\n',
            ),
            (
                'func main()\n'
                '  mut a = null ?? 42\n'
                '  puti(a)\n'
                '/func\n',
                '42\n',
            ),
            (
                emit_forklang('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'func main()\n  if 1\n    puts("x")\n',
    ),
    'swallow65017': (
        'Swallow',
        'Peregrine statically-typed Python-indented language with def -> types, classes and printf / CPython WASI',
        'github.com/peregrine-lang/Peregrine',
        [
            (
                'def fib(int n) -> int:\n'
                '    if n <= 1:\n'
                '        return 1\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                'def main() -> int:\n'
                '    printf("%d\\n", fib(6))\n'
                '    return 0\n',
                '13\n',
            ),
            (
                'class Vec2:\n'
                '    x: int\n'
                '    y: int\n'
                '    def __init__(self, int x, int y):\n'
                '        self.x = x\n'
                '        self.y = y\n'
                '    def dot(self, Vec2 other) -> int:\n'
                '        return self.x * other.x + self.y * other.y\n'
                'def main() -> int:\n'
                '    a = Vec2(3, 5)\n'
                '    b = Vec2(4, 6)\n'
                '    printf("%d\\n", a.dot(b))\n'
                '    return 0\n',
                '42\n',
            ),
            (
                'def main() -> int:\n'
                '    int total = 0\n'
                '    for i in range(1, 5):\n'
                '        total += i\n'
                '    printf("%d\\n", total)\n'
                '    return 0\n',
                '10\n',
            ),
            (
                emit_swallow('a"b\\c%d\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c%d\nd\nZ',
            ),
        ],
        'def main() -> int:\n    return missing_fn(1)\n',
    ),
    'hakaru65017': (
        'hakaru',
        'Hakaru probabilistic programming language with fn, <~ measure bind, categorical/dirac and expect / CPython WASI',
        'hakaru-dev.github.io/',
        [
            (
                'def bern = fn p prob:\n'
                '  b <~ categorical([1 - p, p]);\n'
                '  dirac(b);\n'
                'print(expect(bern(0.25), fn x: x * 100));\n',
                '25\n',
            ),
            (
                'def two_coins = (\n'
                '  a <~ categorical([0.5, 0.5]);\n'
                '  b <~ categorical([0.5, 0.5]);\n'
                '  dirac(a + b)\n'
                ');\n'
                'print(mean(two_coins));\n',
                '1\n',
            ),
            (
                'def g = normal(42, 3);\n'
                'print(mean(g));\n',
                '42\n',
            ),
            (
                emit_hakaru('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'x <~ 123;\nprint(x);\n',
    ),
    'opencomal65017': (
        'OpenComal',
        'Structured COMAL-80 / OpenCOMAL with PROC/ENDPROC, FUNC/ENDFUNC, EXEC, FOR..TO..STEP and PRINT / CPython WASI',
        'github.com/poldy/OpenCOMAL',
        [
            (
                '// Structured procedure & function test\n'
                'FUNC square#(n#)\n'
                '  RETURN n# * n#\n'
                'ENDFUNC square#\n'
                'PROC show(x#)\n'
                '  PRINT square#(x#)\n'
                'ENDPROC show\n'
                'EXEC show(7)\n',
                '49\n',
            ),
            (
                'sum# := 0\n'
                'FOR i# := 1 TO 7 STEP 2 DO\n'
                '  sum# := sum# + i#\n'
                'ENDFOR i#\n'
                'PRINT sum#\n',
                '16\n',
            ),
            (
                'v# := 2\n'
                'IF v# = 1 THEN\n'
                '  PRINT "ONE"\n'
                'ELIF v# = 2 THEN\n'
                '  PRINT "TWO"\n'
                'ELSE\n'
                '  PRINT "OTHER"\n'
                'ENDIF\n',
                'TWO\n',
            ),
            (
                emit_opencomal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'EXEC missing_proc(1)\n',
    ),
    'bml65017': (
        'BML',
        'SAIBA Behavior Markup Language XML with <bml>, <speech>/<text>, <gesture>/<gaze>/<face> and sync points / CPython WASI',
        'pldb.io/concepts/behavior-markup-language.html',
        [
            (
                '<bml id="b1" schedule="true">\n'
                '  <speech id="sp1" duration="2.0"><text>Hello agent</text></speech>\n'
                '  <gesture id="g1" name="wave" start="sp1:stroke" duration="1.0"/>\n'
                '  <face id="f1" lexeme="smile" start="g1:end" end="sp1:end"/>\n'
                '</bml>\n',
                'sp1(speech)[0.0..2.0]:Hello agent\ng1(gesture)[1.0..2.0]:wave\nf1(face)[2.0..2.0]:smile\n',
            ),
            (
                '<bml id="b2">\n'
                '  <speech id="sp1"><text>Hello </text></speech>\n'
                '  <gaze id="gz1" target="user" start="sp1:start"/>\n'
                '  <speech id="sp2"><text>World</text></speech>\n'
                '</bml>',
                'Hello World',
            ),
            (
                '<bml id="b3" schedule="true">\n'
                '  <wait id="w1" start="1.5" duration="0.5"/>\n'
                '  <head id="h1" lexeme="nod" start="w1:end" duration="1.0"/>\n'
                '</bml>\n',
                'w1(wait)[1.5..2.0]:wait\nh1(head)[2.0..3.0]:nod\n',
            ),
            (
                emit_bml('a<b&c>d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a<b&c>d\nZ',
            ),
        ],
        '<bml id="bad" schedule="true"><gesture id="g1" start="missing:end"/></bml>\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _ref, _tests, _bad) in SPECS.items()}
bad = {k: _bad for k, (_name, _desc, _ref, _tests, _bad) in SPECS.items()}


def register(reg):
    for k, (_name, _desc, ref, tests, _bad) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65017a.py', k], tests, ref)

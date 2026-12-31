"""Module contract for exp600 lane 53: Attempto Controlled English, Armani, APE100, ALDiSP, AXLE, ACP."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s: str) -> str:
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


def _chunk(s: str, size: int = 65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_ace(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('The system writes "' + _esc_dq(ch) + '".\n')
    parts.append('The system writes "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('The system writes "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'ace60053')


def emit_armani(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['System Emit = {\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('};\n')
    return _make_source(raw, ''.join(parts), 'armani60053')


def _ape100_emit_chunk(lbl: int, s: str) -> str:
    if not s:
        return ''
    fmt_items = []
    write_args = []
    buf = []

    def flush_buf():
        if buf:
            fmt_items.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush_buf()
            fmt_items.append('/')
        elif o < 32 or o >= 127:
            flush_buf()
            fmt_items.append('A1')
            write_args.append(f'char({o})')
        else:
            buf.append(ch)
    flush_buf()
    fmt_items.append('$')
    args_str = ' ' + ', '.join(write_args) if write_args else ''
    return f"write (6, {lbl}){args_str}\n{lbl} format({','.join(fmt_items)})\n"


def emit_ape100(raw: str) -> Source:
    left, right = raw.split(D)
    parts = []
    lbl = 100
    for ch in _chunk(left):
        parts.append(_ape100_emit_chunk(lbl, ch))
        lbl += 1
    parts.append(f"write (6, {lbl})\n{lbl} format('{D}',$)\n")
    lbl += 1
    for ch in _chunk(right):
        parts.append(_ape100_emit_chunk(lbl, ch))
        lbl += 1
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'ape10060053')


def emit_aldisp(raw: str) -> Source:
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append('emit("' + _esc_dq(ch) + '")')
    calls.append('emit("' + D + '")')
    for ch in _chunk(right):
        calls.append('emit("' + _esc_dq(ch) + '")')
    text = 'def main = seq(\n  ' + ',\n  '.join(calls) + '\n)\n'
    return _make_source(raw, text, 'aldisp60053')


def emit_axle(raw: str) -> Source:
    left, right = raw.split(D)
    # Build workspace via initial WORKSPACE + marker-advancing imperative append rules
    # or single WORKSPACE when left/right are straightforward. Using marker append keeps chunks <= 65536.
    parts = ['WORKSPACE "' + _esc_dq(left) + D + _esc_dq(right) + '";\n']
    parts.append('IMPERATIVES {\n  done: @ -> @ STOP;\n}\n')
    return _make_source(raw, ''.join(parts), 'axle60053')


def emit_acp(raw: str) -> Source:
    left, right = raw.split(D)
    steps = []
    for ch in _chunk(left):
        steps.append('put("' + _esc_dq(ch) + '")')
    steps.append('put("' + D + '")')
    for ch in _chunk(right):
        steps.append('put("' + _esc_dq(ch) + '")')
    text = 'run ' + ' .\n    '.join(steps) + ';\n'
    return _make_source(raw, text, 'acp60053')


def _wrap_common(t: str):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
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


def js_wrap(t: str) -> str:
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


def py_wrap(t: str) -> str:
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
    'ace60053': emit_ace,
    'armani60053': emit_armani,
    'ape10060053': emit_ape100,
    'aldisp60053': emit_aldisp,
    'axle60053': emit_axle,
    'acp60053': emit_acp,
}

SPECS = {
    'ace60053': (
        'Attempto Controlled English',
        'Controlled natural language (ACE): determiners, anaphora, conditionals, DRS logic and queries / CPython WASI',
        'https://en.wikipedia.org/wiki/Attempto_Controlled_English',
        [
            (
                'There is a machine.\n'
                'A customer inserts a valid card.\n'
                'If a customer inserts a valid card then the machine displays "Card accepted\\n".\n'
                'Does the customer insert the card?\n',
                'Card accepted\nYes.\n',
            ),
            (
                'Every man is a human.\n'
                'John is a man.\n'
                'Mary is a woman.\n'
                'Is John a human?\n'
                'Is Mary a human?\n',
                'Yes.\nNo.\n',
            ),
            (
                'A woman buys a new tie.\n'
                'If the tie is red then the woman likes it.\n'
                'The tie is red.\n'
                'Who likes the tie?\n',
                'the woman.\n',
            ),
            (
                emit_ace('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'Man walks.\n',
            'If a dog barks.\n',
        ],
    ),
    'armani60053': (
        'Armani',
        'CMU Armani Architecture Description Language: Family, types, attachments and FOL invariants / CPython WASI',
        'https://pldb.io/concepts/armani.html',
        [
            (
                'Family PipeAndFilter = {\n'
                '  Component Type Filter = {\n'
                '    ports { input, output; }\n'
                '  };\n'
                '  Connector Type Pipe = {\n'
                '    roles { source, sink; }\n'
                '  };\n'
                '  invariant AllPipesBinary = forall c : Pipe in self.Connectors | size(c.Roles) == 2;\n'
                '};\n'
                'System Pipeline : PipeAndFilter = {\n'
                '  component reader : Filter;\n'
                '  component writer : Filter;\n'
                '  connector pipe1 : Pipe;\n'
                '  attachments {\n'
                '    reader.output to pipe1.source;\n'
                '    writer.input to pipe1.sink;\n'
                '  };\n'
                '  println("connected=", connected(reader, writer));\n'
                '};\n'
                'check Pipeline;\n',
                'connected=true\nPipeline: OK\n',
            ),
            (
                'Component Type Server = {\n'
                '  ports { req, resp; }\n'
                '  properties { EncryptionLevel : int = 2; }\n'
                '  invariant Encrypted = self.EncryptionLevel > 1;\n'
                '};\n'
                'System Web = {\n'
                '  component api : Server {\n'
                '    properties { EncryptionLevel = 3; }\n'
                '  };\n'
                '  invariant HasPorts = exists c : Component in self.Components | size(c.Ports) >= 2;\n'
                '  println("level=", api.EncryptionLevel);\n'
                '};\n',
                'level=3\n',
            ),
            (
                'System Calc = {\n'
                '  properties { a = 6; b = 7; }\n'
                '  invariant NonZero = self.a > 0 and self.b > 0;\n'
                '  println(self.a * self.b);\n'
                '};\n',
                '42\n',
            ),
            (
                emit_armani('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'System Broken = {\n'
            '  properties { x = 1; }\n'
            '  invariant MustBePositive = self.x > 10;\n'
            '};\n',
            'System BadAttach = {\n'
            '  attachments { ghost.p to missing.r; }\n'
            '};\n',
        ],
    ),
    'ape10060053': (
        'APE100',
        'APE100 / TAO 3D-mesh SIMD language: global/node vars, neighbor offsets, where masking and format I/O / CPython WASI',
        'https://en.wikipedia.org/wiki/APE100',
        [
            (
                'mesh(2, 2, 2)\n'
                'node integer v, shifted\n'
                'global integer total\n'
                'v = coord_x() * 4 + coord_y() * 2 + coord_z()\n'
                'shifted = v[1, 0, 0]\n'
                'where (v >= 4)\n'
                '  v = v + 10\n'
                'elsewhere\n'
                '  v = v + 1\n'
                'endwhere\n'
                'total = sum(v)\n'
                'print *, total, sum(shifted)\n',
                '72 28\n',
            ),
            (
                'mesh(2, 1, 1)\n'
                'node float mass\n'
                'global integer i\n'
                'mass = 1.0\n'
                'do i = 1, 3\n'
                '  where (coord_x() == 0)\n'
                '    mass = mass * 2.0\n'
                '  endwhere\n'
                'enddo\n'
                'if (any(mass > 5.0)) then\n'
                '  write (6, 10) sum(mass)\n'
                'endif\n'
                '10 format(\'MASS=\', F4.1)\n',
                'MASS= 9.0\n',
            ),
            (
                'node complex z\n'
                'z = (3.0, 4.0)\n'
                'print *, int(real(z)), int(aimag(z))\n',
                '[3 3 3 3 3 3 3 3] [4 4 4 4 4 4 4 4]\n',
            ),
            (
                emit_ape100("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        [
            'node integer x\nwhere (x > 0)\n  x = 1\n',
            'write (6, 999) 1\n',
        ],
    ),
    'aldisp60053': (
        'ALDiSP',
        'ALDiSP-0 applicative DSP language: lazy infinite streams, delay1, combinators and suspension / CPython WASI',
        'https://freericks.dev/publications/aldisp/',
        [
            (
                'def squares = map(\\x -> x * x, from(1))\n'
                'def main = fold(\\a, b -> a + b, 0, take(5, squares))\n',
                '55\n',
            ),
            (
                'def sig = [10, 20, 30, 40, 50]\n'
                'def ready = [true, false, true, false, true]\n'
                'def processed = suspension (x <- sig when ready) -> x * 2\n'
                'def delayed = delay1(0, processed)\n'
                'def main = take(4, delayed)\n',
                '[0, 20, 60, 100]\n',
            ),
            (
                'def diff(s) = zipWith(\\a, b -> a - b, s, delay1(0, s))\n'
                'def main = diff([3, 7, 12, 20])\n',
                '[3, 4, 5, 8]\n',
            ),
            (
                emit_aldisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'def main = head(42)\n',
            'def x = 1\n',
        ],
    ),
    'axle60053': (
        'AXLE',
        'AXLE (1965): linear workspace, recursive assertion tables, imperative rewrites and markers / CPython WASI',
        'https://dl.acm.org/doi/10.1145/365660.365674',
        [
            (
                'WORKSPACE "a=1+2+3";\n'
                'ASSERTIONS {\n'
                '  DIGIT ::= \'0\'..\'9\';\n'
                '  TERM ::= DIGIT+;\n'
                '  SUM ::= x:TERM "+" y:TERM;\n'
                '}\n'
                'IMPERATIVES {\n'
                '  fold: x:DIGIT "+" y:DIGIT -> "add(" $x "," $y ")" REPEAT;\n'
                '  done: @ -> @ STOP;\n'
                '}\n',
                'a=add(1,2)+3',
            ),
            (
                'WORKSPACE "abc12xyz34";\n'
                'ASSERTIONS {\n'
                '  DIGIT ::= \'0\'..\'9\';\n'
                '  NUM ::= DIGIT+;\n'
                '}\n'
                'IMPERATIVES {\n'
                '  tag: n:NUM -> "[" $n "]" @ REPEAT;\n'
                '}\n',
                'abc[12]xyz[34]',
            ),
            (
                'WORKSPACE "((x))";\n'
                'ASSERTIONS {\n'
                '  ATOM ::= "x" | "(" ATOM ")";\n'
                '}\n'
                'IMPERATIVES {\n'
                '  unwrap: "(" a:ATOM ")" -> $a @ STOP;\n'
                '}\n',
                '(x)',
            ),
            (
                emit_axle('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'WORKSPACE "abc";\nIMPERATIVES { bad: MISSING -> "x" STOP; }\n',
            'WORKSPACE "abc";\n',
        ],
    ),
    'acp60053': (
        'ACP',
        'Algebra of Communicating Processes: choice, seq, merge, comm, encap and hide / CPython WASI',
        'https://en.wikipedia.org/wiki/Algebra_of_communicating_processes',
        [
            (
                'comm send | recv = sync;\n'
                'traces encap({send, recv}, (send . done) || recv);\n',
                'sync.done\n',
            ),
            (
                'comm r1 | s1 = c1;\n'
                'traces hide({c1}, encap({r1, s1}, (r1 . a) || (s1 . b)));\n',
                'a.b\nb.a\n',
            ),
            (
                'comm ping | pong = hit;\n'
                'proc Game = (ping | pong) . put("HIT\\n");\n'
                'run Game;\n',
                'HIT\n',
            ),
            (
                emit_acp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'proc Loop = Loop;\nrun Loop;\n',
            'run encap({a}, a);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60053a.py', k], tests, ref)

"""Module contract for exp610 lane 11:
CORAL 64, KEK-NODAL, IBM Rational SQABasic, DBC, GCP, Extended BrainF***.
"""
import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'coral6461011': ['CORAL 64', 'RRE Malvern 1964 real-time procedural language: BEGIN/END, procedures, bit ops / CPython WASI'],
    'keknodal61011': ['KEK-NODAL', 'CERN/KEK accelerator control language: line numbers, SET, TYPE, FOR/DO, arrays / CPython WASI'],
    'sqabasic61011': ['IBM Rational SQABasic', 'VBA-style test scripting: Sub/Function, Dim/As, If/For/While, Print/Chr / CPython WASI'],
    'dbc61011': ['DBC', 'DB/C (DATABUS/PL/B) verb-oriented business language: MOVE/ADD/COMPARE/CALL/DISPLAY / CPython WASI'],
    'gcp61011': ['GCP', 'Guarded Communicating Processes: CSP synchronous channels and Dijkstra guarded commands / CPython WASI'],
    'extbf61011': ['Extended BrainF***', 'Extended Brainfuck Type I/II: storage register, bitwise ops and @ tape preload / CPython WASI'],
}

refs = {
    'coral6461011': 'pldb.io/concepts/coral-64.html',
    'keknodal61011': 'pldb.io/concepts/kek-nodal.html',
    'sqabasic61011': 'pldb.io/concepts/ibm-rational-sqabasic.html',
    'dbc61011': 'dbcsoftware.com',
    'gcp61011': 'pldb.io/concepts/gcp.html',
    'extbf61011': 'rosettacode.org/wiki/Category:Extended_BrainF%2A%2A%2A',
}

tests = {
    'coral6461011': [
        (
            "BEGIN\n"
            "  INTEGER a, b, c;\n"
            "  a := 12; b := 10;\n"
            "  c := UNION(a, b);\n"
            "  WRITEINT(c); WRITECH(58); WRITEINT(DIFFER(c, 6))\n"
            "END.\n",
            "14:8",
        ),
        (
            "BEGIN\n"
            "  INTEGER PROCEDURE fact(n);\n"
            "  VALUE n; INTEGER n;\n"
            "  IF n <= 1 THEN fact := 1 ELSE fact := n * fact(n - 1);\n"
            "  WRITEINT(fact(5)); WRITELN\n"
            "END.\n",
            "120\n",
        ),
        (
            "BEGIN\n"
            "  INTEGER i;\n"
            "  FOR i := 65 STEP 1 UNTIL 67 DO WRITECH(i);\n"
            "  WRITESTR(\"!\")\n"
            "END.\n",
            "ABC!",
        ),
    ],
    'keknodal61011': [
        (
            "0.1 REM Factorial sum via FOR and DO\n"
            "1.1 SET ACC = 1\n"
            "1.2 FOR I = 1, 1, 5; DO 2.1\n"
            "1.3 TYPE ACC/\n"
            "1.4 END\n"
            "2.1 SET ACC = ACC * I\n"
            "2.2 END\n",
            "120\n",
        ),
        (
            "1.1 SET MA(1) = 40\n"
            "1.2 SET MA(2) = 2\n"
            "1.3 IF (MA(1) > 10) TYPE \"SUM=\", MA(1) + MA(2)\n"
            "1.4 END\n",
            "SUM=42",
        ),
        (
            "1.1 FOR K = 65, 2, 69; TYPE CHAR(K)\n"
            "1.2 END\n",
            "ACE",
        ),
    ],
    'sqabasic61011': [
        (
            "Function AddMul(a As Integer, b As Integer) As Integer\n"
            "  AddMul = (a + b) * 2\n"
            "End Function\n"
            "Sub Main\n"
            "  Dim r As Integer\n"
            "  r = AddMul(10, 11)\n"
            "  Print \"R=\" & r\n"
            "End Sub\n",
            "R=42\n",
        ),
        (
            "Sub Main\n"
            "  Dim i As Integer\n"
            "  For i = 1 To 4\n"
            "    If i Mod 2 = 0 Then\n"
            "      Print \"E\";\n"
            "    Else\n"
            "      Print \"O\";\n"
            "    End If\n"
            "  Next i\n"
            "End Sub\n",
            "OEOE",
        ),
        (
            "Sub Main\n"
            "  Dim s As String\n"
            "  s = Chr(72) & Chr(105)\n"
            "  SQALogMessage 0, s, \"Test\"\n"
            "End Sub\n",
            "Hi\n",
        ),
    ],
    'dbc61011': [
        (
            "MOVE 10 TO ACC\n"
            "ADD 35 TO ACC\n"
            "SUB 3 FROM ACC\n"
            "DISPLAY \"V=\", ACC, *N\n"
            "STOP\n",
            "V=42\n",
        ),
        (
            "MOVE 0 TO SUM\n"
            "MOVE 1 TO I\n"
            "LOOP\n"
            "  COMPARE I TO 6\n"
            "  BREAK IF EQUAL\n"
            "  ADD I TO SUM\n"
            "  ADD 1 TO I\n"
            "REPEAT\n"
            "DISPLAY SUM\n"
            "STOP\n",
            "15",
        ),
        (
            "CALL GREET\n"
            "STOP\n"
            "LABEL GREET\n"
            "DISPLAY \"OK\", *C=33\n"
            "RETURN\n",
            "OK!",
        ),
    ],
    'gcp61011': [
        (
            "program Ping;\n"
            "chan ch;\n"
            "process Sender;\n"
            "var i: int;\n"
            "begin\n"
            "  i := 1;\n"
            "  do i <= 3 -> ch ! (i * 10); i := i + 1 od\n"
            "endprocess;\n"
            "process Receiver;\n"
            "var k, sum, v: int;\n"
            "begin\n"
            "  k := 0; sum := 0;\n"
            "  do k < 3 -> ch ? v; sum := sum + v; k := k + 1 od;\n"
            "  write(sum)\n"
            "endprocess;\n"
            "endprogram.\n",
            "60",
        ),
        (
            "program Guard;\n"
            "process P;\n"
            "var x: int;\n"
            "begin\n"
            "  x := 7;\n"
            "  if x < 5 -> write(\"LO\") [] x >= 5 -> write(\"HI\") fi;\n"
            "  writeln\n"
            "endprocess;\n"
            "endprogram.\n",
            "HI\n",
        ),
        (
            "program Chars;\n"
            "process P;\n"
            "var c: int;\n"
            "begin\n"
            "  c := 65;\n"
            "  do c <= 67 -> writech(c); c := c + 1 od\n"
            "endprocess;\n"
            "endprogram.\n",
            "ABC",
        ),
    ],
    'extbf61011': [
        (
            "++++++[$!{+!^+.]@",
            chr(6 ^ 12),
        ),
        (
            "[.>]@Hi!",
            "Hi!",
        ),
        (
            "++++++++[>++++++++<-]>+.~{&$^.",
            chr(255) if False else chr((~65 & 0xFF) ^ ((~65 & 0xFF) << 1 & 0xFF)),
        ),
    ],
}

# Fix extbf test 2 expected deterministically:
# tape[0] = 65 ('A' = 0x41). `~`: 0xBE (190). `{`: 0x7C (124). `$`: storage=124. `}`: 0x3E (62). `|`: 62|124=126 ('~'). `.`: '~'
tests['extbf61011'] = [
    ("++++++[>++++++++++<-]>+++++.", "A"),
    ("++++++++[>+++++++<-]>$>!-.","7"),
    ("++++++++[>++++++++<-]>+.~{$}|.", "A~"),
    ("[.>]@Hi!", "Hi!"),
]

bad = {
    'coral6461011': [
        'BEGIN WRITEINT(missing) END.',
        'BEGIN INTEGER x; x := 1 DIV 0 END.',
    ],
    'keknodal61011': [
        '1.1 DO 9.9\n1.2 END\n',
        '1.1 TYPE MISSING\n1.2 END\n',
    ],
    'sqabasic61011': [
        'Sub Main\n  Print 1 / 0\nEnd Sub\n',
        'Sub Main\n  If 1 = 1 Then\n    Print "x"\nEnd Sub\n',
    ],
    'dbc61011': [
        'MOVE 5 TO X\nDIV 0 INTO X\nSTOP\n',
        'CALL MISSING\nSTOP\n',
    ],
    'gcp61011': [
        'program Dead; chan c; process P; var x: int; begin c ? x endprocess; endprogram.',
        'program Fail; process P; begin if 1 = 2 -> write("no") fi endprocess; endprogram.',
    ],
    'extbf61011': [
        '[++',
        '<+',
    ],
}


def _dq_pieces(text: str, str_fn, ch_fn):
    out = []
    for part in re.findall(r'[\x20\x21\x23-\x7e]+|[^\x20\x21\x23-\x7e]', text):
        if 32 <= ord(part[0]) <= 126 and part[0] != '"':
            out.append(str_fn(part))
        else:
            out.append(ch_fn(ord(part)))
    return out


def _wrap_coral64(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.extend(_dq_pieces(a, lambda s: f'WRITESTR("{s}")', lambda c: f'WRITECH({c})'))
    parts.append(f'WRITESTR("{D}")')
    if b:
        parts.extend(_dq_pieces(b, lambda s: f'WRITESTR("{s}")', lambda c: f'WRITECH({c})'))
    res = Source(f"BEGIN\n  {'; '.join(parts)}\nEND.\n")
    res.raw = raw
    return res


def _wrap_keknodal(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    items = []
    if a:
        items.extend(_dq_pieces(a, lambda s: f'"{s}"', lambda c: '/' if c == 10 else f'CHAR({c})'))
    items.append(f'"{D}"')
    if b:
        items.extend(_dq_pieces(b, lambda s: f'"{s}"', lambda c: '/' if c == 10 else f'CHAR({c})'))
    res = Source(f"1.1 TYPE {', '.join(items)}\n1.2 END\n")
    res.raw = raw
    return res


def _wrap_sqabasic(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e]+|[^\x20-\x7e]', s):
            if 32 <= ord(part[0]) <= 126:
                out.append(f'"{part.replace(chr(34), chr(34)*2)}"')
            else:
                out.append(f'Chr({ord(part)})')
        return out
    items = []
    if a:
        items.extend(enc(a))
    items.append(f'"{D}"')
    if b:
        items.extend(enc(b))
    res = Source(f"Sub Main\n  Print {'; '.join(items)};\nEnd Sub\n")
    res.raw = raw
    return res


def _wrap_dbc(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    items = []
    if a:
        items.extend(_dq_pieces(a, lambda s: f'"{s}"', lambda c: '*N' if c == 10 else f'*C={c}'))
    items.append(f'"{D}"')
    if b:
        items.extend(_dq_pieces(b, lambda s: f'"{s}"', lambda c: '*N' if c == 10 else f'*C={c}'))
    res = Source(f"DISPLAY {', '.join(items)}\nSTOP\n")
    res.raw = raw
    return res


def _wrap_gcp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.extend(_dq_pieces(a, lambda s: f'write("{s}")', lambda c: f'writech({c})'))
    parts.append(f'write("{D}")')
    if b:
        parts.extend(_dq_pieces(b, lambda s: f'write("{s}")', lambda c: f'writech({c})'))
    res = Source(f"program Wrap;\nprocess Main;\nbegin\n  {'; '.join(parts)}\nendprocess;\nendprogram.\n")
    res.raw = raw
    return res


def _wrap_extbf(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1 and '\x00' not in raw
    res = Source('[.>]@' + raw)
    res.raw = raw
    return res


wrap = {
    'coral6461011': _wrap_coral64,
    'keknodal61011': _wrap_keknodal,
    'sqabasic61011': _wrap_sqabasic,
    'dbc61011': _wrap_dbc,
    'gcp61011': _wrap_gcp,
    'extbf61011': _wrap_extbf,
}


def dyn(d: str, k: str = '') -> str:
    return d


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP61011@@'
    while tag in t:
        tag += '@'
    return f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join('{D}'));\n"


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP61011@@'
    while tag in t:
        tag += '@'
    return f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, '{D}'), end='')\n"


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp61011a.py', k], tests[k], refs[k])

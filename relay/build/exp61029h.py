import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord("'")] = r"\'"
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and "'" not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source("PROGRAM RELAY\nBEGIN\n  WRITE('" + body + "');\nEND RELAY.\n")
    t.raw = raw
    return t

def py_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"

def js_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"

labels = {
    'irl61029': ['IRL', 'DIN 66312 Industrial Robot Language 6-DOF motion and I/O / CPython WASI']
}

wrap = {'irl61029': emit}

bad = {
    'irl61029': 'PROGRAM BAD\nVAR P : POS;\nBEGIN\n  MOVE LIN P VEL 0.0;\nEND BAD.\n'
}

_tests = [
    (
        'PROGRAM PATH\nVAR P1, P2 : POS;\nBEGIN\n  P1 := POS(0, 0, 0, 0, 0, 0);\n  P2 := POS(300, 400, 0, 0, 180, 0);\n  MOVE PTP P1 VEL 100;\n  MOVE LIN P2 VEL 50 PRECISION FINE;\n  WRITELN(PATH_DIST, " ", PATH_TIME, " ", TCP.Y);\nEND PATH.\n',
        '500 10 400\n',
    ),
    (
        'PROGRAM GRIP\nVAR G : BOOLEAN;\nBEGIN\n  G := TRUE;\n  IF G THEN\n    SET OUT[1] = ON;\n  END_IF;\n  WRITELN(OUT[1], ",", OUT[2]);\nEND GRIP.\n',
        'ON,OFF\n',
    ),
    (
        'PROGRAM STEP\nVAR P : POS; I : INTEGER;\nBEGIN\n  P := POS(10, 0, 0, 0, 0, 0);\n  FOR I := 1 TO 3 DO\n    MOVE LIN P VEL 10;\n    P := P + POS(10, 0, 0, 0, 0, 0);\n  END_FOR;\n  WRITE(TCP.X);\nEND STEP.\n',
        '30',
    ),
    (
        'PROGRAM OFFSET\nVAR A, B : POS;\nBEGIN\n  A := POS(1, 2, 3, 0, 0, 0);\n  B := POS(4, 6, 3, 0, 0, 0);\n  WRITELN(B - A);\nEND OFFSET.\n',
        'POS(3,4,0,0,0,0)\n',
    ),
]

def register(reg):
    reg('irl61029', 'python', ['-B', '/tools/exp61029h.py', 'irl61029'], _tests, 'en.wikipedia.org/wiki/Industrial_Robot_Language')

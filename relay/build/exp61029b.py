import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('"')] = r'\"'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source('BEGIN\nEXTERNAL CLASS DEMOS;\nDEMOS BEGIN\n  OUTTEXT("' + body + '");\nEND;\nEND;\n')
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
    'demos61029': ['DEMOS', 'Birtwistle 1978 Discrete Event Modelling on Simula / CPython WASI']
}

wrap = {'demos61029': emit}

bad = {
    'demos61029': 'BEGIN\nEXTERNAL CLASS DEMOS;\nDEMOS BEGIN\n  REF(RES) R;\n  R :- NEW RES("R", 1);\n  R.RELEASE(1);\nEND;\nEND;\n'
}

_tests = [
    (
        'BEGIN\nEXTERNAL CLASS DEMOS;\nDEMOS BEGIN\n  REF(RES) PUMP;\n  ENTITY CLASS CAR;\n  BEGIN\n    PUMP.ACQUIRE(1);\n    HOLD(5.0);\n    OUTTEXT("DONE@"); OUTINT(TIME, 0); OUTIMAGE;\n    PUMP.RELEASE(1);\n  END;\n  BEGIN\n    PUMP :- NEW RES("PUMP", 1);\n    NEW CAR("C1").SCHEDULE(0.0);\n    NEW CAR("C2").SCHEDULE(1.0);\n    HOLD(20.0);\n  END;\nEND;\nEND;\n',
        'DONE@5\nDONE@10\n',
    ),
    (
        'BEGIN\nEXTERNAL CLASS DEMOS;\nDEMOS BEGIN\n  REF(BIN) B;\n  ENTITY CLASS CONSUMER;\n  BEGIN\n    B.TAKE(2);\n    OUTTEXT("GOT@"); OUTINT(TIME, 0); OUTIMAGE;\n  END;\n  ENTITY CLASS PRODUCER;\n  BEGIN\n    HOLD(4.0);\n    B.GIVE(2);\n  END;\n  BEGIN\n    B :- NEW BIN("B", 0);\n    NEW CONSUMER("C").SCHEDULE(0.0);\n    NEW PRODUCER("P").SCHEDULE(0.0);\n    HOLD(10.0);\n  END;\nEND;\nEND;\n',
        'GOT@4\n',
    ),
    (
        'BEGIN\nEXTERNAL CLASS DEMOS;\nDEMOS BEGIN\n  REF(RDIST) D;\n  INTEGER I, S;\n  D :- NEW CONSTANT("D", 3.5);\n  S := 0;\n  FOR I := 1 STEP 1 UNTIL 4 DO S := S + I;\n  OUTINT(S, 0); OUTTEXT(" "); OUTFIX(D.SAMPLE, 1, 0); OUTIMAGE;\nEND;\nEND;\n',
        '10 3.5\n',
    ),
    (
        'BEGIN\nEXTERNAL CLASS DEMOS;\nDEMOS BEGIN\n  INTEGER X;\n  X := 7;\n  IF X > 5 THEN OUTTEXT("HI") ELSE OUTTEXT("LO");\nEND;\nEND;\n',
        'HI',
    ),
]

def register(reg):
    reg('demos61029', 'python', ['-B', '/tools/exp61029b.py', 'demos61029'], _tests, 'en.wikipedia.org/wiki/DEMOS')

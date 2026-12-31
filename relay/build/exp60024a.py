import json
import string

D = '__INSERT_TABLE__'
TABLE_CHARS = '0123456789abcdefX'

class Source(str):
    pass

def _escape_cstr(s):
    out = []
    for ch in s:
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
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append('\\x%02x' % ord(ch))
        else:
            out.append(ch)
    return ''.join(out)

def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ once'

# !or variable dictionary: map TABLE_CHARS + printable ASCII + whitespace to 1-2 char names
_NOTOR_POOL = (
    list(string.ascii_uppercase)
    + list(string.ascii_lowercase)
    + [a + b for a in string.ascii_uppercase for b in string.digits]
)
_PREDEF_CHARS = (
    list(TABLE_CHARS)
    + [c for c in (string.printable) if c not in TABLE_CHARS and c not in '\x0b\x0c']
)
_NOTOR_CHAR_MAP = {c: _NOTOR_POOL[i] for i, c in enumerate(_PREDEF_CHARS)}

def _bits_lit(ch):
    b = format(ord(ch), '08b')
    return '{' + ' '.join(b) + '}'

def _emit_notor(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    extra = sorted(set(left + right) - set(_NOTOR_CHAR_MAP))
    cmap = dict(_NOTOR_CHAR_MAP)
    pool_idx = len(_PREDEF_CHARS)
    for ch in extra:
        cmap[ch] = _NOTOR_POOL[pool_idx]
        pool_idx += 1
    defs = ''.join(f'{cmap[c]}:{_bits_lit(c)}' for c in _PREDEF_CHARS + extra)
    enc_left = ''.join(cmap[c] + ',' for c in left)
    enc_right = ''.join(cmap[c] + ',' for c in right)
    res = Source(defs + '\n' + enc_left + D + enc_right)
    res.raw = raw
    res.k = 'notor60024'
    return res

def _emit_el1(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('BEGIN PRINT("' + _escape_cstr(left) + D + _escape_cstr(right) + '"); END.')
    res.raw = raw
    res.k = 'el160024'
    return res

def _emit_mathmatic(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('(1) TYPE-OUT "' + _escape_cstr(left) + D + _escape_cstr(right) + '" .\n(2) STOP .')
    res.raw = raw
    res.k = 'mathmatic60024'
    return res

def _emit_lisp(k):
    def _fn(raw):
        _check_raw(raw)
        left, right = raw.split(D)
        res = Source('(PRINC "' + _escape_cstr(left) + D + _escape_cstr(right) + '")')
        res.raw = raw
        res.k = k
        return res
    return _fn

wrap = {
    'notor60024': _emit_notor,
    'el160024': _emit_el1,
    'mathmatic60024': _emit_mathmatic,
    'conniver60024': _emit_lisp('conniver60024'),
    'kee60024': _emit_lisp('kee60024'),
}

def dyn(d, k):
    if k == 'notor60024':
        parts = []
        for ch in d:
            if ch in _NOTOR_CHAR_MAP:
                parts.append(_NOTOR_CHAR_MAP[ch] + ',')
            else:
                parts.append(_bits_lit(ch) + ',')
        return ''.join(parts)
    if k in wrap:
        return _escape_cstr(d)
    raise ValueError(f'unknown language key: {k}')

def _pick_tag(s):
    idx = 0
    while True:
        tag = f'@@TBL{idx}@@'
        if tag not in s:
            return tag
        idx += 1

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    k = getattr(t, 'k', None)
    if k == 'notor60024':
        m_js = json.dumps({c: _NOTOR_CHAR_MAP[c] + ',' for c in _PREDEF_CHARS})
        return (
            f"const d={json.dumps(D)};"
            f"const m={m_js};"
            f"const p=d.split('').map(c=>m[c]||('{{'+c.charCodeAt(0).toString(2).padStart(8,'0').split('').join(' ')+'}},')).join('');"
            f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(p));"
        )
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(d));"
    )

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    k = getattr(t, 'k', None)
    if k == 'notor60024':
        m_py = repr({c: _NOTOR_CHAR_MAP[c] + ',' for c in _PREDEF_CHARS})
        return (
            f"d={D!r}\n"
            f"m={m_py}\n"
            f"enc=''.join(m.get(c) or '{{'+' '.join(format(ord(c),'08b'))+'}},' for c in d)\n"
            f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},enc),end='')\n"
        )
    return (
        f"d={D!r}\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},d),end='')\n"
    )

labels = {
    'notor60024': ['!or', 'Boolean gate, bit-list and function esolang / C17 WASI'],
    'el160024': ['EL1', 'Algol-surface extensible modes, EXPR and REPEAT / QuickJS WASI'],
    'mathmatic60024': ['MATH-MATIC', 'UNIVAC AT-3 numbered sentences, VARY and IF-JUMP / QuickJS WASI'],
    'conniver60024': ['CONNIVER', 'MIT AI context tree, pattern DB, demons and generators / CPython WASI'],
    'kee60024': ['KEE', 'IntelliCorp frame units, slots and TellAndAsk rules / CPython WASI'],
}

_SPECS = {
    'notor60024': (
        'exp60024a',
        [],
        'esolangs.org/wiki/!or',
        [
            ('((1^1)^0)`((1&1)|(0&(1^1)))`(1!&1)`(0!|0)`(1!^0)`', '01010'),
            ('A:{0 1 0 0 1 0 0 0} B:{0 1 1 0 1 0 0 1} C:{0x8} (A^C),(B|C),', 'Hi'),
            ('+[X Y][(X^Y)`(X&Y)`] A:1 B:0 {A}>+ {B}>+', '10'),
            ('A:0 [A:1]A A.', '1'),
        ],
    ),
    'el160024': (
        'qjs',
        ['--std', '--script', '/tools/exp60024a_el160024.js'],
        'en.wikipedia.org/wiki/ECL_(programming_system)',
        [
            (
                '% Euclidean GCD in EL1 %\n'
                'gcd <- EXPR(m:INT BYVAL, n: INT BYVAL; INT)\n'
                'BEGIN\n'
                '  DECL r:INT;\n'
                '  REPEAT\n'
                '    r <- rem(m, n);\n'
                '    r = 0 => n;\n'
                '    m <- n;\n'
                '    n <- r;\n'
                '  END;\n'
                'END;\n'
                'PRINT(gcd(48, 18));',
                '6',
            ),
            (
                'MODE PAIR = RECORD(x: INT, y: INT);\n'
                'DECL p: PAIR <- NEW PAIR(6, 7);\n'
                'DECL s: INT <- 0;\n'
                'FOR i := 1 UPTO 4 DO s <- s + i; OD;\n'
                'PRINT(p.x * p.y, ":", s);',
                '42:10',
            ),
            (
                '[) DECL w: STRING <- "EL1";\n'
                'IF len(w) = 3 THEN PRINT(w, "-", w[2]); ELSE PRINT("bad"); FI; (]',
                'EL1-L',
            ),
        ],
    ),
    'mathmatic60024': (
        'qjs',
        ['--std', '--script', '/tools/exp60024a_mathmatic60024.js'],
        'en.wikipedia.org/wiki/MATH-MATIC',
        [
            (
                '(1) ARRAY A(5) .\n'
                '(2) VARY I 1 (1) 3 SENTENCE 3 THRU 4 .\n'
                '(3) A(I) = I * I .\n'
                '(4) IGNORE .\n'
                '(5) VARY I 3 (-1) 1 SENTENCE 6 THRU 9 .\n'
                '(6) Y = SQR | A(I) | + 5 * I ^ 2 .\n'
                '(7) IF Y > 30, JUMP TO SENTENCE 9 .\n'
                '(8) PRINT-OUT I, Y .\n'
                '(9) IGNORE .\n'
                '(10) STOP .',
                '2 22\n1 6\n',
            ),
            (
                '(1) S = 0 .\n'
                '(2) VARY K 1 (1) 5 SENTENCE 3 THRU 3 .\n'
                '(3) S = S + K * 2 .\n'
                '(4) PRINT-OUT S .\n'
                '(5) STOP .',
                '30\n',
            ),
            (
                '(1) X = 10 .\n'
                '(2) IF X = 10 JUMP TO SENTENCE 4 .\n'
                '(3) TYPE-OUT "NO" .\n'
                '(4) TYPE-OUT "OK:", ABS | -7 | .\n'
                '(5) STOP .',
                'OK:7',
            ),
        ],
    ),
    'conniver60024': (
        'python',
        ['-B', '/tools/exp60024a.py', 'conniver60024'],
        'en.wikipedia.org/wiki/Conniver_(programming_language)',
        [
            (
                '(CDEFUN GEN-PAIRS (N "AUX" X)\n'
                '  (CSETQ X N)\n'
                '  (AU-REVOIR X)\n'
                '  (CSETQ X (* X 2))\n'
                '  (AU-REVOIR X)\n'
                '  (ADIEU (+ X 1)))\n'
                '(CSETQ P (GEN-PAIRS 5))\n'
                '(PRINC (TRY-NEXT P)) (PRINC ",") (PRINC (TRY-NEXT P)) (PRINC ",") (PRINC (TRY-NEXT P))',
                '5,10,11',
            ),
            (
                '(IF-ADDED LOG-ON \'(BLOCK ?X ON ?Y) (PRINC ?X) (PRINC "->") (PRINC ?Y) (PRINC " "))\n'
                '(ADD \'(BLOCK B ON A))\n'
                '(PUSH-CONTEXT)\n'
                '(ADD \'(BLOCK C ON B))\n'
                '(REMOVE \'(BLOCK B ON A))\n'
                '(PRINC (LENGTH (FETCH \'(BLOCK ?U ON ?V))))\n'
                '(POP-CONTEXT)\n'
                '(PRINC ":")\n'
                '(PRINC (LENGTH (FETCH \'(BLOCK ?U ON ?V))))',
                'B->A C->B 1:1',
            ),
            (
                '(CDEFUN FACT (N "AUX" ACC)\n'
                '  (PROG ()\n'
                '    (CSETQ ACC 1)\n'
                '    LOOP\n'
                '    (COND ((= N 0) (RETURN ACC)))\n'
                '    (CSETQ ACC (* ACC N))\n'
                '    (CSETQ N (- N 1))\n'
                '    (GO LOOP)))\n'
                '(PRINC (FACT 5))',
                '120',
            ),
        ],
    ),
    'kee60024': (
        'python',
        ['-B', '/tools/exp60024a.py', 'kee60024'],
        'en.wikipedia.org/wiki/IntelliCorp_(Software)',
        [
            (
                '(CREATE.UNIT \'ANIMAL)\n'
                '(PUT.VALUE \'ANIMAL \'BLOOD \'WARM)\n'
                '(CREATE.UNIT \'DOG \'(ANIMAL))\n'
                '(ASSERT \'(THE AGE OF MY.BROTHER IS 28))\n'
                '(DEF.RULE \'DOG-MAMMAL \'(IF (THE BLOOD OF ?U IS WARM) THEN (THE CLASS OF ?U IS MAMMAL)))\n'
                '(PRINC (GET.VALUE \'DOG \'BLOOD))\n'
                '(PRINC ":")\n'
                '(PRINC (CADR (ASSOC \'?WHAT (CAR (QUERY \'(THE AGE OF MY.BROTHER IS ?WHAT))))))\n'
                '(PRINC ":")\n'
                '(PRINC (CADR (ASSOC \'?C (CAR (QUERY \'(THE CLASS OF DOG IS ?C))))))',
                'WARM:28:MAMMAL',
            ),
            (
                '(DEFUN GREET-UNIT (SELF NAME) (PRINC SELF) (PRINC ":") (PRINC NAME))\n'
                '(CREATE.UNIT \'AGENT)\n'
                '(PUT.VALUE \'AGENT \'SAY \'GREET-UNIT)\n'
                '(UNITMSG \'AGENT \'SAY "KEE")',
                'AGENT:KEE',
            ),
            (
                '(ASSERT \'(THE TEMP OF BOILER IS 120))\n'
                '(DEF.RULE \'ALERT \'(IF (THE TEMP OF ?X IS 120) THEN (THE STATE OF ?X IS HOT)))\n'
                '(PRINC (GET.VALUE \'BOILER \'STATE))\n'
                '(RETRACT \'(THE TEMP OF BOILER IS 120))\n'
                '(PRINC ":")\n'
                '(PRINC (QUERY \'(THE TEMP OF BOILER IS ?T)))',
                'HOT:NIL',
            ),
        ],
    ),
}

bad = {
    'notor60024': 'A:{0 1} A[]',
    'el160024': 'BEGIN PRINT("unclosed")',
    'mathmatic60024': '(1) JUMP TO SENTENCE 99 .',
    'conniver60024': '(POP-CONTEXT)',
    'kee60024': '(GET.VALUE \'MISSING.UNIT \'SLOT)',
}

def register(reg):
    for k, (vm, args, ref, tests) in _SPECS.items():
        reg(k, vm, args, tests, ref)

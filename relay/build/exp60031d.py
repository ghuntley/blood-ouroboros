import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _leap_expr(s):
    if not s:
        return '""'
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append('""' if ch == '"' else ch)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'CHAR({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return ' & '.join(parts)


def _emit_outstrs(s):
    if not s:
        return ''
    out = []
    step = 32768
    for i in range(0, len(s), step):
        out.append('  OUTSTR(' + _leap_expr(s[i:i + step]) + ');\n')
    return ''.join(out)


def leap_emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'BEGIN\n'
        + _emit_outstrs(left)
        + '  OUTSTR("' + D + '");\n'
        + _emit_outstrs(right)
        + 'END\n'
    )
    src = Source(code)
    src.raw = raw
    return src


def py_wrap(t):
    m = '__EXP60031_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + ".replace(" + json.dumps(m) + ",d),end='')\n"


def js_wrap(t):
    m = '__EXP60031_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + ".split(" + json.dumps(m) + ").join(d));\n"


wrap = {'leap60031': leap_emit}
labels = {'leap60031': ['LEAP', 'ALGOL-60 associative triples, sets and FOREACH pattern queries / CPython WASI']}

tests = [
    (
        """BEGIN
  ITEM father, alice, bob, carol;
  ITEMVAR x, y;
  SET res;
  MAKE father XOR carol EQV bob;
  MAKE father XOR bob EQV alice;
  FOREACH x, y SUCH THAT father XOR carol EQV x AND father XOR x EQV y DO
    PUT y IN res;
  FOREACH y SUCH THAT y IN res DO
    OUTSTR(NAME(y));
END
""",
        'alice',
    ),
    (
        """BEGIN
  ITEM color, cube, pyr, red, blue;
  ITEMVAR obj, col;
  INTEGER i;
  MAKE color XOR cube EQV red;
  MAKE color XOR pyr EQV blue;
  ERASE color XOR pyr EQV ANY;
  FOREACH obj, col SUCH THAT color XOR obj EQV col DO
    OUTSTR(NAME(obj) & "=" & NAME(col) & ";");
  FOR i := 1 STEP 2 UNTIL 5 DO
    OUTSTR(CVS(i));
END
""",
        'cube=red;135',
    ),
    (
        """BEGIN
  ITEM a, b, c;
  SET s;
  INTEGER k;
  PUT a IN s;
  PUT b IN s;
  REMOVE a FROM s;
  k := 0;
  WHILE k < 2 DO
  BEGIN
    IF (b IN s) AND NOT (a IN s) THEN
      OUTSTR(CVS(k));
    k := k + 1;
  END;
  IF (1 = 1) XOR (1 = 2) THEN
    OUTSTR(CHAR(10));
END
""",
        '01\n',
    ),
]

bad = {
    'leap60031': """BEGIN
  ITEM father, bob;
  FOREACH bob SUCH THAT father XOR bob EQV bob DO
    OUTSTR("bad");
END
"""
}


def register(reg):
    reg('leap60031', 'python', ['-B', '/tools/exp60031d.py', 'leap60031'], tests, 'en.wikipedia.org/wiki/LEAP_(programming_language)')

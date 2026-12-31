import json

D = '__INSERT_TABLE__'
K = 'fortransit60009'
REF = 'pldb.io/concepts/fortransit.html'

class Source(str):
    pass

def emit_fortransit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    items = []
    if pre:
        items.append(f'{len(pre)}H{pre}')
    items.append(f'<<<{D}>>>')
    if post:
        items.append(f'{len(post)}H{post}')
    prog = '      PRINT 10\n   10 FORMAT (' + ', '.join(items) + ')\n      END\n'
    src = Source(prog)
    src.raw = raw
    return src

labels = {
    K: ['FORTRANSIT', 'IBM 650 1957 FORTRAN-to-IT system with 5-char names, 2D arrays, arithmetic IF and Hollerith FORMAT / C17 WASI'],
}

wrap = {K: emit_fortransit}

tests = [
    (
        'C SUM OF SQUARES\n'
        '      ISUM = 0\n'
        '      DO 10 I = 1, 4\n'
        '      ISUM = ISUM + I * I\n'
        '   10 CONTINUE\n'
        '      IF (ISUM - 30) 20, 30, 20\n'
        '   20 PRINT 100, ISUM\n'
        '      STOP\n'
        '   30 PRINT 101, ISUM\n'
        '  100 FORMAT (3HNO=, I3)\n'
        '  101 FORMAT (3HOK=, I3)\n'
        '      END\n',
        'OK= 30',
    ),
    (
        '      DIMENSION X(3)\n'
        '      X(1) = 3.0\n'
        '      X(2) = 4.0\n'
        '      X(3) = SQRTF(X(1)**2 + X(2)**2)\n'
        '      K = FIXF(X(3) + 0.5)\n'
        '      PRINT 10, K\n'
        '   10 FORMAT (I2)\n'
        '      END\n',
        ' 5',
    ),
    (
        '      DIMENSION M(2, 2)\n'
        '      DO 10 I = 1, 2\n'
        '      DO 10 J = 1, 2\n'
        '      M(I, J) = I * 10 + J\n'
        '   10 CONTINUE\n'
        '      PRINT 20, M(1, 2), M(2, 1)\n'
        '   20 FORMAT (I2, 1H/, I2)\n'
        '      END\n',
        '12/21',
    ),
]

bad = {
    K: [
        '      TOOLONG = 1\n      END\n',
        '      DIMENSION A(2, 2, 2)\n      END\n',
        '      GOTO 999\n      END\n',
    ]
}

def register(reg):
    reg(K, 'exp60009b', [], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"

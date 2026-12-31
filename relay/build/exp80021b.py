import json

D = '__INSERT_TABLE__'
KEY = 'bfx80021'
NAME = 'BFX'
REF = 'https://esolangs.org/wiki/BFX'
K_CELLS = 12
INIT_CELLS = [0, 10, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]
INIT_CODE = '++++++++++[>+>+++>++++>+++++>++++++>+++++++>++++++++>+++++++++>++++++++++>+++++++++++>++++++++++++<<<<<<<<<<<-]'


class Source(str):
    pass


def dyn(d, k=KEY):
    assert isinstance(d, str) and d.isascii()
    cells = INIT_CELLS[:]
    ptr = 0
    out = []
    for ch in d:
        t = ord(ch)
        best_cost = 10**9
        best_j = 0
        best_df = 0
        for j in range(K_CELLS):
            mv = abs(j - ptr)
            df = (t - cells[j]) & 255
            step = df if df <= 128 else (256 - df)
            cost = mv + step + 1
            if cost < best_cost:
                best_cost = cost
                best_j = j
                best_df = df
        if best_j > ptr:
            out.append('>' * (best_j - ptr))
        elif best_j < ptr:
            out.append('<' * (ptr - best_j))
        if best_df != 0:
            if best_df <= 128:
                out.append('+' * best_df)
            else:
                out.append('-' * (256 - best_df))
        out.append('.')
        cells[best_j] = t
        ptr = best_j
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    header = '!8bit\n!unsigned\n(BFX table wrapper)\n'
    next_win = '>' * K_CELLS
    res = Source(
        header
        + INIT_CODE
        + dyn(left)
        + next_win
        + INIT_CODE
        + D
        + next_win
        + INIT_CODE
        + dyn(right)
    )
    res.raw = raw
    res.k = KEY
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = '@@BFX_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    lines = [
        f'const d={json.dumps(D)};',
        f'const K={K_CELLS};',
        f'const cells=new Uint8Array({json.dumps(INIT_CELLS)});',
        'let ptr=0;',
        'const chunks=[];',
        'for(let i=0;i<d.length;i++){',
        '  const t=d.charCodeAt(i)&255;',
        '  let bestCost=1e9,bestJ=0,bestDf=0;',
        '  for(let j=0;j<K;j++){',
        '    const mv=j>=ptr?(j-ptr):(ptr-j);',
        '    const df=(t-cells[j])&255;',
        '    const step=df<=128?df:(256-df);',
        '    const cost=mv+step+1;',
        '    if(cost<bestCost){bestCost=cost;bestJ=j;bestDf=df;}',
        '  }',
        "  if(bestJ>ptr)chunks.push('>'.repeat(bestJ-ptr));",
        "  else if(bestJ<ptr)chunks.push('<'.repeat(ptr-bestJ));",
        "  if(bestDf!==0)chunks.push(bestDf<=128?'+'.repeat(bestDf):'-'.repeat(256-bestDf));",
        "  chunks.push('.');",
        '  cells[bestJ]=t;',
        '  ptr=bestJ;',
        '}',
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(chunks.join("")));',
    ]
    return '\n'.join(lines) + '\n'


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = '@@BFX_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    lines = [
        f'd = {json.dumps(D)}',
        f'K = {K_CELLS}',
        f'cells = {json.dumps(INIT_CELLS)}',
        'ptr = 0',
        'out = []',
        'for ch in d:',
        '    t = ord(ch) & 255',
        '    best_cost = 10**9',
        '    best_j = 0',
        '    best_df = 0',
        '    for j in range(K):',
        '        mv = (j - ptr) if j >= ptr else (ptr - j)',
        '        df = (t - cells[j]) & 255',
        '        step = df if df <= 128 else (256 - df)',
        '        cost = mv + step + 1',
        '        if cost < best_cost:',
        '            best_cost = cost',
        '            best_j = j',
        '            best_df = df',
        '    if best_j > ptr:',
        "        out.append('>' * (best_j - ptr))",
        '    elif best_j < ptr:',
        "        out.append('<' * (ptr - best_j))",
        '    if best_df:',
        "        out.append(('+' * best_df) if best_df <= 128 else ('-' * (256 - best_df)))",
        "    out.append('.')",
        '    cells[best_j] = t',
        '    ptr = best_j',
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, ''.join(out)), end='')",
    ]
    return '\n'.join(lines) + '\n'


labels = {
    KEY: [
        NAME,
        'Brainfuck extension with !8/16/32/64bit and !signed/unsigned metadata, #! shebang, (...) comments / C17 WASI',
    ]
}

wrap = {KEY: emit}

tests = [
    # 1. #! line-1 shebang + !16bit + !unsigned + nested (...) comment: 16*16=256 is nonzero in 16-bit
    (
        '#!/usr/bin/env bfx\n'
        '!16bit\n'
        '!unsigned\n'
        '(Outer (nested +-[]{}!) comment)\n'
        '++++++++++++++++[>++++++++++++++++<-]>\n'
        '[[-]>+++++++[>+++++++<-]>.[-]<]\n',
        '1',
    ),
    # 2. !8bit + !signed: 0 - 1 wraps to 255, divided by 3 = 85 ('U')
    (
        '!8bit\n'
        '!signed\n'
        '-[>+<---]>.\n',
        'U',
    ),
    # 3. !32bit loop printing "BFX" with inline (...) comments containing BF symbols
    (
        '!32bit\n'
        '++++++++++(ignored +-[]<<>>.,)[>++++++>+++++++>+++++++++<<<-]\n'
        '>++++++.>.[-]++[>+++++++++++<-]>-(--)>------.\n'
        '(Reset? No, wait: 10*6+6=66=B, 10*7=70=F, 2*11+66? No: use cell 3!)\n',
        '',  # placeholder replaced below
    ),
]

# Build clean test 3: 10 * [6, 7, 9] -> [60, 70, 90] -> +6='B'(66), .'F'(70), -2='X'(88)
tests[2] = (
    '!32bit\n'
    '++++++++++(ignored +-[]<<>>.,)[>++++++>+++++++>+++++++++<<<-]\n'
    '>++++++.>.>--.\n',
    'BFX',
)
tests.append((
    emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, dyn('Z')),
    'a"b\\c\nd\nZ',
))

bad = [
    '{unknown_ext}',
    '(unclosed comment',
    '[+',
    '!128bit\n+.\n',
    '<',
]


def register(reg):
    reg(KEY, 'exp80021b', [], tests, REF)

import json
import re

D = '__INSERT_TABLE__'
K_MAZE = 'themaze80045'
K_QWERTY = 'qwertycode80045'


class Source(str):
    pass


def _maze_push_str(s):
    """Return Maze commands that push chars of s onto stack (first char on top)."""
    if not s:
        return ''
    # Split into safe printable chunks (no '"', control chars, or DEL) vs single char codes
    tokens = re.findall(r'[^\x00-\x1f\x7f"]+|[\x00-\x1f\x7f"]', s)
    parts = []
    for tok in reversed(tokens):
        if len(tok) == 1 and (ord(tok) < 32 or ord(tok) == 127 or tok == '"'):
            parts.append(f' {ord(tok)} ')
        else:
            parts.append(f'"{tok}"')
    return ''.join(parts)


def emit_maze(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    push_left = _maze_push_str(left)
    push_right = _maze_push_str(right)
    row1 = f'WM0{push_left} 3 3|W'
    row3 = f'W   >wG0"{D}" 6 6|W'
    row6 = f'W      >wG0{push_right} 9 9|W'
    grid = '\n'.join([
        'WWWWWWWWWW',
        row1,
        'WWWWWWWWWW',
        row3,
        'W W^OWWWWW',
        'WWWWWWWWWW',
        row6,
        'W    W^OWW',
        'WWWWWWWWWWWWWWW',
        'W         >wKW',
        'W       W^OWWWW',
        'WWWWWWWWWWWWWWW',
    ]) + '\n'
    res = Source(grid)
    res.raw = raw
    res.k = K_MAZE
    return res


def _build_qwerty_lut():
    # Put digits 0-9 in indices 0..9 (5 bytes each: B[i].)
    # Remaining printable ASCII 32..126 + \n, \t, \r in 10..97 (6 bytes each)
    # Remaining control chars in 98..127 (6-7 bytes each)
    priority = (
        [ord(c) for c in '0123456789']
        + [o for o in range(32, 127) if chr(o) not in '0123456789']
        + [10, 9, 13]
        + [o for o in range(128) if o not in range(32, 127) and o not in (10, 9, 13)]
    )
    init_parts = []
    lut = [None] * 128
    for idx, b in enumerate(priority):
        init_parts.append(f'B[{idx}]A({b})')
        lut[b] = f'B[{idx}].'
    return ''.join(init_parts) + '\n', lut


_QWERTY_HEADER, _QWERTY_LUT = _build_qwerty_lut()


def emit_qwerty(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_enc = ''.join(_QWERTY_LUT[ord(c)] for c in left)
    right_enc = ''.join(_QWERTY_LUT[ord(c)] for c in right)
    code = _QWERTY_HEADER + left_enc + D + right_enc + 'E\n'
    res = Source(code)
    res.raw = raw
    res.k = K_QWERTY
    return res


def dyn(d, k=K_MAZE):
    assert isinstance(d, str) and d.isascii()
    if k == K_QWERTY:
        lut = _QWERTY_LUT
        return ''.join(lut[ord(c)] for c in d)
    return d


def _is_qwerty(t):
    k = getattr(t, 'k', None)
    if k is not None:
        return k == K_QWERTY
    return t.startswith('B[0]A(')


def _slot(t):
    m = '@@EXP80045_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    if _is_qwerty(t):
        lut_json = json.dumps(_QWERTY_LUT)
        return (
            f"const d = '{D}';\n"
            f'const lut = {lut_json};\n'
            'const parts = [];\n'
            'for (let i = 0; i < d.length; i++) parts.push(lut[d.charCodeAt(i)]);\n'
            f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
        )
    return (
        f"const d = '{D}';\n"
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    if _is_qwerty(t):
        lut_json = json.dumps(_QWERTY_LUT)
        return (
            f"d = '{D}'\n"
            f'lut = {lut_json}\n'
            "enc = ''.join(lut[ord(c)] for c in d)\n"
            f"print({body!r}.replace({slot!r}, enc), end='')\n"
        )
    return (
        f"d = '{D}'\n"
        f"print({body!r}.replace({slot!r}, d), end='')\n"
    )


labels = {
    K_MAZE: [
        'The Maze',
        '2D creature-based stack maze language (mice, directional walls, stacks, teleport) / QuickJS',
    ],
    K_QWERTY: [
        'Qwertycode',
        'Tape-based QWERTY command language with loops, subroutines, gotos, conditionals and byte indexing / QuickJS',
    ],
}

wrap = {
    K_MAZE: emit_maze,
    K_QWERTY: emit_qwerty,
}

bad = {
    K_MAZE: [
        '',
        'WWWW\nW  W\nWWWW\n',
        'WWWW\nWM"unterminated\nWWWW\n',
        'WWWW\nWMOW\nWWWW\n',
    ],
    K_QWERTY: [
        '',
        'K\n',
        'BA(\n',
        '$(99)\n',
        ':(99)\n',
    ],
}


def register(reg):
    maze_tests = [
        (
            'WWWWWWWWWWWWWWWWWWWWWW\n'
            'WM0"Hello World!"`OwKW\n'
            'WWWWWWWWWWWWWWWWWWWWWW\n',
            'Hello World!',
        ),
        (
            'WWWWWWWWWWWWWWW\n'
            'WM1 1`Q+Do~   W\n'
            'WWWWWWWWWW W  W\n'
            'W   W    W W  W\n'
            'W   W    K w <W\n'
            'WWWWWWWWWWWWWWW\n',
            '2',
        ),
        (
            'WWWWWWWWWWWWWWWWWW\n'
            'WM67N66N65N 1 3| W\n'
            'WWWWWWWWWWWWWWWWWW\n'
            'W nO12 3|        W\n'
            'WWWWWWWWWWWWWWWWWW\n'
            'WWWWWWWWWWWWWWWWWW\n',
            'A',
        ),
        (
            emit_maze('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\nd\nZ',
        ),
    ]
    # Let's make maze test 2 and 3 compute clean non-trivial multi-char outputs:
    # Test 2: compute 5! = 120 using stack + conditional loop
    maze_tests[1] = (
        'WWWWWWWWWWWWWWWWWWW\n'
        'WM1 5`>DR*S1- wGoKW\n'
        'WWWWWW^      <WWWWW\n'
        'WWWWWWWWWWWWWWWWWWW\n',
        '120',
    )
    # Test 3: global stack N/n + arithmetic ('A' + 1 = 'B', 'C')
    maze_tests[2] = (
        'WWWWWWWWWWWWWWWWWW\n'
        'WM67N65 1+NnOnOKW \n'
        'WWWWWWWWWWWWWWWWWW\n',
        'BC',
    )

    qwerty_tests = [
        (
            'BA(72)B.BA(101)B.BA(108)#B.#(2)BA(111)B.BA(32)B.'
            'BA(87)B.BA(111)B.BA(114)B.BA(108)B.BA(100)B.BA(33)B._\n',
            'Hello World!\n',
        ),
        (
            '~(1){B.B+}BA(65)#$(1)#(5)?"B=(70)"{B.}_\n',
            'ABCDEF\n',
        ),
        (
            'B[0]A(30)B[1]A(12)B[0]+(B[1])B[0]`E\n',
            '42',
        ),
        (
            emit_qwerty('a"b\\c\nd\n__INSERT_TABLE__').replace(D, dyn('Z', K_QWERTY)),
            'a"b\\c\nd\nZ',
        ),
    ]

    reg(
        K_MAZE,
        'qjs',
        ['--std', '--script', '/tools/exp80045a_maze.js'],
        maze_tests,
        'https://esolangs.org/wiki/The_Maze',
    )
    reg(
        K_QWERTY,
        'qjs',
        ['--std', '--script', '/tools/exp80045a_qwerty.js'],
        qwerty_tests,
        'https://esolangs.org/wiki/Qwertycode',
    )

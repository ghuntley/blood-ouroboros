D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def _escape_mod_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\u%04x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _encode_mod_literal(s):
    # Prevent $(...) interpolation triggers in raw text without inventing escapes
    if '$(' not in s:
        return '"' + _escape_mod_str(s) + '"'
    parts = s.split('$(')
    exprs = []
    for idx, p in enumerate(parts):
        if idx > 0:
            exprs.append('"$"+' + '"(' + _escape_mod_str(p) + '"')
        else:
            exprs.append('"' + _escape_mod_str(p) + '"')
    return '+'.join(exprs)


def emit_modulelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '$(' not in left and '$(' not in right and not left.endswith('$'):
        prog = 'print("' + _escape_mod_str(left) + D + _escape_mod_str(right) + '")\n'
    else:
        chunks = []
        if left:
            chunks.append(_encode_mod_literal(left))
        chunks.append('"' + D + '"')
        if right:
            chunks.append(_encode_mod_literal(right))
        prog = 'print(' + '+'.join(chunks) + ')\n'
    return _make_source(raw, prog, 'modulelang93032')


def _is_assem_safe_str(s):
    return all(32 <= ord(c) <= 126 and c not in ('"', '\\') for c in s)


def _segment_assem(s):
    segs = []
    i = 0
    n = len(s)
    while i < n:
        if 32 <= ord(s[i]) <= 126 and s[i] not in ('"', '\\'):
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] not in ('"', '\\'):
                j += 1
            if j - i >= 5:
                segs.append(('asset', s[i:j]))
                i = j
                continue
        segs.append(('byte', ord(s[i])))
        i += 1
    return segs


def emit_assemscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    # Compact RPT loop form when raw consists of 3 newline-terminated safe segments:
    # A + "\n" + D + "\n" + B + "\n"
    if (
        left.endswith('\n')
        and right.startswith('\n')
        and right.endswith('\n')
        and len(right) >= 2
        and _is_assem_safe_str(left[:-1])
        and _is_assem_safe_str(right[1:-1])
        and left[:-1]
        and right[1:-1]
    ):
        lines = [
            f'#asset 3 "{left[:-1]}"',
            f'#asset 2 "{D}"',
            f'#asset 1 "{right[1:-1]}"',
            'MOV -3',
            'VAL 3',
            'RPT -3 {',
            'MOV -1',
            'VAL -3',
            'MOV -2',
            'VAL -1',
            'MOV 0',
            'VAL 1',
            'CAL',
            'MOV -2',
            'VAL 1',
            'MOV 0',
            'VAL 2',
            'CAL',
            'MOV -1',
            'VAL 1',
            'MOV 0',
            'VAL 101',
            'CAL',
            'MOV 1',
            'VAL 10',
            'MOV 0',
            'VAL 100',
            'CAL',
            'MOV -3',
            'VAL --',
            '}',
        ]
        prog = '\n'.join(lines) + '\n'
        return _make_source(raw, prog, 'assemscript93032')

    segs = _segment_assem(left) + [('asset', D)] + _segment_assem(right)
    asset_decls = []
    body_lines = ['MOV -2', 'VAL 1']
    aid = 0
    in_byte_mode = False
    first_asset = True

    for kind, val in segs:
        if kind == 'asset':
            asset_decls.append(f'#asset {aid} "{val}"')
            if not first_asset:
                body_lines.extend(['MOV -2', 'VAL 1'])
            first_asset = False
            body_lines.extend([
                'MOV -1',
                f'VAL {aid}',
                'MOV 0',
                'VAL 2',
                'CAL',
                'MOV -1',
                'VAL 1',
                'MOV 0',
                'VAL 101',
                'CAL',
            ])
            aid += 1
            in_byte_mode = False
        else:
            if not in_byte_mode:
                if first_asset:
                    body_lines.extend(['MOV -1', 'VAL 1'])
                    first_asset = False
                body_lines.extend(['MOV 0', 'VAL 100'])
                in_byte_mode = True
            body_lines.extend(['MOV 1', f'VAL {val}', 'CAL'])

    prog = '\n'.join(asset_decls + body_lines) + '\n'
    return _make_source(raw, prog, 'assemscript93032')


wrap = {
    'modulelang93032': emit_modulelang,
    'assemscript93032': emit_assemscript,
}


_MOD_CTRL_1 = """\
! Forward function declarations, recursion, and string interpolation
def fib (int) -> int
def div (int, int) -> int

fib (n)
  if n <= 1
    ret n
  end
  ret fib(n - 1) + fib(n - 2)

div (x, y)
  if y is 0
    ret 0
  end
  ret x / y

PI := 3.14
print("fib=$(fib(8)) div=$(div(19, 4)) pi=$(PI)\\n")
"""

_MOD_CTRL_2 = """\
! Arrays with new, negative indexing, :push/:pop/:free, loop, break, continue
int i; int<u16> result;
int list1 = new [4]{1, 4, 3, 6}
int list2 = new [4]{2, 3, 7, 1}

loop
  if i >= len(list1)
    break
  end
  if i is 1
    i += 1
    continue
  end
  result += (list1[i] * list2[i])
  i += 1
end

list1:push(9)
int popped = list1:pop()
int freed = list2:free()
print("res=$(result) last=$(list1[-1]) pop=$(popped) free=$(freed)\\n")
"""

_MOD_CTRL_3 = """\
! Types, bit-wise/logic operators, shifts, references, and compound expressions
int x = 0b0101
int y = 0x0F
int a = not 5
bool b1 = (typeof(1.2) is float)
bool b2 = (typeof("hi") is char)
int c = (x += 3)
int r = ref c
r += 4
int sh = 5 << 2
int pw = 2 ^ 5
print("a=$(a) y=$(y) b=$(b1)$(b2) c=$(c) sh=$(sh) pw=$(pw)\\n")
"""

_MOD_CTRL_4 = """\
! Namespaces/structs (tef), methods, and string escape rules
tef Pair<T>
  T first = 0
  T second = 0
  def sum () -> T
end

Pair<int> : sum ()
  ret first + second

Pair<int> p = Pair<int>(17, 25)
print("\\'\\"\\\\\\s\\tSum=$(p:sum())\\n")
"""


_ASSEM_CTRL_1 = """\
// Asset store, getAsset (002), and writeStr (101)
#asset 0 "Hello, AssemScript!"
#asset 1 " | OK"

MOV -1
VAL 0
MOV -2
VAL 1
MOV 0
VAL 2
CAL

MOV -1
VAL 1
MOV 0
VAL 101
CAL

MOV -1
VAL 1
MOV -2
VAL 1
MOV 0
VAL 2
CAL

MOV -1
VAL 1
MOV 0
VAL 101
CAL

MOV 1
VAL 10
MOV -1
VAL 1
MOV 0
VAL 100
CAL
"""

_ASSEM_CTRL_2 = """\
// RPT <pos> loop, VAL ++ / --, MOV nxt / prv, write (100), and writeNum (102)
MOV 1
VAL 65
MOV 2
VAL 5

RPT 2 {
  MOV -1
  VAL 1
  MOV 0
  VAL 100
  CAL
  MOV 1
  VAL ++
  MOV 2
  VAL --
}

MOV 1
VAL 58
MOV -1
VAL 1
MOV 0
VAL 100
CAL

MOV -1
VAL 42
MOV 0
VAL 102
CAL

MOV 1
VAL 10
MOV -1
VAL 1
MOV 0
VAL 100
CAL
"""

_ASSEM_CTRL_3 = """\
// Logic & comparison library functions: equals (4), and (5), or (6), not (7), bigger (8), copyTo (1)
MOV 10
VAL 15
MOV 11
VAL 15
MOV 12
VAL 9

// equals(10, 11, 20) -> 1
MOV -1
VAL 10
MOV -2
VAL 11
MOV -3
VAL 20
MOV 0
VAL 4
CAL

// bigger(10, 12, 21) -> 1
MOV -1
VAL 10
MOV -2
VAL 12
MOV -3
VAL 21
MOV 0
VAL 8
CAL

// bigger(12, 10, 22) -> 0
MOV -1
VAL 12
MOV -2
VAL 10
MOV -3
VAL 22
MOV 0
VAL 8
CAL

// and(20, 21, 23) -> 1; or(22, 21, 24) -> 1; not(20, 25) -> 0
MOV -1
VAL 20
MOV -2
VAL 21
MOV -3
VAL 23
MOV 0
VAL 5
CAL

MOV -1
VAL 22
MOV -2
VAL 21
MOV -3
VAL 24
MOV 0
VAL 6
CAL

MOV -1
VAL 20
MOV -2
VAL 25
MOV 0
VAL 7
CAL

// copyTo(23, 26) -> 1
MOV -1
VAL 23
MOV -2
VAL 26
MOV 0
VAL 1
CAL

MOV 1
VAL 20
MOV 2
VAL 7
RPT 2 {
  MOV -1
  VAL 1
  MOV -2
  VAL -1
  MOV 0
  VAL 1
  CAL
  MOV 0
  VAL 1
  CAL
  MOV 0
  VAL 102
  CAL
  MOV 1
  VAL ++
  MOV 2
  VAL --
}
MOV 1
VAL 10
MOV -1
VAL 1
MOV 0
VAL 100
CAL
"""

_ASSEM_CTRL_4 = """\
// RPT cur dynamic pointer traversal transforming characters in-place
#asset 0 "ABCD"
MOV -1
VAL 0
MOV -2
VAL 10
MOV 0
VAL 2
CAL

MOV 10
RPT cur {
  VAL ++
  MOV nxt
}

MOV -1
VAL 10
MOV 0
VAL 101
CAL

MOV 1
VAL 10
MOV -1
VAL 1
MOV 0
VAL 100
CAL
"""


SPECS = {
    'modulelang93032': (
        'module-lang',
        'Module Language statically-typed procedural scripting language (bool/int/float/char/wchar, new arrays & :push/:pop/:free, def/ret, tef namespaces, 22-level precedence, if/loop, escapes & $() interpolation, no-newline print) / CPython WASI',
        'https://github.com/Module-language/module-lang',
        [
            (_MOD_CTRL_1, 'fib=21 div=4 pi=3.14\n'),
            (_MOD_CTRL_2, 'res=29 last=6 pop=9 free=1\n'),
            (_MOD_CTRL_3, 'a=2 y=15 b=11 c=12 sh=20 pw=32\n'),
            (_MOD_CTRL_4, '\'"\\ \tSum=42\n'),
        ],
        [
            'int x = 10\nint x = 20\nprint(x)\n',
            'PI := 3\nPI = 4\nprint(PI)\n',
            'if 1 is 1\n  print("unclosed")\n',
            'print(missing_ident)\n',
        ],
    ),
    'assemscript93032': (
        'AssemScript',
        'AssemScript assembly-and-pointer hybrid scripting language (#asset, MOV pos/nxt/prv, VAL val/++/--, RPT pos/cur, CAL library ABI, copyTo/getAsset/logic/write/writeStr/writeNum) / CPython WASI',
        'https://github.com/ericlee05/AssemScript',
        [
            (_ASSEM_CTRL_1, 'Hello, AssemScript! | OK\n'),
            (_ASSEM_CTRL_2, 'ABCDE:42\n'),
            (_ASSEM_CTRL_3, '1101101\n'),
            (_ASSEM_CTRL_4, 'BCDE\n'),
        ],
        [
            'JMP 10\n',
            'MOV 1\nVAL 5\nRPT 1 {\nVAL --\n',
            'MOV 0\nVAL 999\nCAL\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {
    k: {
        'id': k,
        'name': name,
        'desc': desc,
        'ref': ref,
        'vm': 'python',
        'args': ['-B', '/tools/exp93032a.py', k],
    }
    for k, (name, desc, ref, _, _) in SPECS.items()
}
tools = {
    k: ['/tools/exp93032a.py', '/tools/lang_modulelang.py' if k == 'modulelang93032' else '/tools/lang_assemscript.py']
    for k in SPECS
}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93032a.py', k], tests, ref)

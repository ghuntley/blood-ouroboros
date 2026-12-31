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


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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


def emit_stackstream(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "{ dup { drop } { 1 - swap stream-stdio swap stream-write putn } elseif } 'putn def\n"
        '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'packed-unmake putn\n'
    )
    return _make_source(raw, prog, 'stackstream86045')


wrap = {
    'stackstream86045': emit_stackstream,
}


_STACKSTREAM_CTRL_1 = """\
# Arithmetic, comparisons, dive, negative dive, dig, bury, stack-size, assert
10 20 30 40 50
{ 1 + } 3 dive
{ { 2 * } -1 dive } 3 dive
stack-size 5 = assert
4 dig 10 = assert
65 `A = assert
100 30 - 70 = assert
7 3 / 2 = assert
7 3 % 1 = assert
6 3 | 7 = assert
6 3 & 2 = assert
5 9 < assert
9 5 > assert
5 5 <= assert
5 5 >= assert
2 bury
stream-stdio swap stream-write
stream-stdio swap stream-write
stream-stdio swap stream-write
44 + stream-stdio swap stream-write
stream-stdio 10 stream-write
"""

_STACKSTREAM_CTRL_2 = """\
# def, redef, while, repeat, recursion, decimal output
{ dup 1 dive swap { drop } { while } elseif } 'while def
{ dup { drop drop } { 1 - swap dup 2 dive swap repeat } elseif } 'repeat def
'repeat 'do-times redef
{
    dup 10 >=
    { `0 + stream-stdio swap stream-write }
    { dup 10 / putu 10 % `0 + stream-stdio swap stream-write }
    elseif
} 'putu def

1 6
{
    dup 1 >
    { 0 }
    { dup 1 - 2 bury * swap dup 1 > }
    elseif
} while
drop putu

`! { dup stream-stdio swap stream-write } 3 do-times drop
stream-stdio 10 stream-write
"""

_STACKSTREAM_CTRL_3 = """\
# packedblock primitives: concat, size, reverse, get, set, new, resize, make, unmake
{ dup { drop } { 1 - swap stream-stdio swap stream-write putn } elseif } 'putn def
{ packed-unmake putn } 'puts def

"ab" "cd" packed-concat
dup packed-size 4 = assert
dup packed-reverse 0 packed-get `d = assert
1 `X packed-set

3 packed-new
0 `P packed-set 1 `Q packed-set 5 packed-resize
4 `R packed-set
dup 2 packed-get 0 = assert
0 packed-get `P = assert

`1 `2 `3 3 packed-make
packed-concat
puts
stream-stdio 10 stream-write
"""

_STACKSTREAM_CTRL_4 = """\
# buffers, streams, tell/seek/read/eof?, parse, codeblock-pack/make, exec
buffer-new
dup `H stream-write
dup `i stream-write
dup stream-tell 2 = assert
dup 0 stream-seek
dup stream-read stream-stdio swap stream-write
dup stream-read stream-stdio swap stream-write
dup stream-eof? 0 = assert
dup stream-read drop
dup stream-eof? 1 = assert
dup 1 `O buffer-write
dup 1 buffer-read stream-stdio swap stream-write
drop

"42" parse 42 = assert
{ `K `O } codeblock-pack
dup packed-size 2 = assert
codeblock-make exec
stream-stdio swap stream-write
stream-stdio swap stream-write
stream-stdio 10 stream-write
"""


SPECS = {
    'stackstream86045': (
        'StackStream',
        'StackStream stack-and-stream esoteric language (dive/dig/bury, codeblocks, packedblocks, streams/buffers, def/if/elseif) / QuickJS WASI',
        'https://github.com/puckipedia/StackStream',
        [
            (_STACKSTREAM_CTRL_1, '(<2A\n'),
            (_STACKSTREAM_CTRL_2, '720!!!\n'),
            (_STACKSTREAM_CTRL_3, 'aXcd321\n'),
            (_STACKSTREAM_CTRL_4, 'HiOOK\n'),
        ],
        [
            '1 2 unknown-method-xyz\n',
            '{ 1 2 +\n',
            '0 assert\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp86045a_{k}.js'], tests, ref)

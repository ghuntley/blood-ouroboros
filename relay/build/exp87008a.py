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


def _escape_html_text(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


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


def emit_rawrcat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" write\n'
    return _make_source(raw, prog, 'rawrcat87008')


def emit_htmlisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('htm-lisp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '<htm-lisp>\n'
        '<print><str>'
        + _escape_html_text(left)
        + D
        + _escape_html_text(right)
        + '</str></print>\n'
        '</htm-lisp>\n'
    )
    return _make_source(raw, prog, 'htmlisp87008')


wrap = {
    'rawrcat87008': emit_rawrcat,
    'htmlisp87008': emit_htmlisp,
}


# --- Positive controls & negative checks ---

_RAWRCAT_CTRL_1 = """\
( Recursive fibonacci definition and arithmetic )
define fib [ dup 1 <= [] [ dup 1 - fib swap 2 - fib + ] if ]
8 fib to_string "fib(8)=" swap + "\\n" + write
"""

_RAWRCAT_CTRL_2 = """\
( Quotations, compose, dip, and list operations )
[ 1 2 ] [ 3 + ] compose apply
popd to_string "composed=" swap +
10 [ 20 30 ] list cons uncons
count to_string " tail_len=" swap +
[ to_string " head=" swap + ] dip
+ + "\\n" + write
"""

_RAWRCAT_CTRL_3 = """\
( While loop, repeat, fold, and channels )
#ch create_channel
1 [ dup #ch <- 2 * ] [ dup 8 <= ] while pop
0 [ #ch -> + ] 4 repeat
[ 10 20 30 ] list 0 [ + ] fold
to_string " sum=" swap +
[ to_string "chan=" swap + ] dip + "\\n" + write
"""

_RAWRCAT_CTRL_4 = """\
( Hashes and lookups )
hash "a" 7 hash_set "b" 35 hash_set
dup "a" hash_get swap
dup "b" hash_safe_get swap
"missing" hash_contains
[ + to_string "sum=" swap + ] dip
to_string " has_missing=" swap + + "\\n" + write
"""

_HTMLISP_CTRL_1 = """\
<htm-lisp>
    <!-- Basic variables and addition -->
    <def><l>x</l><int>1</int></def>
    <def><l>y</l><int>2</int></def>
    <def>
        <l>z</l>
        <add><var><l>x</l></var><var><l>y</l></var></add>
    </def>
    <print><var><l>x</l></var><var><l>y</l></var><var><l>z</l></var></print>
</htm-lisp>
"""

_HTMLISP_CTRL_2 = """\
<htm-lisp>
    <!-- Lexical block scoping, mutation, inc, and dec -->
    <def><l>a</l><int>10</int></def>
    <def><l>b</l><int>20</int></def>
    <block>
        <def><l>a</l><int>100</int></def>
        <mut><l>b</l><int>25</int></mut>
        <inc><l>a</l><int>5</int></inc>
        <dec><l>b</l><int>3</int></dec>
        <print><l>inner</l><var><l>a</l></var><var><l>b</l></var></print>
    </block>
    <print><l>outer</l><var><l>a</l></var><var><l>b</l></var></print>
</htm-lisp>
"""

_HTMLISP_CTRL_3 = """\
<htm-lisp font-size="20px" color="cyan">
    <print sep=",">
        <int>2.9</int>
        <float>2.5</float>
        <str>3.5</str>
        <noop></noop>
        <str>&lt;ok&amp;done&gt;</str>
    </print>
</htm-lisp>
"""

_HTMLISP_CTRL_4 = """\
<htm-lisp>
    <def>
        <l>msg</l>
        <print><l>hello</l><l>htm-lisp</l></print>
    </def>
    <print><add><str>echo=</str><var><l>msg</l></var></add></print>
</htm-lisp>
"""


SPECS = {
    'rawrcat87008': (
        'RawrCat',
        'RawrCat concatenative stack/quotation language (define/[...]/compose/apply/dip/if/while/repeat/fold/list/hash/channels/write, ( ... ) comments) / CPython WASI',
        'https://github.com/ephsec/RawrCat',
        [
            (_RAWRCAT_CTRL_1, 'fib(8)=21\n'),
            (_RAWRCAT_CTRL_2, 'composed=5 head=10 tail_len=2\n'),
            (_RAWRCAT_CTRL_3, 'chan=15 sum=60\n'),
            (_RAWRCAT_CTRL_4, 'sum=42 has_missing=false\n'),
        ],
        [
            'unknown_word_here\n',
            '1 +\n',
            '"unterminated string\n',
        ],
    ),
    'htmlisp87008': (
        'htm-lisp',
        'htm-lisp HTML-tag Lisp programming language (<htm-lisp>/<def>/<mut>/<inc>/<dec>/<var>/<block>/<print>/<noop>/<l>/<int>/<float>/<str>/<add>, <!-- --> comments) / CPython WASI',
        'https://github.com/santerijps/htm-lisp',
        [
            (_HTMLISP_CTRL_1, '1 2 3\n'),
            (_HTMLISP_CTRL_2, 'inner 105 22\nouter 10 22\n'),
            (_HTMLISP_CTRL_3, '2,2.5,3.5,null,<ok&done>\n'),
            (_HTMLISP_CTRL_4, 'hello htm-lisp\necho=hello htm-lisp\n'),
        ],
        [
            '<htm-lisp><print><var><l>missing</l></var></print></htm-lisp>\n',
            '<htm-lisp><print>mixed<int>1</int></print></htm-lisp>\n',
            '<htm-lisp><print>unclosed</htm-lisp>\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87008a.py', k], tests, ref)

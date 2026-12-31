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


def emit_plainprog(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Plain-Programming wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'plainprog85041')


def emit_lcarnitine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('l-carnitine wrapper requires trailing LF')
    body = raw[:-1]
    if '```' in body or body.endswith('`'):
        raise ValueError('l-carnitine triple-backtick string cannot contain ``` or end with `')
    left, right = body.split(D)
    prog = 'PrintToCLI <( ```' + left + D + right + '``` >) %%\n'
    return _make_source(raw, prog, 'lcarnitine85041')


wrap = {
    'plainprog85041': emit_plainprog,
    'lcarnitine85041': emit_lcarnitine,
}


_PLAINPROG_CTRL_1 = """\
// Case-insensitive keywords, variables, and repeat loop
SET name TO "World"
say "Hello, " + name + "!"
repeat 2 times
    Say "Plain!"
end repeat
"""

_PLAINPROG_CTRL_2 = """\
// Math commands and conditional branches
set score to 100
add 50 to score
subtract 20 from score
multiply score by 2
divide score by 4
if score is greater than 200 then
    say "amazing"
else if score is greater than 60 then
    say "score=" + score
else
    say "low"
end if
"""

_PLAINPROG_CTRL_3 = """\
// Lists, while loop, for-each loop, and string pattern matching
create list called fruits
add "apple" to fruits
add "banana" to fruits
set count to 1
while count is less than or equal to 2
    say count
    add 1 to count
end while
for each fruit in fruits
    if fruit starts with "a" and fruit ends with "e" then
        say "match:" + fruit
    else if fruit contains "nan" then
        say "mid:" + fruit
    end if
end for
"""

_PLAINPROG_CTRL_4 = """\
// Functions (define/call/return) and persistent memory (remember/recall/forget)
define greet using who, times_n
    set i to 0
    while i is less than times_n
        say "Hi," + who
        add 1 to i
    end while
    return times_n * 10
end define
remember "Alice" as "user"
recall "user" to u
set r to call greet with u, 2
forget "user"
say "ret=" + r
"""

_LCARNITINE_CTRL_1 = """\
PrintToCLI <( ```Goodbye, cruel world.``` >) %%
The following variable: x Is assigned the following value of: 8 %%
PrintToCLI <( x >) %%
"""

_LCARNITINE_CTRL_2 = """\
The following variable: x Is assigned the following value of: 12 %%
The following variable: y Is assigned the following value of: 10 %%
If is is the case that: <( x Is greater than or equal to: y >)
    <@
        PrintToCLI <( ```Yes.``` >) %%
    >@ %%
If is is the case that: <( y Is less than: x >)
    <@
        PrintToCLI <( x - y >) %%
    >@ %%
"""

_LCARNITINE_CTRL_3 = """\
Perform the procedure: testFunctionArgs<( test >)
    <@
        Return the value of: test + 2 %%
    >@
Perform the procedure: combine<( a %% b >)
    <@
        Return the value of: a * 3 + b %%
    >@
The following variable: ftest Is assigned the following value of: 5 %%
The following variable: atest Is assigned the following value of: testFunctionArgs<( ftest >) %%
PrintToCLI <( atest >) %%
PrintToCLI <( combine<( atest %% 4 >) >) %%
"""

_LCARNITINE_CTRL_4 = """\
Perform the procedure: fact<( n >)
    <@
        If is is the case that: <( n Is less than or equal to: 1 >)
            <@
                Return the value of: 1 %%
            >@ %%
        Return the value of: n * fact<( n - 1 >) %%
    >@
The following variable: res Is assigned the following value of: fact<( 6 >) %%
PrintToCLI <( ```fact6=``` + res >) %%
"""


SPECS = {
    'plainprog85041': (
        'Plain-Programming',
        'Plain English-like imperative language (set..to/say/add/subtract/multiply/divide/if-else-end if/repeat/while/for each/define-call/remember-recall) / CPython WASI',
        'https://github.com/deeptanu100/Plain-Programming',
        [
            (_PLAINPROG_CTRL_1, 'Hello, World!\nPlain!\nPlain!\n'),
            (_PLAINPROG_CTRL_2, 'score=65\n'),
            (_PLAINPROG_CTRL_3, '1\n2\nmatch:apple\nmid:banana\n'),
            (_PLAINPROG_CTRL_4, 'Hi,Alice\nHi,Alice\nret=20\n'),
        ],
        [
            'say missing_var\n',
            'if 1 is less than 2 then\n    say "unclosed"\n',
            'set x 10\n',
        ],
    ),
    'lcarnitine85041': (
        'l-carnitine',
        'L-Carnitine verbose imperative language (PrintToCLI, ```...```, <( >), <@ >@, %%, variables, If blocks, Perform the procedure/Return) / CPython WASI',
        'https://github.com/m-slee/l-carnitine',
        [
            (_LCARNITINE_CTRL_1, 'Goodbye, cruel world.\n8\n'),
            (_LCARNITINE_CTRL_2, 'Yes.\n2\n'),
            (_LCARNITINE_CTRL_3, '7\n25\n'),
            (_LCARNITINE_CTRL_4, 'fact6=720\n'),
        ],
        [
            'PrintToCLI <( missing_var >) %%\n',
            'PrintToCLI <( ```unterminated >) %%\n',
            'The following variable: x Is assigned the following value of: 8\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85041a.py', k], tests, ref)

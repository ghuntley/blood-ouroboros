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


def _escape_entron_lit(s):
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
            raise ValueError(f'Unsupported control char in entron string: 0x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _entron_str_expr(s):
    if '{{' not in s:
        return '"' + _escape_entron_lit(s) + '"'
    chunks = []
    cur = s
    while '{{' in cur:
        ix = cur.index('{{')
        chunks.append('"' + _escape_entron_lit(cur[: ix + 1]) + '"')
        cur = cur[ix + 1 :]
    chunks.append('"' + _escape_entron_lit(cur) + '"')
    return ' joined with '.join(chunks)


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


def emit_entron(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('entron wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    left_lines = left.split('\n')
    right_lines = right.split('\n')
    out_lines = []
    for ln in left_lines[:-1]:
        out_lines.append('display ' + _entron_str_expr(ln))
    mid_parts = []
    if left_lines[-1]:
        mid_parts.append(_entron_str_expr(left_lines[-1]))
    mid_parts.append('"' + D + '"')
    if right_lines[0]:
        mid_parts.append(_entron_str_expr(right_lines[0]))
    out_lines.append('display ' + ' joined with '.join(mid_parts))
    for ln in right_lines[1:]:
        out_lines.append('display ' + _entron_str_expr(ln))
    prog = '\n'.join(out_lines) + '\n'
    return _make_source(raw, prog, 'entron91021')


wrap = {
    'entron91021': emit_entron,
}


_ENTRON_CTRL_1 = """\
note: Variables, plain-English math, string joins, and {{ }} interpolation
define variable score as 100
create greeting as "Hello"
set score to 15 times 4 plus 10
add 25 to score
subtract 5 from score
change score by negative 10
display greeting joined with "!"
display "Score: {{ score }} (half={{ score divided by 2 }}, rem={{ score modulo 7 }})"
display "pow={{ math power of 2 to 6 }}, sqrt={{ math square root of 144 }}, abs={{ math absolute value of negative 9 }}"
display "raw {{ unterminated"
"""

_ENTRON_CTRL_2 = """\
comment: Recursive functions and loops (repeat, count, while with break)
define function fibonacci with n
    if n is at most 0 then
        return 0
    end if
    if n is equal to 1 then
        return 1
    end if
    define variable n1 as n minus 1
    define variable n2 as n minus 2
    define variable r1 as call fibonacci with n1
    define variable r2 as call fibonacci with n2
    return r1 plus r2
end function

define variable f7 as call fibonacci with 7
display "fib7=" joined with f7

repeat 2 times
    display "rep"
end repeat

define variable acc as 0
count from 10 to 4 by negative 3 as step_num do
    add step_num to acc
end count
display "acc=" joined with acc

define variable timer as 1
while timer is at most 10 do
    if timer is equal to 4 then
        break loop
    end if
    add 1 to timer
end while
display "timer=" joined with timer
"""

_ENTRON_CTRL_3 = """\
-- Conditionals, strict switch, and try/otherwise error recovery
define variable age as 17
define variable has_ticket as true
if age is at least 18 and has_ticket then
    display "granted"
otherwise if age is less than 18 or not has_ticket then
    display "denied"
otherwise
    display "review"
end if

define variable day as 2
switch day
    case "2"
        display "str-two"
    case 1 plus 1
        display "num-two"
    otherwise
        display "other"
end switch

try
    define variable broken as 100 divided by 0
otherwise on error err
    display "caught:" joined with err
end try
"""

_ENTRON_CTRL_4 = """\
note: Lists, records, for-each loops, and string helpers
define variable nums as list containing 30 and 10 and 20
append 40 to nums
display "len=" joined with length of nums
display "first=" joined with first item of nums
display "last=" joined with last item of nums
if nums contains 20 then
    display "has20"
end if
display sorted nums
display reversed nums

define variable total as 0
for each x in nums do
    add x to total
end for
display "sum=" joined with total

define variable user as record with key "name" as "Grace" and key "role" as "Eng"
set key "city" in user to "NYC"
display "who={{ value for key "name" in user }}/{{ value for key "city" in user }}"
display uppercase of trimmed "  hi  "
display lowercase of "OK"
display split "a,b,c" by ","
"""


SPECS = {
    'entron91021': (
        'entron',
        'Entron plain-English dynamic language (define variable/set/add/subtract/change, plus/minus/times/divided by/modulo/joined with, math ops, if/otherwise/switch, repeat/count/while/for-each, define function/return/call, lists/records, try/otherwise on error, {{ }} interpolation, \\" escapes, display stdout) / CPython WASI',
        'https://github.com/samirxpikachuio/entron',
        [
            (
                _ENTRON_CTRL_1,
                'Hello!\n'
                'Score: 80 (half=40, rem=3)\n'
                'pow=64, sqrt=12, abs=9\n'
                'raw {{ unterminated\n',
            ),
            (
                _ENTRON_CTRL_2,
                'fib7=13\nrep\nrep\nacc=21\ntimer=4\n',
            ),
            (
                _ENTRON_CTRL_3,
                'denied\nnum-two\ncaught:Division by zero\n',
            ),
            (
                _ENTRON_CTRL_4,
                'len=4\nfirst=30\nlast=40\nhas20\n[10, 20, 30, 40]\n[40, 20, 10, 30]\n'
                'sum=100\nwho=Grace/NYC\nHI\nok\n["a", "b", "c"]\n',
            ),
        ],
        [
            'define variable x as 10 divided by 0\ndisplay x\n',
            'display missing_var\n',
            'define variable s as "unterminated\ndisplay s\n',
            'if 1 is equal to 1 then\ndisplay "unclosed"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91021a.py', k], tests, ref)

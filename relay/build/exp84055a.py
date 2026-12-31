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
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f'std.out.puts({expr});\n'
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


def emit_nua(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nua wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, prog, 'nua84055')


def emit_liwb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('liwb wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'(print "{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, prog, 'liwb84055')


def emit_frest(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '>>' in left or '>>' in right or left.endswith('>') or right.endswith('>'):
        raise ValueError('f.rest <<...>> string cannot contain >> or end with >')
    prog = f'echo<<{left}{D}{right}>>\n'
    return _make_source(raw, prog, 'frest84055')


def emit_pable(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pable wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'out("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, prog, 'pable84055')


wrap = {
    'nua84055': emit_nua,
    'liwb84055': emit_liwb,
    'frest84055': emit_frest,
    'pable84055': emit_pable,
}


_NUA_CTRL_1 = """\
# Nua numbers, booleans, strings, tables, lists, if/elif/else
v1 = 114000 + 514
v2 = true
v3 = "nua-ok"
v4 = {
  "a": 123,
  "b": 456,
  c: 789
}
v5 = [123, true, "item", {"k": "v"}, ["inner", "x"]]

if v1 > 100000 {
  print(v1)
}
if v2 {
  print(v3)
} else {
  print("no")
}
if len(v4) > 3 {
  print("gt3")
} elif len(v4) > 1 {
  print(v4.c)
} else {
  print("empty")
}
print(v5[4][0])
"""

_NUA_CTRL_2 = """\
# Nua for..of and for..in loops
sum_v = 0
for v of 1, 5 {
  sum_v = sum_v + v
}
print(sum_v)

tbl = { first: 10, "second": 20 }
for key, value in tbl {
  print(key)
  print(value)
}
"""

_NUA_CTRL_3 = """\
fn fact(n) {
  if n <= 1 {
    return 1
  }
  return n * fact(n - 1)
}

acc = 1
i = 1
while i <= 4 {
  acc = acc + i * 2
  i = i + 1
}
print("fact=" + str(fact(6)))
print(acc)
"""

_LIWB_CTRL_1 = """\
; First 13 Fibonacci numbers
(fn fib [n]
    (if (<= n 2)
        (if (= n 1)
            0
            1)
        (+ (fib (- n 1)) (fib (- n 2)))))

(print (map fib (range 1 13)))
"""

_LIWB_CTRL_2 = """\
; FizzBuzz 1..15
(fn fizz-buzz [number]
    (if (= 0 (mod number 3))
        (if (= 0 (mod number 5))
            "FizzBuzz"
            "Fizz")
        (if (= 0 (mod number 5))
            "Buzz"
            number)))

(define numbers (range 1 15))
(print (map fizz-buzz numbers))
"""

_LIWB_CTRL_3 = """\
(define base 10)
(fn scale [x] (+ (* x 3) base))
(define evens (filter (fn is_even [n] (= (mod n 2) 0)) (range 1 8)))
(print (map scale evens))
(print (+ "len=" (if (> (len evens) 3) "four" "other")))
"""

_FREST_CTRL_1 = """\
WALK_PATH_IF_SEE^30^(*)>^15^OvO^0^echo^<<fizzbuzz
>>^CAMP
WALK_PATH_IF_SEE^6^(*)>^3^OvO^0^echo^<<fizz
>>^CAMP
WALK_PATH_IF_SEE^10^(*)>^5^OvO^0^echo^<<buzz
>>^CAMP
echo^4^OvO^5^echo^<<|>>^echo^5^XvX^6^echo^<<|>>^echo^9^(*)>^2^echo^<<
>>
"""

_FREST_CTRL_2 = """\
BACKPACK:myvar^PACK_WITH^<<forest>>
BACKPACK:count^PACK_WITH^9
WALK_PATH_IF_SEE^count^XvX^0^echo^myvar^echo^<<:>>^echo^count^CAMP
WALK_PATH_IF_SEE^count^OvO^9^echo^<<!
>>^CAMP
"""

_FREST_CTRL_3 = """\
BACKPACK:a^PACK_WITH^14
BACKPACK:b^PACK_WITH^3
BACKPACK:rem^PACK_WITH^a^(*)>^b
BACKPACK:sum^PACK_WITH^a^+^b^*^2
WALK_PATH_IF_SEE^rem^OvO^2^echo^<<rem=>>^echo^rem^echo^<< sum=>>^echo^sum^echo^<<
>>^CAMP
"""

_PABLE_CTRL_1 = """\
# Countdown loop in Pable
int i = 4
while (i ! 0)
  out (i)
  color_out("step", GREEN)
  i = i - 1 + 0 * 1
  if (i = 0)
    color_out("done", BLUE)
  end
end
"""

_PABLE_CTRL_2 = """\
# Arithmetic precedence and if/else
int a = 10
int b = 4
int c = (a + b) * 3 - 8 / 2
out(c)
if (c > 30)
  out("gt30")
else
  out("le30")
end
"""

_PABLE_CTRL_3 = """\
# String concatenation and factorial-like accumulation
string tag = "res="
int n = 1
int prod = 1
while (n <= 5)
  prod = prod * n
  n = n + 1
end
out(tag)
out(prod)
"""


SPECS = {
    'nua84055': (
        'Nua',
        'Nua Lua-inspired scripting language (# comments, numbers/bools/strings, key:val tables, lists, if/elif/else, for..of/for..in, while, fn/return, len, print) / CPython WASI',
        'https://github.com/SlimeNull/Nua',
        [
            (_NUA_CTRL_1, '114514\nnua-ok\n789\ninner\n'),
            (_NUA_CTRL_2, '15\nfirst\n10\nsecond\n20\n'),
            (_NUA_CTRL_3, 'fact=720\n21\n'),
            (emit_nua('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'print(missing_var)\n',
            'if 1 < 2 {\n  print("unclosed")\n',
            'x = 10 / 0\n',
        ],
    ),
    'liwb84055': (
        'liwb',
        'liwb Lisp-like interpreted language ((fn name [params] body), (define name val), (if cond then else), mod/range/map/filter/len, lists [...], (print ...)) / CPython WASI',
        'https://github.com/DanielTheKrote/liwb',
        [
            (_LIWB_CTRL_1, '[ 0 1 1 2 3 5 8 13 21 34 55 89 144 ]\n'),
            (_LIWB_CTRL_2, '[ 1 2 "Fizz" 4 "Buzz" "Fizz" 7 8 "Fizz" "Buzz" 11 "Fizz" 13 14 "FizzBuzz" ]\n'),
            (_LIWB_CTRL_3, '[ 16 22 28 34 ]\nlen=four\n'),
            (emit_liwb('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            '(print unknown_sym)\n',
            '(/ 10 0)\n',
            '(print "unterminated)\n',
        ],
    ),
    'frest84055': (
        'f.rest',
        'Forest (f.rest) esolang (<<...>> strings, ^ delimiter, OvO/XvX/(*)> ops, WALK_PATH_IF_SEE..CAMP, BACKPACK:..PACK_WITH, true/false, echo) / CPython WASI',
        'https://github.com/lucianmot/f.rest',
        [
            (_FREST_CTRL_1, 'fizzbuzz\nfizz\nbuzz\nfalse|true|1\n'),
            (_FREST_CTRL_2, 'forest:9!\n'),
            (_FREST_CTRL_3, 'rem=2 sum=20\n'),
            (emit_frest('a^b<>c\t"\'\\\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a^b<>c\t"\'\\\nZ\n'),
        ],
        [
            'echo<<unclosed\n',
            'echo^unknown_backpack\n',
            'WALK_PATH_IF_SEE^1^OvO^1^echo<<missing_camp>>\n',
        ],
    ),
    'pable84055': (
        'Pable-Programming-Language',
        'Pable imperative language (# comments, int/string vars, + - * /, while/if..end with = and ! comparisons, out, color_out) / CPython WASI',
        'https://github.com/corigan01/Pable-Programming-Language',
        [
            (_PABLE_CTRL_1, '4\nstep\n3\nstep\n2\nstep\n1\nstep\ndone\n'),
            (_PABLE_CTRL_2, '38\ngt30\n'),
            (_PABLE_CTRL_3, 'res=\n120\n'),
            (emit_pable('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'out(missing_var)\n',
            'int x = 10 / 0\n',
            'if (1 = 1)\n  out("missing end")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84055a.py', k], tests, ref)

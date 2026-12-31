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


def _escape_double(s):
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


def _escape_single(s):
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


def _escape_py_str(s):
    return _escape_single(s)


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


def emit_mo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'w<"' + _escape_double(left) + D + _escape_double(right) + '">\n'
    return _make_source(raw, prog, 'mo86020')


def emit_qryndel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'TYPE _t { v: Text };\n'
        "INSERT INTO _t { v: '" + _escape_single(left) + D + _escape_single(right) + "' };\n"
        'FROM _t RETURN v\n'
    )
    return _make_source(raw, prog, 'qryndel86020')


wrap = {
    'mo86020': emit_mo,
    'qryndel86020': emit_qryndel,
}


# --- Mo controls ---

_MO_CTRL_1 = """\
# Variables, arithmetic, conditionals, and single-line blocks
x := 10
y := 3
sum := x + y * 2
? sum == 16 => w<"sum=16"> :endc
? sum < 10 =>
    w<"nope">
:endc
w<" rem=" + (x % y) + "\n">
"""

_MO_CTRL_2 = """\
## Functions, recursion, while loop, and ++/--
f fact <n> =>
    ? n <= 1 => r 1 :endc
    r n * c fact<n - 1>
:endf

i := 1
acc := 0
_ i <= 4 =>
    acc := acc + c fact<i>
    i++
:endl
i--
w<"acc=" + acc + " i=" + i + "\n">
"""

_MO_CTRL_3 = """\
// Arrays: literal, index, update, push, pop, unshift, shift, length, and display
arr := <<10 20 30>>
arr<<1>> => 99
arr <= 40
5 => arr
<= arr
arr =>
w<"len=" + l<arr> + " head=" + <<0>>arr + "\n">
_arr
"""

_MO_CTRL_4 = """\
# For loop with _: and nested function calls
f double <v> => r v * 2 :endf
total := 0
_: k:=1 to 4 =>
    total := total + c double<k>
:endl
w<"total=" + total + "\n">
"""


# --- Qryndel controls ---

_QRYNDEL_CTRL_1 = """\
-- RULE expansion, JOIN, GROUP BY, HAVING, ORDER BY, LIMIT
RULE is_adult(x) = x.age >= 18;
INSERT INTO users { name: 'Alice', age: 25, city: 'Singapore' };
INSERT INTO users { name: 'Bob', age: 16, city: 'Singapore' };
INSERT INTO users { name: 'Cara', age: 30, city: 'Jakarta' };
INSERT INTO orders { user_id: 1, product: 'Pen', amount: 12, quantity: 3 };
INSERT INTO orders { user_id: 1, product: 'Book', amount: 20, quantity: 1 };
INSERT INTO orders { user_id: 3, product: 'Bag', amount: 50, quantity: 2 };
FROM users AS u
JOIN orders AS o ON u.id = o.user_id
WHERE is_adult(u) AND (u.city = "Singapore" OR u.city = "Jakarta")
RETURN u.name AS customer, COUNT(*) AS orders, SUM(o.amount * o.quantity) AS spent
GROUP BY u.name
HAVING COUNT(*) >= 1
ORDER BY spent DESC
LIMIT 2
"""

_QRYNDEL_CTRL_2 = """\
-- Transactions (BEGIN/COMMIT/ROLLBACK) and safe UPDATE/DELETE
INSERT INTO users { name: 'Hana', age: 22, email: 'hana@example.com', city: 'Singapore' };
INSERT INTO users { name: 'Eve', age: 29, email: 'eve@example.com', city: 'Bangkok' };
BEGIN
UPDATE users SET city = 'Jakarta' WHERE name = 'Hana';
DELETE FROM users WHERE name = 'Eve';
ROLLBACK;
BEGIN
UPDATE users SET age = age + 1 WHERE name = 'Hana';
COMMIT;
FROM users RETURN name, age, city ORDER BY name ASC
"""

_QRYNDEL_CTRL_3 = """\
-- TYPE schema, NUMBER() conversion, nested JSON fields, IS NULL / IS MISSING / EXISTS
TYPE items { sku: Text, price: Text, meta: Json };
INSERT INTO items { sku: 'A1', price: '1200', meta: { address: { city: 'Tokyo' } } };
INSERT INTO items { sku: 'B2', price: '500', meta: NULL };
FROM items
WHERE NUMBER(price) > 1000 AND EXISTS(meta.address.city) AND meta.note IS MISSING
RETURN sku, meta.address.city, NUMBER(price) - 200
"""

_QRYNDEL_CTRL_4 = """\
-- DISTINCT, arithmetic, TEXT(), and ORDER BY NULLS FIRST
TYPE scores { player: Text, pts: Number };
INSERT INTO scores { player: 'Zed', pts: 10 };
INSERT INTO scores { player: 'Zed', pts: 10 };
INSERT INTO scores { player: 'Amy', pts: NULL };
INSERT INTO scores { player: 'Bo', pts: 25 };
FROM scores
RETURN DISTINCT player, TEXT(pts)
ORDER BY pts ASC NULLS FIRST, player ASC
"""


labels = {
    'mo86020': [
        'mo-programming-language',
        'Symbol-driven Mo language (:=, ?..:endc, _..:endl, _:..to..=>, f..:endf/c<>/r, <<..>> arrays, w<>) / CPython WASI',
    ],
    'qryndel86020': [
        'qryndel',
        'Unified Data Language UDL for safe schema-checked SQLite queries (TYPE/RULE/FROM/JOIN/GROUP/HAVING/INSERT/UPDATE/DELETE/TX) / CPython WASI',
    ],
}

tests = {
    'mo86020': [
        (_MO_CTRL_1, 'sum=16 rem=1\n'),
        (_MO_CTRL_2, 'acc=33 i=4\n'),
        (_MO_CTRL_3, 'len=3 head=10\n10 99 30\n'),
        (_MO_CTRL_4, 'total=20\n'),
    ],
    'qryndel86020': [
        (_QRYNDEL_CTRL_1, 'Cara\t1\t100\nAlice\t2\t56'),
        (_QRYNDEL_CTRL_2, 'Eve\t29\tBangkok\nHana\t23\tSingapore'),
        (_QRYNDEL_CTRL_3, 'A1\tTokyo\t1000'),
        (_QRYNDEL_CTRL_4, 'Amy\tNULL\nZed\t10\nBo\t25'),
    ],
}

bad = {
    'mo86020': [
        'w<"unterminated\n',
        'x := 10\n? x == 10 =>\n    w<"missing endc">\n',
        'w<missing_var>\n',
    ],
    'qryndel86020': [
        'DELETE FROM users\n',
        'DELETE FROM orders WHERE 1 = 1\n',
        'FROM users RETURN nmae\n',
        'TYPE order_items { price: Text };\nFROM order_items WHERE price > 1000 RETURN COUNT(*)\n',
    ],
}

refs = {
    'mo86020': 'https://github.com/Mohammad-y-abbass/mo-programming-language',
    'qryndel86020': 'https://github.com/Manveer04/qryndel',
}


def register(reg):
    for k in ('mo86020', 'qryndel86020'):
        reg(k, 'python', ['-B', '/tools/exp86020a.py', k], tests[k], refs[k])

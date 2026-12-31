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


def emit_bardic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        ':: Start\n'
        '@py:\n'
        "_out = '" + _escape_py_str(left) + D + _escape_py_str(right) + "'\n"
        '@endpy\n'
        '{_out}'
    )
    return _make_source(raw, prog, 'bardic83052')


wrap = {
    'bardic83052': emit_bardic,
}


# --- Positive controls & negative checks ---

_BARDIC_CTRL_1 = """\
# Passage flow, @if/@elif/@else/@endif, @for/@endfor, ~ assignment, and interpolation
:: Start
~ name = "Aria"
~ total = 0
Hello, {name}!
@for n in [1, 2, 3, 4]:
    ~ total = total + n
@endfor
@if total == 10:
    sum=10
@elif total > 10:
    sum>10
@else:
    sum<10
@endif
"""

_BARDIC_CTRL_2 = """\
# Parameterized passages, diverts, _visits counter, and conditional choices
:: Start
~ gold = 50
-> Shop("Potion", 20)

:: Shop(item, cost)
@if _visits.get("Shop", 0) == 1:
    First visit: {item} costs {cost}.
@else:
    Repeat visit: {item}.
@endif
~ gold = gold - cost
-> Receipt(item, gold)

:: Receipt(bought, left)
Bought {bought}, gold={left}
+ {left >= 10} [Browse again] -> Shop("Map", 10)
* [Leave] -> Exit

:: Exit
Bye
"""

_BARDIC_CTRL_3 = """\
# @py: blocks with list comprehension, helper function, and f-string formatting
:: Start
@py:
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

nums = [fib(i) for i in range(1, 7)]
summary = f"fibs={','.join(str(x) for x in nums)}"
@endpy
{summary}
"""

_BARDIC_CTRL_4 = """\
# Standard library imports: Inventory, Wallet, Shop, QuestJournal, Relationship, dice
from bardic.stdlib.inventory import Inventory
from bardic.stdlib.economy import Wallet, Shop
from bardic.stdlib.quest import QuestJournal
from bardic.stdlib.relationship import Relationship
from bardic.stdlib.dice import roll, skill_check

:: Start
~ bag = Inventory(max_weight=10)
~ bag.add("torch", weight=3)
~ bag.add("rope", weight=4)
~ w = Wallet(100)
~ s = Shop({"lantern": 35})
~ ok = s.buy(w, "lantern")
~ q = QuestJournal()
~ q.start("Crypt")
~ q.complete("Crypt")
~ rel = Relationship(trust=2)
~ rel.adjust(trust=3)
~ chk = skill_check(5, 12, "2d6")
bag={bag.total_weight()},bal={w.balance},ok={ok},q={q.status("Crypt")},trust={rel.trust},roll={roll("2d6+3")},chk={chk}
"""


SPECS = {
    'bardic83052': (
        'bardic',
        'Python-first interactive fiction DSL (:: passages/params, -> diverts, ~ assign, {expr}, @if/@for/@py:, +/* choices, bardic.stdlib) / CPython WASI',
        'https://github.com/katelouie/bardic',
        [
            (_BARDIC_CTRL_1, 'Hello, Aria!\nsum=10\n'),
            (_BARDIC_CTRL_2, 'First visit: Potion costs 20.\nBought Potion, gold=30\n'),
            (_BARDIC_CTRL_3, 'fibs=1,1,2,3,5,8\n'),
            (_BARDIC_CTRL_4, 'bag=7,bal=65,ok=True,q=completed,trust=5,roll=9,chk=False\n'),
        ],
        [
            ':: Start\n@if True:\n    unclosed\n',
            ':: Start\n-> MissingPassage\n',
            'from os import system\n:: Start\nhi\n',
            ':: Start\n~ x = 1 // 0\n{x}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83052a.py', k], tests, ref)

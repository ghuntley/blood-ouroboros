import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'extra61012': [
        'EXTRA',
        'EXTRA/EXCESS (Carey, DeWitt & Vandenberg, 1988) EXODUS complex-object schema, ref path dereferencing and retrieve queries / CPython WASI',
    ]
}

REF = 'dl.acm.org/doi/10.1145/50202.50252'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl;')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('print("' + s[i:j] + '");')
            i = j
        else:
            out.append('putc(' + str(ord(c)) + ');')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append('print("' + D + '");')
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'extra61012': emit}


def py_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({marker!r}, d), end='')\n"


def js_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(marker)}).join(d));\n"
    )


TESTS = [
    (
        'define type Emp: tuple(name: string, mgr: ref Emp);\n'
        'create Emp ada (name="Ada", mgr=ada);\n'
        'create Emp grace (name="Grace", mgr=ada);\n'
        'retrieve (e.name) from e in Emp where e.mgr.name = "Ada" and e.name != "Ada";',
        'Grace',
    ),
    (
        'define type Dept: tuple(title: string, tags: set of string);\n'
        'create Dept (title="Research", tags={"ai", "db"});\n'
        'create Dept (title="Sales", tags={"crm"});\n'
        'retrieve (d.title) from d in Dept where "db" in d.tags;',
        'Research',
    ),
    (
        'define type Item: tuple(id: int, cost: int);\n'
        'create Item (id=1, cost=25);\n'
        'create Item (id=2, cost=40);\n'
        'retrieve (i.id, i.cost * 2) from i in Item where i.cost > 30;',
        '2,80',
    ),
    (
        'define type Node: tuple(val: int);\n'
        'create Node (val=10); create Node (val=20); create Node (val=30);\n'
        'retrieve (n.val) from n in Node where n.val >= 20;',
        '20 30',
    ),
]

bad = {
    'extra61012': [
        'print("unterminated);',
        'create Unknown (x=1);',
        'define type T: tuple(a: int); create T (badField=1);',
        'define type N: tuple(x: int); create N (x=1); retrieve (n.x / 0) from n in N;',
    ]
}


def register(reg):
    reg('extra61012', 'python', ['-B', '/tools/exp61012f.py', 'extra61012'], TESTS, REF)

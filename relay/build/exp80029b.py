import json

D = "__INSERT_TABLE__"
K = "hlaapl80029"


class Source(str):
    pass


labels = {
    K: [
        "HLAAPL",
        "Human Language as a Programming Language: English/Esperanto noun-phrase vars, number words, Repeat until, If/If no, Goto, verb functions / QuickJS",
    ]
}


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'Write "{_esc(left)}{D}{_esc(right)}".\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k=K):
    return d


def _slot(t):
    tag = "@@HLAAPL_SLOT@@"
    while tag in t:
        tag = "@" + tag + "@"
    return tag


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = _slot(t)
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = _slot(t)
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {K: emit}

tests = [
    (
        'Grandi unuan nombron je dua nombro estas:\n'
        '    La unua nombro estas la unua nombro plus la dua nombro.\n'
        'La granda nombro estas ok.\n'
        'Grandu la grandan nombron je okdek.\n'
        'Skribu la grandan nombron.\n',
        "88",
    ),
    (
        'The count is five.\n'
        'The sum is zero.\n'
        'Repeat until the count is zero:\n'
        '    If the count is greater than two,\n'
        '        The sum is the sum plus the count.\n'
        '    If no,\n'
        '        The sum is the sum plus ten.\n'
        '    The count is the count minus one.\n'
        'Write "SUM=" and the sum.\n',
        "SUM=32",
    ),
    (
        'The first number is six.\n'
        'The second number is seven.\n'
        'Go to the calc instruction.\n'
        'Write "SKIPPED".\n'
        'This instruction is calc.\n'
        'Write the first number times the second number and "," and okcent kvindek kvin.\n',
        "42,855",
    ),
    (
        'Skribu dudek du kaj "!" kaj "PREFIX\\nSUFFIX\\n".\n',
        "22!PREFIX\nSUFFIX\n",
    ),
]

bad = {
    K: [
        'Write "missing period"\n',
        'Write the undefined variable.\n',
        'Go to the nonexistent instruction.\n',
    ]
}


def register(reg):
    reg(
        K,
        "qjs",
        ["--std", "--script", "/tools/exp80029b_hlaapl80029.js"],
        tests,
        "https://esolangs.org/wiki/HLAAPL",
    )

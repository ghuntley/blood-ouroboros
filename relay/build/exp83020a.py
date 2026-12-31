D = '__INSERT_TABLE__'
K = 'liza83020'


class Source(str):
    pass


def _esc_liza(s):
    out = []
    for c in s:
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
        elif c == '\0':
            out.append('\\0')
        else:
            out.append(c)
    return ''.join(out)


def emit_liza(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Liza print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = 'print "' + _esc_liza(left) + D + _esc_liza(right) + '";\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker + '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc:
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc:
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


_LIZA_MERGESORT = """\
var unsorted = [
    "satvik"
    "andrew"
    "ronnie"
    "banana"
];

// Capture stdlib functions: len, append
var merge = fn (a b) [len append] {
    var i = 0;
    var j = 0;

    var result = [];

    while i < len(a) or j < len(b) {
        if i >= len(a) {
            result = append (result b[j]);
            j = j + 1;
        } else if j >= len(b) {
            result = append (result a[i]);
            i = i + 1;
        } else if a[i] < b[j] {
            result = append (result a[i]);
            i = i + 1;
        } else {
            result = append (result b[j]);
            j = j + 1;
        }
    }

    ret result;
};

// Capture stdlib functions: floor
var merge_sort = fn (list start end)[floor] {
    if end == start {
        ret [list[start]];
    }

    if end < start {
        ret [];
    }

    var mid = floor ((start + end) / 2);

    var left = merge_sort (list start mid);
    var right = merge_sort (list mid + 1 end);

    ret merge (left right);
};

print "Sorted";
print unsorted;
print "INTO";
print (merge_sort (unsorted 0 len(unsorted) - 1));
"""

_LIZA_CLOSURE = """\
var make_acc = fn (base) {
    ret fn (delta) [base] {
        base = base + delta;
        ret base;
    };
};

var acc = make_acc (10);
print acc (5);
print acc (7);

var n = 6;
var out = 1;
while n > 1 {
    out = out * n;
    n = n - 1;
}
print out;
"""

_LIZA_CONTROL = """\
var xs = [3 8 15 22];
var i = 0;
var evens = [];
while i < len(xs) {
    if xs[i] % 2 == 0 and not (xs[i] == 22) {
        evens = append (evens xs[i]);
    } else if xs[i] == 22 {
        evens = append (evens xs[i] / 2);
    } else {
        print "odd:" + xs[i];
    }
    i = i + 1;
}
print evens;
"""

labels = {
    K: [
        'liza',
        'Dynamically typed language with closure capture lists, space-separated arrays/calls, while/if/ret / QuickJS',
    ],
}

wrap = {K: emit_liza}

bad = {
    K: [
        'print "unterminated',
        'var f = fn (x) [missing_cap] { ret x; };',
        'print (10 / 0);',
        'var x = 1',
    ]
}


def register(reg):
    tests = [
        (
            _LIZA_MERGESORT,
            'Sorted\n["satvik", "andrew", "ronnie", "banana"]\nINTO\n["andrew", "banana", "ronnie", "satvik"]\n',
        ),
        (
            _LIZA_CLOSURE,
            '15\n22\n720\n',
        ),
        (
            _LIZA_CONTROL,
            'odd:3\nodd:15\n[8, 11]\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp83020a_liza83020.js'], tests, 'https://github.com/satvikprasad/liza')

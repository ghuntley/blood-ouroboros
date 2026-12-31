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


def _rosam_chunks(s):
    items = []
    buf = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o == 127:
            if buf:
                items.append('"' + ''.join(buf) + '"')
                buf = []
            items.append(str(o))
        else:
            buf.append(c)
    if buf:
        items.append('"' + ''.join(buf) + '"')
    return items


def emit_rosam(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_items = _rosam_chunks(left)
    r_items = _rosam_chunks(right)
    mid = D
    if l_items and l_items[-1].startswith('"') and l_items[-1].endswith('"'):
        mid = l_items.pop()[1:-1] + mid
    if r_items and r_items[0].startswith('"') and r_items[0].endswith('"'):
        mid = mid + r_items.pop(0)[1:-1]
    all_items = l_items + ['"' + mid + '"'] + r_items
    prog = (
        '%include "rosam.inc"\n'
        'section .data\n'
        'str tbl, ' + ', '.join(all_items) + '\n'
        'section .text\n'
        'export_fn main\n'
        'fn main\n'
        '    print tbl\n'
        '    return_value 0\n'
        'endfn\n'
    )
    return _make_source(raw, prog, 'rosam87036')


def _split_safe_and_ctrl(s, allow_nl=True):
    """Split s into ('str', escaped_chunk) and ('chr', ord_val) segments."""
    segs = []
    buf = []
    for c in s:
        o = ord(c)
        if c == '\n' and allow_nl:
            buf.append('\\n')
        elif c in ('"', '\\') or o < 32 or o == 127:
            if buf:
                segs.append(('str', ''.join(buf)))
                buf = []
            segs.append(('chr', o))
        else:
            buf.append(c)
    if buf:
        segs.append(('str', ''.join(buf)))
    return segs


def emit_anthu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_segs = _split_safe_and_ctrl(left, allow_nl=True)
    r_segs = _split_safe_and_ctrl(right, allow_nl=True)
    mid = D
    if l_segs and l_segs[-1][0] == 'str':
        mid = l_segs.pop()[1] + mid
    if r_segs and r_segs[0][0] == 'str':
        mid = mid + r_segs.pop(0)[1]
    all_segs = l_segs + [('str', mid)] + r_segs
    need_ch = any(k == 'chr' for k, _ in all_segs)
    lines = ['channel _c'] if need_ch else []
    for k, v in all_segs:
        if k == 'str':
            lines.append(f'emit "{v}"')
        else:
            lines.append(f'signal _c = {v}')
            lines.append('measure _c')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'anthu87036')


def emit_fsm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_segs = _split_safe_and_ctrl(left, allow_nl=True)
    r_segs = _split_safe_and_ctrl(right, allow_nl=True)
    mid = D
    if l_segs and l_segs[-1][0] == 'str':
        mid = l_segs.pop()[1] + mid
    if r_segs and r_segs[0][0] == 'str':
        mid = mid + r_segs.pop(0)[1]
    all_segs = l_segs + [('str', mid)] + r_segs
    body = []
    for k, v in all_segs:
        if k == 'str':
            body.append(f'    puts("{v}")')
        else:
            body.append(f'    putc({v})')
    prog = 'fn main () {\n' + '\n'.join(body) + '\n}\n'
    return _make_source(raw, prog, 'fsm87036')


def _bfpp_chunks(s):
    out = []
    for part_idx, part in enumerate(s.split('"')):
        if part_idx > 0:
            out.append("'\">")
        if part:
            out.append('"' + part + '"')
    return ''.join(out)


def emit_bfpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\x00' in raw:
        raise ValueError('Brainfck++ wrapper does not allow NUL bytes')
    left, right = raw.split(D)
    l_parts = left.split('"')
    r_parts = right.split('"')
    l_prefix = ''.join(("'\">" if i > 0 else '') + (f'"{p}"' if p else '') for i, p in enumerate(l_parts[:-1]))
    if len(l_parts) > 1:
        l_prefix += "'\">"
    l_tail = l_parts[-1]
    r_head = r_parts[0]
    r_suffix = ''.join("'\">" + (f'"{p}"' if p else '') for p in r_parts[1:])
    prog = f'>{l_prefix}"{l_tail}{D}{r_head}"{r_suffix}<[<]>[o>]'
    return _make_source(raw, prog, 'bfpp87036')


wrap = {
    'rosam87036': emit_rosam,
    'anthu87036': emit_anthu,
    'fsm87036': emit_fsm,
    'bfpp87036': emit_bfpp,
}


# --- Positive controls & negative checks ---

_ROSAM_CTRL_1 = """\
%include "rosam.inc"

section .data
str hdr, "sum="
str eq, ", prod="

section .bss
i32 a
i32 b
i32 s
i32 p

section .text
export_fn main

fn main
    set_i32 a, 7
    set_i32 b, 6
    copy_i32 s, a
    add_i32 s, b
    copy_i32 p, a
    mul_i32 p, b
    print hdr
    print_i32 s
    print eq
    print_i32 p
    println
    return_value 0
endfn
"""

_ROSAM_CTRL_2 = """\
; Loop countdown and conditional branching
%include "rosam.inc"

section .data
str sep, " "
str done_msg, "done"

section .bss
i32 counter
i32 acc

section .text
export_fn main

fn main
    set_i32 counter, 5
    zero_i32 acc

label loop_start
    add_i32 acc, counter
    loop_dec_i32 counter, loop_start

    if_i32_eq_val acc, 15, ok
    return_value 1

label ok
    print_i32 acc
    print sep
    print done_msg
    println
    return_value 0
endfn
"""

_ROSAM_CTRL_3 = """\
; Array operations and subroutine calls
%include "rosam.inc"

section .data
str lbl, "arr="

section .bss
array_i32 vals, 4
i32 idx
i32 tmp
i32 total

section .text
export_fn main

fn sum_four
    zero_i32 total
    zero_i32 idx
label sloop
    array_get_i32 vals, idx, tmp
    add_i32 total, tmp
    inc_i32 idx
    if_i32_lt_val idx, 4, sloop
    return
endfn

fn main
    array_set_i32 vals, 0, 10
    array_set_i32 vals, 1, 20
    array_set_i32 vals, 2, 30
    array_set_i32 vals, 3, 40
    call_fn sum_four
    print lbl
    print_i32 total
    println
    return_value 0
endfn
"""

_ROSAM_CTRL_4 = """\
; 64-bit arithmetic, subtraction, division, modulo, and str_copy
%include "rosam.inc"

section .data
str src_msg, "rosam64"
str prefix, ":"

section .bss
buffer buf, 32
i64 x
i64 y

section .text
export_fn main

fn main
    set_i64 x, 100
    sub_i64 x, 25
    div_i64 x, 4
    set_i64 y, 100
    mod_i64 y, 7
    str_copy buf, src_msg
    print_buf buf
    print prefix
    print_i64 x
    print prefix
    print_i64 y
    println
    exit 0
endfn
"""

_ANTHU_CTRL_1 = """\
// High-level anthuc: channel capacity, noise degradation, restoration, and loop
channel sig
signal sig = 72
measure sig
inject sig * 8
measure sig
filter sig * 8
measure sig

channel counter
channel digit
signal counter = 4
while counter {
    inject counter * 1
    signal digit = 46
    measure digit
    attenuate digit * 46
}
emit "\\nok\\n"
"""

_ANTHU_CTRL_2 = """\
# Anthu assembly: noise-driven loop counter and repeat syntax
+10 [ !2 > + < ]
> +48 .
> +32 .
> amp*65 .
> +10 .
"""

_ANTHU_CTRL_3 = """\
// Multi-channel copy, amplify, and attenuate
channel a
channel b
signal a = 64
amplify a
copy a -> b
amplify b
measure a
measure b
attenuate b * 56
measure b
"""

_ANTHU_CTRL_4 = (
    # Encodes [72, 101, 108, 108, 111, 10] via Euclidean quotients mod 10 for +72 . > +101 . > ...
    # Using exact convergent builder inline: quotient list [+72, ., >, +101, ., >, +10, .]
    '194890512186342633059417942701219421000237308012377050039990001/'
    '27068126692547587924919158708502697361144070557274590283331944'
)


def _encode_anthu_fraction(cmds):
    # cmd -> mod 10 digit
    rev = {'+': 0, '-': 1, '!': 2, '~': 3, '>': 4, '<': 5, '[': 6, ']': 7, '.': 8, ',': 9}
    p, q = 1, 0
    for ch in reversed(cmds):
        a = rev[ch]
        if a == 0:
            a = 10
        p, q = a * p + q, p
    return f'{p}/{q}'


# Override _ANTHU_CTRL_4 with exact convergent for 'Hi!' + '\n':
_ANTHU_CTRL_4 = _encode_anthu_fraction(
    '+' * 72 + '.>' + '+' * 105 + '.>' + '+' * 33 + '.>' + '+' * 10 + '.'
)

_FSM_CTRL_1 = """\
// Chained comparisons, |==, &!=, and conditional expressions
fn classify(val: i64) : i64 {
    if (23 < val <= 42) {
        if (val == 30 |== 35 |== 40) return 2
        if (val != 24 &!= 25) return 1
    }
    return 0
}

fn main () {
    print(classify(35))
    putc(',')
    print(classify(29))
    putc(',')
    print(classify(24))
    putc('\\n')
}
"""

_FSM_CTRL_2 = """\
// Recursive Fibonacci and FizzBuzz-style logic
fn fib(n) {
    if (n == 1 |== 2) return 1;
    return fib(n - 1) + fib(n - 2);
}

fn main () {
    for (let n = 1; n <= 7; n++) {
        print(fib(n));
        if (n < 7) putc(' ') else putc('\\n');
    }
}
"""

_FSM_CTRL_3 = """\
// Structs, references, auto-deref, and tree visitor
struct TreeNode {
    type: i64;
    value: i64;
    left: TreeNode&;
    right: TreeNode&;
}

fn init_number (n: TreeNode&, v) {
    n.type = 0;
    n.value = v;
}

fn init_add (n: TreeNode&, left: TreeNode&, right: TreeNode&) {
    n.type = 1;
    n.left => left;
    n.right => right;
}

fn tree_visitor(n: TreeNode&) : i64 {
    if (n.type == 1) {
        let a = tree_visitor(n.left)
        let b = tree_visitor(n.right)
        return a + b
    }
    return n.value
}

fn main () {
    let a: TreeNode;
    init_number(&a, 42);
    let b: TreeNode;
    init_number(&b, 2300);
    let c: TreeNode;
    init_number(&c, 13370000);
    let add_1: TreeNode;
    init_add(&add_1, &a, &b);
    let add_2: TreeNode;
    init_add(&add_2, &add_1, &c);
    puts("sum=")
    print(tree_visitor(&add_2))
    putc('\\n')
}
"""

_FSM_CTRL_4 = """\
// Arrays, slices, reference rebinding, bit ops, and result-yielding for loop
fn fill_arr(s: i64[]) {
    s[0] = 10;
    s[1] = 20;
    s[2] = 30;
}

fn main () {
    let arr: i64[3];
    fill_arr(arr);
    let total = for (let i = 0; i < arr.len; i++; i) {
        print(arr[i]);
        putc(':');
    }
    let x = 5;
    let y = 9;
    let r => x;
    r = 7;
    r => y;
    r = 11;
    print(total);
    putc(':');
    print(x + y);
    putc(':');
    print(bitand(bitshift(240, 2), 15));
    putc('\\n');
}
"""

_BFPP_CTRL_1 = """\
> "BF++" #10 <[<]>[o>]
"""

_BFPP_CTRL_2 = """\
|add_10:++++++++++|
|emit_sp:#32o|
#65o {emit_sp} #65{add_10}p {emit_sp} 'Zo #10o
"""

_BFPP_CTRL_3 = """\
> #42 ^ > #0 v ! ( #89o ) > #1 ( #88o ) #78o #10o
"""

_BFPP_CTRL_4 = """\
#5 [ p > ' o < - ] #10o
"""


SPECS = {
    'rosam87036': (
        'ROSAM',
        'ROSAM assembly-oriented low-level language (.roasm/.asm, %include, sections, str/buffer/array_i32, i32/i64 ops, labels/goto/loop_dec_i32, fn/endfn, print) / CPython WASI',
        'https://github.com/mr-r0ot/ROSAM',
        [
            (_ROSAM_CTRL_1, 'sum=13, prod=42\n'),
            (_ROSAM_CTRL_2, '15 done\n'),
            (_ROSAM_CTRL_3, 'arr=100\n'),
            (_ROSAM_CTRL_4, 'rosam64:18:2\n'),
        ],
        [
            '%include "rosam.inc"\nsection .text\nfn main\n    return_value 0\nendfn\n',
            '%include "rosam.inc"\nsection .data\nstr s, "unterminated\nsection .text\nexport_fn main\nfn main\n    print s\nendfn\n',
            '%include "rosam.inc"\nsection .bss\ni32 x\nsection .text\nexport_fn main\nfn main\n    set_i32 x, 10\n    div_i32 x, 0\nendfn\n',
        ],
    ),
    'anthu87036': (
        'Anthu',
        'Anthu information-theoretic esolang (Euclidean continued-fraction decoding, signal/noise assembly, and anthuc high-level syntax with channel/signal/noise/emit/while) / CPython WASI',
        'https://github.com/Askolane/Anthu',
        [
            (_ANTHU_CTRL_1, 'H\nH....\nok\n'),
            (_ANTHU_CTRL_2, '5 A\n'),
            (_ANTHU_CTRL_3, 'AB\n'),
            (_ANTHU_CTRL_4, 'Hi!\n'),
        ],
        [
            'channel x\nunknown_op x\n',
            'signal undeclared = 10\n',
            '355/0\n',
        ],
    ),
    'fsm87036': (
        'fsm',
        'FSM self-hosting systems language (fn/struct/let, refs & rebinding =>, slices, chained comparisons, |==/&!=, result-yielding for, puts/putc/print, bit builtins) / CPython WASI',
        'https://github.com/tixiv/fsm',
        [
            (_FSM_CTRL_1, '2,1,0\n'),
            (_FSM_CTRL_2, '1 1 2 3 5 8 13\n'),
            (_FSM_CTRL_3, 'sum=13372342\n'),
            (_FSM_CTRL_4, '10:20:30:3:18:12\n'),
        ],
        [
            'fn helper() { puts("no main") }\n',
            'fn main() { puts(unknown_ident) }\n',
            'fn main() { let x = 10 / 0; print(x); }\n',
        ],
    ),
    'bfpp87036': (
        'Brainfck-Plus-Plus',
        'Brainfck++ extended Brainfuck esolang (32-bit cells, ^/v save-load, () if, ! not, #num, \'char, "str", o/p output, |name:val| macros, bounds-checked <) / CPython WASI',
        'https://github.com/HedgehogDubz/Brainfck-Plus-Plus',
        [
            (_BFPP_CTRL_1, 'BF++\n'),
            (_BFPP_CTRL_2, 'A 75 Z\n'),
            (_BFPP_CTRL_3, 'YN\n'),
            (_BFPP_CTRL_4, '5 4 3 2 1 \n'),
        ],
        [
            '<\n',
            '"unterminated\n',
            '++[+\n',
            '{missing_macro}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87036a.py', k], tests, ref)

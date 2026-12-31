from __future__ import annotations

import json


D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({'\\': '\\\\', '"': '\\"', '\n': '\\n', '\r': '\\r', '\t': '\\t'})


def _chunk(s: str, n: int = 65536):
    if not s:
        return []
    return [s[i:i + n] for i in range(0, len(s), n)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _emit_huginn(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'  print("{c.translate(_ESC)}");' for c in _chunk(left)]
    parts.append(f'  print("{D}");')
    parts.extend(f'  print("{c.translate(_ESC)}");' for c in _chunk(right))
    return _make_source(raw, 'fn main() {\n' + '\n'.join(parts) + '\n}\n', 'huginn64004')


def _emit_ecstasy(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'        console.print("{c.translate(_ESC)}");' for c in _chunk(left)]
    parts.append(f'        console.print("{D}");')
    parts.extend(f'        console.print("{c.translate(_ESC)}");' for c in _chunk(right))
    return _make_source(raw, 'module TableEmit {\n    @Inject Console console;\n    void run() {\n' + '\n'.join(parts) + '\n    }\n}\n', 'ecstasy64004')


def _emit_neat(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'    write("{c.translate(_ESC)}");' for c in _chunk(left)]
    parts.append(f'    write("{D}");')
    parts.extend(f'    write("{c.translate(_ESC)}");' for c in _chunk(right))
    return _make_source(raw, 'module main;\nimport std.stdio;\nvoid main() {\n' + '\n'.join(parts) + '\n}\n', 'neat64004')


def _masm_db(chunk: str) -> str:
    if not chunk:
        return '0'
    items: list[str] = []
    cur: list[str] = []
    for ch in chunk:
        code = ord(ch)
        if 32 <= code <= 126 and ch != '"':
            cur.append(ch)
        else:
            if cur:
                items.append('"' + ''.join(cur) + '"')
                cur = []
            items.append(str(code))
    if cur:
        items.append('"' + ''.join(cur) + '"')
    items.append('0')
    return ', '.join(items)


def _emit_masm(raw: str) -> Source:
    left, right = raw.split(D)
    data_lines = []
    code_lines = []
    idx = 0
    for c in _chunk(left):
        data_lines.append(f's{idx} BYTE {_masm_db(c)}')
        code_lines.append(f'    INVOKE StdOut, ADDR s{idx}')
        idx += 1
    data_lines.append(f's{idx} BYTE "{D}", 0')
    code_lines.append(f'    INVOKE StdOut, ADDR s{idx}')
    idx += 1
    for c in _chunk(right):
        data_lines.append(f's{idx} BYTE {_masm_db(c)}')
        code_lines.append(f'    INVOKE StdOut, ADDR s{idx}')
        idx += 1
    return _make_source(
        raw,
        '.386\n.model flat, stdcall\noption casemap:none\n'
        '.data\n' + '\n'.join(data_lines) + '\n'
        '.code\nmain PROC\n' + '\n'.join(code_lines) + '\n    INVOKE ExitProcess, 0\nmain ENDP\nEND main\n',
        'masm64004',
    )


def _emit_alan(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'    app.write("{c.translate(_ESC)}")' for c in _chunk(left)]
    parts.append(f'    app.write("{D}")')
    parts.extend(f'    app.write("{c.translate(_ESC)}")' for c in _chunk(right))
    return _make_source(raw, 'import @std/app\non start {\n' + '\n'.join(parts) + '\n    app.exit()\n}\n', 'alan64004')


wrap = {
    'huginn64004': _emit_huginn,
    'ecstasy64004': _emit_ecstasy,
    'neat64004': _emit_neat,
    'masm64004': _emit_masm,
    'alan64004': _emit_alan,
}

labels = {
    'huginn64004': ['Huginn', 'General-purpose imperative/functional language with deterministic scoping and explicit types'],
    'ecstasy64004': ['Ecstasy', 'Cloud-native object-oriented language for the XVM with service concurrency and modules'],
    'neat64004': ['Neat', 'Compiled statically typed systems language with slices, lambdas, and ADTs'],
    'masm64004': ['MASM', 'Microsoft Macro Assembler for x86/x64 with data directives, procs, and INVOKE'],
    'alan64004': ['Alan', 'Event-driven TypeScript-like systems language compiled via event handlers and lambdas'],
}


def _wrap_common(t: str):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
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


def js_wrap(t: str) -> str:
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
    return f"std.out.puts({expr});\n"


def py_wrap(t: str) -> str:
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
    return f"print(({expr}), end='')\n"


bad = {
    'huginn64004': [
        'fn main() {\n  x = (1 +\n}\n',
        'fn main() {\n  println(missing_sym);\n}\n',
    ],
    'ecstasy64004': [
        'module Bad { void run() { Int x = (; } }\n',
        'module Bad2 { @Inject Console console; void run() { console.println(unknown_id); } }\n',
    ],
    'neat64004': [
        'void main() { int x = (\n',
        'void main() { print(no_such_var); }\n',
    ],
    'masm64004': [
        '.386\n.model flat\n.code\nmain PROC\n  BADINSN EAX, EBX\nmain ENDP\nEND main\n',
        'not masm syntax at all !!!\n',
    ],
    'alan64004': [
        'on start {\n  let x = (\n}\n',
        'on start {\n  print(undef_name)\n}\n',
    ],
}


_HUGINN_SORT = """\
import Algorithms as algo;
import Text as txt;

fn sumList(xs) {
    acc = 0;
    for (v : xs) {
        acc += v;
    }
    return acc;
}

fn main() {
    nums = algo.sort([9, 2, 7, 1, 5]);
    println("{} -> {}".format(txt.join(nums, ","), sumList(nums)));
}
"""

_HUGINN_FACT = """\
fn fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

fn main() {
    res = [];
    i = 1;
    while (i <= 6) {
        push(res, fact(i));
        i += 1;
    }
    println(res);
}
"""

_HUGINN_FIZZ = """\
fn main() {
    out = [];
    for (k : range(1, 8)) {
        if (k % 6 == 0) {
            push(out, "FB");
        } else if (k % 2 == 0) {
            push(out, "E");
        } else if (k % 3 == 0) {
            push(out, "T");
        } else {
            push(out, string(k));
        }
    }
    println(txt.join(out, "-"));
}
"""

_ECSTASY_SUM = """\
module Demo {
    @Inject Console console;

    Int fib(Int n) {
        if (n <= 1) {
            return n;
        }
        return fib(n - 1) + fib(n - 2);
    }

    void run() {
        Int total = 0;
        for (Int i : 1..6) {
            total += fib(i);
        }
        console.println($"fibsum={total}");
    }
}
"""

_ECSTASY_SWITCH = """\
module SwitchApp {
    @Inject Console console;

    String tagOf(Int x) {
        switch (x) {
            case 0: return "zero";
            case 1, 2: return "few";
            default: return "many";
        }
    }

    void run() {
        console.println(tagOf(0) + ":" + tagOf(2) + ":" + tagOf(9));
    }
}
"""

_ECSTASY_LIST = """\
module ListApp {
    @Inject Console console;

    void run() {
        val xs = [10, 20, 30];
        xs.add(40);
        console.println($"len={xs.size},last={xs[3]}");
    }
}
"""

_NEAT_RANGE = """\
module main;
import std.stdio;

int square(int x) {
    return x * x;
}

void main() {
    mut int acc = 0;
    for (int i in 1 .. 6) {
        acc += square(i);
    }
    print(itoa(acc));
}
"""

_NEAT_LAMBDA = """\
module lambdas;
import std.stdio;

void main() {
    auto xs = [1, 2, 3, 4, 5];
    auto ys = xs.filter(x => x % 2 == 1).map(x => x * 10);
    print(ys.join("-"));
}
"""

_NEAT_STRUCT = """\
module structs;
import std.stdio;

struct Pair {
    int a;
    int b;
}

void main() {
    auto p = Pair(17, 25);
    print("sum=" ~ itoa(p.a + p.b));
}
"""

_MASM_LOOP = """\
.386
.model flat, stdcall
option casemap:none
.data
hdr BYTE "sum=", 0
.code
main PROC
    INVOKE StdOut, ADDR hdr
    XOR EAX, EAX
    MOV ECX, 10
L1:
    ADD EAX, ECX
    LOOP L1
    CALL WriteDec
    CALL Crlf
    INVOKE ExitProcess, 0
main ENDP
END main
"""

_MASM_ARRAY = """\
.386
.model flat, stdcall
.data
arr DWORD 3, 7, 11, 19
msg BYTE "total=", 0
.code
main PROC
    MOV EDX, OFFSET msg
    CALL WriteString
    XOR EAX, EAX
    MOV EBX, OFFSET arr
    MOV ECX, LENGTHOF arr
    XOR ESI, ESI
Lsum:
    ADD EAX, [EBX+ESI*4]
    INC ESI
    DEC ECX
    JNZ Lsum
    CALL WriteDec
    CALL Crlf
    RET
main ENDP
END main
"""

_MASM_PRINTF = """\
.386
.model flat, stdcall
.data
fmt BYTE "%s:%d:%x", 10, 0
tag BYTE "masm", 0
.code
main PROC
    INVOKE crt_printf, ADDR fmt, ADDR tag, 42, 255
    INVOKE ExitProcess, 0
main ENDP
END main
"""

_ALAN_MAP = """\
from @std/app import start, print, exit

fn double(n: int64): int64 {
    return n * 2
}

on start {
    let nums = [1, 2, 3, 4]
    let out = nums.map((x: int64) => double(x) + 1)
    print(toString(out))
    exit(0)
}
"""

_ALAN_REDUCE = """\
from @std/app import start, print, exit

on start {
    let xs = range(1, 7)
    let evens = xs.filter(x => x % 2 == 0)
    let total = evens.reduce((a, b) => a + b, 0)
    print(`evenSum=${total},count=${evens.length()}`)
    exit(0)
}
"""

_ALAN_REC = """\
import @std/app

fn gcd(a: int64, b: int64): int64 {
    if b == 0 {
        return a
    } else {
        return gcd(b, a % b)
    }
}

on start {
    app.print(`${gcd(84, 30)}`)
    app.exit()
}
"""


def register(reg) -> None:
    sample_raw = 'a"b\\c\nd\t__INSERT_TABLE__'
    sample_out = 'a"b\\c\nd\tZ'

    reg(
        'huginn64004',
        'qjs',
        ['--std', '--script', '/tools/exp64004b_huginn64004.js'],
        [
            (_HUGINN_SORT, '1,2,5,7,9 -> 24\n'),
            (_HUGINN_FACT, '[1, 2, 6, 24, 120, 720]\n'),
            (_HUGINN_FIZZ, '1-E-T-E-5-FB-7\n'),
            (_emit_huginn(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://huginn.org/',
    )
    reg(
        'ecstasy64004',
        'qjs',
        ['--std', '--script', '/tools/exp64004b_ecstasy64004.js'],
        [
            (_ECSTASY_SUM, 'fibsum=20\n'),
            (_ECSTASY_SWITCH, 'zero:few:many\n'),
            (_ECSTASY_LIST, 'len=4,last=40\n'),
            (_emit_ecstasy(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://github.com/xtclang/xvm',
    )
    reg(
        'neat64004',
        'qjs',
        ['--std', '--script', '/tools/exp64004b_neat64004.js'],
        [
            (_NEAT_RANGE, '55\n'),
            (_NEAT_LAMBDA, '10-30-50\n'),
            (_NEAT_STRUCT, 'sum=42\n'),
            (_emit_neat(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://github.com/Neat-Lang/neat',
    )
    reg(
        'masm64004',
        'qjs',
        ['--std', '--script', '/tools/exp64004b_masm64004.js'],
        [
            (_MASM_LOOP, 'sum=55\n'),
            (_MASM_ARRAY, 'total=40\n'),
            (_MASM_PRINTF, 'masm:42:ff\n'),
            (_emit_masm(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://en.wikipedia.org/wiki/Microsoft_Macro_Assembler',
    )
    reg(
        'alan64004',
        'qjs',
        ['--std', '--script', '/tools/exp64004b_alan64004.js'],
        [
            (_ALAN_MAP, '[3, 5, 7, 9]\n'),
            (_ALAN_REDUCE, 'evenSum=12,count=3\n'),
            (_ALAN_REC, '6\n'),
            (_emit_alan(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://github.com/alantech/alan',
    )

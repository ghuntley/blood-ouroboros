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


def _crystal_esc(s: str) -> str:
    return s.translate(_ESC).replace('#{', '\\x23{')


def _emit_crystal(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'print "{_crystal_esc(c)}"' for c in _chunk(left)]
    parts.append(f'print "{D}"')
    parts.extend(f'print "{_crystal_esc(c)}"' for c in _chunk(right))
    return _make_source(raw, '\n'.join(parts) + '\n', 'crystal64004')


def _emit_odin(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'    fmt.print("{c.translate(_ESC)}")' for c in _chunk(left)]
    parts.append(f'    fmt.print("{D}")')
    parts.extend(f'    fmt.print("{c.translate(_ESC)}")' for c in _chunk(right))
    return _make_source(raw, 'package main\nimport "core:fmt"\nmain :: proc() {\n' + '\n'.join(parts) + '\n}\n', 'odin64004')


def _emit_cryptol(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'print "{c.translate(_ESC)}"' for c in _chunk(left)]
    parts.append(f'print "{D}"')
    parts.extend(f'print "{c.translate(_ESC)}"' for c in _chunk(right))
    return _make_source(raw, 'module TableEmit where\n\n' + '\n'.join(parts) + '\n', 'cryptol64004')


def _emit_blech(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'    print("{c.translate(_ESC)}")' for c in _chunk(left)]
    parts.append(f'    print("{D}")')
    parts.extend(f'    print("{c.translate(_ESC)}")' for c in _chunk(right))
    return _make_source(raw, '@[EntryPoint]\nactivity Main () ()\n' + '\n'.join(parts) + '\nend\n', 'blech64004')


wrap = {
    'crystal64004': _emit_crystal,
    'odin64004': _emit_odin,
    'cryptol64004': _emit_cryptol,
    'blech64004': _emit_blech,
}

labels = {
    'crystal64004': ['Crystal', 'Compiled Ruby-inspired statically typed language with type inference and fibers'],
    'odin64004': ['Odin', 'Data-oriented systems language with distinct types, defer, slices, and multiple returns'],
    'cryptol64004': ['Cryptol', 'Domain-specific language for specifying cryptographic algorithms over bitvectors'],
    'blech64004': ['Blech', 'Synchronous imperative embedded programming language with deterministic concurrency'],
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
    'crystal64004': [
        'def broken(x\n  x + 1\nend\n',
        'puts unknown_ident\n',
    ],
    'odin64004': [
        'package main\nmain :: proc() {\n  x := (1 + 2\n}\n',
        'package main\nimport "core:fmt"\nmain :: proc() { fmt.println(missing_var) }\n',
    ],
    'cryptol64004': [
        'module Bad where\nx = (1 +\n',
        'module Bad2 where\ny = 0xff ^ 0x1\nmain = y\n',
    ],
    'blech64004': [
        '@[EntryPoint]\nactivity Main () ()\n  var x = (\nend\n',
        '@[EntryPoint]\nactivity Main () ()\n  print(undef_sig)\nend\n',
    ],
}


_CRYSTAL_SIEVE = """\
n = 30
primes = Array.new(n + 1, true)
primes[0] = false
primes[1] = false
2.upto(n) do |i|
  if primes[i]
    j = i * i
    while j <= n
      primes[j] = false
      j += i
    end
  end
end
out = []
2.upto(n) do |i|
  out << i if primes[i]
end
puts out.join(",")
"""

_CRYSTAL_CLASSES = """\
class Greeter
  def initialize(name)
    @name = name
  end

  def greet
    "Hello, #{@name}!"
  end
end

g = Greeter.new("Crystal")
puts g.greet
"""

_CRYSTAL_FIB = """\
def fib(n)
  return n if n <= 1
  fib(n - 1) + fib(n - 2)
end
puts "#{fib(8)}:#{fib(10)}"
"""

_ODIN_PROCS = """\
package main
import "core:fmt"

swap :: proc(a, b: int) -> (int, int) {
    return b, a
}

main :: proc() {
    x, y := swap(14, 99)
    sum := 0
    for i in 1..=5 {
        sum += i
    }
    fmt.println(x, y, sum)
}
"""

_ODIN_STRUCT = """\
package main
import "core:fmt"

Vec2 :: struct {
    x: int,
    y: int,
}

dot :: proc(a, b: Vec2) -> int {
    return a.x * b.x + a.y * b.y
}

main :: proc() {
    u := Vec2{3, 4}
    v := Vec2{5, 6}
    defer fmt.println("done")
    fmt.println(dot(u, v))
}
"""

_ODIN_SWITCH = """\
package main
import "core:fmt"

classify :: proc(n: int) -> string {
    switch n {
    case 0:
        return "zero"
    case 1, 2:
        return "small"
    case:
        return "many"
    }
}

main :: proc() {
    fmt.println(classify(0), classify(2), classify(7))
}
"""

_CRYPTOL_ROT = """\
module Demo where

rotStep : [8] -> [8] -> [8]
rotStep k x = (x <<< 3) ^ k

main = [ rotStep 0x5a b | b <- [0x12, 0x34, 0xf0] ]
"""

_CRYPTOL_PAR = """\
module ParZip where

xorMix xs ys = [ x ^ y | x <- xs | y <- ys ]
main = join (xorMix (split 2 0xdead) (split 2 0xbeef))
"""

_CRYPTOL_WHERE = """\
module KeySched where

main = trace "out=" (take 3 [ subByte b | b <- [0x00, 0x11, 0x22, 0x33] ])
  where
    subByte x = (x ^ 0x63) <<< 1
"""

_BLECH_COBEGIN = """\
module SyncDemo

@[EntryPoint]
activity Main () ()
    var a: int32 = 0
    var b: int32 = 0
    cobegin
        a = 10
        await true
        a += 5
    with
        b = 20
        await true
        b += 2
    end
    println(a + b)
end
"""

_BLECH_FUNC = """\
function Fact (n: int32) returns int32
    var acc: int32 = 1
    var k: int32 = n
    while k > 1 repeat
        acc *= k
        k -= 1
    end
    return acc
end

@[EntryPoint]
activity Main () ()
    println(Fact(6))
end
"""

_BLECH_RUN = """\
activity Counter (step: int32) (acc: int32)
    acc += step
    await true
    acc += step
end

@[EntryPoint]
activity Main () ()
    var total: int32 = 1
    run Counter(4)(total)
    println(total)
end
"""


def register(reg) -> None:
    sample_raw = 'a"b\\c\nd\t__INSERT_TABLE__'
    sample_out = 'a"b\\c\nd\tZ'

    reg(
        'crystal64004',
        'python',
        ['-B', '/tools/exp64004a.py', 'crystal64004'],
        [
            (_CRYSTAL_SIEVE, '2,3,5,7,11,13,17,19,23,29\n'),
            (_CRYSTAL_CLASSES, 'Hello, Crystal!\n'),
            (_CRYSTAL_FIB, '21:55\n'),
            (_emit_crystal('hello #{world} \\ "line"\n__INSERT_TABLE__').replace(D, 'Z'), 'hello #{world} \\ "line"\nZ'),
        ],
        'https://crystal-lang.org/',
    )
    reg(
        'odin64004',
        'python',
        ['-B', '/tools/exp64004a.py', 'odin64004'],
        [
            (_ODIN_PROCS, '99 14 15\n'),
            (_ODIN_STRUCT, '39\ndone\n'),
            (_ODIN_SWITCH, 'zero small many\n'),
            (_emit_odin(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://odin-lang.org/',
    )
    reg(
        'cryptol64004',
        'python',
        ['-B', '/tools/exp64004a.py', 'cryptol64004'],
        [
            (_CRYPTOL_ROT, '[0xca, 0xfb, 0xdd]\n'),
            (_CRYPTOL_PAR, '0x6042\n'),
            (_CRYPTOL_WHERE, 'out=[0xc6, 0xe4, 0x82]\n[0xc6, 0xe4, 0x82]\n'),
            (_emit_cryptol(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://cryptol.net/',
    )
    reg(
        'blech64004',
        'python',
        ['-B', '/tools/exp64004a.py', 'blech64004'],
        [
            (_BLECH_COBEGIN, '37\n'),
            (_BLECH_FUNC, '720\n'),
            (_BLECH_RUN, '9\n'),
            (_emit_blech(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://www.blech-lang.org/',
    )

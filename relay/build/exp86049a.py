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


def _escape_porth_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t' or (32 <= o <= 126):
            out.append(c)
        else:
            raise ValueError(f'Unsupported control byte {o:#x} in Porth string literal')
    return ''.join(out)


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


def emit_porth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'include "std.porth"\n\n'
        'proc main in\n'
        '  "' + _escape_porth_str(left) + D + _escape_porth_str(right) + '" puts\n'
        'end\n'
    )
    return _make_source(raw, prog, 'porth86049')


wrap = {
    'porth86049': emit_porth,
}


# --- Positive controls & negative checks ---

_PORTH_CTRL_1 = r"""include "std.porth"

// Enum and struct offsets + global memory buffer loop
const MON 1 offset end
const TUE 1 offset end
const WED 1 offset end
const THU 1 offset end
const FRI 1 offset end
const SAT 1 offset end
const SUN 1 offset end
const WEEK_DAYS reset end

const Str.count sizeof(int) offset end
const Str.data  sizeof(ptr) offset end
const sizeof(Str) reset end

const N 5 end
memory buf N end

proc main in
  0 while dup N < do
    dup 'A' +
    over buf +ptr
    !8
    1 +
  end drop

  N buf puts ":" puts
  WEEK_DAYS putu ":" puts
  sizeof(Str) putu ":" puts
  FRI putu "\n" puts
end
"""

_PORTH_CTRL_2 = r"""include "std.porth"

// Recursive Fibonacci with local memory and if/else if*/else
proc fib int -- int in
  memory a sizeof(u64) end
  memory b sizeof(u64) end

  dup 1 > if
    dup 1 - fib a !64
    dup 2 - fib b !64
    drop
    a @64 b @64 +
  end
end

proc classify int -- int in
  dup 10 < if
    drop 1
  else dup 20 < if*
    drop 2
  else
    drop 3
  end
end

proc main in
  7 fib print
  5 classify print
  15 classify print
  25 classify print
end
"""

_PORTH_CTRL_3 = r"""include "std.porth"

// Inline proc, let/peek bindings, early return, and char literals
inline proc ptr+
  ptr int
  --
  ptr
in
  swap cast(int)
  swap cast(int)
  +
  cast(ptr)
end

proc hex-digit int -- int bool in
  let d in
    d '0' >= d '9' <= land if d '0' -      true return end
    d 'a' >= d 'f' <= land if d 'a' - 10 + true return end
    d 'A' >= d 'F' <= land if d 'A' - 10 + true return end
  end
  0 false
end

proc main in
  'E' print
  'f' hex-digit if
    print
  else
    drop
  end
  10 20 peek x y in
    x y + print
  end
  + print
  "ok"c cast(int) 0 != if
    "cstr\n" puts
  end
end
"""

_PORTH_CTRL_4 = r"""include "std.porth"

// Arithmetic, divmod, max, bitwise ops, stack manipulation, and 16/32-bit memory
memory scratch 16 end

proc main in
  43 5 divmod
  swap putu " rem " puts putu "\n" puts
  12 99 max print
  1 4 shl 3 or 7 and print
  128 3 shr print
  1 2 3 rot print print print
  -7 10 + print
  1025 scratch !16
  scratch @16 print
  65537 scratch 8 ptr+ !32
  scratch 8 ptr+ @32 print
end
"""


SPECS = {
    'porth86049': (
        'porth',
        'Porth statically-typed concatenative stack-oriented language (proc/inline proc/return, const/offset/reset, global/local memory, let/peek, if/else/if*/while, puts/putu/print) / CPython WASI',
        'https://gitlab.com/tsoding/porth',
        [
            (_PORTH_CTRL_1, 'ABCDE:7:16:4\n'),
            (_PORTH_CTRL_2, '13\n1\n2\n3\n'),
            (_PORTH_CTRL_3, '69\n15\n30\n30\ncstr\n'),
            (_PORTH_CTRL_4, '8 rem 3\n99\n3\n16\n1\n3\n2\n3\n1025\n65537\n'),
        ],
        [
            'proc helper int -- int in 1 + end\n',
            'include "std.porth"\nproc main in "hello" + drop end\n',
            'proc main in + print end\n',
            'include "std.porth"\nproc main in "bad\nline" puts end\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86049a.py', k], tests, ref)

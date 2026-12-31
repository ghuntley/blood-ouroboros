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


def _is_hlml_special(c):
    o = ord(c)
    return c == '"' or c == '\\' or (o < 32 and c != '\n') or o == 127


def _escape_hlml_chunk(s):
    return s.replace('[', '[[').replace('\n', '\\n')


def _emit_hlml_stmts(s):
    stmts = []
    buf = []
    for c in s:
        if _is_hlml_special(c):
            if buf:
                stmts.append('  mlog::print("' + _escape_hlml_chunk(''.join(buf)) + '");\n')
                buf.clear()
            stmts.append(f'  mlog::printchar({ord(c)});\n')
        else:
            buf.append(c)
    if buf:
        stmts.append('  mlog::print("' + _escape_hlml_chunk(''.join(buf)) + '");\n')
    return ''.join(stmts)


def emit_hlml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    left_split = -1
    for idx, c in enumerate(left):
        if _is_hlml_special(c):
            left_split = idx
    left_head = left[: left_split + 1]
    left_tail = left[left_split + 1 :]

    right_split = len(right)
    for idx, c in enumerate(right):
        if _is_hlml_special(c):
            right_split = idx
            break
    right_head = right[:right_split]
    right_tail = right[right_split:]

    prog = (
        'link message1;\n'
        'entrypoint {\n'
        + _emit_hlml_stmts(left_head)
        + '  mlog::print("'
        + _escape_hlml_chunk(left_tail)
        + D
        + _escape_hlml_chunk(right_head)
        + '");\n'
        + _emit_hlml_stmts(right_tail)
        + '  mlog::printflush(message1);\n'
        '}\n'
    )
    return _make_source(raw, prog, 'hlml87052')


def _escape_json_str(s):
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
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif o < 32 or o == 127:
            out.append('\\u%04x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_knowlieif(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('knowlieif wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_json_str(left) + D + _escape_json_str(right) + '" .\n'
    return _make_source(raw, prog, 'knowlieif87052')


wrap = {
    'hlml87052': emit_hlml,
    'knowlieif87052': emit_knowlieif,
}


# --- Positive controls & negative checks ---

_HLML_CTRL_1 = """\
# Constants, radix literals, bitwise/integer division, and if-var branch
link message1;
const offset = 0b1010 + 0x1_0;
const c = 0p00_ef_ff;
var base = 0o77;

entrypoint {
  if var v = base // 5; v >= 12 && c != 0 {
    mlog::print("v=");
    mlog::print(v);
    mlog::print(" off=");
    mlog::print(offset);
    mlog::print(" inv=");
    mlog::print(~0);
    mlog::print("\\n");
  } else {
    mlog::print("skip\\n");
  }
  mlog::printflush(message1);
}
"""

_HLML_CTRL_2 = """\
/* Procedures, recursion, default null params, output & params, member-call */
link message1;

proc fact(n) {
  if n <= 1 { return 1; }
  return n * fact(n - 1);
}

proc add_or_default(a, b) {
  if b === mlog::null { return a + 100; }
  return a + b;
}

proc scale(x&, factor) {
  x *= factor;
}

entrypoint {
  var v = 7;
  v.scale(3);
  var r;
  mlog::op_sqrt(r, 49);
  mlog::print(fact(5));
  mlog::print(" ");
  mlog::print(add_or_default(5));
  mlog::print(" ");
  mlog::print(v);
  mlog::print(" ");
  mlog::print(r);
  mlog::print("\\n");
  mlog::printflush(message1);
}
"""

_HLML_CTRL_3 = """\
# Memory cell read/write, while with init/step, and labeled break/continue
link cell1;
link cell2;
link message1;

entrypoint {
  while var i = 0; i < 6; i++ {
    mlog::write(i * 10, cell1, i);
  }
  var total = 0;
  outer: while var a = 0; a < 4; a++ {
    while var b = 0; b < 6; b++ {
      var val;
      mlog::read(val, cell1, b);
      if val == 20 { continue; }
      if a == 1 && val == 40 { break outer; }
      total += val;
    }
  }
  mlog::write(total, cell2, 0);
  var out;
  mlog::read(out, cell2, 0);
  mlog::print("total=");
  mlog::print(out);
  mlog::print("\\n");
  mlog::printflush(message1);
}
"""

_HLML_CTRL_4 = """\
# Using aliases, lexical block shadowing, compound ops, and sensor member access
using mlog::print as emit;
using mlog::printflush as flush;
using mlog::memory as mem_prop;
link message1;
link cell1;

entrypoint {
  var x = 10;
  {
    var x = 99;
    x <<= 1;
    emit("inner=");
    emit(x);
  }
  x += 5;
  x--;
  emit(" outer=");
  emit(x);
  emit(" mem=");
  emit(cell1.mem_prop);
  emit(" [[ok]\\n");
  flush(message1);
}
"""

_KNOWLIEIF_CTRL_1 = """\
# Word definition, stack manipulation, and arithmetic
"square" [ dup * ] def
"sum_sq" [ square swap square + ] def
3 4 sum_sq .
10 3 % .
7 2 - 4 * .
"""

_KNOWLIEIF_CTRL_2 = """\
# Booleans, comparisons, equality distinction, and conditional quotations
true 1 == .
42 42 == .
"abc" "abc" == .
5 3 > [ "gt" . ] [ "le" . ] if
false [ "bad" . ] [ "ok" . ] if
[ 6 7 * . ] call
"""

_KNOWLIEIF_CTRL_3 = """\
# Execution-time recursive word resolution and times loop
"fact" [
  dup 1 <=
  [ drop 1 ]
  [ dup 1 - fact * ]
  if
] def
5 fact .
1 4 [ 2 * ] times .
"""

_KNOWLIEIF_CTRL_4 = """\
# Byte strings: utf8, hex, cat, len, u32be, crc32
"hi" utf8 "21 0a" hex cat dup .
dup len .
crc32 u32be .
"""


SPECS = {
    'hlml87052': (
        'hlml',
        'High Level Mindustry Logic statically-scoped procedural language (link/using/const/var/proc with & output params, entrypoint, lexical blocks, if/else, while/labeled break/continue, return, ++/--/compound assign, 0b/0o/0d/0x/0p literals, member access/call, mlog:: builtins) / CPython WASI',
        'https://github.com/gecgeldev/hlml',
        [
            (_HLML_CTRL_1, 'v=12 off=26 inv=-1\n'),
            (_HLML_CTRL_2, '120 105 21 7\n'),
            (_HLML_CTRL_3, 'total=170\n'),
            (_HLML_CTRL_4, 'inner=198 outer=14 mem=0 [ok]\n'),
        ],
        [
            'var x = 1;\n',
            'link message1;\nconst c = 1;\nentrypoint { c = 2; }\n',
            'link message1;\nentrypoint { mlog::print(missing_var); }\n',
            'link message1;\nentrypoint { break; }\n',
        ],
    ),
    'knowlieif87052': (
        'knowlieif',
        'Stack-based interpreted language (integers, decimals, JSON strings, true/false, [ ... ] quotations, # comments, dup/drop/swap/., arithmetic/comparisons, call/if/times/def, hex/utf8/cat/len/u32be/crc32) / CPython WASI',
        'https://github.com/amatzk/knowlieif',
        [
            (_KNOWLIEIF_CTRL_1, '25\n1\n20\n'),
            (_KNOWLIEIF_CTRL_2, 'false\ntrue\ntrue\ngt\nok\n42\n'),
            (_KNOWLIEIF_CTRL_3, '120\n16\n'),
            (_KNOWLIEIF_CTRL_4, '6869210a\n4\nf49a0ca2\n'),
        ],
        [
            '1 +\n',
            '[ 1 ] [ 2 ] == .\n',
            '1 [ "yes" . ] [ "no" . ] if\n',
            '[ 1 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87052a.py', k], tests, ref)

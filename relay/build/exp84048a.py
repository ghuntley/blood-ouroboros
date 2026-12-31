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


def _escape_c_double(s):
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
        elif o < 32 or o == 127:
            out.append('\\u%04x' % o)
        else:
            out.append(c)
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


def emit_caustic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'use "std/io.cst" as io;\n'
        'fn main() as i32 {\n'
        '    io.printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'caustic84048')


def emit_spell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '{"t":{"op":"Const","value":{"literal":"'
        + _escape_json_str(left)
        + D
        + _escape_json_str(right)
        + '","type":"String"},"returns":"String"},'
        '"o":{"op":"Print","in":{"ref":"t","type":"String"},"returns":"String"}}\n'
    )
    return _make_source(raw, prog, 'spell84048')


wrap = {
    'caustic84048': emit_caustic,
    'spell84048': emit_spell,
}


# --- Positive controls & negative checks ---

_CAUSTIC_CTRL_1 = """\
use "std/mem.cst" as mem;
use "std/io.cst" as io;

struct Point { x as i32; y as i32; }

impl Point {
    fn new(x as i32, y as i32) as Point {
        let is Point as p;
        p.x = x; p.y = y;
        return p;
    }
    fn sum(self as *Point) as i32 { return self.x + self.y; }
}

fn main() as i32 {
    mem.gheapinit(1048576);
    let is Point as p = Point.new(3, 4);
    io.printf("sum = %d\\n", cast(i64, p.sum()));
    return 0;
}
"""

_CAUSTIC_CTRL_2 = """\
use "std/io.cst" as io;

enum Option gen T {
    None;
    Some(T);
}

fn step_log(tag as string) as void {
    io.printf("%s", tag);
}

fn run_match(opt as Option gen i32) as i32 {
    defer step_log("cleanup\\n");
    let is i32 as out = 0;
    match opt {
        case Some(v) { out = v * 2; }
        case None { out = -1; }
    }
    return out;
}

fn main() as i32 {
    let is i32 as a = run_match(Option.Some gen i32 (21));
    let is i32 as b = run_match(Option.None gen i32 ());
    io.printf("a=%d,b=%d\\n", a, b);
    return 0;
}
"""

_CAUSTIC_CTRL_3 = """\
use "std/io.cst" as io;

fn fib(n as i64) as i64 {
    if n <= 1 { return n; }
    return fib(n - 1) + fib(n - 2);
}

fn main() as i32 {
    let is i64 as limit with imut = 8;
    let is [5]i32 as arr = [10, 20, 30, 40, 50];
    let is i32 as i = 0;
    let is i32 as total = 0;
    while i < 5 {
        total = total + arr[i];
        i = i + 1;
    }
    let is fn_ptr(i64) as i64 as fp = fib;
    let is i64 as f = call(fp, limit);
    io.printf("tot=%d fib=%lld sz=%lld\\n", total, f, sizeof(i64));
    return 0;
}
"""

_CAUSTIC_CTRL_4 = """\
use "std/io.cst" as io;
use "std/math.cst" as math;

fn max_pair gen T (a as T, b as T) as T {
    if a > b { return a; }
    return b;
}

fn bump(p as *i32, delta as i32) as void {
    *p = *p + delta;
}

fn main() as i32 {
    let is i32 as v = 12;
    bump(&v, 30);
    let is i32 as m = max_pair gen i32 (v, 19);
    let is i32 as g = math.gcd(48, 18);
    io.printf("v=%d m=%d g=%d\\n", v, m, g);
    return 0;
}
"""

_SPELL_CTRL_1 = """\
{
  "data": {
    "op": "Const",
    "value": { "literal": [1, 2, 3, 4, 5], "type": "Array<Number>" },
    "returns": "Array<Number>"
  },
  "sum": {
    "op": "Reduce",
    "list": { "ref": "data", "type": "Array<Number>" },
    "apply_op": { "literal": "Add", "type": "String" },
    "initial": { "literal": 0, "type": "Number" },
    "acc_arg": { "literal": "a", "type": "String" },
    "item_arg": { "literal": "b", "type": "String" },
    "returns": "Number"
  },
  "result": {
    "op": "Print",
    "in": { "ref": "sum", "type": "Number" },
    "returns": "Number"
  }
}
"""

_SPELL_CTRL_2 = """\
{
  "nums": {
    "op": "Const",
    "value": { "literal": [2, 5, 8, 11, 14], "type": "Array<Number>" },
    "returns": "Array<Number>"
  },
  "big": {
    "op": "Filter",
    "list": { "ref": "nums", "type": "Array<Number>" },
    "apply_op": { "literal": "Gt", "type": "String" },
    "arg": { "literal": "x", "type": "String" },
    "params": { "literal": [6], "type": "Array<Number>" },
    "returns": "Array<Number>"
  },
  "doubled": {
    "op": "Map",
    "list": { "ref": "big", "type": "Array<Number>" },
    "apply_op": { "literal": "Mul", "type": "String" },
    "arg": { "literal": "x", "type": "String" },
    "params": { "literal": [2], "type": "Array<Number>" },
    "returns": "Array<Number>"
  },
  "count": {
    "op": "Len",
    "list": { "ref": "doubled", "type": "Array<Number>" },
    "returns": "Number"
  },
  "show_list": {
    "op": "Print",
    "in": { "ref": "doubled", "type": "Array<Number>" },
    "returns": "Array<Number>"
  },
  "nl": {
    "op": "Print",
    "in": { "literal": "\\n", "type": "String" },
    "returns": "String"
  },
  "show_len": {
    "op": "Print",
    "in": { "ref": "count", "type": "Number" },
    "returns": "Number"
  }
}
"""

_SPELL_CTRL_3 = """\
{
  "diff": {
    "op": "Sub",
    "a": { "literal": 50, "type": "Number" },
    "b": { "literal": 8, "type": "Number" },
    "returns": "Number"
  },
  "quot": {
    "op": "Div",
    "a": { "ref": "diff", "type": "Number" },
    "b": { "literal": 6, "type": "Number" },
    "returns": "Number"
  },
  "is_seven": {
    "op": "Eq",
    "a": { "ref": "quot", "type": "Number" },
    "b": { "literal": 7, "type": "Number" },
    "returns": "Boolean"
  },
  "branch": {
    "op": "Switch",
    "cond": { "ref": "is_seven", "type": "Boolean" },
    "true": { "literal": "ok:7\\n", "type": "String" },
    "false": { "literal": "bad\\n", "type": "String" },
    "returns": "String"
  },
  "out": {
    "op": "Print",
    "in": { "ref": "branch", "type": "String" },
    "returns": "String"
  }
}
"""

_SPELL_CTRL_4 = """\
{
  "small": {
    "op": "Lt",
    "a": { "literal": 3, "type": "Number" },
    "b": { "literal": 9, "type": "Number" },
    "returns": "Boolean"
  },
  "flag": {
    "op": "Print",
    "in": { "ref": "small", "type": "Boolean" },
    "returns": "Boolean"
  }
}
"""


SPECS = {
    'caustic84048': (
        'Caustic',
        'Caustic statically-typed systems language (use/fn/let is Type as/with imut/struct/enum/impl/match/defer/generics/cast/sizeof/io.printf) / CPython WASI',
        'https://github.com/Caua726/Caustic',
        [
            (_CAUSTIC_CTRL_1, 'sum = 7\n'),
            (_CAUSTIC_CTRL_2, 'cleanup\ncleanup\na=42,b=-1\n'),
            (_CAUSTIC_CTRL_3, 'tot=150 fib=21 sz=8\n'),
            (_CAUSTIC_CTRL_4, 'v=42 m=42 g=6\n'),
        ],
        [
            'use "std/io.cst" as io;\nfn main() as i32 {\n    let is i32 as x with imut = 5;\n    x = 6;\n    return 0;\n}\n',
            'use "std/io.cst" as io;\nfn main() as i32 {\n    let is i32 as n = "bad";\n    return 0;\n}\n',
            'use "std/io.cst" as io;\nfn helper() as i32 { return 1; }\n',
        ],
    ),
    'spell84048': (
        'spell',
        'SPELL explicitly-typed JSON dataflow DAG language (Const/Add/Sub/Mul/Div/Eq/Gt/Lt/Map/Filter/Reduce/Len/Switch/Print) / CPython WASI',
        'https://github.com/santino-research/spell',
        [
            (_SPELL_CTRL_1, '15'),
            (_SPELL_CTRL_2, '[16, 22, 28]\n3'),
            (_SPELL_CTRL_3, 'ok:7\n'),
            (_SPELL_CTRL_4, 'true'),
        ],
        [
            '{"a":{"op":"Add","a":{"literal":"x","type":"String"},"b":{"literal":1,"type":"Number"},"returns":"Number"},"p":{"op":"Print","in":{"ref":"a","type":"Number"},"returns":"Number"}}',
            '{"a":{"op":"Add","a":{"ref":"b","type":"Number"},"b":{"literal":1,"type":"Number"},"returns":"Number"},"b":{"op":"Add","a":{"ref":"a","type":"Number"},"b":{"literal":1,"type":"Number"},"returns":"Number"},"p":{"op":"Print","in":{"ref":"a","type":"Number"},"returns":"Number"}}',
            '{"d":{"op":"Div","a":{"literal":5,"type":"Number"},"b":{"literal":0,"type":"Number"},"returns":"Number"},"p":{"op":"Print","in":{"ref":"d","type":"Number"},"returns":"Number"}}',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84048a.py', k], tests, ref)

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


def emit_antro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('antro wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'require: "sys.module/io";\n'
        'begin: (void)\n'
        '  call: print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        'end;\n'
    )
    return _make_source(raw, prog, 'antro87022')


wrap = {
    'antro87022': emit_antro,
}


# --- Positive controls & negative checks ---

_ANTRO_CTRL_1 = """\
require: "sys.module/io";
require: "asserts.module";
require: "errors.module";

def: MAX 200;

def: <%IO> UNSAFE_convertToFactor(c .bool, d .int) .int ->> .Err {
  var error_message_prefix = "Argument type error: ";

  defer -> guard {
    call: print("leaving UNSAFE_convertToFactor");
  }

  guard {
    error_message_prefix += "check ~ ";
    var error = call: Error::new(error_message_prefix + "`c` is not a boolean");
    call: UNSAFE_isType(c, "boolean") -> eject_on error;
    var _error = call: Error::new(error_message_prefix + "`d` is not a number");
    call: UNSAFE_isType(d, "number") -> eject_on _error;
  }

  retn c ? d * 2 : 0;
};

def: UNSAFE_factorUpBy2(x .int) .int ->> .Err {
  var y, g = true;
  var error = call: Error::new("could not factor value by 2");
  if (x > 0) {
    y = (x / 2) * 4;
  } else {
    g = false;
  }
  y = call: UNSAFE_convertToFactor(g, x) -> eject_on error;
  retn y;
};

begin: (void) void ->> .Err
  var err = call: Error::new("Program crashed");
  var ty = call: UNSAFE_factorUpBy2(MAX) -> eject_on err -> use {
    call: print(f"{err:message} - {err:context:cause}");
  };
  call: print(f"ty={ty}");

  var fail_err = call: Error::new("outer");
  var bad_res = call: UNSAFE_convertToFactor(42, 10) -> eject_on fail_err -> use {
    if (fail_err:isEjected) {
      call: print(f"caught: {fail_err:message} -> {fail_err:context:cause}");
    }
  };
end;
"""

_ANTRO_CTRL_2 = """\
require: "sys.module/io";
require: "asserts.module";

enum Shape_2D {
  Circle ({ radius .double }),
  Rectangle ({ width .double, height .double }),
  Triangle ({ base .double, height .double })
};

const shapes .Shape_2D[] = @{};

def: <%IO> areaOfShape(shape .Shape_2D) .double {
  const result = match (shape .Shape_2D) {
    .Shape_2D of Circle => {
      retn 3 * shape:radius * shape:radius;
    },
    .Shape_2D of Rectangle => {
      retn shape:width * shape:height;
    },
    _ => {
      call: print(f"unhandled: {call: getType(shape)}");
      retn 0;
    }
  };
  retn result;
};

begin: (void)
  call: shapes::push(Shape_2D:Circle[radius = 4]);
  call: shapes::push(Shape_2D:Rectangle[width = 5, height = 6]);
  call: shapes::push(Shape_2D:Triangle[base = 2, height = 3]);
  var total = 0;
  for (i in 0..call: shapes::length()) {
    total += call: areaOfShape(shapes[i]);
  }
  call: print(f"total={total}");
end;
"""

_ANTRO_CTRL_3 = """\
require: "sys.module/io";
require: "errors.module";

struct Student { name .str, grade .char };

trait Person {
  inherits Student { name };
  isOld .bool,
  walk (void) void ->> .Err
};

impl abstract Me on Person {
  init ($age .uint8) void {
    priv |> age = $age;
    publ |> isOld = $age > 60;
    publ |> name = "Gideon Omah";
  }

  publ |> self&: walk (void) void ->> .Err {
    var error = call: Error::new("too young");
    if (self:age < 3) { eject_on error; }
    call: print("walk, " + self:name);
  }
};

impl Runner on Me {
  inherits { walk, name, isOld };

  init ($age .uint8, $speed .int) void {
    call: super::init($age);
    priv |> speed = $speed;
  }

  publ |> self&: run (void) .str {
    retn f"{self:name} runs at {self:speed}";
  }
};

begin: (void)
  const runner = call: Runner::new(23, 12);
  call: print(call: runner::run());
  const person .Person = runner;
  var error = call: Error::new("could not walk");
  call: person::walk() -> eject_on error -> use {
    call: print(error:context:cause);
  };
end;
"""

_ANTRO_CTRL_4 = """\
require: "actors.module";
require: "sys.module/io";

struct Pair<A, B=.str> { first A, second B };

def: first<T>(items T[], fallback T) T {
  if (call: items::length() == 0) { retn fallback; }
  retn items[0];
};

def: make<T>(size .int) T[] {
  var items T[] = @{};
  for (_i in 0..size) { call: items::push(0); }
  retn items;
};

impl Counter on Actor {
  init ($start .int) void { priv |> count = $start; }
  publ |> self&: add (amount .int) void { self:count += amount; }
  publ |> self&: total (void) .int { retn self:count; }
};

begin: (void)
  call: print(call: first(@{ "a", "b" }, "none"));
  const zs = call: make<.long>(3);
  call: print(f"len={call: zs::length()}");
  const pair = Pair[first = 1.5, second = true];
  call: print(pair:first);
  const counter = call: Counter::spawn(10);
  call: counter::add(5);
  call: print(call: counter::total());
end;
"""


SPECS = {
    'antro87022': (
        'antro',
        'Antro statically-typed language (.int/.str/.bool/.Err, require:/def:/begin:..end;, struct/enum/trait/impl/inherits, generics, actors, match/for, guard/defer, eject_on/use) / CPython WASI',
        'https://github.com/coolandcodes/antro',
        [
            (_ANTRO_CTRL_1, 'leaving UNSAFE_convertToFactor\nty=400\nleaving UNSAFE_convertToFactor\ncaught: outer -> Argument type error: check ~ `c` is not a boolean\n'),
            (_ANTRO_CTRL_2, 'unhandled: Shape_2D:Triangle\ntotal=78\n'),
            (_ANTRO_CTRL_3, 'Gideon Omah runs at 12\nwalk, Gideon Omah\n'),
            (_ANTRO_CTRL_4, 'a\nlen=3\n1.5\n15\n'),
        ],
        [
            'require: "sys.module/io";\nvar bad_global = 1;\nbegin: (void)\n  call: print(bad_global);\nend;\n',
            'require: "sys.module/io";\nbegin: (void)\n  const x = 10;\n  x = 20;\n  call: print(x);\nend;\n',
            'require: "sys.module/io";\nrequire: "errors.module";\nbegin: (void)\n  var e = call: Error::new("boom");\n  panic_on e;\nend;\n',
            'def: helper(x .int) .int {\n  retn x + 1;\n};\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87022a.py', k], tests, ref)

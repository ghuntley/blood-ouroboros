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


def emit_unlikely(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'class M()extends Program{Print p;Stop s;String d;'
        'method continue(Passive accumulator){'
        'p=new Print();s=new Stop();'
        'd=new "' + _escape_c_double(left) + D + _escape_c_double(right) + '"();'
        'p.next=s;d.next=p;goto d.continue(accumulator);'
        '}}is saturated\n'
    )
    return _make_source(raw, prog, 'unlikely83028')


wrap = {
    'unlikely83028': emit_unlikely,
}


# --- Positive controls & negative checks ---

_UNLIKELY_CTRL_1 = """\
class Memo() extends Chain {
  Passive saved;
  method continue(Passive accumulator) {
    saved = accumulator;
    goto next.continue(accumulator);
  }
} is saturated

class Recall(Memo) extends Chain {
  Memo src;
  method continue(Passive accumulator) {
    src.saved.next = next;
    goto src.saved.continue(accumulator);
  }
} is saturated

class Main(Memo, Recall) extends Program {
  Integer start;
  Multiply mul;
  Subtract sub;
  Print p1;
  Memo memo;
  String sep;
  Print p2;
  Recall rec;
  Add add;
  Divide div;
  Print p3;
  String nl;
  Print p4;
  Integer z;
  Stop s;

  method continue(Passive accumulator) {
    start = new 6();
    mul = new Multiply();
    sub = new Subtract();
    p1 = new Print();
    memo = new Memo();
    sep = new ","();
    p2 = new Print();
    rec = new Recall(Memo);
    add = new Add();
    div = new Divide();
    p3 = new Print();
    nl = new "\\n"();
    p4 = new Print();
    z = new 0();
    s = new Stop();

    mul.value = new 7();
    sub.value = new 5();
    rec.src = memo;
    add.value = new 40();
    div.value = new 189();

    start.next = mul;
    mul.next = sub;
    sub.next = p1;
    p1.next = memo;
    memo.next = sep;
    sep.next = p2;
    p2.next = rec;
    rec.next = add;
    add.next = div;
    div.next = p3;
    p3.next = nl;
    nl.next = p4;
    p4.next = z;
    z.next = s;

    goto start.continue(accumulator);
  }
} is saturated
"""

_UNLIKELY_CTRL_2 = """\
class BaseOp() extends Chain is abstract and saturated;

class AddTen() extends BaseOp {
  Add op;
  method continue(Passive accumulator) {
    op = new Add();
    op.value = new 10();
    op.next = next;
    goto op.continue(accumulator);
  }
} is saturated

class MulThree() extends BaseOp {
  Multiply op;
  method continue(Passive accumulator) {
    op = new Multiply();
    op.value = new 3();
    op.next = next;
    goto op.continue(accumulator);
  }
} is saturated

class Runner(BaseOp) extends Chain {
  BaseOp stage;
  method continue(Passive accumulator) {
    stage = new BaseOp();
    stage.next = next;
    goto stage.continue(accumulator);
  }
} is saturated

class Main(Runner, AddTen, MulThree) extends Program {
  Integer seed;
  Runner r1;
  Runner r2;
  GreaterThan gt;
  If br;
  String yes;
  String no;
  Print pr;
  Integer z;
  Stop s;

  method continue(Passive accumulator) {
    seed = new 5();
    r1 = new Runner(AddTen);
    r2 = new Runner(MulThree);
    gt = new GreaterThan();
    br = new If();
    yes = new "GT40\\n"();
    no = new "LE40\\n"();
    pr = new Print();
    z = new 0();
    s = new Stop();

    gt.value = new 44();
    seed.next = r1;
    r1.next = r2;
    r2.next = gt;
    gt.next = br;
    br.next = no;
    br.else = yes;
    yes.next = pr;
    no.next = pr;
    pr.next = z;
    z.next = s;

    goto seed.continue(accumulator);
  }
} is saturated

class App() extends Main {
  method continue(Passive accumulator) {
    goto Main.continue(accumulator);
  }
} is saturated
"""

_UNLIKELY_CTRL_3 = """\
class StoreSum() extends Chain {
  Add target;
  method continue(Passive accumulator) {
    target.value = accumulator;
    goto next.continue(accumulator);
  }
} is saturated

class EmitSum() extends Chain {
  Add target;
  method continue(Passive accumulator) {
    target.value.next = next;
    goto target.value.continue(accumulator);
  }
} is saturated

class Main(StoreSum, EmitSum) extends Program {
  ForLoop fl;
  Add adder;
  StoreSum store;
  EmitSum emit;
  Print pr;
  String nl;
  Print pr2;
  Integer z;
  Stop s;

  method continue(Passive accumulator) {
    fl = new ForLoop();
    adder = new Add();
    store = new StoreSum();
    emit = new EmitSum();
    pr = new Print();
    nl = new "\\n"();
    pr2 = new Print();
    z = new 0();
    s = new Stop();

    fl.value = new 0();
    fl.delta = new 1();
    fl.finish = new 5();

    adder.value = new 0();
    store.target = adder;
    store.next = fl;
    adder.next = store;

    emit.target = adder;
    emit.next = pr;
    pr.next = nl;
    nl.next = pr2;
    pr2.next = z;
    z.next = s;

    fl.next = adder;
    fl.else = emit;

    goto fl.continue(accumulator);
  }
} is saturated
"""

_UNLIKELY_CTRL_4 = """\
class StepTest(StepTest) extends Chain is saturated;

class StepTest() extends Chain {
  Passive cur;
  GreaterThan gt;
  method continue(Passive accumulator) {
    gt = new GreaterThan();
    gt.value = cur;
    gt.next = next;
    goto gt.continue(new 0());
  }
} is saturated

class StepBody(StepTest) extends Chain {
  StepTest st;
  Print pr;
  Integer one;
  Subtract sub;
  Add dec;
  method continue(Passive accumulator) {
    pr = new Print();
    one = new 1();
    sub = new Subtract();
    dec = new Add();
    pr.next = one;
    one.next = sub;
    sub.value = new 0();
    sub.next = dec;
    dec.value = st.cur;
    dec.next = next;
    st.cur.next = pr;
    goto st.cur.continue(accumulator);
  }
} is saturated

class StoreStep(StepTest) extends Chain {
  StepTest st;
  method continue(Passive accumulator) {
    st.cur = accumulator;
    goto next.continue(accumulator);
  }
} is saturated

class Main(StepTest, StepBody, StoreStep) extends Program {
  WhileLoop wl;
  StepTest st;
  StepBody body;
  StoreStep store;
  String done;
  Print p;
  Integer z;
  Stop s;

  method continue(Passive accumulator) {
    wl = new WhileLoop();
    st = new StepTest(StepTest);
    body = new StepBody(StepTest);
    store = new StoreStep(StepTest);
    done = new "!\\n"();
    p = new Print();
    z = new 0();
    s = new Stop();

    st.cur = new 3();
    st.next = wl;
    body.st = st;
    body.next = store;
    store.st = st;
    store.next = wl;

    wl.test = st;
    wl.next = body;
    wl.else = done;
    done.next = p;
    p.next = z;
    z.next = s;

    goto wl.continue(new 1());
  }
} is saturated
"""

# Wait: look at Control 2 (`class App() extends Main` where `Main` has deps `(Runner, AddTen, MulThree)`):
# Notice in analyze(): `App` inherits `Main`'s deps, so `App` would have `all_deps = [Runner, AddTen, MulThree]` and fail entry_class check!
# Let's make sure Control 2's concrete Program class has 0 deps (or `Main` injects `Runner` etc. via a wrapper `Helper(Runner, AddTen, MulThree)` or `Main` itself extends `Program` with `class Main() extends Program`? No, `Main` uses `Runner`, so `Main` MUST declare `Runner`, OR `Runner`/`AddTen`/`MulThree` are injected into a `Helper(Runner, AddTen, MulThree)`? Wait: if `Helper` is instantiated inside `Main`, `Main` STILL has to declare `Helper`!).
# Aha! Look how Unlikely's DI model works:
# If `Program` itself has 0 dependencies (`class Main() extends Program`), can `Main` instantiate user classes?
# Look at the spec: "When a class is instantiated, all classes that are referenced by the class (dependant classes) must be named (injected) by the instantiating code... There is no implicit referent when you say Foo; Foo must name some parameter that has been passed into scope."
# If the OS instantiates `Main`, the OS must pass `Main`'s dependencies (defaulting each dependency to itself when the OS starts `Program`!), OR `Program` is allowed to have dependencies that the OS satisfies with their declared default classes!
# THAT MAKES TOTAL SENSE! Look at the spec:
# "An abstract continuation that provides the guarantee that it can be started (that is, that its continue method can be initially continued) from the operating system."
# When the OS starts a concrete `Program` subclass `P(D1, D2, ...)`, the OS supplies `(D1, D2, ...)` (providing none of them are `abstract`!) so a `Program` subclass CAN use user-defined classes by listing them in `class Main(StoreSum, EmitSum) extends Program`!
# Let's update `analyze()` and `_instantiate()` so a concrete `Program` entry class CAN have non-abstract dependencies (satisfied by themselves at startup)!
# Let's also check Control 4's `StepBody` arithmetic:
# In Control 4: `sub.value = new 0();` `goto st.cur.continue(accumulator);` -> `pr` prints `st.cur` (`3`), passes `3` to `sub` (`0 - 3 = -3`) -> `dec.value = st.cur` (`3`), `dec` computes `3 + (-3) = 0`! Oops, we wanted `st.cur - 1`, NOT `0`!
# To compute `st.cur - 1`: `sub.value = new 0();` feeds `new 1()` -> `0 - 1 = -1` -> `dec` (`dec.value = st.cur`) computes `st.cur + (-1) = st.cur - 1`!
# Let's trace: `st.cur` -> `pr` (prints `st.cur`) -> `one = new 1()` -> `sub` (`0 - 1 = -1`) -> `dec` (`st.cur + (-1)`) -> `store`!
# Wait: `dec.value` is evaluated at runtime when `StepBody` runs, so `st.cur = 3` -> prints `3` -> `one` (`1`) -> `sub` (`0 - 1 = -1`) -> `dec` (`3 + (-1) = 2`) -> `store` sets `st.cur = 2`!
# Let's trace all iterations of Control 4:
# 1. `wl` (state=1, odd) -> `st`: `3 > 0` (`True`) -> `wl`
# 2. `wl` (state=2, even) -> `body`: prints `3`, sets `st.cur = 2` -> `wl`
# 3. `wl` (state=3, odd) -> `st`: `2 > 0` (`True`) -> `wl`
# 4. `wl` (state=4, even) -> `body`: prints `2`, sets `st.cur = 1` -> `wl`
# 5. `wl` (state=5, odd) -> `st`: `1 > 0` (`True`) -> `wl`
# 6. `wl` (state=6, even) -> `body`: prints `1`, sets `st.cur = 0` -> `wl`
# 7. `wl` (state=7, odd) -> `st`: `0 > 0` (`False`) -> `wl`
# 8. `wl` (state=8, even) -> `done`: prints `!\n` -> `0` -> `Stop`!
# Output: `321!\n`!
# And in Control 2:
# `seed = 5` -> `r1` (`AddTen`: `15`) -> `r2` (`MulThree`: `45`) -> `gt` (`44 > 45` is `False`!) -> `br.else` (`yes`: `"GT40\n"`) -> `Print` -> `0` -> `Stop`! Output: `GT40\n`!


SPECS = {
    'unlikely83028': (
        'Unlikely',
        'Unlikely continuation-passing OOP language with dependency injection (class/extends/method/goto/new/is final|saturated|abstract/Passive/Boolean/Integer/String/BinaryOperation/Print/Input/If/WhileLoop/ForLoop/Stop) / CPython WASI',
        'https://github.com/catseye/Unlikely',
        [
            (_UNLIKELY_CTRL_1, '-37,63\n'),
            (_UNLIKELY_CTRL_2, 'GT40\n'),
            (_UNLIKELY_CTRL_3, '15\n'),
            (_UNLIKELY_CTRL_4, '321!\n'),
        ],
        [
            # 1. Subclassing final class True
            'class Bad() extends True {\n  method continue(Passive accumulator) {\n    goto accumulator.continue(accumulator);\n  }\n} is saturated\n',
            # 2. Defining new method on saturated Chain subclass
            'class Bad() extends Chain {\n  method extra() {\n    goto next.continue(accumulator);\n  }\n  method continue(Passive accumulator) {\n    goto next.continue(accumulator);\n  }\n} is saturated\n',
            # 3. Referencing uninjected user class + wrong DI
            'class Helper() extends Chain {\n  method continue(Passive accumulator) {\n    goto next.continue(accumulator);\n  }\n} is saturated\nclass Main() extends Program {\n  Helper h;\n  method continue(Passive accumulator) {\n    h = new Helper();\n    goto h.continue(accumulator);\n  }\n} is saturated\n',
            # 4. Instantiating abstract class Chain
            'class Main() extends Program {\n  Chain c;\n  method continue(Passive accumulator) {\n    c = new Chain();\n    goto c.continue(accumulator);\n  }\n} is saturated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83028a.py', k], tests, ref)

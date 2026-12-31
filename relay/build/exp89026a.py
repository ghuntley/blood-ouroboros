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


def emit_cabbage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        stmt = 'IO.printLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '");'
    else:
        left, right = raw.split(D)
        stmt = 'IO.printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");'
    prog = (
        'package main;\n'
        'import "IO";\n'
        'class Main() {\n'
        '    static void main() {\n'
        f'        {stmt}\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cabbage89026')


def emit_brev(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('brev-compiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'rite tally genesis() {\n'
        '    proclaim("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    dismiss 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'brev89026')


def emit_8l(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('8L_Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() : int {\n'
        '  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '  return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lang8l89026')


wrap = {
    'cabbage89026': emit_cabbage,
    'brev89026': emit_brev,
    'lang8l89026': emit_8l,
}


_CBG_CTRL_1 = """\
package demo;
import "IO";
import "Algorithms";
import "Algorithms/DSU";

class Main() {
    static int descending(double left, double right) {
        return left > right;
    }

    static void main() {
        Array scores = Array.Array(72, 95, 88);
        Function comparator = Main.descending;
        Algorithms.sort(scores.begin(), scores.end(), comparator);
        foreach (int score : scores) IO.printf("%d ", score);
        IO.printLine("");
        DSU groups = new DSU(4);
        groups.unite(0, 1);
        groups.unite(1, 2);
        IO.printf("%d %d\\n", groups.sets(), groups.sizeOf(0));
    }
}
"""

_CBG_CTRL_2 = """\
package oop;
import "IO";

class Vec() {
    int x;
    int y;

    void __init__(int x, int y) {
        self.x = x;
        self.y = y;
    }

    Vec operator+(Vec other) {
        return new Vec(self.x + other.x, self.y + other.y);
    }

    bool operator==(Vec other) {
        return self.x == other.x && self.y == other.y;
    }

    Generic operator[](int index) {
        return index == 0 ? self.x : self.y;
    }
}

class Main() {
    static String wrap(String text, char open = '[', char close = ']') {
        String answer = "";
        answer += open;
        answer += text;
        answer += close;
        return answer;
    }

    static void main() {
        Vec a = new Vec(2, 5);
        Vec b = new Vec(3, 4);
        Vec c = a + b;
        IO.printf("%d,%d\\n", (int)c[0], (int)c[1]);
        IO.printLine(Main.wrap("cbg"));
    }
}
"""

_CBG_CTRL_3 = """\
package exctest;
import "IO";

class Temperature() {
    int degrees;

    String toString() {
        return IO.strPrintf("%dC", self.degrees);
    }
}

cast Temperature : int {
    Temperature made = new Temperature();
    made.degrees = source;
    return made;
}

class Main() {
    static void main() {
        Temperature reading = (Temperature)37;
        IO.printLine(reading.toString());
        try {
            Array small = Array.Array(1);
            int crash = (int)small[3];
            IO.printf("%d\\n", crash);
        } catch (RangeException error) {
            IO.printLine("out of range");
        } finally {
            IO.printLine("done");
        }
    }
}
"""

_CBG_CTRL_4 = """\
package flow;
import "IO";

class Range() {
    int from;
    int to;

    void __init__(int f, int t) {
        self.from = f;
        self.to = t;
    }

    int size() { return self.to - self.from; }

    Generic __iterator_at(int index) { return self.from + index; }
}

class Main() {
    static void main() {
        int total = 0;
        Range r = new Range(1, 6);
        foreach (int v : r) {
            if (v == 3) continue;
            total += v;
        }
        int step = 0;
        label retry;
        step = step + 1;
        if (step < 3) goto retry;
        IO.printf("sum=%d steps=%d\\n", total, step);
    }
}
"""

_BREV_CTRL_1 = """\
sacred tally LIMIT = 3;

order Record {
    tally id;
    scripture name;
    verity active;
};

rite tally add(tally a, tally b) {
    tally result = 0;
    result = a + b;
    dismiss result;
}

rite tally genesis() {
    ordain Record rec;
    tally total = 0;
    tally index = 0;

    rec.id = 1;
    rec.name = "Archive";
    rec.active = holy;

    procession(index = 0; index < LIMIT; index++) {
        total += add(index, rec.id);
    }

    decree(rec.active) {
        proclaim(rec.name, total);
    } absolution {
        proclaim("Inactive record");
    }

    dismiss 0;
}
"""

_BREV_CTRL_2 = """\
rite tally genesis() {
    tally matrix[2][3] = {
        {1, 2, 3},
        {4, 5, 6}
    };
    tally acc = 0;
    tally r = 0;
    tally c = 0;

    procession(r = 0; r < 2; r++) {
        procession(c = 0; c < 3; c++) {
            acc += matrix[r][c];
        }
    }
    proclaim("mat", acc);

    discern(acc) {
        verse 21:
            proclaim("exact");
            absolve;
        grace:
            proclaim("other");
    }
    dismiss 0;
}
"""

_BREV_CTRL_3 = """\
rite tally fact(tally n) {
    decree(n <= 1) {
        dismiss 1;
    }
    dismiss n * fact(n - 1);
}

rite tally genesis() {
    tally k = 4;
    scripture s = "Brev" & "Lang";

    proclaim(s, verseof(s), fact(5));

    ritual {
        k--;
    } endure(k > 1);
    proclaim("after", k);

    decree(!!unholy && (2 ** 4 == 16)) {
        proclaim("pow_ok");
    }
    dismiss 0;
}
"""

_BREV_CTRL_4 = """\
sacred divine RATE = 2.5;

rite hollow log_step(tally v) {
    proclaim("step", v);
    dismiss;
}

rite tally genesis() {
    tally i = 0;
    endure(i < 5) {
        i++;
        decree(i == 2) {
            proceed;
        }
        decree(i == 4) {
            absolve;
        }
        log_step(i);
    }
    proclaim("rate", RATE * 2);
    dismiss 0;
}
"""

_8L_CTRL_1 = """\
func fib(int n) : int {
  int prev1 = 1, prev2 = 1, res = 1;
  for (int i = 0; i < n - 2; i++) {
    res = prev1 + prev2;
    prev1 = prev2;
    prev2 = res;
  }
  return res;
}

func main() : int {
  print(fib(10));
  return 0;
}
"""

_8L_CTRL_2 = """\
func main() : int {
  int32 arr[4];
  int sum = 0;
  for (int i = 0; i < 4; i++) {
    arr[i] = (i + 1) ** 2;
    sum = sum + arr[i];
  }
  int label = 100 if sum == 30 else 0;
  print("sum", sum, label);
  return 0;
}
"""

_8L_CTRL_3 = """\
func main() : int {
  int outer = 0;
  int count = 0;
  while (outer < 5) {
    outer = outer + 1;
    int inner = 0;
    while (inner < 5) {
      inner = inner + 1;
      count = count + 1;
      if ((outer == 2) && (inner == 3)) {
        break 2;
      }
    }
  }
  print(outer, count);
  return 0;
}
"""

_8L_CTRL_4 = """\
func classify(int x) : int {
  if (x < 0) {
    print("neg");
    return -1;
  } else if (x == 0) {
    print("zero");
    return 0;
  } else {
    print("pos");
    return 1;
  }
}

func main() : int {
  int a = classify(-5);
  int b = classify(0);
  int c = classify(7);
  print(a + b + c, !false, 6 ^ 3);
  return 0;
}
"""


SPECS = {
    'cabbage89026': (
        'Cabbagelang',
        'Cabbagelang statically-typed OOP language (package/import, class/inheritance, operator overloading, cast Target:Source, Generic/Array, try/catch/finally, foreach/switch/goto, IO.printLine/IO.printf) / CPython WASI',
        'https://github.com/Cabbagelang-Studio/Cabbagelang',
        [
            (_CBG_CTRL_1, '95 88 72 \n2 3\n'),
            (_CBG_CTRL_2, '5,9\n[cbg]\n'),
            (_CBG_CTRL_3, '37C\nout of range\ndone\n'),
            (_CBG_CTRL_4, 'sum=12 steps=3\n'),
        ],
        [
            'package p; import "IO"; class Other() { static void hi() { IO.printLine("hi"); } }\n',
            'package p; import "IO"; class Main() { static void main() { const int x = 1; x = 2; } }\n',
            'package p; import "IO"; class Main() { static void main() { throw new Exception("boom"); } }\n',
        ],
    ),
    'brev89026': (
        'brev-compiler',
        'Brev liturgical-themed imperative language (tally/divine/sigil/scripture/verity/hollow, sacred constants, 2D arrays, order/ordain, rite/genesis, decree/discern/procession/endure/ritual, proclaim) / CPython WASI',
        'https://github.com/jm-laygo/brev-compiler',
        [
            (_BREV_CTRL_1, 'Archive 6\n'),
            (_BREV_CTRL_2, 'mat 21\nexact\n'),
            (_BREV_CTRL_3, 'BrevLang 8 120\nafter 1\npow_ok\n'),
            (_BREV_CTRL_4, 'step 1\nstep 3\nrate 5.0\n'),
        ],
        [
            'rite tally not_genesis() { dismiss 0; }\n',
            'sacred tally K = 5;\nrite tally genesis() { K = 6; dismiss 0; }\n',
            'rite tally genesis() { tally x = "bad"; dismiss 0; }\n',
        ],
    ),
    'lang8l89026': (
        '8L_Lang',
        '8L_Lang statically-typed imperative/functional language with formal BNF grammar (func, int/int32/int64/bool/float/double, arrays, if/else, while, for, break [N], ternary, **, print) / CPython WASI',
        'https://github.com/evilstivie/8L_Lang',
        [
            (_8L_CTRL_1, '55\n'),
            (_8L_CTRL_2, 'sum 30 100\n'),
            (_8L_CTRL_3, '2 8\n'),
            (_8L_CTRL_4, 'neg\nzero\npos\n0 true 5\n'),
        ],
        [
            'func main() : int { print(missing); return 0; }\n',
            'func main() : int { int x = 1 / 0; return 0; }\n',
            'func main() : int { int a[2]; a[5] = 1; return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89026a.py', k], tests, ref)

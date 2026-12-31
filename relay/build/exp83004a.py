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


def _escape_jspy_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c in ('\n', '\t'):
            out.append(c)
        elif o < 32 or o == 127:
            out.append('" + String.fromCharCode(' + str(o) + ') + "')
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


def emit_jsaucer(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('JSAUCER wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '<JSAUCER>\n'
        '@Remote\n'
        '<%\n'
        'public class Main {\n'
        '  public void JSAUCER-Main() {\n'
        '    JSaucer.Writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '  }\n'
        '}\n'
        '%>\n'
        '</JSAUCER>\n'
    )
    return _make_source(raw, prog, 'jsaucer83004')


def emit_jspython(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('JSPython wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_jspy_double(left) + D + _escape_jspy_double(right) + '")\n'
    return _make_source(raw, prog, 'jspython83004')


wrap = {
    'jsaucer83004': emit_jsaucer,
    'jspython83004': emit_jspython,
}


# --- Positive controls & negative checks ---

_JSAUCER_CTRL_1 = """\
<JSAUCER>
@Remote
<%
public class Employee {
   private int id;
   private String first_name;
   private String last_name;
   private int salary;

   public Employee() {}

   public Employee(String fname, String lname, int salary) {
      <IS>.first_name = fname;
      <IS>.last_name = lname;
      <IS>.salary = salary;
   }

   public int getId() {
      return id;
   }

   public void <S>Id(int id) {
      <IS>.id = id;
   }

   public String getFirstName() {
      return first_name;
   }

   public void <S>FirstName(String fname) {
      <IS>.first_name = fname;
   }

   public String getLastName() {
      return last_name;
   }

   public void <S>lastName(String lname) {
      <IS>.last_name = lname;
   }

   public int getSalary() {
      return salary;
   }

   public void <S>Salary(int salary) {
      <IS>.salary = salary;
   }
}

public class IbatisResult<M> {
   public void JSAUCER-Main( ) {
      <! Instantiate Employee via <NEW> and update fields with <S> setters !>
      int id = 1;
      Employee e = <NEW> Employee("Ada", "Lovelace", 1000);
      e.<S>Id(id);
      e.<S>Salary(2500);
      JSaucer.Writeln("ID:" + e.getId() + " " + e.getFirstName() + " " + e.getLastName() + " $" + e.getSalary());
   }
}
%>
</JSAUCER>
"""

_JSAUCER_CTRL_2 = """\
<JSAUCER>
@Remote
<%
public class Accumulator {
   private int total;

   public Accumulator(int seed) {
      <IS>.total = seed;
   }

   public void add(int n) {
      <IS>.total = <IS>.total + n;
   }

   public int getTotal() {
      return total;
   }
}

public class Runner {
   public int fact(int n) {
      if (n <= 1) {
         return 1;
      }
      return n * fact(n - 1);
   }

   public void JSAUCER-Main() {
      Accumulator acc = <NEW> Accumulator(10);
      for (int i = 1; i <= 4; i++) {
         acc.add(i);
      }
      JSaucer.Writeln("acc=" + acc.getTotal() + " fact=" + fact(5));
   }
}
%>
</JSAUCER>
"""

_JSAUCER_CTRL_3 = """\
<JSAUCER>
<! Multi-block JSAUCER program with gcd and while loop !>
<%
public class MathBox {
   public int gcd(int a, int b) {
      while (b != 0) {
         int r = a % b;
         a = b;
         b = r;
      }
      return a;
   }
}
%>
<%
public class App {
   public void JSAUCER-Main() {
      MathBox m = <NEW> MathBox();
      int g = m.gcd(84, 36);
      boolean ok = (g == 12) && !(g < 10);
      if (ok) {
         JSaucer.Writeln("gcd=" + g + " ok=" + ok);
      } else {
         JSaucer.Writeln("fail");
      }
   }
}
%>
</JSAUCER>
"""

_JSAUCER_CTRL_4 = """\
<JSAUCER>
@Remote
<%
public class FibMain {
   public int fib(int n) {
      if (n <= 1) {
         return n;
      } else {
         return fib(n - 1) + fib(n - 2);
      }
   }

   public void JSAUCER-Main() {
      String out = "";
      int k = 5;
      while (k <= 8) {
         out = out + fib(k);
         if (k < 8) {
            out = out + ",";
         }
         k++;
      }
      JSaucer.Writeln(out);
   }
}
%>
</JSAUCER>
"""

_JSPY_CTRL_1 = """\
\"\"\"Hoisted def, arrow functions (single and multi-line), and object literals\"\"\"
arr = [4, 9, 16]
roots = arr.map(sqrt).join(",")

def sqrt(a):
  return Math.sqrt(a)

data = [{ name: "pen", price: 3, qty: 2 }, { name: "pad", price: 4, qty: 3 }]
rows = data.map(r =>
  total = r.price * r.qty
  tag = "item"
  return { name: r.name, total: total, [tag]: r.qty }
)
filtered = rows.filter(r => r.total > 6).map(r => r.name + ":" + r.total).join(";")
print(roots, "|", filtered)
"""

_JSPY_CTRL_2 = """\
# Strict JS equality, boolean/null synonyms, ?. chaining, and scope isolation
user = { name: "Ann", roles: ["admin"], addr: null }
city = user?.addr?.city or "N/A"
strict_eq = 1 == "1"
strict_neq = 1 <> "1"
has_admin = "admin" in user.roles

counter = 0
state = { counter: 0 }
def inc():
  counter = counter + 1
  state.counter += 1

inc()
inc()
print(city, strict_eq, strict_neq, has_admin, counter, state.counter)
"""

_JSPY_CTRL_3 = """\
# try / except / else / finally, raise, and re-raise
log = []
def check(x):
  if x == null:
    raise ValueError("missing")
  return x * 2

for v in [5, null]:
  try:
    res = check(v)
  except ValueError as err:
    log.push(err.name + ":" + err.message)
  else:
    log.push("ok:" + res)
  finally:
    log.push("done")

try:
  try:
    raise Error("inner")
  except Error err:
    log.push("caught:" + err.message)
    raise
except Error outer:
  log.push("outer:" + outer.message)

print(log.join("|"))
"""

_JSPY_CTRL_4 = """\
# Hoisted recursion, while/break/continue, floor div, pow, and Object/JSON helpers
print("fib6=" + fib(6))

def fib(n):
  if n <= 1:
    return n
  return fib(n - 1) + fib(n - 2)

acc = 0
i = 0
while i < 8:
  i += 1
  if i % 2 == 0:
    continue
  if i > 6:
    break
  acc += i

cfg = { a: 1, b: 2 }
deleteProperty(cfg, "a")
print(acc, 7 // 2, 2 ** 5, JSON.stringify(Object.keys(cfg)), isNull(null), isString("hi"))
"""


SPECS = {
    'jsaucer83004': (
        'JSAUCER',
        'JSAUCER OOP server/mobile language (<JSAUCER>, @Remote, <% ... %>, <! ... !>, <NEW>, <IS>, <S> setters, JSAUCER-Main, JSaucer.Writeln) / CPython WASI',
        'https://github.com/wilmix2/JSAUCER',
        [
            (_JSAUCER_CTRL_1, 'ID:1 Ada Lovelace $2500\n'),
            (_JSAUCER_CTRL_2, 'acc=20 fact=120\n'),
            (_JSAUCER_CTRL_3, 'gcd=12 ok=true\n'),
            (_JSAUCER_CTRL_4, '5,8,13,21\n'),
        ],
        [
            '<JSAUCER>\n<%\npublic class Secret { private int x = 7; }\npublic class Main { public void JSAUCER-Main() { Secret s = <NEW> Secret(); JSaucer.Writeln(s.x); } }\n%>\n</JSAUCER>\n',
            'public class Main { public void JSAUCER-Main() { JSaucer.Writeln("missing envelope"); } }\n',
            '<JSAUCER>\n<%\npublic class Main { public void JSAUCER-Main() { JSaucer.Writeln(unknown_var); } }\n%>\n</JSAUCER>\n',
        ],
    ),
    'jspython83004': (
        'jspython',
        'JSPython Python-like scripting language over JS semantics (hoisted def, => arrows, ?. chaining, strict ===, try/except/finally, print) / CPython WASI',
        'https://github.com/jspython-dev/jspython',
        [
            (_JSPY_CTRL_1, '2,3,4 | pad:12\n'),
            (_JSPY_CTRL_2, 'N/A false true true 0 2\n'),
            (_JSPY_CTRL_3, 'ok:10|done|ValueError:missing|done|caught:inner|outer:inner\n'),
            (_JSPY_CTRL_4, 'fib6=8\n9 3 32 ["b"] true true\n'),
        ],
        [
            'print(not true)\n',
            'print(undefined_symbol)\n',
            'raise ValueError("unhandled")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83004a.py', k], tests, ref)

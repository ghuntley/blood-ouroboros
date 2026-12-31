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


def emit_educode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('educode wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'program Relay\n'
        '  method main()\n'
        '    robot.say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '  end method\n'
        'end program\n'
    )
    return _make_source(raw, prog, 'educode82031')


def emit_lynxer(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lynxer wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lynxer82031')


def emit_lucode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lucode wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'lucode82031')


def emit_cou(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cou wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "say '" + _escape_py_str(left) + D + _escape_py_str(right) + "';\n"
    return _make_source(raw, prog, 'cou82031')


def emit_jera(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jera82031')


wrap = {
    'educode82031': emit_educode,
    'lynxer82031': emit_lynxer,
    'lucode82031': emit_lucode,
    'cou82031': emit_cou,
    'jera82031': emit_jera,
}


# --- Positive controls ---

_EDUCODE_CTRL_1 = """\
using Math

program SheepHunt
  method main()
    foreach Entity nearby in robot.getNearbyEntities()
      if nearby.toString() equals "Sheep" then
        kill(nearby)
        break
      end if
    end foreach
  end method

  method kill(Entity target)
    repeat while target.getHealth() greater than 0
      number distance = round(robot.getDistanceTo(target))
      if robot.getDistanceTo(target) greater than 2 then
        robot.say(target + " is " + distance + " away!")
        robot.walkTo(target.getCoordinates())
      else
        robot.attack(target)
        robot.say("Sheep has " + target.getHealth() + " health!")
      end if
      wait(500)
    end repeat
    robot.say(target + " is now dead!")
  end method
end program
"""

_EDUCODE_CTRL_2 = """\
program Factorial
  method main()
    number res = fact(5)
    robot.say("5! = " + res)
  end method

  method fact(number n)
    if n <= 1 then
      return 1
    else
      return n * fact(n - 1)
    end if
  end method
end program
"""

_EDUCODE_CTRL_3 = """\
program CoordsLoop
  method main()
    coordinates pos = robot.getCoordinates() + (1, 2, 3)
    robot.walkTo(pos)
    robot.say(robot.getCoordinates().toString())
    foreach number item in [10, 20, 30, 40]
      if item == 20 then
        continue
      end if
      robot.say(item)
      if item == 30 then
        break
      end if
    end foreach
  end method
end program
"""

_LYNXER_CTRL_1 = """\
fn setup(){
    importAs("math", "m");
    const str LANG = "Lynxer";
}

fn greet(str name){
    println("Hello, ", name, "!");
}

fn main(){
    int x = 10;
    float pi = 3.14;
    bool ok = true;
    x += 5;
    if(x > 10 && ok){
        greet(LANG);
    }
    for(int i = 0; i < 3; i = i + 1){
        println(i);
    }
    println(m.sqrt(144), " ", pi);
}
"""

_LYNXER_CTRL_2 = """\
fn fib(int n) -> int {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() {
    int k = 0;
    while (k < 6) {
        k += 1;
        if (k == 2) {
            continue;
        }
        if (k == 5) {
            break;
        }
        println(k, ":", fib(k));
    }
}
"""

_LYNXER_CTRL_3 = """\
fn main() {
    list xs = [10, 20];
    xs.push(30);
    println(xs.len(), ":", xs[2]);
    try {
        raise("caught");
    } catch (err) {
        println("err=", err);
    }
}
"""

_LUCODE_CTRL_1 = """\
has_key = false
is_owner = true

rule can_enter = has_key and is_owner

when can_enter
    print "Door opened"

print "Before: " + can_enter
why can_enter
has_key = true
print "After: " + can_enter
why can_enter
"""

_LUCODE_CTRL_2 = """\
rule tier = "vip"
rule tier = "guest"

scores = list 30, 5, 100
add 12 to scores
insert 50 at 2 in scores
remove item 1 from scores
print scores.sorted
print scores.reversed
sort scores descending
print "count=" + scores.count + " first=" + scores.first + " last=" + scores.last

total = 0
repeat 3 times
    total = total + 2
print total
"""

_LUCODE_CTRL_3 = """\
to fact n
    if n <= 1
        give 1
    give n * fact (n - 1)

person = name: "Sam", age: 30
set age of person to 31
print person.name + ":" + (age of person) + ":" + (fact 5)
print replace "a" with "o" in "banana"
print (join (split "red,green,blue" by ",") with " + ")
print (2 ^ 3 ^ 2) + ":" + (-2 ^ 2) + ":" + (sum of (list 3, 9, 4))
"""

_COU_CTRL_1 = """\
proc factorial: num(curr: num) {
    if (curr <= 1) {
        return 1;
    }
    return curr * factorial(curr - 1);
}

proc cool_proc_1: str() {
    s1: str = 'hello';
    proc cool_proc_2: str() {
        s2: str = s1 + ' whattap ';
        proc cool_proc_3: str() {
            return '?';
        }
        return s2 + cool_proc_3();
    }
    s1 = cool_proc_2();
    return s1;
}

say cool_proc_1();
say factorial(5);
"""

_COU_CTRL_2 = """\
i: num = 1;
if (i == 0) {
    say 'zero';
} elif (i == 1) {
    say 'one';
} else {
    say 'other';
}

say 7 / 2;
say 7 %/ 2;
say 'val=' + true + ':' + nothing;

as (int: j = 0; j < 3; j = j + 1) {
    say j;
}
"""

_COU_CTRL_3 = """\
xs: arr = arr[3];
xs[0] = 10;
xs[2] = 'ok';
say xs;

ok: bool = (5 > 2) && !(false || false);
say ok;
"""

_JERA_CTRL_1 = """\
// Print 1 to 5, then the sum
define title = "Counting";
println(title);

let i = 1;
let sum = 0;
while (i <= 5) {
  println(i);
  sum += i;
  i++;
}

if (sum == 15) {
  println("sum is 15");
} else {
  println("wrong sum");
}

exit(sum);
println("unreachable");
"""

_JERA_CTRL_2 = """\
/* Nested scopes and for-loop */
let x = 10;
{
  let x = 99;
  print("inner=");
  println(x);
}
print("outer=");
println(x);

let acc = 1;
for (let k = 1; k <= 4; ++k) {
  acc *= k;
}
println(acc);
"""

_JERA_CTRL_3 = """\
const base = 100;
let v = base;
v -= 25;
v /= 3;
if (v == 25 && !(v < 10)) {
  println("ok:", v);
} else {
  println("bad");
}
"""


SPECS = {
    'educode82031': (
        'educode',
        'EduCode Minecraft OOP language (using/program/method/repeat while/foreach/if-then-else/equals/greater than/robot.say) / CPython WASI',
        'https://github.com/bruunand/educode',
        [
            (_EDUCODE_CTRL_1, 'Sheep is 5 away!\nSheep has 5 health!\nSheep has 0 health!\nSheep is now dead!\n'),
            (_EDUCODE_CTRL_2, '5! = 120\n'),
            (_EDUCODE_CTRL_3, '(1, 2, 3)\n10\n30\n'),
        ],
        [
            'program NoMain\n  method helper()\n    robot.say("hi")\n  end method\nend program\n',
            'program BadBreak\n  method main()\n    break\n  end method\nend program\n',
        ],
    ),
    'lynxer82031': (
        'Lynxer',
        'Lynxer C-style statically-typed language (fn setup/main, const/typed vars, importAs, for/while/try-catch, println) / CPython WASI',
        'https://github.com/andy64lol/Lynxer',
        [
            (_LYNXER_CTRL_1, 'Hello, Lynxer!\n0\n1\n2\n12 3.14\n'),
            (_LYNXER_CTRL_2, '1:1\n3:2\n4:3\n'),
            (_LYNXER_CTRL_3, '3:30\nerr=caught\n'),
        ],
        [
            'fn main() {\n    const int X = 5;\n    X = 6;\n}\n',
            'fn main() {\n    int x = "not an int";\n}\n',
        ],
    ),
    'lucode82031': (
        'Lucode',
        'Lucode reactive language (rule live formulas, when reactions, why explanations, to/give commands, lists/records) / CPython WASI',
        'https://github.com/somore100/Lucode',
        [
            (
                _LUCODE_CTRL_1,
                'Before: false\ncan_enter is false, because has_key is false\n'
                'Door opened\nAfter: true\ncan_enter is true, because has_key is true, and is_owner is true\n',
            ),
            (
                _LUCODE_CTRL_2,
                'list 5, 12, 50, 100\nlist 12, 100, 5, 50\ncount=4 first=100 last=5\n6\n',
            ),
            (
                _LUCODE_CTRL_3,
                'Sam:31:120\nbonono\nred + green + blue\n512:-4:16\n',
            ),
        ],
        [
            'rule a = b\nrule b = a\nprint a\n',
            'rule x = 10\nx = 20\n',
        ],
    ),
    'cou82031': (
        'cou',
        'Cou statically-typed imperative language (num/bool/str/nil/arr, proc/nested proc, declaration-order scope, as loops, say) / CPython WASI',
        'https://github.com/malcolmramirez/cou',
        [
            (_COU_CTRL_1, 'hello whattap ?\n120\n'),
            (_COU_CTRL_2, 'one\n3.5\n3\nval=true:nothing\n0\n1\n2\n'),
            (_COU_CTRL_3, '[10, nothing, ok]\ntrue\n'),
        ],
        [
            'say "double quotes forbidden";\n',
            "proc p1: nil() {\n    p2();\n}\nproc p2: nil() {\n    say 'ok';\n}\np1();\n",
            "x: num = 'wrong';\n",
        ],
    ),
    'jera82031': (
        'jera-compiler',
        'JeraScript compiled language (define/let/const, 64-bit uint ops, ++/--, if/while/for, nested scopes, exit, print/println) / CPython WASI',
        'https://github.com/add-le/jera-compiler',
        [
            (_JERA_CTRL_1, 'Counting\n1\n2\n3\n4\n5\nsum is 15\n'),
            (_JERA_CTRL_2, 'inner=99\nouter=10\n24\n'),
            (_JERA_CTRL_3, 'ok:25\n'),
        ],
        [
            'const x = 1;\nx = 2;\n',
            'println(missing_var);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82031a.py', k], tests, ref)

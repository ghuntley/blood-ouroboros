D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _escape_c_str(s):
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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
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
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_novus(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'import "std.ns"\n'
        'act main()\n'
        '  out = consoleOpen(ConsoleKind.StdOut);\n'
        f'  out.write("{_escape_c_str(left)}");\n'
        f'  out.write("{D}");\n'
        f'  out.write("{_escape_c_str(right)}")\n'
        'main()\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_crema(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'extern void putstr(string s)\n'
        'def int main(){\n'
        f'  putstr("{_escape_c_str(left)}")\n'
        f'  putstr("{D}")\n'
        f'  putstr("{_escape_c_str(right)}")\n'
        '  return 0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_magic(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = f'print "{_escape_c_str(left)}{D}{_escape_c_str(right[:-1])}"\n'
    else:
        prog = f'write "{_escape_c_str(left)}{D}{_escape_c_str(right)}"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'novus77053': ['Novus', 'Statically typed pure-functional + action language (fun/act/struct/union/enum/fork/lambda) / CPython WASI'],
    'crema77053': ['Crema', 'Sub-Turing-complete C-like LLVM front-end (def/foreach/extern/struct/eq/neq/lt/le/gt/ge) / CPython WASI'],
    'magic77053': ['Magic', 'Concurrent spirit/spell-summoning prefix language (conjure/enchant/summon/unsummon/skip/return) / CPython WASI'],
}

wrap = {
    'novus77053': emit_novus,
    'crema77053': emit_crema,
    'magic77053': emit_magic,
}

tests = {
    'novus77053': [
        (
            'fun square(int x) x * x\n'
            'fun cube(int x) sqr = x * x; sqr * x\n'
            'fun fizzbuzz(int i)\n'
            '  fizz = i % 3 == 0;\n'
            '  buzz = i % 5 == 0;\n'
            '  if fizz && buzz -> "FizzBuzz"\n'
            '  if fizz -> "Fizz"\n'
            '  if buzz -> "Buzz"\n'
            '  else -> string(i)\n'
            'act main()\n'
            '  print(cube(3));\n'
            '  print(fizzbuzz(15));\n'
            '  print(fizzbuzz(7))\n'
            'main()\n',
            '27\nFizzBuzz\n7\n',
        ),
        (
            'struct Pair = int first, int second\n'
            'fun +(Pair a, Pair b) Pair(a.first + b.first, a.second + b.second)\n'
            'fun [](Pair p, int i) i == 0 ? p.first : p.second\n'
            'union IntOrBool = int, bool\n'
            'fun getNum(IntOrBool ib)\n'
            '  if ib as int i -> i\n'
            '  if ib as bool b -> b ? 1 : 0\n'
            'enum WeekDay = Monday : 1, Tuesday : 2, Wednesday : 3, Thursday, Friday, Saturday, Sunday\n'
            'act main()\n'
            '  p = Pair(3, 4) + Pair(10, 20);\n'
            '  print(p[0] + p[1]);\n'
            '  print(getNum(true) + getNum(41));\n'
            '  print(WeekDay.Sunday == WeekDay.Sunday)\n'
            'main()\n',
            '37\n42\ntrue\n',
        ),
        (
            'fun isEven(int x) (x % 2) == 0\n'
            'fun square(int x) x * x\n'
            'fun makeAdder(int y) lambda (int x) x + y\n'
            'fun fib(int n) n <= 1 ? n : fib(n - 1) + fib(n - 2)\n'
            'act main()\n'
            '  a = fork fib(8);\n'
            '  b = fork fib(9);\n'
            '  add5 = makeAdder(5);\n'
            '  xs = rangeList(0, 6).filter(isEven).map(square);\n'
            '  print(a.get() + b.get());\n'
            '  print(add5(xs[2]))\n'
            'main()\n',
            '55\n21\n',
        ),
    ],
    'crema77053': [
        (
            'extern int printf(string fmt, ...)\n'
            'def int binarySearch(int values[], int searchTarget){\n'
            '  int upperBound = list_length(values) - 1 # Upper index\n'
            '  int lowerBound = 0 # Lower index\n'
            '  int delta = list_length(values)\n'
            '  int middleValueIndex = 0\n'
            '  int middleValue = 0\n'
            '  int foundIndex = -1\n'
            '  foreach(values as value){\n'
            '    if(lowerBound <= upperBound){\n'
            '      middleValueIndex = ((upperBound + lowerBound) / 2)\n'
            '      middleValue = values[middleValueIndex]\n'
            '      if(middleValue == searchTarget){\n'
            '        foundIndex = middleValueIndex\n'
            '        break\n'
            '      }\n'
            '      if(middleValue >= searchTarget){\n'
            '        upperBound = middleValueIndex - 1\n'
            '      }else{\n'
            '        lowerBound = middleValueIndex + 1\n'
            '      }\n'
            '      delta = upperBound - lowerBound\n'
            '    }\n'
            '  }\n'
            '  return foundIndex\n'
            '}\n'
            'def int main(){\n'
            '  int nums[] = [2, 5, 9, 14, 21, 33]\n'
            '  printf("%d:%d\\n", binarySearch(nums, 21), binarySearch(nums, 10))\n'
            '  return 0\n'
            '}\n',
            '4:-1\n',
        ),
        (
            'extern int printf(string fmt, ...)\n'
            'def int main(){\n'
            '  int a = 7\n'
            '  int b = 12\n'
            '  bool ok = (a lt b) && (b ge 12) && (a neq b) && (a eq 7)\n'
            '  if(ok && (b gt a) && (a le 7)){\n'
            '    printf("PASS:%d\\n", a + b)\n'
            '  }else{\n'
            '    printf("FAIL\\n")\n'
            '  }\n'
            '  return 0\n'
            '}\n',
            'PASS:19\n',
        ),
        (
            'extern int putchar(int c)\n'
            'struct Box {\n'
            '  int code\n'
            '  int delta\n'
            '}\n'
            'def int main(){\n'
            '  Box bx = Box(65, 2)\n'
            '  int steps[] = [0, 1, 2, 3]\n'
            '  foreach(steps as s){\n'
            '    putchar(bx.code + s * bx.delta)\n'
            '  }\n'
            '  putchar(10)\n'
            '  return 0\n'
            '}\n',
            'ACEG\n',
        ),
    ],
    'magic77053': [
        (
            'bind self fib conjure empty\n'
            'enchant fib if (= n 0) unsummon self with a\n'
            'enchant fib set t b\n'
            'enchant fib set b + a b\n'
            'enchant fib set a t\n'
            'enchant fib set n - n 1\n'
            'bind self result summon fib with a 0 and b 1 and n 10\n'
            'print (return result)\n',
            '55\n',
        ),
        (
            'bindself fizzbuzz conjure empty\n'
            'enchant fizzbuzz if (> n 15) unsummon self\n'
            'enchant fizzbuzz if (= (% n 15) 0) and (print "FizzBuzz") (skip 3)\n'
            'enchant fizzbuzz if (= (% n 5) 0) and (print "Buzz") (skip 2)\n'
            'enchant fizzbuzz if (= (% n 3) 0) and (print "Fizz") (skip 1)\n'
            'enchant fizzbuzz print n\n'
            'enchant fizzbuzz set n + n 1\n'
            'summon fizzbuzz with n 1\n',
            '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
        ),
        (
            'bind self countdown conjure empty\n'
            'enchant countdown if (= n 0) unsummon self with acc\n'
            'enchant countdown set acc + acc n\n'
            'enchant countdown set n - n 1\n'
            'bind self s1 summon countdown with n 4 and acc 0\n'
            'bind self s2 summon countdown with n 5 and acc 0\n'
            'print + (return s1) (return s2)\n',
            '25\n',
        ),
    ],
}

bad = {
    'novus77053': 'fun badPure(int x) print(x); x + 1\nact main() badPure(3)\nmain()\n',
    'crema77053': 'def int main(){\n  int x = 0\n  while(x < 3){ x = x + 1 }\n  return x\n}\n',
    'magic77053': 'bind self x 1\nprint (return x)\n',
}

REFS = {
    'novus77053': 'github.com/BastianBlokland/novus',
    'crema77053': 'github.com/ainfosec/crema',
    'magic77053': 'esolangs.org/wiki/Magic',
}


def register(reg):
    for k in ('novus77053', 'crema77053', 'magic77053'):
        reg(
            k,
            'python',
            ['-B', '/tools/exp77053a.py', k],
            tests[k],
            REFS[k],
        )

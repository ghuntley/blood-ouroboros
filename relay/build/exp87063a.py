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


def emit_sicpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'sicpy87063')


def emit_ds(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'FUNCTION main(){\n'
        "  print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
        '}\n'
    )
    return _make_source(raw, prog, 'ds87063')


def emit_kyten(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kyten putln wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '@format "sh.io";\n'
        'putln "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    )
    return _make_source(raw, prog, 'kyten87063')


wrap = {
    'sicpy87063': emit_sicpy,
    'ds87063': emit_ds,
    'kyten87063': emit_kyten,
}


# --- Positive controls & negative checks ---

_SICPY_CTRL_1 = """\
# For loop, if/elif/else, and implicit string concatenation
for (i = 0; i < 5; i = i + 1) {
    if (i == 0) {
        print("i = 0\\n");
    }
    elif (i == 1) {
        print("i = 1\\n");
    }
    elif (i == 2) {
        print("i = 2\\n");
    }
    else {
        print("i = else\\n");
    }
}
"""

_SICPY_CTRL_2 = """\
# Local vs global scoping with global keyword
value = 10;
function func() {
    global value;
    value = 20;
}
function func2() {
    value = 30;
    print("value.." + value + "\\n");
}
func();
func2();
print("value.." + value + "\\n");
"""

_SICPY_CTRL_3 = """\
# Recursion, while loop, break/continue, boolean/null/double coercion
function fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

acc = 0;
k = 0;
while (k < 8) {
    k = k + 1;
    if (k == 3) {
        continue;
    }
    if (k == 6) {
        break;
    }
    acc = acc + k;
}

x = null;
ok = (x == null) && !(false || (2 > 3));
print("fact=" + fact(5) + " acc=" + acc + " ok=" + ok + " mod=" + (10.0 % 8.0) + "\\n");
"""

_SICPY_CTRL_4 = """\
# Short-circuit logical operators and nested calls
touched = false;
function touch() {
    global touched;
    touched = true;
    return true;
}

a = false && touch();
b = true || touch();
print("a=" + a + " b=" + b + " touched=" + touched + "\\n");
"""

_DS_CTRL_1 = """\
FUNCTION helper(x){
  return x * 2 + 1
}

FUNCTION main(){
  num = 3
  fn_ref = helper
  res = fn_ref(num)
  print('res=' + str(res) + ' adult=' + ((res >= 7) ? 'yes' : 'no') + '\\n')
}
"""

_DS_CTRL_2 = """\
FUNCTION main(){
  STACK st
  st.push(10)
  st.push(20)
  st.push(30)
  st.print()
  topv = st.top()
  popv = st.pop()
  print('top=' + str(topv) + ' pop=' + str(popv) + ' sz=' + str(st.size()) + ' empty=' + str(st.isEmpty()) + '\\n')

  QUEUE q
  q.offer('a')
  q.offer('b')
  q.offer('c')
  q.print()
  print('peek=' + q.peek() + ' poll=' + q.poll() + ' sz=' + str(q.size()) + '\\n')
}
"""

_DS_CTRL_3 = """\
FUNCTION main(){
  LIST lst
  lst.add(10)
  lst.add(20)
  lst.add(30)
  lst.set(1, 25)
  lst.remove(0)
  lst.print()
  print('get0=' + str(lst.get(0)) + '\\n')

  SET s
  s.add(1)
  s.add(2)
  s.add(1)
  s.remove(2)
  s.print()
  print('has1=' + str(s.contains(1)) + ' has2=' + str(s.contains(2)) + '\\n')

  MAP m
  m.put('k1', 42)
  m.put('k2', 99)
  m.remove('k1')
  m.print()
  print('k2=' + str(m.get('k2')) + '\\n')
}
"""

_DS_CTRL_4 = """\
FUNCTION main(){
  acc = 0
  for(i = 0; i < 10; i+=2){
    acc += i
  }
  w = 3
  prod = 1
  while(w > 0){
    prod *= w
    w--
  }
  bits = (6 & 3) | (5 ^ 1)
  f = float('2.5')
  n = int(f)
  print('acc=' + str(acc) + ' prod=' + str(prod) + ' bits=' + str(bits) + ' n=' + str(n) + '\\n')
}
"""

_KYTEN_CTRL_1 = """\
@format "sh.io";
-# Single-line comment with required semicolon;
###
Multi-line comment
###
?static name = "Bob";
putln "Hello "/name;
set count::<@Integer> = 12;
set ratio::<@Float> = 2.5;
set ch::<@Char> = "W";
count = count + 8;
putln "count="/count%" ch="%ch%" ratio="..ratio;
"""

_KYTEN_CTRL_2 = """\
@format "sh.io";
func fact(n):{
  if (n <= 1):{
    return 1;
  }elseif (n == 2):{
    return 2;
  }else{
    return n * fact(n - 1);
  end};
end};

running = false;
if (!running && (fact(5) == 120)):{
  putln "fact5="/fact(5);
end};
"""

_KYTEN_CTRL_3 = """\
@format "sh.io";
set arr::<@Array> = {"First", "Second", "Third"};
acc = "";
for (i in pairs(arr)):{
  acc = acc/i/":"%arr[i]%" ";
end};
putln acc;

k = 1;
sum = 0;
while (k <= 4):{
  sum = sum + k;
  k = k + 1;
end};
putln "sum="/sum;
"""

_KYTEN_CTRL_4 = """\
@format "sh.io";
s = "Hello Kyten";
putln s:toLower()%" | "%s:toUpper()%" | idx="%s:findFirst("Kyten");
t = table.split("a,b,c", ",");
putln "pos="%table.position(t, "b")%" has="%table.search(t, "c")%" type="%type(t);
"""


SPECS = {
    'sicpy87063': (
        'Sicpy',
        'Sicpy typeless C/Python-hybrid language (# comments, dynamic types, global, function/return, if/elif/else, while/for, break/continue, print) / CPython WASI',
        'https://github.com/yewentao256/Sicpy',
        [
            (_SICPY_CTRL_1, 'i = 0\ni = 1\ni = 2\ni = else\ni = else\n'),
            (_SICPY_CTRL_2, 'value..30\nvalue..20\n'),
            (_SICPY_CTRL_3, 'fact=120 acc=12 ok=true mod=2.0\n'),
            (_SICPY_CTRL_4, 'a=false b=true touched=false\n'),
        ],
        [
            'print("unterminated\n',
            'gtestfunc();\n',
            'print(10.0 % 8.0)aas\n',
            'if (true) { print("no close");\n',
        ],
    ),
    'ds87063': (
        'Data-Structures-Programming-Language',
        'Data Structures (DS) language (FUNCTION main()/{}, STACK/QUEUE/LIST/SET/MAP with methods, first-class functions, int/float/str casts, ternary ? :, if/else, for/while, print) / CPython WASI',
        'https://github.com/dariomtz/Data-Structures-Programming-Language',
        [
            (_DS_CTRL_1, 'res=7 adult=yes\n'),
            (_DS_CTRL_2, '[10, 20, 30]\ntop=30 pop=30 sz=2 empty=false\n[a, b, c]\npeek=a poll=a sz=2\n'),
            (_DS_CTRL_3, '(25, 30)\nget0=25\n{1}\nhas1=true has2=false\n[k2: 99]\nk2=99\n'),
            (_DS_CTRL_4, 'acc=20 prod=6 bits=6 n=2\n'),
        ],
        [
            "print('outside function')\n",
            "FUNCTION helper(){\n  print('no main')\n}\n",
            "FUNCTION main(){\n  print('unterminated)\n}\n",
            "FUNCTION main(){\n  STACK s\n  s.pop()\n}\n",
        ],
    ),
    'kyten87063': (
        'Kyten',
        'Kyten Lua-interpreted semicolon language (@format header, -#;/### comments, ?static/set::<@Type> vars, tables, func/return, if/elseif/else, while/for-in-pairs, putln) / CPython WASI',
        'https://github.com/Healing-A-dev/Kyten',
        [
            (_KYTEN_CTRL_1, 'Hello Bob\ncount=20 ch=W ratio=2.5\n'),
            (_KYTEN_CTRL_2, 'fact5=120\n'),
            (_KYTEN_CTRL_3, '1:First 2:Second 3:Third \nsum=10\n'),
            (_KYTEN_CTRL_4, 'hello kyten | HELLO KYTEN | idx=7\npos=2 has=true type=table\n'),
        ],
        [
            'putln "missing format";\n',
            '@format "sh.io";\nputln "missing semicolon"\n',
            '@format "sh.io";\nset n::<@Integer> = 5;\nn = "wrong_type";\n',
            '@format "sh.io";\n-# unterminated comment\nputln "hi";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87063a.py', k], tests, ref)

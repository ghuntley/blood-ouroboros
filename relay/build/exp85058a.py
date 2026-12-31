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


def _escape_nexora(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif ord(c) < 32 or ord(c) == 127:
            raise ValueError(f'Nexora string literal cannot escape control byte {ord(c):#x}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_tavu(s):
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


def emit_nexora(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nexora show wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'show "' + _escape_nexora(left) + D + _escape_nexora(right) + '"\n'
    return _make_source(raw, prog, 'nexora85058')


def emit_bandi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Bandi Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'ghar pe akeli hu\n'
        '  thats what she said "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'sabka katega\n'
    )
    return _make_source(raw, prog, 'bandi85058')


def emit_luna(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Luna print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'luna85058')


def emit_tavu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_tavu(left) + D + _escape_tavu(right) + '");\n'
    return _make_source(raw, prog, 'tavu85058')


wrap = {
    'nexora85058': emit_nexora,
    'bandi85058': emit_bandi,
    'luna85058': emit_luna,
    'tavu85058': emit_tavu,
}


# --- Positive controls & negative checks ---

_NEXORA_CTRL_1 = """\
// Squares and a chain of conditions from README
define square(n)
    give n ** 2
end

make total = 0
loop i from 1 to 5
    make total = total + square(i)
end
show "Sum of squares:", total

make score = 72
when score >= 90 then
    show "Grade A"
orwhen score >= 70 then
    show "Grade B"
otherwise
    show "Grade C"
end
"""

_NEXORA_CTRL_2 = """\
// Recursive factorial, precedence, and boolean logic
show factorial(5), 2 ** 3 ** 2, -2 ** 2

define factorial(n)
    when n <= 1 then
        give 1
    end
    give n * factorial(n - 1)
end

make ok = yes and not no
when ok or (10 / 2 == 5) then
    show "ok=" + ok, 7 / 2, 6 / 2
end
"""

_NEXORA_CTRL_3 = """\
// Repeat, negative-step loop, and while countdown
repeat 3 times
    show "hi"
end

make acc = 0
loop k from 10 to 2 step -3
    make acc = acc + k
end

make w = 4
while w > 0
    make acc = acc + w
    make w = w - 1
end
show "acc=" + acc
"""

_NEXORA_CTRL_4 = """\
// String concatenation and modulo arithmetic
make a = 17
make b = 5
show "q=" + (a / b) + ",r=" + (a % b)
"""


_BANDI_CTRL_1 = """\
This preamble is ignored
ghar pe akeli hu
  thats what she said "I Love You";
  meri wali hai a = 10;
  {
    meri wali hai b = 20;
    thats what she said a + b;
  }
  thats what she said 5, "ok", meri wali alag hai, meri bandi, mai;
sabka katega
Trailing text ignored too
"""

_BANDI_CTRL_2 = """\
ghar pe akeli hu
  meri wali hai a = 10;
  ya toh meri wali sahi (a < 20) {
    thats what she said "a is less than 20";
  } ya ye wali (a < 25) {
    thats what she said "a is less than 25";
  } ya fir ye wali {
    thats what she said "a is greater than or equal to 25";
  }
sabka katega
"""

_BANDI_CTRL_3 = """\
ghar pe akeli hu
  meri wali hai a = 0;
  wo degi jab bhi (a < 10) {
    a += 1;
    ya toh meri wali sahi (a == 5) {
      thats what she said "andar se", a;
      rukna mat;
    }
    ya toh meri wali sahi (a == 6) {
      break up;
    }
    thats what she said a;
  }
  thats what she said "done";
sabka katega
"""

_BANDI_CTRL_4 = """\
ghar pe akeli hu
  meri wali hai x = 3;
  x *= 4;
  x -= 2;
  ya toh meri wali sahi ((x == 10) && !mai) {
    thats what she said "val=" + x;
  }
sabka katega
"""


_LUNA_CTRL_1 = """\
# Recursive factorial and ternary operators
-> fact f(n){
  n <= 2 >>
  n !>
  n * fact(n - 1)
}
print(fact(4))
print(3 = 3 >> "equal" !> "not equal")
print(3 = 4 >> "equal" !> "not equal")
"""

_LUNA_CTRL_2 = """\
# Scopes, maps, lists, and switch
-> var_1 1
-> var_2 2
-> update_vars f(){
  -> var_1 99
  => var_2 99
}
update_vars()
print(var_1)
print(var_2)

-> result switch(3+4)`
  6: 'six',
  7: 'seven'
`
print(result)

-> my_map map`'key':'value'`
-> my_nested [1,[2,[3]]]
print(my_map\\key + ":" + my_nested\\(1)\\(1)\\(0))
"""

_LUNA_CTRL_3 = """\
# Loops, freeze, and polymorphism
loop('abc', item, idx){
  if (idx = 1) {
    continue
  }
  print(item + idx)
}
-> x 10
-> frozen <>print(x + 5)
-> x 20
frozen()
print(true + 1 + 1 + 'ue')
print('ab' * 2)
"""

_LUNA_CTRL_4 = """\
# Blueprints, units, and method binding
-> bug blueprint(
  "bug", void, map`
    'is_bug':true,
    'name':void
  `
)
-> silverfish blueprint(
  "silverfish", bug, map`
    'food':0,
    'eat_food':f(){=> food food + 1}
  `
)
-> bob silverfish(map`'name':'bob'`)
bob\\eat_food()
print(bob\\name + ":" + bob\\food + ":" + isinstance(bob, bug))
"""


_TAVU_CTRL_1 = """\
print("yay it works\\n" * 2);
println("Hello there, " + "General Kenobi");
"""

_TAVU_CTRL_2 = """\
foo = {
    println("inside block");
    "foo"
};
println(foo + "!");
"""

_TAVU_CTRL_3 = """\
emit = () {
    println("hello from fn");
    "ok"
};
res = emit();
print(res * 3);
"""

_TAVU_CTRL_4 = """\
x = (2 + 3) * 4;
msg = "hex" * (1 + 1);
println(msg);
"""


SPECS = {
    'nexora85058': (
        'Nexora',
        'Nexora LL(1) statically-checked imperative/functional language (make/show/when/orwhen/otherwise/repeat/loop/while/define/give) / CPython WASI',
        'https://github.com/davidhalim22/Nexora',
        [
            (_NEXORA_CTRL_1, 'Sum of squares: 55\nGrade B\n'),
            (_NEXORA_CTRL_2, '120 512 -4\nok=yes 3.5 3\n'),
            (_NEXORA_CTRL_3, 'hi\nhi\nhi\nacc=31\n'),
            (_NEXORA_CTRL_4, 'q=3.4,r=2\n'),
        ],
        [
            'show 1 + yes\n',
            'make x = 5\nmake x = "bad"\n',
            'show 1 < 2 < 3\n',
        ],
    ),
    'bandi85058': (
        'CustomTranspiler',
        'Bandi Lang imperative scripting language (ghar pe akeli hu/sabka katega/thats what she said/meri wali hai/ya toh meri wali sahi/wo degi jab bhi) / CPython WASI',
        'https://github.com/im4vk/CustomTranspiler',
        [
            (_BANDI_CTRL_1, 'I Love You\n30\n5 ok null true false\n'),
            (_BANDI_CTRL_2, 'a is less than 20\n'),
            (_BANDI_CTRL_3, '1\n2\n3\n4\nandar se 5\ndone\n'),
            (_BANDI_CTRL_4, 'val=10\n'),
        ],
        [
            'thats what she said "missing entrypoint";\n',
            'ghar pe akeli hu\n  thats what she said missing_var;\nsabka katega\n',
            'ghar pe akeli hu\n  break up;\nsabka katega\n',
        ],
    ),
    'luna85058': (
        'luna-programming-language',
        'Luna dynamic expression-oriented language (->/=>/if-else/>>!>/switch/loop/f/<>/map/blueprint/unit/\\) / CPython WASI',
        'https://github.com/smokie777/luna-programming-language',
        [
            (_LUNA_CTRL_1, '24\nequal\nnot equal\n'),
            (_LUNA_CTRL_2, '1\n99\nseven\nvalue:3\n'),
            (_LUNA_CTRL_3, 'a0\nc2\n25\n3ue\nabab\n'),
            (_LUNA_CTRL_4, 'bob:1:true\n'),
        ],
        [
            'print(unknown_var)\n',
            'return 1\n',
            'break\n',
        ],
    ),
    'tavu85058': (
        'tavu',
        'Tavu Java-hosted expression/block/function language (blocks {...}, () {...}, +/*, =, print/println) / CPython WASI',
        'https://github.com/bluelhf/tavu',
        [
            (_TAVU_CTRL_1, 'yay it works\nyay it works\nHello there, General Kenobi\n'),
            (_TAVU_CTRL_2, 'inside block\nfoo!\n'),
            (_TAVU_CTRL_3, 'hello from fn\nokokok'),
            (_TAVU_CTRL_4, 'hexhex\n'),
        ],
        [
            'println(123);\n',
            'f = () { "x" }; f(1);\n',
            'print("unterminated);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85058a.py', k], tests, ref)

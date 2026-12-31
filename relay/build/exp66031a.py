import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_noweb(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'@text "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'noweb66031'
    return s


def emit_mckeemanform(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'#emit "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'mckeemanform66031'
    return s


def emit_shrubbery(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'@emit "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'shrubbery66031'
    return s


def emit_turnstileplus(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'#lang turnstile+\n(display "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw; s.k = 'turnstileplus66031'
    return s


def emit_sugarj(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'sugarj66031'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'noweb66031': ['Noweb', 'Norman Ramsey literate programming web tangle language / Python'],
    'mckeemanform66031': ['McKeeman Form', 'Bill McKeeman indentation-based grammar notation & matcher / Python'],
    'shrubbery66031': ['Shrubbery Notation', 'Matthew Flatt Rhombus indentation-sensitive surface notation / Python'],
    'turnstileplus66031': ['turnstile-plus', 'Chang et al. macro-based dependent type-system DSL / Python'],
    'sugarj66031': ['sugarj', 'Erdweg et al. extensible syntactic-sugar rewrite language / Python'],
}

wrap = {
    'noweb66031': emit_noweb,
    'mckeemanform66031': emit_mckeemanform,
    'shrubbery66031': emit_shrubbery,
    'turnstileplus66031': emit_turnstileplus,
    'sugarj66031': emit_sugarj,
}

tests = {
    'noweb66031': [
        (
            '@ Literate Noweb root web\n'
            '<<*>>=\n'
            '<<setup>>\n'
            'main() {\n'
            '  <<body_stmt>>\n'
            '}\n'
            '@ Add first setup\n'
            '<<setup>>=\n'
            'int x = 1;\n'
            '@ Append second setup chunk\n'
            '<<setup>>=\n'
            'int y = 2;\n'
            '<<body_stmt>>=\n'
            'return x + y;\n',
            'int x = 1;\nint y = 2;\nmain() {\n  return x + y;\n}\n',
        ),
        (
            '<<*>>=\n'
            'printf("@<<noweb@>>=<<val>>");\n'
            '<<val>>=\n'
            '42\n',
            'printf("<<noweb>>=42");\n',
        ),
        (
            '<<only>>=\n'
            '  ok\n',
            '  ok\n',
        ),
        (
            emit_noweb('NW1\n"__INSERT_TABLE__"\\NW2\n').replace(D, 'a9X'),
            'NW1\n"a9X"\\NW2\n',
        ),
    ],
    'mckeemanform66031': [
        (
            '# Crockford McKeeman Form digits grammar\n'
            'number\n'
            '  onenine digits\n'
            '  digit\n'
            'digits\n'
            '  digit digits\n'
            '  digit\n'
            'onenine\n'
            "  '1' . '9'\n"
            'digit\n'
            "  '0' . '9'\n"
            '#parse number "420"\n',
            "(number (onenine '4') (digits (digit '2') (digits (digit '0'))))\n",
        ),
        (
            'safe\n'
            "  'a' . 'z' - 'q'\n"
            '#parse safe "k"\n',
            "(safe 'k')\n",
        ),
        (
            'opt\n'
            '  ""\n'
            "  '0041' . '0043'\n"
            '#parse opt ""\n',
            '(opt)\n',
        ),
        (
            emit_mckeemanform('MK1\n"__INSERT_TABLE__"\tMK2\n').replace(D, 'b8X'),
            'MK1\n"b8X"\tMK2\n',
        ),
    ],
    'shrubbery66031': [
        (
            '// Shrubbery function block\n'
            'fun f(x):\n'
            '  x + 1\n',
            '(group (id fun) (id f) (parens (group (id x))) (block (group (id x) (op +) (num 1))))\n',
        ),
        (
            'match n:\n'
            '| 0: "zero"\n'
            '| _: "many"\n',
            "(group (id match) (id n) (block (group (alts (alt (group (num 0) (block (group (str 'zero'))))) (alt (group (id _) (block (group (str 'many')))))))))\n",
        ),
        (
            '[1; 2; 3]\n',
            '(group (brackets (group (num 1)) (group (num 2)) (group (num 3))))\n',
        ),
        (
            emit_shrubbery('SH1\n"__INSERT_TABLE__"\\SH2\n').replace(D, 'c7X'),
            'SH1\n"c7X"\\SH2\n',
        ),
    ],
    'turnstileplus66031': [
        (
            '#lang turnstile+\n'
            '(define-typed-syntax (inc ?e)\n'
            '  ([⊢ ?e : Int]\n'
            '   --------\n'
            '   [⊢ (inc ?e) : Int])\n'
            '  (expand (+ ?e 1)))\n'
            '(typeof (inc 41))\n'
            '(eval (inc 41))\n',
            'Int\n42\n',
        ),
        (
            '(typeof (lam ([x : Int]) (+ x 5)))\n',
            '(-> Int Int)\n',
        ),
        (
            '(eval (app (lam ([x : Int]) (* x x)) 7))\n',
            '49\n',
        ),
        (
            emit_turnstileplus('TP1\n"__INSERT_TABLE__"\tTP2\n').replace(D, 'd6X'),
            'TP1\n"d6X"\tTP2\n',
        ),
    ],
    'sugarj66031': [
        (
            'sugar Pipe {\n'
            '  ?x |> ?f => ?f(?x);\n'
            '}\n'
            'let dbl = fn(v) => v * 2 in println(21 |> dbl);\n',
            '42\n',
        ),
        (
            'sugar Guard {\n'
            '  unless ?c do ?b => if ?c then 0 else ?b;\n'
            '}\n'
            'print(unless 3 > 5 do 99);\n',
            '99',
        ),
        (
            'let add = fn(a, b) => a + b in print(add(18, 25));\n',
            '43',
        ),
        (
            emit_sugarj('SJ1\n"__INSERT_TABLE__"\\SJ2\n').replace(D, 'e5X'),
            'SJ1\n"e5X"\\SJ2\n',
        ),
    ],
}

bad = {
    'noweb66031': '<<*>>=\n<<a>>\n<<a>>=\n<<*>>\n',  # circular chunk reference
    'mckeemanform66031': 'safe\n  \'a\' . \'z\' - \'q\'\n#parse safe "q"\n',  # excluded character 'q'
    'shrubbery66031': 'fun f(x:\n  1\n',  # mismatched delimiter (
    'turnstileplus66031': '(typeof (+ 1 true))',  # Int vs Bool type error
    'sugarj66031': 'print(unless 1 > 2 do 10);',  # unexpanded sugar without `sugar` rule
}

refs = {
    'noweb66031': 'pldb.io/concepts/noweb.html',
    'mckeemanform66031': 'pldb.io/concepts/mckeeman-form.html',
    'shrubbery66031': 'pldb.io/concepts/shrubbery.html',
    'turnstileplus66031': 'pldb.io/concepts/turnstile-plus.html',
    'sugarj66031': 'pldb.io/concepts/sugarj.html',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp66031a.py', k], tests[k], refs[k])

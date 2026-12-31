import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make(code, raw):
    s = Source(code)
    s.raw = raw
    return s


def _split_char(text, ch, lit_fn, char_fn):
    parts = []
    for idx, chunk in enumerate(text.split(ch)):
        if idx > 0:
            parts.append(char_fn(ord(ch)))
        if chunk:
            parts.append(lit_fn(chunk))
    return parts


def _split_chars(text, bad_chars, lit_fn, char_fn):
    parts = []
    buf = []
    for ch in text:
        if ch in bad_chars:
            if buf:
                parts.append(lit_fn(''.join(buf)))
                buf.clear()
            parts.append(char_fn(ord(ch)))
        else:
            buf.append(ch)
    if buf:
        parts.append(lit_fn(''.join(buf)))
    return parts


def wrap_ldpl(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: 'q' if n == 34 else ('crlf' if n == 10 else 'cr')
    items = _split_chars(left, '"\n\r', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_chars(right, '"\n\r', lit, ch))
    lines = ['DATA:', 'q is text', 'cr is text', 'PROCEDURE:', 'get ascii character 34 in q', 'get ascii character 13 in cr']
    for i in range(0, len(items), 64):
        lines.append('display ' + ' '.join(items[i:i + 64]))
    return _make('\n'.join(lines) + '\n', raw)


def wrap_pstar(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'chr({n})'
    items = _split_char(left, '"', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('SCENE main {\n  echo ' + ', '.join(items) + ';\n}\n', raw)


def wrap_scar(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'chr({n})'
    items = _split_chars(left, '"\n\r', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_chars(right, '"\n\r', lit, ch))
    lines = []
    for i in range(0, len(items), 64):
        lines.append('print ' + ', '.join(items[i:i + 64]))
    return _make('\n'.join(lines) + '\n', raw)


def wrap_jill(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: f'Output::printString("{s}")'
    ch = lambda n: f'Output::printChar({n})'
    items = _split_char(left, '"', lit, ch)
    items.append(f'Output::printString("{D}")')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('fn main = do(' + ', '.join(items) + ').\n', raw)


def wrap_charity(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'chr({n})'
    items = _split_char(left, '"', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('eval write(' + ', '.join(items) + ').\n', raw)


def wrap_lse(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'CAR({n})'
    items = _split_chars(left, '"\n\r', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_chars(right, '"\n\r', lit, ch))
    lines = []
    ln = 10
    for i in range(0, len(items), 64):
        lines.append(f'{ln} AFFICHER ' + ', '.join(items[i:i + 64]))
        ln += 10
    lines.append(f'{ln} FIN')
    return _make('\n'.join(lines) + '\n', raw)


def wrap_spider(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'String.fromCharCode({n})'
    items = _split_char(left, '"', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('process.stdout.write(' + ', '.join(items) + ');\n', raw)


def _b_esc(s):
    return s.replace('*', '**').replace('"', '*"').replace('\n', '*n').replace('\t', '*t').replace('\r', '*r').replace('\0', '*0')


def wrap_b(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append(f'printf("%s", "{_b_esc(left)}");')
    stmts.append(f'printf("%s", "{D}");')
    if right:
        stmts.append(f'printf("%s", "{_b_esc(right)}");')
    return _make('main() { ' + ' '.join(stmts) + ' }\n', raw)


wrap = {
    'ldpl65023': wrap_ldpl,
    'pstar65023': wrap_pstar,
    'scar65023': wrap_scar,
    'jill65023': wrap_jill,
    'charity65023': wrap_charity,
    'lse65023': wrap_lse,
    'spider65023': wrap_spider,
    'b65023': wrap_b,
}


def py_wrap(t):
    assert t.count(D) == 1
    mark = '__EXP65023__'
    while mark in t:
        mark += '_'
    return 'print(' + json.dumps(t.replace(D, mark)) + '.replace(' + json.dumps(mark) + ', d), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    mark = '__EXP65023__'
    while mark in t:
        mark += '_'
    return 'std.out.puts(' + json.dumps(t.replace(D, mark)) + '.split(' + json.dumps(mark) + ').join(d));\n'


labels = {
    'ldpl65023': ['ldpl', 'COBOL-inspired DATA:/PROCEDURE: compiled language / QuickJS'],
    'pstar65023': ['P*', 'Web scripting language with SCENE/FUNC blocks and typed variables / QuickJS'],
    'scar65023': ['Scar', 'Ruby-like statically typed systems language / QuickJS'],
    'jill65023': ['Jill', 'Nand2Tetris functional language with dot-terminated fn definitions / QuickJS'],
    'charity65023': ['Charity', 'Category-theoretic functional language with inductive data and catamorphisms / QuickJS'],
    'lse65023': ['LSE', '1971 French educational language (Langage Symbolique d\'Enseignement) / QuickJS'],
    'spider65023': ['spider', 'JS-targeting language with null-coalescing and existential operators / QuickJS'],
    'b65023': ['B', '1969 Bell Labs typeless word-oriented systems language / QuickJS'],
}

refs = {
    'ldpl65023': 'github.com/Lartu/ldpl',
    'pstar65023': 'github.com/P-star/P-star',
    'scar65023': 'github.com/scar-lang/scar',
    'jill65023': 'github.com/mpatajac/jillc',
    'charity65023': 'pldb.io/concepts/charity.html',
    'lse65023': 'en.wikipedia.org/wiki/LSE_(programming_language)',
    'spider65023': 'github.com/alongubkin/spider',
    'b65023': 'en.wikipedia.org/wiki/B_(programming_language)',
}

tests = {
    'ldpl65023': [
        ('DATA:\n  a is number\n  b is number\n  r is number\nPROCEDURE:\n  store 6 in a\n  store 7 in b\n  in r solve a * b\n  display r\n', '42'),
        ('DATA:\n  n is number\n  f is number\nPROCEDURE:\n  sub-procedure step\n    multiply f by n in f\n    subtract 1 from n in n\n  end sub-procedure\n  store 5 in n\n  store 1 in f\n  while n is greater than 1 do\n    call sub-procedure step\n  repeat\n  display f\n', '120'),
        ('DATA:\n  x is number\n  s is text\nPROCEDURE:\n  store 10 in x\n  if x is greater than 5 then\n    join "ok:" and "hi" in s\n  else\n    store "no" in s\n  end if\n  display s\n', 'ok:hi'),
    ],
    'pstar65023': [
        ('#!/usr/bin/wpl -f\nSCENE main {\n  int x = 6;\n  int y = 7;\n  echo x * y;\n}\n', '42'),
        ('FUNC int fib(int n) {\n  if (n <= 1) { return n; }\n  return fib(n - 1) + fib(n - 2);\n}\nSCENE main {\n  echo fib(8);\n}\n', '21'),
        ('SCENE main {\n  int s = 0;\n  int i = 1;\n  while (i <= 5) {\n    s = s + i;\n    i++;\n  }\n  echo "sum=" + s;\n}\n', 'sum=15'),
    ],
    'scar65023': [
        ('def add[T](a T, b T) T\n  return a + b\nend\nprint add(19, 23)\n', '42'),
        ('def fact(n i32) i32\n  if n <= 1\n    return 1\n  else\n    return n * fact(n - 1)\n  end\nend\nprint fact(5)\n', '120'),
        ('i32 s = 0\nfor i = 1 to 5\n  s = s + i\nend\nprint "s=", s\n', 's=15'),
    ],
    'jill65023': [
        ('fn main = Output::printInt(6 * 7).\n', '42'),
        ('fn fact(n) = if n <= 1 then 1 else n * fact(n - 1).\nfn main = Output::printInt(fact(5)).\n', '120'),
        ('fn main = let s = "jill" in do(Output::printString(s), Output::printString(":"), Output::printInt(String::length(s))).\n', 'jill:4'),
    ],
    'charity65023': [
        ('data nat -> C = zero: -> C | succ: C -> C.\neval {| zero: 10 | succ: n => n + 2 |} 5.\n', '20'),
        ('data list(A) -> C = nil: -> C | cons: A * C -> C.\neval {| nil: 0 | cons: (h, acc) => h + acc |} [1, 2, 3, 4].\n', '10'),
        ('def fact(n) = if n <= 1 then 1 else n * fact(n - 1).\neval fact(5).\n', '120'),
    ],
    'lse65023': [
        ('10 S <- 0\n20 POUR I <- 1 JUSQUA 5 FAIRE\n30 S <- S + I\n40 FINPOUR\n50 AFFICHER S\n60 FIN\n', '15'),
        ('10 FONCTION FACT(N) DEBUT\n20 SI N <= 1 ALORS\n30 RETOURNER 1\n40 SINON\n50 RETOURNER N * FACT(N - 1)\n60 FINSI\n70 FIN\n80 AFFICHER FACT(5)\n90 FIN\n', '120'),
        ('10 X <- 10\n20 SI X > 5 ALORS\n30 AFFICHER "OUI"\n40 SINON\n50 AFFICHER "NON"\n60 FINSI\n70 FIN\n', 'OUI'),
    ],
    'spider65023': [
        ('let a = null;\nlet b = a ?? 42;\nprocess.stdout.write(b);\n', '42'),
        ('fn fact(n) {\n  if (n <= 1) { return 1; }\n  return n * fact(n - 1);\n}\nlet ok = fact?;\nconsole.log(ok, fact(5));\n', 'true 120\n'),
        ('let s = 0;\nfor (x in [1, 2, 3, 4]) {\n  s = s + x;\n}\nprocess.stdout.write("sum=" + s);\n', 'sum=10'),
    ],
    'b65023': [
        ('main() {\n  auto a, b;\n  a = 6; b = 7;\n  printf("%d", a * b);\n}\n', '42'),
        ('fact(n) {\n  if (n <= 1) return(1);\n  return(n * fact(n - 1));\n}\nmain() {\n  putnumb(fact(5));\n}\n', '120'),
        ('main() {\n  auto v[3], p;\n  v[0] = 10; v[1] = 20;\n  p = &v[0];\n  printf("%d:%s", *(p + 1), "ok");\n}\n', '20:ok'),
    ],
}

bad = {
    'ldpl65023': [
        'DATA:\n  x is unknown_type\nPROCEDURE:\n  display x\n',
        'PROCEDURE:\n  display undeclared\n',
        'DATA:\n  x is number\nPROCEDURE:\n  in x solve 1 / 0\n',
    ],
    'pstar65023': [
        'SCENE other { echo 1; }\n',
        'SCENE main { echo missing; }\n',
        'SCENE main { int x = 1 / 0; }\n',
    ],
    'scar65023': [
        'print undeclared\n',
        'i32 x = 1 / 0\n',
        'def f(a i32) i32\n  return a\n',
    ],
    'jill65023': [
        'fn helper(x) = x.\n',
        'fn main = Output::printInt(missing).\n',
        'fn main = Output::printInt(1 / 0).\n',
    ],
    'charity65023': [
        'eval missing_fn(1).\n',
        'eval 1 / 0.\n',
        'def f(x) = x\n',
    ],
    'lse65023': [
        '10 AFFICHER INCONNU\n',
        '10 X <- 1 / 0\n',
        '10 SI 1 = 1 ALORS\n20 AFFICHER 1\n',
    ],
    'spider65023': [
        'process.stdout.write(undeclared);\n',
        'let x = 1 / 0;\n',
        'fn f(x) { return x;\n',
    ],
    'b65023': [
        'other() { putchar(65); }\n',
        'main() { auto x; x = 1 / 0; }\n',
        'main() { putnumb(missing); }\n',
    ],
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', '/tools/exp65023a_' + k + '.js'], tests[k], refs[k])

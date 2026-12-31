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


def wrap_langh(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'CHAR({n})'
    items = _split_chars(left, '"\n\r', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_chars(right, '"\n\r', lit, ch))
    # Chunk PRINT statements so no single statement is unwieldy in token list
    lines = ['PROGRAM EMIT', 'CHAPTER 1']
    for i in range(0, len(items), 64):
        lines.append('PRINT ' + ', '.join(items[i:i + 64]))
    lines.append('OBEY\n')
    return _make('\n'.join(lines), raw)


def wrap_convert(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'(CHR {n})'
    items = _split_char(left, '"', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('(PRINC ' + ' '.join(items) + ')\n', raw)


def wrap_gypsy(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: "'" + s + "'"
    ch = lambda n: f'chr({n})'
    items = _split_char(left, "'", lit, ch)
    items.append("'" + D + "'")
    items.extend(_split_char(right, "'", lit, ch))
    return _make('procedure MAIN = begin put(' + ', '.join(items) + '); end;\n', raw)


def wrap_eql(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'chr({n})'
    items = _split_char(left, '"', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('? write(' + ', '.join(items) + ').\n', raw)


def wrap_laure(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: '"' + s + '"'
    ch = lambda n: f'[char {n}]'
    items = _split_char(left, '"', lit, ch)
    items.append('"' + D + '"')
    items.extend(_split_char(right, '"', lit, ch))
    return _make('[princ ' + ' '.join(items) + ']\n', raw)


def wrap_andorrai(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lit = lambda s: "write('" + s + "')"
    ch = lambda n: f'put({n})'
    items = _split_char(left, "'", lit, ch)
    items.append("write('" + D + "')")
    items.extend(_split_char(right, "'", lit, ch))
    return _make('?- ' + ', '.join(items) + '.\n', raw)


wrap = {
    'langh60027': wrap_langh,
    'convert60027': wrap_convert,
    'gypsy60027': wrap_gypsy,
    'eql60027': wrap_eql,
    'laure60027': wrap_laure,
    'andorrai60027': wrap_andorrai,
}


def py_wrap(t):
    assert t.count(D) == 1
    mark = '__EXP60027__'
    while mark in t:
        mark += '_'
    return 'print(' + json.dumps(t.replace(D, mark)) + '.replace(' + json.dumps(mark) + ', d), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    mark = '__EXP60027__'
    while mark in t:
        mark += '_'
    return 'std.out.puts(' + json.dumps(t.replace(D, mark)) + '.split(' + json.dumps(mark) + ').join(d));\n'


labels = {
    'langh60027': ['Language H', 'COBOL-derived chaptered commercial language (NCR-Elliott 1962) / QuickJS'],
    'convert60027': ['CONVERT', 'S-expression pattern-matching and skeleton-rewriting language (Guzman & McIntosh 1966) / QuickJS'],
    'gypsy60027': ['Gypsy', 'Pascal-derived formal verification language with entry/exit contracts / QuickJS'],
    'eql60027': ['EqL', 'Conditional pattern-directed equational functional-logic language / QuickJS'],
    'laure60027': ['LAURE', 'Object-oriented deductive and constraint language with bracketed syntax / QuickJS'],
    'andorrai60027': ['Andorra-I', 'Basic Andorra Model determinate-first parallel Prolog / QuickJS'],
}

refs = {
    'langh60027': 'en.wikipedia.org/wiki/Language_H',
    'convert60027': 'dl.acm.org/doi/10.1145/365758.365787',
    'gypsy60027': 'pldb.io/concepts/gypsy.html',
    'eql60027': 'doi.org/10.1109/32.24730',
    'laure60027': 'link.springer.com/chapter/10.1007/3-540-55015-1_16',
    'andorrai60027': 'dl.acm.org/doi/10.1145/109626.109635',
}

tests = {
    'langh60027': [
        (
            '* SALES COMPUTATION *\nPROGRAM SALES\nCHAPTER 1\nSET QTY TO 6\nSET PRICE TO 7\nCALCULATE TOTAL = QTY * PRICE\nPRINT TOTAL\nOBEY\n',
            '42',
        ),
        (
            'PROGRAM BRANCH\nCHAPTER 1\nSET X TO 10\nIF X GREATER THAN 5 THEN GO TO DONE IN CHAPTER 2 ELSE PRINT "LOW" END IF\nOBEY\nCHAPTER 2\nDONE:\nADD 5 TO X\nPRINT "OK:", X\nOBEY\n',
            'OK:15',
        ),
        (
            'PROGRAM LOOP\nCHAPTER 1\nSET N TO 3\nAGAIN:\nIF N = 0 THEN GO TO STOP IN CHAPTER 1 END IF\nPRINT N\nSUBTRACT 1 FROM N\nGO TO AGAIN IN CHAPTER 1\nSTOP:\nPRINT "!"\nOBEY\n',
            '321!',
        ),
    ],
    'convert60027': [
        (
            '(PRINC (CONVERT (PLUS X 0) (((PLUS (=VAR A) 0) A) ((PLUS 0 (=VAR B)) B))))\n',
            'X',
        ),
        (
            '(PRINC (CONVERT (ADD (ADD 1 2) 3) (((ADD (=NUM A) (=NUM B)) (ADD A B)) ((ADD (=VAR X) (=VAR Y)) (RES (ADD (RES X) (RES Y)))) ((=NUM N) N))))\n',
            '6',
        ),
        (
            '(PRINC (CONVERT (SWAP A B C D) (((SWAP (=VAR X) (*VAR M) (=VAR Y)) (Y (*SEG M) X)))))\n',
            '(D B C A)',
        ),
    ],
    'gypsy60027': [
        (
            'procedure MULT(var ANS: integer; I, J: integer) =\nbegin\n  var K: integer := 0;\n  K := J;\n  ANS := 0;\n  loop\n    if K le 0 then leave end;\n    ANS := ANS + I;\n    K := K - 1;\n  end;\nend;\nprocedure MAIN =\nbegin\n  var R: integer := 0;\n  MULT(R, 6, 7);\n  put(R);\nend;\n',
            '42',
        ),
        (
            'function FACT(N: integer): integer =\nbegin\n  entry N ge 0;\n  exit result ge 1;\n  if N le 1 then result := 1 else result := N * FACT(N - 1) end;\nend;\nprocedure MAIN =\nbegin\n  put(FACT(5));\nend;\n',
            '120',
        ),
        (
            'scope DEMO = begin\n  const TAG: string := \'gypsy\';\n  procedure MAIN = begin\n    put(TAG, \':\', size(TAG));\n  end;\nend;\n',
            'gypsy:5',
        ),
    ],
    'eql60027': [
        (
            'fact(0) = 1.\nfact(N) = N * fact(N - 1) where N > 0.\n? fact(5).\n',
            '120',
        ),
        (
            'app([], Y) = Y.\napp([H|T], Y) = [H|app(T, Y)].\n? app([1, 2], [3, 4]).\n',
            '[1, 2, 3, 4]',
        ),
        (
            'app([], Y) = Y.\napp([H|T], Y) = [H|app(T, Y)].\n? solve(X, app(X, [3, 4]) = [1, 2, 3, 4]).\n',
            '[1, 2]',
        ),
    ],
    'laure60027': [
        (
            '[define RECTANGLE class with slot(w -> integer), slot(h -> integer)]\n[define area(r:RECTANGLE) method -> integer => [[w r] * [h r]]]\n[let r := [new RECTANGLE w := 6, h := 7] in [princ [area r]]]\n',
            '42',
        ),
        (
            '[define fib(n:integer) method -> integer => [if [<= n 1] n else [[fib [n - 1]] + [fib [n - 2]]]]]\n[princ [fib 8]]\n',
            '21',
        ),
        (
            '[let s := 0 in [for i in (1 .. 5) [s := [s + i]]] [printf "sum=~I" s]]\n',
            'sum=15',
        ),
    ],
    'andorrai60027': [
        (
            'app([], Y, Y).\napp([H|T], Y, [H|Z]) :- app(T, Y, Z).\n?- app([1, 2], [3, 4], R), write(R).\n',
            '[1,2,3,4]',
        ),
        (
            'gen(1).\ngen(2).\ngen(3).\nvalid(X) :- X > 1, X < 3.\n?- gen(X), valid(X), write(X).\n',
            '2',
        ),
        (
            'fact(0, 1) :- !.\nfact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n?- fact(5, R), write(R).\n',
            '120',
        ),
    ],
}

bad = {
    'langh60027': [
        'PRINT "NO CHAPTER"\nOBEY\n',
        'PROGRAM BAD\nCHAPTER 1\nPRINT UNDECLARED\nOBEY\n',
        'PROGRAM BAD\nCHAPTER 1\nCALCULATE X = 1 / 0\nOBEY\n',
    ],
    'convert60027': [
        '(PRINC (CONVERT (A B)',
        '(PRINC (CONVERT (UNKNOWN 1) (((FOO 1) 2))))',
        '(NOPE 123)',
    ],
    'gypsy60027': [
        'function FACT(N: integer): integer = begin entry N ge 0; result := 1; end;\nprocedure MAIN = begin put(FACT(-1)); end;\n',
        'function BAD(N: integer): integer = begin exit result ge 10; result := 1; end;\nprocedure MAIN = begin put(BAD(1)); end;\n',
        'procedure MAIN = begin var X: integer; put(Y); end;\n',
    ],
    'eql60027': [
        'fact(0) = 1.\n? fact(9).\n',
        '? missing_fn(1).\n',
        'f(X) = X + 1\n',
    ],
    'laure60027': [
        '[princ [unknown_fn 1]]',
        '[define A class with slot(x -> integer)]\n[define f(a:A) method -> integer => [x a]]\n[princ [f 42]]\n',
        '[let x := 1 in [princ x]',
    ],
    'andorrai60027': [
        'p(1).\n?- p(2).\n',
        '?- X is Y + 1.\n',
        'p(1) :-',
    ],
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', '/tools/exp60027a_' + k + '.js'], tests[k], refs[k])

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    t = Source(text)
    t.raw = raw
    t.k = k
    return t


def _esc_c(s):
    if not s:
        return ''
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_reason(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f'print_string("{_esc_c(a)}{D}{_esc_c(b)}");\n', 'reason64007')


def emit_gnuplot(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f'set print "-"\nprintf "%s", "{_esc_c(a)}{D}{_esc_c(b)}"\n', 'gnuplot64007')


def emit_alpaca(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        'module main\n'
        'export main/1\n'
        f'let main _ = beam :io :format ["~s", ["{_esc_c(a)}{D}{_esc_c(b)}"]]\n',
        'alpaca64007',
    )


def emit_blz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f':main\n  echo("{_esc_c(a)}{D}{_esc_c(b)}")\nend\n', 'blz64007')


def emit_brachylogv1(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f'"{_esc_c(a)}{D}{_esc_c(b)}"w\n', 'brachylogv164007')


labels = {
    'reason64007': ['Reason', 'ReasonML syntax for OCaml (let rec, |>, switch, variant types, Js.log) / QuickJS WASI'],
    'gnuplot64007': ['gnuplot', 'Williams & Kelley 1986 plotting & scripting language (do for, sum, functions, printf) / QuickJS WASI'],
    'alpaca64007': ['Alpaca', 'Statically typed strict ML-flavoured BEAM language (module, type, match, beam :io :format) / QuickJS WASI'],
    'blz64007': ['blz', 'BLZ scripting language (:main/end, arrays, for/while, echo/print) / QuickJS WASI'],
    'brachylogv164007': ['Brachylog v1', 'Declarative logic golfing language (unification, backtracking ;, findall {}f, w) / QuickJS WASI'],
}

wrap = {
    'reason64007': emit_reason,
    'gnuplot64007': emit_gnuplot,
    'alpaca64007': emit_alpaca,
    'blz64007': emit_blz,
    'brachylogv164007': emit_brachylogv1,
}

bad = {
    'reason64007': [
        'let x = switch (5) { | 1 => 10 };\n',
        'Js.log(missing_var);\n',
    ],
    'gnuplot64007': [
        'print 10 / 0\n',
        'if (1) {\n  print "unclosed"\n',
    ],
    'alpaca64007': [
        'module bad\nexport main/1\nlet main _ = match 3 with | 1 -> 10\n',
        'let no_module = 1\n',
    ],
    'blz64007': [
        ':helper\n  print(1)\nend\n',
        ':main\n  print(missing_var)\n',
    ],
    'brachylogv164007': [
        '[1,2]=w\n',
        '"unterminated\n',
    ],
}

SPECS = {
    'reason64007': (
        [
            (
                'type expr = | Val(int) | Add(expr, expr) | Mul(expr, expr);\n'
                'let rec eval = e => switch (e) {\n'
                '  | Val(n) => n\n'
                '  | Add(l, r) => eval(l) + eval(r)\n'
                '  | Mul(l, r) => eval(l) * eval(r)\n'
                '};\n'
                'Mul(Add(Val(2), Val(4)), Val(5)) |> eval |> string_of_int |> Js.log;\n',
                '30\n',
            ),
            (
                'let rec sum = xs => switch (xs) {\n'
                '  | [] => 0\n'
                '  | [h, ...t] => h + sum(t)\n'
                '};\n'
                '[3, 4, 5, 6] |> sum |> string_of_int |> print_endline;\n',
                '18\n',
            ),
            (
                'let greet = who => "Re:" ++ who;\n'
                '"OK" |> greet |> print_string;\n',
                'Re:OK',
            ),
        ],
        'https://reasonml.github.io',
    ),
    'gnuplot64007': (
        [
            (
                'set print "-"\n'
                'fact(n) = (n <= 1) ? 1 : n * fact(n - 1)\n'
                'print sum [i=1:4] fact(i)\n',
                '33\n',
            ),
            (
                'set print "-"\n'
                's = ""\n'
                'do for [i=1:4] {\n'
                '  if (i % 2 == 0) { s = s . "E" } else { s = s . "O" }\n'
                '}\n'
                'print s, sprintf(":%d", strlen(s))\n',
                'OEOE:4\n',
            ),
            (
                'set print "-"\n'
                'printf "%s:%d", "gp", int(3.9)\n',
                'gp:3',
            ),
        ],
        'http://www.gnuplot.info/',
    ),
    'alpaca64007': (
        [
            (
                'module tree_sum\n'
                'export main/1\n'
                'type tree = Leaf int | Node (tree, int, tree)\n'
                'let tsum t =\n'
                '  match t with\n'
                '  | Leaf n -> n\n'
                '  | Node (l, v, r) -> (tsum l) + v + (tsum r)\n'
                'let main _ =\n'
                '  let t = Node (Leaf 4, 5, Node (Leaf 2, 3, Leaf 1)) in\n'
                '  beam :io :format ["~w~n", [tsum t]]\n',
                '15\n',
            ),
            (
                'module list_ops\n'
                'export main/1\n'
                'let sum xs =\n'
                '  match xs with\n'
                '  | [] -> 0\n'
                '  | h :: t -> h + (sum t)\n'
                'let main _ =\n'
                '  beam :io :format ["sum=~w~n", [sum [10, 20, 30]]]\n',
                'sum=60\n',
            ),
            (
                'module exact\n'
                'export main/1\n'
                'let add x y = x + y\n'
                'let main _ =\n'
                '  let inc = add 1 in\n'
                '  beam :io :format ["~s:~w", ["ok", inc 41]]\n',
                'ok:42',
            ),
        ],
        'http://alpaca-lang.org',
    ),
    'blz64007': (
        [
            (
                ':fact(n)\n'
                '  if n <= 1\n'
                '    return 1\n'
                '  else\n'
                '    return n * fact(n - 1)\n'
                '  end\n'
                'end\n'
                ':main\n'
                '  print(fact(6))\n'
                'end\n',
                '720\n',
            ),
            (
                ':main\n'
                '  xs = [2, 4, 6]\n'
                '  xs.push(8)\n'
                '  total = 0\n'
                '  for (i = 0; i < xs.length(); i++)\n'
                '    total = total + xs[i]\n'
                '  end\n'
                '  print(total)\n'
                'end\n',
                '20\n',
            ),
            (
                ':main\n'
                '  echo("blz:" + str(3 * 7))\n'
                'end\n',
                'blz:21',
            ),
        ],
        'https://blazingk.in/blz',
    ),
    'brachylogv164007': (
        [
            (
                '5{e>2}f+w\n',
                '12',
            ),
            (
                '([1,2]=;"backtrack"w)\n',
                'backtrack',
            ),
            (
                '["a","b","c"]rcw\n',
                'cba',
            ),
        ],
        'https://github.com/JCumin/Brachylog/releases',
    ),
}


def register(reg):
    for k, (tests, ref) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp64007b_{k}.js'], tests, ref)


def js_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'const a = ' + json.dumps(a_marker) + ';\n'
        'const d = "' + D + '";\n'
        'const b = ' + json.dumps(b_marker) + ';\n'
        'std.out.puts(a + d + b);\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'import sys\n'
        'a = ' + repr(a_marker) + '\n'
        'd = "' + D + '"\n'
        'b = ' + repr(b_marker) + '\n'
        '_ = sys.stdout.write(a + d + b)\n'
    )

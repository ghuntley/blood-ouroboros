import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_copilot(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit "' + _esc_dq(ch) + '"\n')
    parts.append('emit "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('emit "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'copilot61010')


def emit_dezyne(raw):
    left, right = raw.split(D)
    parts = ['main {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'dezyne61010')


def emit_easycrypt(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '").\n')
    parts.append('print("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'easycrypt61010')


def emit_forte(raw):
    left, right = raw.split(D)
    parts = ['method Main() =\nbegin\n']
    for ch in _chunk(left):
        parts.append('  put("' + _esc_dq(ch) + '");\n')
    parts.append('  put("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  put("' + _esc_dq(ch) + '");\n')
    parts.append('end;\nend method;\n')
    return _make_source(raw, ''.join(parts), 'forte61010')


def emit_gcla(raw):
    left, right = raw.split(D)
    parts = [':- ']
    items = []
    for ch in _chunk(left):
        items.append('write("' + _esc_dq(ch) + '")')
    items.append('write("' + D + '")')
    for ch in _chunk(right):
        items.append('write("' + _esc_dq(ch) + '")')
    parts.append(', '.join(items) + '.\n')
    return _make_source(raw, ''.join(parts), 'gcla61010')


def emit_gsl(raw):
    left, right = raw.split(D)
    parts = ['.template 0\n']
    for ch in _chunk(left):
        parts.append('emit "' + _esc_dq(ch) + '"\n')
    parts.append('emit "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('emit "' + _esc_dq(ch) + '"\n')
    parts.append('.endtemplate\n')
    return _make_source(raw, ''.join(parts), 'gsl61010')


def emit_hmsl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('S" ' + _esc_dq(ch) + '" TYPE\n')
    parts.append('S" ' + D + '" TYPE\n')
    for ch in _chunk(right):
        parts.append('S" ' + _esc_dq(ch) + '" TYPE\n')
    return _make_source(raw, ''.join(parts), 'hmsl61010')


def emit_plas(raw):
    left, right = raw.split(D)
    parts = ['EMIT: PROCEDURE OPTIONS(MAIN);\n']
    for ch in _chunk(left):
        parts.append('  PUTRAW("' + _esc_dq(ch) + '");\n')
    parts.append('  PUTRAW("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  PUTRAW("' + _esc_dq(ch) + '");\n')
    parts.append('END EMIT;\n')
    return _make_source(raw, ''.join(parts), 'plas61010')


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP61010_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + '.replace(' + json.dumps(m) + ',d),end="")\n'


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP61010_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + '.split(' + json.dumps(m) + ').join(d));\n'


wrap = {
    'copilot61010': emit_copilot,
    'dezyne61010': emit_dezyne,
    'easycrypt61010': emit_easycrypt,
    'forte61010': emit_forte,
    'gcla61010': emit_gcla,
    'gsl61010': emit_gsl,
    'hmsl61010': emit_hmsl,
    'plas61010': emit_plas,
}

SPECS = {
    'copilot61010': (
        'Copilot',
        'NASA Langley hard real-time synchronous stream DSL (extern, ++ delays, mux, triggers) / CPython WASI',
        'pldb.io/concepts/copilot.html',
        [
            (
                'extern temp = [15, 19, 23, 20]\n'
                'stream prev = [0] ++ temp\n'
                'trigger "heaton" (temp < 18) [temp, prev]\n'
                'trigger "heatoff" (temp > 21) [temp, prev]\n'
                'step 4\n',
                '0:heaton(15,0)\n2:heatoff(23,19)\n',
            ),
            (
                'extern sig = [10, 50, 120, 80]\n'
                'stream avg = (([0] ++ sig) + sig) / 2\n'
                'trigger "spike" (avg > 60) [sig, avg]\n'
                'step 4\n',
                '2:spike(120,85)\n3:spike(80,100)\n',
            ),
            (
                'extern flag = [true, false, true]\n'
                'stream val = mux flag 10 99\n'
                'trigger "pick" (val > 50) [val]\n'
                'step 3\n',
                '1:pick(99)\n',
            ),
            (
                emit_copilot('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'trigger "bad" (missingStream > 0) []\nstep 1\n',
            'stream x = [1\n',
        ],
    ),
    'dezyne61010': (
        'Dezyne',
        'Verum Dezyne formal interface/component state machine (in/out, provides, behavior, reply) / CPython WASI',
        'pldb.io/concepts/dezyne.html',
        [
            (
                'interface ihello {\n'
                '  in void hello();\n'
                '  out void world();\n'
                '  behavior {\n'
                '    on hello: world;\n'
                '  }\n'
                '}\n'
                'component hello_server {\n'
                '  provides ihello p;\n'
                '  behavior {\n'
                '    on p.hello(): {\n'
                '      p.world();\n'
                '    }\n'
                '  }\n'
                '}\n'
                'main {\n'
                '  srv = hello_server();\n'
                '  srv.hello();\n'
                '}\n',
                'p.world()\n',
            ),
            (
                'interface icount {\n'
                '  in int inc(int d);\n'
                '  behavior {\n'
                '    on inc(d): {}\n'
                '  }\n'
                '}\n'
                'component counter {\n'
                '  provides icount c;\n'
                '  behavior {\n'
                '    int total = 10;\n'
                '    on c.inc(d): {\n'
                '      total = total + d;\n'
                '      println("TOTAL=", total);\n'
                '      reply(total);\n'
                '    }\n'
                '  }\n'
                '}\n'
                'main {\n'
                '  k = counter();\n'
                '  k.inc(32);\n'
                '}\n',
                'TOTAL=42\n',
            ),
            (
                'interface igated {\n'
                '  in void open();\n'
                '  in void step();\n'
                '  behavior {\n'
                '    bool opened = false;\n'
                '    on open: { opened = true; }\n'
                '    on step: { if (opened) {} }\n'
                '  }\n'
                '}\n'
                'component gate {\n'
                '  provides igated g;\n'
                '  behavior {\n'
                '    bool active = false;\n'
                '    on g.open(): { active = true; println("OPEN"); }\n'
                '    on g.step(): { if (active) println("RUN"); }\n'
                '  }\n'
                '}\n'
                'main {\n'
                '  gt = gate();\n'
                '  gt.open();\n'
                '  gt.step();\n'
                '}\n',
                'OPEN\nRUN\n',
            ),
            (
                emit_dezyne('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'interface i { in void ping(); behavior {} }\n'
            'component c { provides i p; behavior { on p.ping(): {} } }\n'
            'main { x = c(); x.ping(); }\n',
            'interface broken {\n',
        ],
    ),
    'easycrypt61010': (
        'EasyCrypt',
        'EasyCrypt cryptographic proof & module language (module/proc, hoare lemmas, smt/exec) / CPython WASI',
        'github.com/EasyCrypt/easycrypt',
        [
            (
                'require import AllCore.\n'
                'module M = {\n'
                '  var x : int\n'
                '  var y : int\n'
                '  proc f() : unit = {\n'
                '    if (0 <= x) {\n'
                '      while (0 < x) { x <- x - 1; y <- y + 1; }\n'
                '    } else {\n'
                '      while (x < 0) { x <- x + 1; y <- y - 1; }\n'
                '    }\n'
                '  }\n'
                '}.\n'
                'lemma correct (x_ : int) (y_ : int) :\n'
                '  hoare [ M.f : M.x = x_ /\\ M.y = y_ ==> M.y = x_ + y_ ].\n'
                'proof. proc. smt. qed.\n'
                'println("HOARE_OK").\n',
                'HOARE_OK\n',
            ),
            (
                'module Calc = {\n'
                '  proc fact(n : int) : int = {\n'
                '    var acc : int <- 1;\n'
                '    while (1 < n) { acc <- acc * n; n <- n - 1; }\n'
                '    return acc;\n'
                '  }\n'
                '}.\n'
                'println(Calc.fact(5)).\n',
                '120\n',
            ),
            (
                'module Acc = {\n'
                '  var s : int\n'
                '  proc add(v : int) : int = {\n'
                '    s <- s + v;\n'
                '    return s;\n'
                '  }\n'
                '}.\n'
                'exec(Acc.add(10)).\n'
                'println(Acc.add(32)).\n',
                '42\n',
            ),
            (
                emit_easycrypt('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'module M = {\n'
            '  var x : int\n'
            '  proc f() : unit = { x <- x + 2; }\n'
            '}.\n'
            'lemma bad (x_ : int) : hoare [ M.f : M.x = x_ ==> M.x = x_ + 1 ].\n'
            'proof. proc. smt. qed.\n',
            'module Broken = {\n',
        ],
    ),
    'forte61010': (
        'Forte 4GL',
        'Sun/Forte TOOL (Transactional Object-Oriented Language) with methods, declare..begin..end, loops and task / CPython WASI',
        'pldb.io/concepts/forte-4gl.html',
        [
            (
                'method Main() =\n'
                'declare\n'
                '  loc : String;\n'
                'begin\n'
                '  loc := task.GetLocale();\n'
                '  if loc = "fr_FR" then\n'
                '    trace("Bonjour");\n'
                '  else\n'
                '    trace("Hello:" + loc);\n'
                '  end if;\n'
                'end;\nend method;\n',
                'Hello:en_US\n',
            ),
            (
                'method Fact(input n: Integer): Integer =\n'
                'declare\n'
                '  acc : Integer := 1;\n'
                '  i : Integer := 1;\n'
                'begin\n'
                '  for i in 1 to n do\n'
                '    acc := acc * i;\n'
                '  end for;\n'
                '  return acc;\n'
                'end;\nend method;\n'
                'method Main() =\nbegin\n'
                '  trace(Fact(5));\n'
                'end;\nend method;\n',
                '120\n',
            ),
            (
                'method Main() =\n'
                'declare\n'
                '  k : Integer := 3;\n'
                'begin\n'
                '  while k > 0 do\n'
                '    put(k, ";");\n'
                '    k := k - 1;\n'
                '  end while;\n'
                '  trace("GO");\n'
                'end;\nend method;\n',
                '3;2;1;GO\n',
            ),
            (
                emit_forte('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'method Main() =\nbegin\n  trace(unknownVar);\nend;\nend method;\n',
            'method Broken() =\nbegin\n  trace("x");\n',
        ],
    ),
    'gcla61010': (
        'GCLA II',
        'SICS Generalized Horn Clause Language (Partial Inductive Definitions <=, -> arrows, unification) / CPython WASI',
        'pldb.io/concepts/gcla-ii.html',
        [
            (
                '0 <= 0.\n'
                's(X) <= s(X).\n'
                'succ(X) <= (X -> Y) -> s(Y).\n'
                'plus(0, N) <= N.\n'
                'plus(s(M), N) <= succ(plus(M, N)).\n'
                ':- eval(plus(s(s(0)), s(0)), R), write(R), nl.\n',
                's(s(s(0)))\n',
            ),
            (
                'edge(a, b).\n'
                'edge(b, c).\n'
                'path(X, Y) <= edge(X, Y).\n'
                'path(X, Z) <= edge(X, Y), path(Y, Z).\n'
                ':- path(a, c), write("REACHABLE"), nl.\n',
                'REACHABLE\n',
            ),
            (
                'fact(0, 1).\n'
                'fact(N, F) <= N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                ':- fact(5, F), write(F), nl.\n',
                '120\n',
            ),
            (
                emit_gcla('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'p(1).\n:- p(2).\n',
            'broken(X) <= \n',
        ],
    ),
    'gsl61010': (
        'GSL',
        'iMatix Generator Scripting Language (template & .template 0 script modes, .for, .while, .if, $(...) interpolation) / CPython WASI',
        'github.com/zeromq/gsl',
        [
            (
                '.name = "GSL"\n'
                '.for i from 1 to 3\n'
                'Item $(i) of $(name)\n'
                '.endfor\n',
                'Item 1 of GSL\nItem 2 of GSL\nItem 3 of GSL\n',
            ),
            (
                '.template 0\n'
                '  acc = 1\n'
                '  k = 1\n'
                '  while k <= 5\n'
                '    acc = acc * k\n'
                '    k = k + 1\n'
                '  endwhile\n'
                '  if acc == 120\n'
                '    echoln "FACT5=" + acc\n'
                '  else\n'
                '    echoln "ERR"\n'
                '  endif\n'
                '.endtemplate\n',
                'FACT5=120\n',
            ),
            (
                '.x = 7\n'
                '.if x > 5\n'
                'HIGH=$(x * 6)\n'
                '.else\n'
                'LOW=0\n'
                '.endif\n',
                'HIGH=42\n',
            ),
            (
                emit_gsl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '.template 0\n  echoln missingVar\n.endtemplate\n',
            '.if 1\nhello\n',
        ],
    ),
    'hmsl61010': (
        'HMSL',
        'Hierarchical Music Specification Language (Forth + ODE OB.SHAPE, OB.PLAYER, DO..LOOP, stack words) / CPython WASI',
        'pldb.io/concepts/hmsl.html',
        [
            (
                'OB.SHAPE MY-MELODY\n'
                '2 3 MY-MELODY SYN.INIT.SHAPE\n'
                '100 60 0 MY-MELODY PUT.DIM.ELEM\n'
                '100 62 1 MY-MELODY PUT.DIM.ELEM\n'
                '200 64 2 MY-MELODY PUT.DIM.ELEM\n'
                'OB.PLAYER MY-PLAYER\n'
                'MY-MELODY MY-PLAYER SET.PLAYER.SHAPE\n'
                '1 MY-PLAYER PUT.REPEAT\n'
                'MY-PLAYER START.MORPH\n',
                '[100,60][100,62][200,64]\n',
            ),
            (
                ': SQUARE DUP * ;\n'
                '6 SQUARE 6 + . CR\n',
                '42 \n',
            ),
            (
                '4 1 DO I . LOOP ." GO" CR\n',
                '1 2 3 GO\n',
            ),
            (
                emit_hmsl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'OB.PLAYER P\nP START.MORPH\n',
            ': BROKEN 1 2 +\n',
        ],
    ),
    'plas61010': (
        'IBM Programming Language/Advanced Systems',
        'IBM PL/AS systems language (PROCEDURE OPTIONS(MAIN), DCL, DO..END, IF..THEN..ELSE, PUT SKIP LIST) / CPython WASI',
        'pldb.io/concepts/pl-as.html',
        [
            (
                'SAMPLE_PROG: PROCEDURE OPTIONS (MAIN);\n'
                '  DCL I FIXED BIN(31);\n'
                '  DCL SUM FIXED BIN(31) INIT(0);\n'
                '  DO I = 1 TO 5;\n'
                '    SUM = SUM + I;\n'
                '  END;\n'
                '  PUT SKIP LIST (\'SUM=\', SUM);\n'
                'END SAMPLE_PROG;\n',
                'SUM= 15\n',
            ),
            (
                'FACT: PROCEDURE(N);\n'
                '  DCL N FIXED BIN(31);\n'
                '  IF N <= 1 THEN RETURN(1);\n'
                '  RETURN(N * FACT(N - 1));\n'
                'END FACT;\n'
                'MAINP: PROCEDURE OPTIONS(MAIN);\n'
                '  PUT SKIP LIST (\'F5=\', FACT(5));\n'
                'END MAINP;\n',
                'F5= 120\n',
            ),
            (
                'TEST: PROCEDURE OPTIONS(MAIN);\n'
                '  DCL K FIXED BIN(31) INIT(4);\n'
                '  DO WHILE (K > 0);\n'
                '    IF MOD(K, 2) = 0 THEN PUT LIST(\'E\'); ELSE PUT LIST(\'O\');\n'
                '    K = K - 1;\n'
                '  END;\n'
                '  PUT SKIP LIST(\'!\');\n'
                'END TEST;\n',
                'EOEO!\n',
            ),
            (
                emit_plas('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'BAD: PROCEDURE OPTIONS(MAIN);\n  PUT SKIP LIST(UNDEF);\nEND BAD;\n',
            'BAD: PROCEDURE OPTIONS(MAIN);\n  DCL X FIXED BIN(31);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61010a.py', k], tests, ref)

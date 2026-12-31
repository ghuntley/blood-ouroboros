"""Ouroboros module for Wave 650 Lane 28 (JSLT, Modula-3, JADE, tampio)."""

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s: str) -> str:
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


def _chunk(s: str, size: int = 65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_jslt(raw: str) -> Source:
    left, right = raw.split(D)
    pieces = ['"' + _esc_dq(ch) + '"' for ch in _chunk(left)]
    pieces.append('"' + D + '"')
    pieces.extend('"' + _esc_dq(ch) + '"' for ch in _chunk(right))
    return _make_source(raw, ' + '.join(pieces) + '\n', 'jslt65028')


def emit_modula3(raw: str) -> Source:
    left, right = raw.split(D)
    parts = ['MODULE Main;\nIMPORT IO;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  IO.Put("' + _esc_dq(ch) + '");\n')
    parts.append('  IO.Put("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  IO.Put("' + _esc_dq(ch) + '");\n')
    parts.append('END Main.\n')
    return _make_source(raw, ''.join(parts), 'modula365028')


def _jade_expr_parts(s: str):
    parts = []
    cur = []
    for ch in s:
        if ch == '\n':
            if cur:
                parts.append('"' + ''.join(cur) + '"')
                cur = []
            parts.append('Lf')
        elif ch == '\r':
            if cur:
                parts.append('"' + ''.join(cur) + '"')
                cur = []
            parts.append('Cr')
        elif ch == '\t':
            if cur:
                parts.append('"' + ''.join(cur) + '"')
                cur = []
            parts.append('Tab')
        elif ch == '"':
            cur.append('""')
        else:
            cur.append(ch)
        if len(cur) >= 65536:
            parts.append('"' + ''.join(cur) + '"')
            cur = []
    if cur:
        parts.append('"' + ''.join(cur) + '"')
    return parts


def emit_jade(raw: str) -> Source:
    left, right = raw.split(D)
    parts = _jade_expr_parts(left)
    parts.append('"' + D + '"')
    parts.extend(_jade_expr_parts(right))
    body = ' & '.join(parts)
    src = f'main(): String;\nbegin\n  return {body};\nend;\n'
    return _make_source(raw, src, 'jade65028')


def emit_tampio(raw: str) -> Source:
    left, right = raw.split(D)
    stmts = [f'tulostetaan teksti "{_esc_dq(ch)}"' for ch in _chunk(left)]
    stmts.append(f'tulostetaan teksti "{D}"')
    stmts.extend(f'tulostetaan teksti "{_esc_dq(ch)}"' for ch in _chunk(right))
    src = 'Kun aloitetaan, ' + ' ja '.join(stmts) + '.\n'
    return _make_source(raw, src, 'tampio65028')


def js_wrap(t: str) -> str:
    assert t.count(D) == 1
    left, right = t.split(D)
    return (
        f'const a = {json.dumps(left)};\n'
        f'const d = {json.dumps(D)};\n'
        f'const b = {json.dumps(right)};\n'
        'std.out.puts(a + d + b);\n'
        'std.out.flush();\n'
    )


def py_wrap(t: str) -> str:
    assert t.count(D) == 1
    left, right = t.split(D)
    return (
        'import sys\n'
        f'a = {left!r}\n'
        f'd = {D!r}\n'
        f'b = {right!r}\n'
        'sys.stdout.buffer.write((a + d + b).encode("ascii"))\n'
    )


labels = {
    'jslt65028': [
        'JSLT',
        'Schibsted JSLT JSON query and transformation language (let/def/if/for/. paths/built-ins) / CPython WASI',
    ],
    'modula365028': [
        'Modula-3',
        'DEC SRC / Olivetti Modula-3 modular systems language (MODULE/IMPORT/PROCEDURE/OBJECT/FOR/CASE/TRY) / CPython WASI',
    ],
    'jade65028': [
        'JADE',
        'Jade Software JADE OO database application language (vars/constants/write/return/if/while/foreach/&) / CPython WASI',
    ],
    'tampio65028': [
        'tampio',
        'Iikka Hauhio Tampio Finnish imperative natural-language programming language (Kun aloitetaan/Olkoon/tulostetaan) / CPython WASI',
    ],
}

wrap = {
    'jslt65028': emit_jslt,
    'modula365028': emit_modula3,
    'jade65028': emit_jade,
    'tampio65028': emit_tampio,
}

refs = {
    'jslt65028': 'https://github.com/schibsted/jslt',
    'modula365028': 'https://en.wikipedia.org/wiki/Modula-3',
    'jade65028': 'https://en.wikipedia.org/wiki/JADE_(programming_language)',
    'tampio65028': 'https://github.com/fergusq/tampio',
}

bad = {
    'jslt65028': [
        'let x = [1, 2',
        '$missing_var + 1',
        'def f(a) $a + ',
    ],
    'modula365028': [
        'MODULE A; IMPORT IO; BEGIN IO.Put("x") END B.',
        'MODULE A; BEGIN x := 1; END A.',
        'MODULE A; CONST c = 1; BEGIN c := 2; END A.',
    ],
    'jade65028': [
        'main(); begin write "unterminated; end;',
        'main(); begin unknown_var := 1; end;',
    ],
    'tampio65028': [
        'Kun aloitetaan, tulostetaan teksti "missing period"',
        'Olkoon x uusi muuttuja, jonka arvo on 5.',
        'Kun aloitetaan, tuntematon_komento 42.',
    ],
}

_TESTS = {
    'jslt65028': [
        (
            '// factorial + string join\n'
            'def fact(n) if ($n <= 1) 1 else $n * fact($n - 1)\n'
            'let nums = [1, 2, 3, 4, 5]\n'
            'join([for ($nums) string(.) if (. > 2)], "-") + ":" + string(fact(5))\n',
            '3-4-5:120',
        ),
        (
            'let base = {"a": 1, "b": 2}\n'
            '{"c": size($base) + 10, * - b : $base}\n',
            '{"c":12,"a":1}',
        ),
        (
            'let s = lowercase(trim("  Hello JSLT  "))\n'
            'if (starts-with($s, "hello")) uppercase(replace($s, " ", "_")) else "no"\n',
            'HELLO_JSLT',
        ),
        (
            emit_jslt('line1\n"quote"\\slash\t__INSERT_TABLE__\nend').replace(D, 'OK'),
            'line1\n"quote"\\slash\tOK\nend',
        ),
    ],
    'modula365028': [
        (
            'MODULE Demo EXPORTS Main;\n'
            'IMPORT IO, Fmt, Text;\n'
            'CONST Base = 16_0A;\n'
            'TYPE Counter = OBJECT n: INTEGER := 0; METHODS inc(d: INTEGER): INTEGER := DoInc; END;\n'
            'PROCEDURE DoInc(self: Counter; d: INTEGER): INTEGER = BEGIN INC(self.n, d); RETURN self.n; END DoInc;\n'
            'VAR c: Counter; i, acc: INTEGER := 0;\n'
            'BEGIN\n'
            '  c := NEW(Counter);\n'
            '  FOR i := 1 TO 4 DO acc := c.inc(i); END;\n'
            '  IO.Put(Text.Cat("sum=", Fmt.Int(Base + acc)));\n'
            'END Demo.\n',
            'sum=20',
        ),
        (
            'MODULE ExTest;\n'
            'IMPORT IO;\n'
            'EXCEPTION Boom;\n'
            'BEGIN\n'
            '  TRY\n'
            '    RAISE Boom;\n'
            '  EXCEPT Boom => IO.Put("caught");\n'
            '  END;\n'
            '  CASE 3 OF 1..2 => IO.Put("lo") | 3, 4 => IO.Put("-ok") ELSE IO.Put("?") END;\n'
            'END ExTest.\n',
            'caught-ok',
        ),
        (
            'MODULE LoopMod;\n'
            'IMPORT IO, Fmt;\n'
            'VAR k: INTEGER := 1;\n'
            'BEGIN\n'
            '  (* nested (* comment *) check *)\n'
            '  LOOP\n'
            '    IF k > 3 THEN EXIT END;\n'
            '    IO.Put(Fmt.Int(k));\n'
            '    INC(k);\n'
            '  END;\n'
            'END LoopMod.\n',
            '123',
        ),
        (
            emit_modula3('A\n"B"\\C\t__INSERT_TABLE__\nZ').replace(D, 'MID'),
            'A\n"B"\\C\tMID\nZ',
        ),
    ],
    'jade65028': [
        (
            'helloWorld();\n'
            'constants\n'
            '  Step = 3;\n'
            'vars\n'
            '  i, sum : Integer;\n'
            'begin\n'
            '  i := 1;\n'
            '  sum := 0;\n'
            '  while i <= Step do\n'
            '    sum := sum + i * 2;\n'
            '    i := i + 1;\n'
            '  endwhile;\n'
            '  write "sum=" & sum.String;\n'
            'end;\n',
            'sum=12\n',
        ),
        (
            'helper(n : Integer) : Integer;\n'
            'begin\n'
            '  if n > 5 then\n'
            '    return n * 10;\n'
            '  else\n'
            '    return n + 1;\n'
            '  endif;\n'
            'end;\n'
            'main();\n'
            'vars\n'
            '  ch : String;\n'
            'begin\n'
            '  foreach ch in "ab" do\n'
            '    write ch.toUpper & ":" & helper(6).String;\n'
            '  endforeach;\n'
            'end;\n',
            'A:60\nB:60\n',
        ),
        (
            'quoteDemo(): String;\n'
            'begin\n'
            '  return "He said ""Hi""" & Lf & "next";\n'
            'end;\n',
            'He said "Hi"\nnext',
        ),
        (
            emit_jade('P\n"Q"\t__INSERT_TABLE__\nR').replace(D, 'XYZ'),
            'P\n"Q"\tXYZ\nR',
        ),
    ],
    'tampio65028': [
        (
            'Kun aloitetaan, tulostetaan teksti "Hello, World!".\n',
            'Hello, World!',
        ),
        (
            'Olkoon x uusi muuttuja, jonka arvo on 6.\n'
            'Olkoon y uusi muuttuja, jonka arvo on x kerrottuna 7.\n'
            'Kun aloitetaan, tulostetaan teksti "ans=" ja tulostetaan y.\n',
            'ans=42',
        ),
        (
            'Luvun tupla on riippuen siita, onko se pienempi kuin 5, joko se kerrottuna kaksi tai se jaettuna kaksi.\n'
            'Olkoon luku uusi muuttuja, jonka arvo on kolme.\n'
            'Kun aloitetaan, tulostetaan luku tupla ja tulostetaan teksti ":" ja tulostetaan 8 tupla.\n',
            '6:4',
        ),
        (
            emit_tampio('A\n"B"\\C\t__INSERT_TABLE__\nZ').replace(D, 'MID'),
            'A\n"B"\\C\tMID\nZ',
        ),
    ],
}


def register(reg):
    for k in ('jslt65028', 'modula365028', 'jade65028', 'tampio65028'):
        reg(k, 'python', ['-B', '/tools/exp65028a.py', k], _TESTS[k], refs[k])

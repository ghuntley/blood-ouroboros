import json

D = '__INSERT_TABLE__'


class Source(str):
    def __new__(cls, text, raw, k):
        obj = super().__new__(cls, text)
        obj.raw = raw
        obj.k = k
        return obj


def _esc_dbl(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _esc_sgl(s):
    return (
        s.replace('\\', '\\\\')
        .replace("'", "\\'")
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _wrap_split(raw, esc_fn):
    pre, post = raw.split(D, 1)
    return esc_fn(pre) + D + esc_fn(post)


def emit_ats(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(f'implement main0 () = {{\n  val () = print! ("{body}")\n}}\n', raw, 'ats64026')


def emit_yorick(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(f'write, format="%s", "{body}";\n', raw, 'yorick64026')


def emit_cixl(raw):
    body = _wrap_split(raw, _esc_sgl)
    return Source(f"use: (cx/io print);\n'{body}' print\n", raw, 'cixl64026')


def emit_gdb(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(f'printf "%s", "{body}"\n', raw, 'gdb64026')


def emit_fstar(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(f'module TableOut\nopen FStar.IO\nlet _ = print_string "{body}"\n', raw, 'fstar64026')


def emit_pep8(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(
        f'         BR      main\n'
        f'tbl:     .ASCII  "{body}"\n'
        f'         .BYTE   0\n'
        f'main:    STRO    tbl,d\n'
        f'         STOP\n'
        f'         .END\n',
        raw,
        'pep864026',
    )


def emit_baysick(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(
        f'object TableOut extends Baysick {{\n'
        f'  def main(args: Array[String]) = {{\n'
        f'    10 PRINT "{body}";\n'
        f'    20 END\n'
        f'  }}\n'
        f'}}\n',
        raw,
        'baysick64026',
    )


def emit_croc(raw):
    body = _wrap_split(raw, _esc_dbl)
    return Source(f'write("{body}")\n', raw, 'croc64026')


def emit_emerald(raw):
    body = _wrap_split(raw, _esc_sgl)
    return Source(f"import core\ncore.print('{body}')\n", raw, 'emerald64026')


def py_wrap(t):
    pre, post = t.split(D, 1)
    code = f"import sys\nsys.stdout.write({pre!r} + '{D}' + {post!r})\n"
    return Source(code, getattr(t, 'raw', t), getattr(t, 'k', ''))


def js_wrap(t):
    pre, post = t.split(D, 1)
    code = f"std.out.puts({json.dumps(pre)} + '{D}' + {json.dumps(post)});\n"
    return Source(code, getattr(t, 'raw', t), getattr(t, 'k', ''))


labels = {
    'ats64026': ['ATS', 'ATS2/Postiats val, fun, implement main0(), conditionals and print! subset / CPython WASI'],
    'yorick64026': ['Yorick', 'Yorick func, loops, 1-based arrays, arithmetic and write command subset / CPython WASI'],
    'cixl64026': ['cixl', 'Cixl stack/Lisp let:, func:, refs, quote blocks and say/print subset / CPython WASI'],
    'gdb64026': ['GDB', 'GDB pure command-language define, set $, if/while loops and printf subset / CPython WASI'],
    'fstar64026': ['F*', 'F* module, let rec, match/with, arithmetic and FStar.IO.print_string subset / CPython WASI'],
    'pep864026': ['Pep8', 'Pep/8 16-bit assembly simulator, registers, branches, DECO, STRO and CHARO subset / CPython WASI'],
    'baysick64026': ['baysick', 'Baysick Scala-embedded line-numbered BASIC DSL, symbols and GOTO/IF subset / CPython WASI'],
    'croc64026': ['Croc', 'Croc local/function, numeric for/while, arrays/tables and write/writeln subset / CPython WASI'],
    'emerald64026': ['emerald-lang', 'Emerald prototypal objects, clone, def/while/if and core.print subset / CPython WASI'],
}

wrap = {
    'ats64026': emit_ats,
    'yorick64026': emit_yorick,
    'cixl64026': emit_cixl,
    'gdb64026': emit_gdb,
    'fstar64026': emit_fstar,
    'pep864026': emit_pep8,
    'baysick64026': emit_baysick,
    'croc64026': emit_croc,
    'emerald64026': emit_emerald,
}

bad = {
    'ats64026': [
        'val x = 10\n',  # missing implement main0 ()
        'implement main0 () = { val x = "unclosed\n }\n',
    ],
    'yorick64026': [
        'func broken(x) { return x + 1;\n',
        'write, unknown_var;\n',
    ],
    'cixl64026': [
        "let: a 1; let: a 2; $a say\n",  # rebinding disallowed in cixl
        "1 0 / say\n",
    ],
    'gdb64026': [
        'shell echo nope\n',  # host command forbidden
        'if 1\nprintf "unclosed"\n',
    ],
    'fstar64026': [
        'open FStar.IO\nlet _ = print_string "no module"\n',
        'module Bad\nlet x = 1 / 0\n',
    ],
    'pep864026': [
        'LDA 5,i\nSTOP\n',  # missing .END
        'BOGUS 1,i\n.END\n',
    ],
    'baysick64026': [
        'object Bad extends Baysick { def main(args: Array[String]) = {\n10 PRINT "hi"\n}\n',  # missing closing brace
        '10 GOTO 999\n20 END\n',
    ],
    'croc64026': [
        'function f(x) { return x + 1\n',
        'writeln(missing_ident)\n',
    ],
    'emerald64026': [
        'import core\ndef f : n\n  core.print(n)\n',  # missing end
        'import unknownmod\n',
    ],
}


def register(reg):
    reg(
        'ats64026', 'python', ['-B', '/tools/exp64026a.py', 'ats64026'],
        [
            ('#include "share/atspre_define.hats"\nimplement main0 () = {\n  val () = println! ("Hello, ATS!")\n}\n', 'Hello, ATS!\n'),
            ('fun fib (n: int): int = if n <= 1 then n else fib (n - 1) + fib (n - 2)\nimplement main0 () = {\n  val r = fib (7)\n  val () = println! ("fib7=", r)\n}\n', 'fib7=13\n'),
            ('fun fact (n: int): int = if n = 0 then 1 else n * fact (n - 1)\nimplement main0 () = {\n  val () = print! (fact (5), ":", 3 + 4 * 2)\n}\n', '120:11'),
            ('implement main0 () = {\n  val s = let val a = 9 val b = 4 in a * a - b end\n  val () = println! (if s > 70 then "big" else "small")\n}\n', 'big\n'),
        ],
        'ats-lang.sourceforge.net/DOCUMENT/INT2PROGINATS/HTML/book1.html',
    )
    reg(
        'yorick64026', 'python', ['-B', '/tools/exp64026a.py', 'yorick64026'],
        [
            ('write, format="%s\\n", "Hello Yorick";\n', 'Hello Yorick\n'),
            ('func sq_sum(n) {\n  local i, total;\n  total = 0;\n  for (i = 1; i <= n; i++) {\n    total += i^2;\n  }\n  return total;\n}\nwrite, format="s=%d\\n", sq_sum(4);\n', 's=30\n'),
            ('a = [10, 20, 30, 40];\na(3) = 99;\nwrite, a(1), sum(a), numberof(a);\n', '10 169 4\n'),
            ('x = 1;\nwhile (x < 20) {\n  x *= 3;\n}\nwrite, format="%d", x;\n', '27'),
        ],
        'github.com/LLNL/yorick',
    )
    reg(
        'cixl64026', 'python', ['-B', '/tools/exp64026a.py', 'cixl64026'],
        [
            ("use: (cx/io say);\n'hello cixl' upper say\n", 'HELLO CIXL\n'),
            ("let: (x y) 6 7;\n$x $y * 4 + say\n", '46\n'),
            ("func: fib(n Int)\n  $n 1 <= { $n } { $n 1 - fib $n 2 - fib + } if-else;\n8 fib say\n", '21\n'),
            ("let: acc 0 ref;\n5 { $acc @ 2 + $acc swap set } times\n$acc @ print\n", '10'),
        ],
        'github.com/basic-gongfu/cixl',
    )
    reg(
        'gdb64026', 'python', ['-B', '/tools/exp64026a.py', 'gdb64026'],
        [
            ('define countdown\n  set $i = $arg0\n  while $i >= 0\n    printf "%d ", $i\n    set $i = $i - 1\n  end\nend\ncountdown 3\n', '3 2 1 0 '),
            ('set $sum = 0\nset $k = 1\nwhile $k <= 10\n  set $sum = $sum + $k\n  set $k = $k + 1\nend\nprintf "sum=%d\\n", $sum\n', 'sum=55\n'),
            ('set $x = 12\nif $x > 10\n  printf "gt10"\nelse\n  printf "le10"\nend\n', 'gt10'),
            ('set $a = 5\nset $b = 9\nprint $a * $b\n', '$1 = 45\n'),
        ],
        'sourceware.org/gdb/current/onlinedocs/gdb.html/Sequences.html',
    )
    reg(
        'fstar64026', 'python', ['-B', '/tools/exp64026a.py', 'fstar64026'],
        [
            ('module HelloIO\nopen FStar.IO\nlet _ = print_string "Hello F*!\\n"\n', 'Hello F*!\n'),
            ('module Fib\nopen FStar.IO\nlet rec fib (n: int) : int = if n <= 1 then n else fib (n - 1) + fib (n - 2)\nlet _ = print_string (string_of_int (fib 8) ^ "\\n")\n', '21\n'),
            ('module MatchTest\nopen FStar.IO\nlet desc x = match x with\n  | 0 -> "zero"\n  | 1 -> "one"\n  | _ -> "many"\nlet _ = print_string (desc 0 ^ "," ^ desc 2)\n', 'zero,many'),
            ('module LetIn\nopen FStar.IO\nlet _ = let a = 7 in let b = 6 in print_int (a * b)\n', '42'),
        ],
        'github.com/FStarLang/FStar',
    )
    reg(
        'pep864026', 'python', ['-B', '/tools/exp64026a.py', 'pep864026'],
        [
            ('         STRO    msg,d\n         STOP\nmsg:     .ASCII  "Pep8 ok\\n\\0"\n         .END\n', 'Pep8 ok\n'),
            ('         LDA     15,i\n         ADDA    27,i\n         STA     res,d\n         DECO    res,d\n         CHARO   \'\\n\',i\n         STOP\nres:     .BLOCK  2\n         .END\n', '42\n'),
            ('         LDA     5,i\n         LDX     0,i\nloop:    ADDX    10,i\n         SUBA    1,i\n         BRGT    loop\n         STX     out,d\n         DECO    out,d\n         STOP\nout:     .WORD   0\n         .END\n', '50'),
            ('         CALL    greet\n         STOP\ngreet:   CHARO   \'H\',i\n         CHARO   \'i\',i\n         RET0\n         .END\n', 'Hi'),
        ],
        'github.com/StanWarford/pep8',
    )
    reg(
        'baysick64026', 'python', ['-B', '/tools/exp64026a.py', 'baysick64026'],
        [
            ('object Hi extends Baysick {\n  def main(args: Array[String]) = {\n    10 PRINT "Hello Baysick"\n    20 END\n  }\n}\n', 'Hello Baysick\n'),
            ('object Loop extends Baysick {\n  def main(args: Array[String]) = {\n    10 LET (\'i := 1)\n    20 LET (\'s := 0)\n    30 LET (\'s := \'s + \'i)\n    40 LET (\'i := \'i + 1)\n    50 IF \'i <= 5 THEN 30\n    60 PRINT "sum=" % \'s\n    70 END\n  }\n}\n', 'sum=15\n'),
            ('10 LET (\'x := -9)\n20 PRINT ABS(\'x) % "," % SQR(16);\n30 END\n', '9,4'),
            ('10 GOSUB 50\n20 PRINT "done"\n30 END\n50 PRINT "sub,"\n60 RETURN\n', 'sub,\ndone\n'),
        ],
        'github.com/fogus/baysick',
    )
    reg(
        'croc64026', 'python', ['-B', '/tools/exp64026a.py', 'croc64026'],
        [
            ('function greet(n) {\n  writeln("Hello, " ~ n)\n}\ngreet("Croc")\n', 'Hello, Croc\n'),
            ('local s = 0\nfor(i; 1, 6) {\n  s += i\n}\nwritefln("sum=%d", s)\n', 'sum=15\n'),
            ('local arr = [10, 20, 30, 40]\nlocal t = {a = 7, b = 3}\nwrite(#arr, ":", t.a * t.b)\n', '4:21'),
            ('local x = 1\nwhile(x < 16) {\n  x *= 2\n}\nwriteln(x)\n', '16\n'),
        ],
        'github.com/JarrettBillingsley/Croc',
    )
    reg(
        'emerald64026', 'python', ['-B', '/tools/exp64026a.py', 'emerald64026'],
        [
            ("import core\ncore.print('hello world\\n')\n", 'hello world\n'),
            ("import core\ndef fib : n\n  if (n == 0) return 0\n  if (n == 1) return 1\n  return fib(n - 1) + fib(n - 2)\nend\ncore.println(fib(8))\n", '21\n'),
            ("import core\nlet base = { val: 10 }\nlet derived = clone base\nderived.val = 32\ncore.print(base.val + derived.val)\n", '42'),
            ("import core\nlet n = 6\nlet steps = 0\nwhile (n != 1) do\n  if (n % 2 == 0) then\n    n = n / 2\n  else\n    n = 3 * n + 1\n  end\n  steps += 1\nend\ncore.println(steps)\n", '8\n'),
        ],
        'emeraldlang.github.io/emerald/',
    )

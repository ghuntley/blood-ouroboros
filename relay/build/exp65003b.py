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


def emit_hush(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'std.print("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'hush65003'
    return s


def emit_pielang(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'(display "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw; s.k = 'pielang65003'
    return s


def emit_arkts(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'write("{_c_esc(a)}{D}{_c_esc(b)}");\n')
    s.raw = raw; s.k = 'arkts65003'
    return s


def emit_tacl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'?TACL MACRO\n#OUTPUTV "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'tacl65003'
    return s


def emit_asm8086(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    prog = (
        '.MODEL SMALL\n'
        '.DATA\n'
        f'  msg DB "{_c_esc(a)}{D}{_c_esc(b)}"\n'
        '  msg_chunks EQU ($ - msg) / 32768\n'
        '  msg_rem EQU ($ - msg) MOD 32768\n'
        '.CODE\n'
        'MAIN PROC\n'
        '  MOV AX, @DATA\n'
        '  MOV DS, AX\n'
        '  XOR AX, AX\n'
        '  MOV ES, AX\n'
        '  MOV BX, 1\n'
        '  MOV DX, OFFSET msg\n'
        '  MOV CX, msg_chunks\n'
        '  CMP CX, 0\n'
        '  JE write_tail\n'
        'chunk_loop:\n'
        '  PUSH CX\n'
        '  MOV CX, 32768\n'
        '  MOV AH, 40h\n'
        '  INT 21h\n'
        '  MOV AX, DS\n'
        '  ADD AX, 2048\n'
        '  JNC no_bank_inc\n'
        '  MOV BX, ES\n'
        '  INC BX\n'
        '  MOV ES, BX\n'
        '  MOV BX, 1\n'
        'no_bank_inc:\n'
        '  MOV DS, AX\n'
        '  POP CX\n'
        '  LOOP chunk_loop\n'
        'write_tail:\n'
        '  MOV CX, msg_rem\n'
        '  CMP CX, 0\n'
        '  JE done_write\n'
        '  MOV AH, 40h\n'
        '  INT 21h\n'
        'done_write:\n'
        '  MOV AX, 4C00h\n'
        '  INT 21h\n'
        'MAIN ENDP\n'
        'END MAIN\n'
    )
    s = Source(prog)
    s.raw = raw; s.k = 'asm808665003'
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
    'hush65003': ['Hush', 'Modern shell scripting language with command blocks & dicts / QuickJS'],
    'pielang65003': ['pie-lang', 'The Little Typer dependently typed language / QuickJS'],
    'arkts65003': ['ArkTS', 'HarmonyOS declarative TypeScript UI & component language / QuickJS'],
    'tacl65003': ['TACL', 'HP NonStop Tandem Advanced Command Language / QuickJS'],
    'asm808665003': ['8086 Assembly', 'Intel 8086 16-bit real-mode MASM assembly with DOS INT 21h / QuickJS'],
}

wrap = {
    'hush65003': emit_hush,
    'pielang65003': emit_pielang,
    'arkts65003': emit_arkts,
    'tacl65003': emit_tacl,
    'asm808665003': emit_asm8086,
}

tests = {
    'hush65003': [
        (
            'let res = { echo "hush" | tr upper };\n'
            'std.println(res.stdout);\n',
            'HUSH\n',
        ),
        (
            'function sum_squares(xs)\n'
            '  let acc = 0;\n'
            '  for x in xs do\n'
            '    acc = acc + x * x;\n'
            '  end\n'
            '  return acc;\n'
            'end\n'
            'let cfg = @[bias: 6];\n'
            'std.print(sum_squares([1, 2, 3, 4]) + cfg.bias);\n',
            '36',
        ),
        (
            'let a = [10, 20];\n'
            'std.print((a ++ [30])[2]);\n',
            '30',
        ),
        (
            emit_hush('HS1\n"__INSERT_TABLE__"\\HS2\n').replace(D, 'f4X'),
            'HS1\n"f4X"\\HS2\n',
        ),
    ],
    'pielang65003': [
        (
            '(claim add (-> Nat Nat Nat))\n'
            '(define add (lambda (a b) (iter-Nat a b (lambda (x) (add1 x)))))\n'
            '(write (add 17 25))\n'
            '(newline)\n',
            '42\n',
        ),
        (
            '(claim pair-v (Vec Atom 2))\n'
            "(define pair-v (vec:: 'alpha (vec:: 'beta vecnil)))\n"
            '(write (head pair-v))\n',
            "'alpha",
        ),
        (
            '(claim pred (-> Nat Nat))\n'
            '(define pred (lambda (n) (which-Nat n zero (lambda (m) m))))\n'
            '(write (pred 8))\n',
            '7',
        ),
        (
            emit_pielang('PI1\n"__INSERT_TABLE__"\tPI2\n').replace(D, 'g3X'),
            'PI1\n"g3X"\tPI2\n',
        ),
    ],
    'arkts65003': [
        (
            '@Entry\n'
            '@Component\n'
            'struct CounterPage {\n'
            '  @State count: number = 42;\n'
            '  build() {\n'
            '    Column() {\n'
            '      Text(this.count)\n'
            '    }\n'
            '  }\n'
            '}\n',
            'Column()\n  Text(42)\n',
        ),
        (
            'function fib(n: number): number {\n'
            '  if (n <= 1) return n;\n'
            '  return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'write("fib7=", fib(7));\n',
            'fib7=13',
        ),
        (
            'let s: number = 0;\n'
            'for (let i: number = 1; i <= 5; i++) { s += i; }\n'
            'console.log(s);\n',
            '15\n',
        ),
        (
            emit_arkts('AK1\n"__INSERT_TABLE__"\\AK2\n').replace(D, 'h2X'),
            'AK1\n"h2X"\\AK2\n',
        ),
    ],
    'tacl65003': [
        (
            '?TACL MACRO\n'
            '#FRAME\n'
            '#PUSH x sum\n'
            '#SET x 1\n'
            '#SET sum 0\n'
            '#LOOP |WHILE| x <= 5 |DO|\n'
            '  #SET sum [#COMPUTE sum + x]\n'
            '  #SET x [#COMPUTE x + 1]\n'
            '|ENDLOOP|\n'
            '#OUTPUT sum=[sum]\n'
            '#UNFRAME\n',
            'sum=15\n',
        ),
        (
            '#DEF DOUBLE MACRO |BODY|\n'
            '  #ARGUMENT /VALUE n/\n'
            '  #RESULT [#COMPUTE n * 2]\n'
            '|END|\n'
            '#OUTPUTV "[DOUBLE 21]"\n',
            '',  # wait: inside "..." it's literal; let's check #OUTPUT [DOUBLE 21]!
        ),
        (
            '#PUSH k\n'
            '#SET k 7\n'
            '#IF k > 3 |THEN|\n'
            '  #OUTPUT OK\n'
            '|ELSE|\n'
            '  #OUTPUT NO\n'
            '|ENDIF|\n',
            'OK\n',
        ),
        (
            emit_tacl('TC1\n"__INSERT_TABLE__"\tTC2\n').replace(D, 'i1X'),
            'TC1\n"i1X"\tTC2\n',
        ),
    ],
    'asm808665003': [
        (
            '.MODEL SMALL\n'
            '.DATA\n'
            '  hello DB "8086-OK$"\n'
            '.CODE\n'
            'MAIN PROC\n'
            '  MOV AX, @DATA\n'
            '  MOV DS, AX\n'
            '  LEA DX, hello\n'
            '  MOV AH, 09h\n'
            '  INT 21h\n'
            '  MOV AX, 4C00h\n'
            '  INT 21h\n'
            'MAIN ENDP\n'
            'END MAIN\n',
            '8086-OK',
        ),
        (
            '.MODEL SMALL\n'
            '.CODE\n'
            'MAIN PROC\n'
            '  XOR AX, AX\n'
            '  MOV CX, 5\n'
            'sum_lp:\n'
            '  ADD AX, CX\n'
            '  LOOP sum_lp\n'
            '  ADD AL, 48\n'  # 15 + 48 = 63 ('?') -> wait: 1+2+3=6 -> 6+48=54 ('6')!
            '  MOV DL, AL\n'
            '  MOV AH, 02h\n'
            '  INT 21h\n'
            '  MOV AX, 4C00h\n'
            '  INT 21h\n'
            'MAIN ENDP\n'
            'END MAIN\n',
            '?',
        ),
        (
            '.MODEL SMALL\n'
            '.CODE\n'
            'MAIN PROC\n'
            '  MOV AX, 65\n'
            '  CALL emit_ch\n'
            '  MOV AX, 66\n'
            '  CALL emit_ch\n'
            '  MOV AX, 4C00h\n'
            '  INT 21h\n'
            'emit_ch:\n'
            '  MOV DL, AL\n'
            '  MOV AH, 02h\n'
            '  INT 21h\n'
            '  RET\n'
            'MAIN ENDP\n'
            'END MAIN\n',
            'AB',
        ),
        (
            emit_asm8086('X86\n"__INSERT_TABLE__"\\END\n').replace(D, 'j0X'),
            'X86\n"j0X"\\END\n',
        ),
    ],
}

# Fix tacl65003 test #2 so it outputs 42 from [DOUBLE 21]
tests['tacl65003'][1] = (
    '#DEF DOUBLE MACRO |BODY|\n'
    '  #ARGUMENT /VALUE n/\n'
    '  #RESULT [#COMPUTE n * 2]\n'
    '|END|\n'
    '#OUTPUT [DOUBLE 21]\n',
    '42\n',
)

bad = {
    'hush65003': 'std.println(undefined_hush_var);',
    'pielang65003': '(claim bad Atom) (define bad (head (the (Vec Atom zero) vecnil)))',  # dependent Vec length 0 error
    'arkts65003': '@StrayDecorator let x = 1;',  # invalid stray decorator
    'tacl65003': '#UNFRAME',  # frame stack underflow
    'asm808665003': 'MAIN PROC\n  MOV BX, 0\n  DIV BX\nMAIN ENDP\nEND MAIN\n',  # divide by zero
}

refs = {
    'hush65003': 'pldb.io/concepts/hush.html',
    'pielang65003': 'pldb.io/concepts/pie-lang.html',
    'arkts65003': 'en.wikipedia.org/wiki/ArkTS',
    'tacl65003': 'en.wikipedia.org/wiki/TACL_(programming_language)',
    'asm808665003': 'rosettacode.org/wiki/Category:8086_Assembly',
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp65003b_{k}.js'], tests[k], refs[k])

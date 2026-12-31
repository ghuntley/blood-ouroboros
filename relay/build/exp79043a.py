D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_heron(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('    print("' + _escape_c_double(left) + '");')
    stmts.append('    print("' + D + '");')
    if right:
        stmts.append('    print("' + _escape_c_double(right) + '");')
    prog = (
        'language heron:std:0.1;\n'
        'module heron:relay:0.1 {\n'
        '  function main() {\n'
        + '\n'.join(stmts) + '\n'
        '  }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_vyne(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('out("' + _escape_c_double(left) + '");')
    stmts.append('out("' + D + '");')
    if right:
        stmts.append('out("' + _escape_c_double(right) + '");')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_hawk(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('  printf "%s", "' + _escape_c_double(left) + '"')
    stmts.append('  printf "%s", "' + D + '"')
    if right:
        stmts.append('  printf "%s", "' + _escape_c_double(right) + '"')
    prog = 'BEGIN {\n' + '\n'.join(stmts) + '\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_kasm(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    data_lines = []
    text_lines = []
    if left:
        data_lines.append('p_left: .asciiz "' + _escape_c_double(left) + '"')
        text_lines.extend(['  li $a0, 6', '  la $a1, p_left', '  sys'])
    data_lines.append('p_tbl: .asciiz "' + D + '"')
    text_lines.extend(['  li $a0, 6', '  la $a1, p_tbl', '  sys'])
    if right:
        data_lines.append('p_right: .asciiz "' + _escape_c_double(right) + '"')
        text_lines.extend(['  li $a0, 6', '  la $a1, p_right', '  sys'])
    text_lines.extend(['  li $a0, 0', '  li $a1, 0', '  sys'])
    prog = '.data\n' + '\n'.join(data_lines) + '\n.text\n' + '\n'.join(text_lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_phox(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('print "' + _escape_c_double(left) + '";')
    stmts.append('print "' + D + '";')
    if right:
        stmts.append('print "' + _escape_c_double(right) + '";')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'heron79043': ['heron-language', 'Heron pure functional type-inferred language (module, operator overloads, ArrayBuilder, dot-calls) / QuickJS WASI'],
    'vyne79043': ['vyne', 'Vyne C-shaped numerical language (through loops, interfaces, groups, enums, regions, pipelines) / QuickJS WASI'],
    'hawk79043': ['hawk', 'Hawk Go/PHP-flavored Awk dialect (BEGIN/END, for k, v in m, len, fields, printf) / QuickJS WASI'],
    'kasm79043': ['kasm', 'KASM MIPS-like virtual machine & assembler (.data/.text/.macro/pseudoinstructions/syscalls) / QuickJS WASI'],
    'phox79043': ['phox', 'Phox ML-family functional language (ADTs, match, traits, pipelines, sections, iterators) / QuickJS WASI'],
}

wrap = {
    'heron79043': emit_heron,
    'vyne79043': emit_vyne,
    'hawk79043': emit_hawk,
    'kasm79043': emit_kasm,
    'phox79043': emit_phox,
}

tests = {
    'heron79043': [
        (
            'language heron:std:0.1;\n'
            'module heron:demo:0.1 {\n'
            '  function sqr(x) = x * x;\n'
            '  function multiply(x, y) = x * y;\n'
            '  function sum(xs) = xs.reduce(0, op+);\n'
            '  function main() {\n'
            '    print(6.sqr);\n'
            '    print(",");\n'
            '    print(6.multiply(7));\n'
            '    print(",");\n'
            '    print((1..6).sum);\n'
            '  }\n'
            '}\n',
            '36,42,15',
        ),
        (
            'language heron:std:0.1;\n'
            'module heron:arrays:0.1 {\n'
            '  function main() {\n'
            '    var xs = [1, 2, 3].mutable;\n'
            '    xs[0] = 5;\n'
            '    xs.setAt(0, 99);\n'
            '    xs = xs.push(9);\n'
            '    var ys = xs.immutable.map((x) => x * 2).filter((x) => x > 4);\n'
            '    print(ys);\n'
            '  }\n'
            '}\n',
            '[10, 6, 18]',
        ),
        (
            'language heron:std:0.1;\n'
            'module heron:loops:0.1 {\n'
            '  function fact(n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '  }\n'
            '  function main() {\n'
            '    var acc = 0;\n'
            '    for (var x in 1..5) acc += x;\n'
            '    var i = 0;\n'
            '    do { i++; } while (i < 3);\n'
            '    print(fact(5) + acc + i);\n'
            '  }\n'
            '}\n',
            '133',
        ),
    ],
    'vyne79043': [
        (
            'interface Circle {\n'
            '  r :: Float64;\n'
            '  area() -> Float64 { return r * r * 3.0; }\n'
            '}\n'
            'group Geom {\n'
            '  const SCALE :: Int64 := 2;\n'
            '  fn double_val(x :: Int64) -> Int64 { return x * SCALE; }\n'
            '}\n'
            'enum Color { RED = 0, GREEN, BLUE, }\n'
            'c := Circle(4.0);\n'
            'sq := through i :: 1..4 -> collect { i * i };\n'
            'out(string(int64(c.area())) + ":" + string(Geom.double_val(Color.BLUE)) + ":" + string(sq));\n',
            '48:4:[1, 4, 9, 16]',
        ),
        (
            'fn bump(x :: Int64) -> Int64 { return x + 10; }\n'
            'res := 5 |> bump;\n'
            'name := null ?? "vyne";\n'
            'bits := (0x0F & 0x06) | (1 << 3);\n'
            'try {\n'
            '  throw "boom";\n'
            '} catch (err) {\n'
            '  out(name + ":" + string(err) + ":" + string(res) + ":" + string(bits));\n'
            '}\n',
            'vyne:boom:15:14',
        ),
        (
            'ruleset { type_check = "strict" };\n'
            'fn max_of<T>(a :: T, b :: T) -> T {\n'
            '  if a > b { return a; }\n'
            '  return b;\n'
            '}\n'
            'region scratch_test {\n'
            '  scratch buf :: Int64[4];\n'
            '  i :: Int64 := 0;\n'
            '  while i < 4 {\n'
            '    buf[i] = i * 3;\n'
            '    i = i + 1;\n'
            '  }\n'
            '  out(string(max_of<Int64>(buf[2], buf[3])));\n'
            '}\n',
            '9',
        ),
    ],
    'hawk79043': [
        (
            'BEGIN {\n'
            '  m["snack"] += 1.5\n'
            '  m["coffee"] += 2.5\n'
            '  m["snack"] += 0.5\n'
            '  total = 0\n'
            '  for k, v in m {\n'
            '    total += v\n'
            '    printf "%s=%.1f;", k, v\n'
            '  }\n'
            '  printf "n=%d,tot=%.1f", len(m), total\n'
            '}\n',
            'snack=2.0;coffee=2.5;n=2,tot=4.5',
        ),
        (
            'BEGIN {\n'
            '  $0 = "120 apple\\n250 banana\\n180 cherry\\n310 date"\n'
            '}\n'
            '$1 > 200 {\n'
            '  printf "%d:%s\\n", NR, $2\n'
            '}\n'
            'END {\n'
            '  printf "rows=%d", NR\n'
            '}\n',
            '2:banana\n4:date\nrows=4',
        ),
        (
            'func fib(n) {\n'
            '  if n <= 1 {\n'
            '    return n\n'
            '  }\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'BEGIN {\n'
            '  sum = 0\n'
            '  for i = 1; i <= 7; i++ {\n'
            '    if i == 4 {\n'
            '      continue\n'
            '    }\n'
            '    sum += fib(i)\n'
            '  }\n'
            '  print "sum", sum\n'
            '}\n',
            'sum 30\n',
        ),
    ],
    'kasm79043': [
        (
            '.text\n'
            '  li $t0, 1\n'
            '  clr $t1\n'
            '  li $t2, 10\n'
            'loop:\n'
            '  add $t1, $t1, $t0\n'
            '  addi $t0, $t0, 1\n'
            '  ble $t0, $t2, loop\n'
            '  li $a0, 2\n'
            '  copy $a1, $t1\n'
            '  sys\n'
            '  li $a0, 4\n'
            '  li $a1, 10\n'
            '  sys\n'
            '  li $a0, 0\n'
            '  clr $a1\n'
            '  sys\n',
            '55\n',
        ),
        (
            '.define LIMIT 5\n'
            '.macro PRINT_INT(reg)\n'
            '  li $a0, 2\n'
            '  copy $a1, reg\n'
            '  sys\n'
            '.end\n'
            '.text\n'
            '  li $a1, LIMIT\n'
            '  call fact\n'
            '  PRINT_INT($v0)\n'
            '  li $a0, 0\n'
            '  clr $a1\n'
            '  sys\n'
            'fact:\n'
            '  enter\n'
            '  li $t0, 1\n'
            '  ble $a1, $t0, fact_base\n'
            '  pushw $a1\n'
            '  addi $a1, $a1, -1\n'
            '  call fact\n'
            '  popw $t1\n'
            '  mult $v0, $v0, $t1\n'
            '  ret\n'
            'fact_base:\n'
            '  li $v0, 1\n'
            '  ret\n',
            '120',
        ),
        (
            '.data\n'
            'nums: .word 10, 20, 30\n'
            'msg: .asciiz "sum="\n'
            '.text\n'
            '  li $a0, 6\n'
            '  la $a1, msg\n'
            '  sys\n'
            '  la $t0, nums\n'
            '  lw $t1, 0($t0)\n'
            '  lw $t2, 4($t0)\n'
            '  lw $t3, 8($t0)\n'
            '  add $t1, $t1, $t2\n'
            '  add $t1, $t1, $t3\n'
            '  li $a0, 2\n'
            '  copy $a1, $t1\n'
            '  sys\n'
            '  li $a0, 0\n'
            '  clr $a1\n'
            '  sys\n',
            'sum=60',
        ),
    ],
    'phox79043': [
        (
            'let rec fact = \\n.\n'
            '  if (0 == n) 1 else n * fact (n - 1);\n'
            'let pipe_fact = counter 1 |> take 5 |> fold (*) 1;\n'
            'let evens = counter 1 |> filter (|(% 2) >> |(== 0)) |> take 4 |> collect @[];\n'
            'println (fact 6);\n'
            'println pipe_fact;\n'
            'println evens;\n',
            '720\n120\n@[2, 4, 6, 8]\n',
        ),
        (
            'type Option a = Some a | None;\n'
            'let getOrZero = \\opt. match (opt) {\n'
            '  Some x => x,\n'
            '  None => 0\n'
            '};\n'
            'let sum = (getOrZero (Some 42)) + (getOrZero None);\n'
            'sum\n',
            '=> 42: Int\n',
        ),
        (
            'let loop_fact = \\n. {\n'
            '  let init = (1, n);\n'
            '  let pred = \\(_, k). 0 < k;\n'
            '  let upd = \\(a, k). (a * k, k - 1);\n'
            '  let (res, _) = for init pred upd;\n'
            '  res\n'
            '};\n'
            'let r = @{ x = 3, y = 4 };\n'
            'let normSq = \\x.\\y. x * x + y * y;\n'
            'print (loop_fact 4);\n'
            'print ":";\n'
            'print (r.x `normSq` r.y);\n',
            '24:25',
        ),
    ],
}

bad = {
    'heron79043': 'module broken:one:0.1 { function main() { var x = 1; } }\n',
    'vyne79043': 'ruleset { type_check = "strict" };\nx := 1;\n',
    'hawk79043': 'BEGIN { if { print 1 } }\n',
    'kasm79043': '.text\n  jal missing_label\n',
    'phox79043': 'let x = 1 + ;\n',
}


def register(reg):
    reg(
        'heron79043',
        'qjs',
        ['--std', '--script', '/tools/exp79043a_heron79043.js'],
        tests['heron79043'],
        'github.com/cdiggins/heron-language',
    )
    reg(
        'vyne79043',
        'qjs',
        ['--std', '--script', '/tools/exp79043a_vyne79043.js'],
        tests['vyne79043'],
        'github.com/t2ncay/vyne',
    )
    reg(
        'hawk79043',
        'qjs',
        ['--std', '--script', '/tools/exp79043a_hawk79043.js'],
        tests['hawk79043'],
        'github.com/mibk/hawk',
    )
    reg(
        'kasm79043',
        'qjs',
        ['--std', '--script', '/tools/exp79043a_kasm79043.js'],
        tests['kasm79043'],
        'github.com/widberg/kasm',
    )
    reg(
        'phox79043',
        'qjs',
        ['--std', '--script', '/tools/exp79043a_phox79043.js'],
        tests['phox79043'],
        'github.com/mori0091/phox',
    )

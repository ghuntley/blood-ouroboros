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
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_mojo(raw):
    left, right = raw.split(D)
    parts = ['fn main():\n']
    for ch in _chunk(left):
        parts.append('    print("' + _esc_dq(ch) + '", end="")\n')
    parts.append('    print("' + D + '", end="")\n')
    for ch in _chunk(right):
        parts.append('    print("' + _esc_dq(ch) + '", end="")\n')
    return _make_source(raw, ''.join(parts), 'mojo64015')


def emit_solidity(raw):
    left, right = raw.split(D)
    parts = ['pragma solidity ^0.8.26;\ncontract Emit {\n  function main() public {\n']
    for ch in _chunk(left):
        parts.append('    prints("' + _esc_dq(ch) + '");\n')
    parts.append('    prints("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    prints("' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'solidity64015')


def emit_nextflow(raw):
    left, right = raw.split(D)
    parts = ['nextflow.enable.dsl = 2\nworkflow {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '")\n')
    parts.append('  print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '")\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'nextflow64015')


def emit_farnsworth(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('prints("' + _esc_dq(ch) + '")\n')
    parts.append('prints("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('prints("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'farnsworth64015')


def emit_gooo(raw):
    left, right = raw.split(D)
    parts = ['package emit\nnamespace emit_ns\n']
    for ch in _chunk(left):
        parts.append('prints("' + _esc_dq(ch) + '")\n')
    parts.append('prints("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('prints("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'gooo64015')


def emit_arpa(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('yaz("' + _esc_dq(ch) + '");\n')
    parts.append('yaz("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('yaz("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'arpa64015')


def emit_toffeescript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('writes("' + _esc_dq(ch) + '")\n')
    parts.append('writes("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('writes("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'toffeescript64015')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'mojo64015': emit_mojo,
    'solidity64015': emit_solidity,
    'nextflow64015': emit_nextflow,
    'farnsworth64015': emit_farnsworth,
    'gooo64015': emit_gooo,
    'arpa64015': emit_arpa,
    'toffeescript64015': emit_toffeescript,
}

SPECS = {
    'mojo64015': (
        'Mojo',
        'Modular systems/AI language with strict fn/let/var/raises, def, struct methods and print(..., end="") / CPython WASI',
        'https://en.wikipedia.org/wiki/Mojo_(programming_language)',
        [
            (
                'struct BankAccount:\n'
                '    var balance: Int\n'
                '    fn __init__(out self, init_bal: Int):\n'
                '        self.balance = init_bal\n'
                '    fn withdraw(mut self, amt: Int) raises:\n'
                '        if amt > self.balance:\n'
                '            raise "Insufficient"\n'
                '        self.balance -= amt\n'
                'fn main():\n'
                '    var acct = BankAccount(100)\n'
                '    try:\n'
                '        acct.withdraw(40)\n'
                '        print("BAL=", acct.balance, sep="")\n'
                '    except err:\n'
                '        print("ERR=", err, sep="")\n',
                'BAL=60\n',
            ),
            (
                'fn fact(n: Int) -> Int:\n'
                '    var acc: Int = 1\n'
                '    for i in range(1, n + 1):\n'
                '        acc *= i\n'
                '    return acc\n'
                'fn main():\n'
                '    let res: Int = fact(6)\n'
                '    print(res)\n',
                '720\n',
            ),
            (
                'fn bad_div(a: Int, b: Int) raises -> Int:\n'
                '    if b == 0:\n'
                '        raise "ZERO"\n'
                '    return a / b\n'
                'fn main():\n'
                '    try:\n'
                '        print(bad_div(10, 0))\n'
                '    except e:\n'
                '        print("CAUGHT:", e, sep="")\n',
                'CAUGHT:ZERO\n',
            ),
            (
                emit_mojo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'fn main():\n    let x: Int = 5\n    x = 6\n',
    ),
    'solidity64015': (
        'Solidity',
        'Ethereum smart contract language with pragma, contract, mapping, event/emit, require revert and @tx calls / CPython WASI',
        'https://en.wikipedia.org/wiki/Solidity',
        [
            (
                'pragma solidity ^0.8.26;\n'
                'contract Vault {\n'
                '  mapping(address => uint256) public balances;\n'
                '  event Deposit(address who, uint256 amt);\n'
                '  function deposit(uint256 amt) public {\n'
                '    require(amt > 0, "positive");\n'
                '    balances[msg.sender] += amt;\n'
                '    emit Deposit(msg.sender, amt);\n'
                '  }\n'
                '  function getBalance(address a) public view returns (uint256) {\n'
                '    return balances[a];\n'
                '  }\n'
                '}\n'
                '// @tx Alice:deposit(50)\n'
                '// @tx Alice:deposit(25)\n'
                '// @tx getBalance(Alice)\n',
                'Deposit(Alice, 50)\nDeposit(Alice, 25)\n75\n',
            ),
            (
                'pragma solidity ^0.8.26;\n'
                'contract Counter {\n'
                '  uint256 public count = 10;\n'
                '  function bump(uint256 n) public returns (uint256) {\n'
                '    for (uint256 i = 0; i < n; i++) {\n'
                '      count += 2;\n'
                '    }\n'
                '    return count;\n'
                '  }\n'
                '}\n'
                '// @tx bump(4)\n',
                '18\n',
            ),
            (
                'pragma solidity ^0.8.26;\n'
                'contract Fib {\n'
                '  function fib(uint256 n) public returns (uint256) {\n'
                '    if (n <= 1) return n;\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '  }\n'
                '  function main() public {\n'
                '    prints("F7="); println(fib(7));\n'
                '  }\n'
                '}\n',
                'F7=13\n',
            ),
            (
                emit_solidity('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'pragma solidity ^0.8.26;\ncontract Fail {\n  function main() public { require(1 == 2, "revert"); }\n}\n',
    ),
    'nextflow64015': (
        'Nextflow',
        'Bioinformatics DSL2 dataflow pipeline language with Channel.of, process input/output/exec, workflow and .view / CPython WASI',
        'https://pldb.io/concepts/nextflow.html',
        [
            (
                'nextflow.enable.dsl = 2\n'
                'process GREET {\n'
                '  input:\n'
                '  val name\n'
                '  output:\n'
                '  val msg\n'
                '  exec:\n'
                '  msg = "HELLO_" + name.toUpperCase()\n'
                '}\n'
                'workflow {\n'
                "  ch = Channel.of('alice', 'bob')\n"
                '  out = GREET(ch)\n'
                '  out.view { r -> r }\n'
                '}\n',
                'HELLO_ALICE\nHELLO_BOB\n',
            ),
            (
                'nextflow.enable.dsl = 2\n'
                'process SQUARE {\n'
                '  input:\n'
                '  val n\n'
                '  output:\n'
                '  val sq\n'
                '  exec:\n'
                '  sq = n * n\n'
                '}\n'
                'workflow {\n'
                '  nums = Channel.of(2, 3, 5)\n'
                '  res = nums | SQUARE | map { v -> v + 1 }\n'
                '  res.view { x -> "V=" + x }\n'
                '}\n',
                'V=5\nV=10\nV=26\n',
            ),
            (
                'nextflow.enable.dsl = 2\n'
                'params.scale = 3\n'
                'workflow {\n'
                '  Channel.of(4, 7).map { x -> x * params.scale }.view\n'
                '}\n',
                '12\n21\n',
            ),
            (
                emit_nextflow('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'nextflow.enable.dsl = 2\nworkflow { print(undefined_var) }\n',
    ),
    'farnsworth64015': (
        'Farnsworth',
        'Dimensional-analysis & physical-unit calculator language with SI dimensions, -> conversions, defun and loops / CPython WASI',
        'https://esolangs.org/wiki/Farnsworth',
        [
            (
                'var d = 5 m + 50 cm\n'
                'print("D_CM=", d -> cm)\n'
                'print("VEL=", (100 m / 10 s))\n',
                'D_CM=550\nVEL=10 m/s\n',
            ),
            (
                'defun kinetic(mass, vel) = 0.5 * mass * vel * vel\n'
                'print(kinetic(2 kg, 3 m / s))\n',
                '9 m^2*kg/s^2\n',
            ),
            (
                'var i = 1\n'
                'var total = 0 s\n'
                'while i <= 4 {\n'
                '  total = total + (i * 15 s)\n'
                '  i = i + 1\n'
                '}\n'
                'print("MIN=", total -> min)\n',
                'MIN=2.5\n',
            ),
            (
                emit_farnsworth('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'print(5 m + 2 s)\n',
    ),
    'gooo64015': (
        'Gooo',
        'Go Of Ontology metaprogramming language with package, namespace, entity URI bindings and activity computations / CPython WASI',
        'https://pldb.io/concepts/gooo.html',
        [
            (
                'package leapyear\n'
                'namespace rosetta_leap_year\n'
                'entity Integer id "gooo://std/integer"\n'
                'entity Boolean id "gooo://std/boolean"\n'
                'activity IsLeapYear(Integer) -> Boolean\n'
                '  id "gooo://examples/leap-year/IsLeapYear"\n'
                '  computes `return input > 0 && (input % 400 == 0 || (input % 4 == 0 && input % 100 != 0))`\n'
                'run IsLeapYear(1900)\n'
                'run IsLeapYear(2000)\n'
                'run IsLeapYear(2024)\n',
                'false\ntrue\ntrue\n',
            ),
            (
                'package math\n'
                'namespace arith\n'
                'entity Integer id "gooo://std/integer"\n'
                'activity Poly(Integer, Integer) -> Integer\n'
                '  id "gooo://examples/Poly"\n'
                '  computes `return arg0 * arg0 + 2 * arg1`\n'
                'run Poly(5, 8)\n',
                '41\n',
            ),
            (
                'package str\n'
                'namespace util\n'
                'entity Integer id "gooo://std/integer"\n'
                'activity Scale(Integer) -> Integer id "gooo://examples/Scale" computes `return input * 7`\n'
                'run Scale(6)\n',
                '42\n',
            ),
            (
                emit_gooo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'package bad\nnamespace n\nactivity F(UnknownEntity) -> UnknownEntity id "u" computes `return input`\n',
    ),
    'arpa64015': (
        'ARPA',
        'BeratARPA Turkish-keyword imperative language (sayi, metin, mantik, eger/degilse, iken, fonksiyon, yazdir/yaz) / CPython WASI',
        'https://pldb.io/concepts/arpa.html',
        [
            (
                'sayi x = 10;\n'
                'sayi y = 20;\n'
                'eger (x < y ve dogru) {\n'
                '  yazdir("KUCUK");\n'
                '} degilse {\n'
                '  yazdir("BUYUK");\n'
                '}\n',
                'KUCUK\n',
            ),
            (
                'fonksiyon fakt(sayi n) {\n'
                '  eger (n <= 1) {\n'
                '    dondur 1;\n'
                '  }\n'
                '  dondur n * fakt(n - 1);\n'
                '}\n'
                'yazdir(fakt(5));\n',
                '120\n',
            ),
            (
                'sayi i = 1;\n'
                'sayi top = 0;\n'
                'iken (i <= 6) {\n'
                '  top += i;\n'
                '  i += 1;\n'
                '}\n'
                'yazdir("TOP=", top);\n',
                'TOP=21\n',
            ),
            (
                emit_arpa('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'yazdir(tanimsiz_degisken);\n',
    ),
    'toffeescript64015': (
        'ToffeeScript',
        'Asynchronous CPS CoffeeScript dialect with ! / !! auto-callback operators inside control flow and loops / CPython WASI',
        'https://pldb.io/concepts/toffeescript.html',
        [
            (
                'fetchPair = (x, cb) ->\n'
                '    cb(x * 2, x + 10)\n'
                'runMain = ->\n'
                '    a, b = fetchPair! 7\n'
                '    console.log a, b\n'
                'runMain()\n',
                '14 17\n',
            ),
            (
                'stepAsync = (v, cb) ->\n'
                '    cb(v + 3)\n'
                'loopDemo = ->\n'
                '    i = 0\n'
                '    acc = 0\n'
                '    while i < 4\n'
                '        acc = stepAsync! acc\n'
                '        i += 1\n'
                '    console.log acc\n'
                'loopDemo()\n',
                '12\n',
            ),
            (
                'checkAsync = (n, cb) ->\n'
                '    cb(n * n)\n'
                'branchDemo = ->\n'
                '    r = checkAsync! 6\n'
                '    if r > 30\n'
                '        console.log "BIG", r\n'
                '    else\n'
                '        console.log "SMALL", r\n'
                'branchDemo()\n',
                'BIG 36\n',
            ),
            (
                emit_toffeescript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'f = (x) ->\n    return x\ny = f! 5\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64015a.py', k], tests, ref)

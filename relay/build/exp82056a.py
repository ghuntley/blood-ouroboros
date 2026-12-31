D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_saba(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            raise ValueError(f'SabaLang string does not support control byte 0x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_nadra(raw):
    if not raw.endswith('\n'):
        raise ValueError('nadra print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    return _make_source(raw, f'print("{body}")\n', 'nadra82056')


def emit_sabalang(raw):
    if not raw.endswith('\n'):
        raise ValueError('sabalang log wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _escape_saba(left) + D + _escape_saba(right)
    src = (
        'bot "ouro" {\n'
        '  intents guilds\n'
        '}\n'
        'on ready {\n'
        f'  log "{body}"\n'
        '}\n'
    )
    return _make_source(raw, src, 'sabalang82056')


def emit_oren(raw):
    if not raw.endswith('\n'):
        raise ValueError('oren print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    src = (
        'fn main() {\n'
        f'    print("{body}")\n'
        '    exit(0)\n'
        '}\n'
        'main()\n'
    )
    return _make_source(raw, src, 'oren82056')


def emit_mfox(raw):
    if not raw.endswith('\n'):
        raise ValueError('mfox io.print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    src = (
        'import io;\n'
        'def main() -> Null! {\n'
        f'    io.print("{body}");\n'
        '}\n'
    )
    return _make_source(raw, src, 'mfox82056')


def emit_gorth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _escape_c_double(left) + D + _escape_c_double(right)
    src = (
        'include "std.gorth"\n'
        'func main : int do\n'
        f'  "{body}" puts\n'
        '  0\n'
        'end\n'
    )
    return _make_source(raw, src, 'gorth82056')


def _bisaya_encode_half(s):
    tokens = []
    buf = []
    for c in s:
        if c == '\n':
            if buf:
                tokens.append('"' + ''.join(buf) + '"')
                buf = []
            tokens.append('$')
        elif c == '"':
            if buf:
                tokens.append('"' + ''.join(buf) + '"')
                buf = []
            tokens.append('["]')
        elif ord(c) < 32 and c != '\t':
            raise ValueError(f'bisaya string cannot encode control byte 0x{ord(c):02x}')
        else:
            buf.append(c)
    if buf:
        tokens.append('"' + ''.join(buf) + '"')
    return tokens


def emit_bisaya(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Build tokens keeping D contiguous inside a double-quoted string literal
    ltoks = _bisaya_encode_half(left)
    rtoks = _bisaya_encode_half(right)
    # Merge D with adjacent string literal pieces if possible
    if ltoks and ltoks[-1].startswith('"'):
        mid = ltoks.pop()[:-1] + D
    else:
        mid = '"' + D
    if rtoks and rtoks[0].startswith('"'):
        mid = mid + rtoks.pop(0)[1:]
    else:
        mid = mid + '"'
    all_toks = ltoks + [mid] + rtoks
    src = 'SUGOD\nIPAKITA: ' + ' & '.join(all_toks) + '\nKATAPUSAN\n'
    return _make_source(raw, src, 'bisaya82056')


wrap = {
    'nadra82056': emit_nadra,
    'sabalang82056': emit_sabalang,
    'oren82056': emit_oren,
    'mfox82056': emit_mfox,
    'gorth82056': emit_gorth,
    'bisaya82056': emit_bisaya,
}


# ---------------------------------------------------------------------
# Positive & Negative Test Suites
# ---------------------------------------------------------------------
_NADRA_1 = (
    'def factorial(n) -> int\n'
    '    result = 1\n'
    '    for i in 1..(n + 1) do\n'
    '        result *= i\n'
    '    done\n'
    '    return result\n'
    'enddef\n'
    'if __name__ == "__main__" then\n'
    '    print(factorial(5))\n'
    'endif\n'
)

_NADRA_2 = (
    'struct Vector\n'
    '    x: int\n'
    '    y: int\n'
    '    def __repr__(self) -> String\n'
    '        return "[" + self.x + "," + self.y + "]"\n'
    '    enddef\n'
    '    def dot(self, other) -> int\n'
    '        return self.x * other.x + self.y * other.y\n'
    '    enddef\n'
    'endstruct\n'
    'v1 = Vector(3, 4)\n'
    'v2 = Vector(5, 6)\n'
    'print(v1, v1.dot(v2))\n'
)

_NADRA_3 = (
    'nums = [1, 2, 3, 4]\n'
    'sq = nums.map((n) -> n ** 2)\n'
    'total = 0\n'
    'i = 0\n'
    'while i < len(sq) do\n'
    '    total += sq[i]\n'
    '    i += 1\n'
    'done\n'
    'if total % 2 == 0 then\n'
    '    print("Even")\n'
    'else\n'
    '    print("Odd")\n'
    'endif\n'
)

_SABA_1 = (
    'bot "calc" {\n'
    '  intents guilds, guild_messages\n'
    '}\n'
    'store guild {\n'
    '  greetings: number default 2\n'
    '}\n'
    'on ready {\n'
    '  let x = 1 + 2\n'
    '  x = x * 3\n'
    '  guild_store.greetings += x\n'
    '  if x >= 9 and not false {\n'
    '    log "sum=" + guild_store.greetings\n'
    '  } else {\n'
    '    log "small"\n'
    '  }\n'
    '}\n'
)

_SABA_2 = (
    'bot "interp" {\n'
    '  intents guilds\n'
    '}\n'
    'fn double(n) {\n'
    '  return n * 2\n'
    '}\n'
    'on ready {\n'
    '  let msg = "hello world"\n'
    '  if msg contains "world" {\n'
    '    log "bot={bot.name} v={double(21)}"\n'
    '  }\n'
    '  stop\n'
    '  log "unreachable"\n'
    '}\n'
)

_SABA_3 = (
    'bot "loop" {\n'
    '  intents guilds\n'
    '}\n'
    'on ready {\n'
    '  let rec = {"title": "Saba"}\n'
    '  let acc = 0\n'
    '  let i = 1\n'
    '  while i <= 5 {\n'
    '    acc += i\n'
    '    i += 1\n'
    '  }\n'
    '  log dict_get(rec, "title", "") + ":" + acc\n'
    '}\n'
)

_OREN_1 = (
    'import bytes "std:bytes"\n'
    'fn main() {\n'
    '    var digest = bytes.from_string("hello").sha256().hex()\n'
    '    print(digest)\n'
    '    exit(0)\n'
    '}\n'
    'main()\n'
)

_OREN_2 = (
    'fn fib(n) {\n'
    '    if n <= 1 { return n }\n'
    '    return fib(n - 1) + fib(n - 2)\n'
    '}\n'
    'fn main() {\n'
    '    var items = [10, 20, 30]\n'
    '    var total = 0\n'
    '    for x in items {\n'
    '        total += x\n'
    '    }\n'
    '    print(fib(7), total)\n'
    '    exit(0)\n'
    '}\n'
    'main()\n'
)

_OREN_3 = (
    'fn make_adder(k) {\n'
    '    return fn(x) { return x + k }\n'
    '}\n'
    'fn main() {\n'
    '    var add5 = make_adder(5)\n'
    '    var m = {"a": add5(37)}\n'
    '    print(m["a"])\n'
    '}\n'
    'main()\n'
)

_MFOX_1 = (
    'import io;\n'
    'class Player {\n'
    '    name: str;\n'
    '    health: int = 100;\n'
    '    def __init__(self, name: str) { self.name = name; }\n'
    '    def __str__(readonly self) -> str { return f"{self.name} ({self.health} HP)"; }\n'
    '}\n'
    'def find(players: Player[], name: str) -> Player? {\n'
    '    for (p in players) {\n'
    '        if (p.name == name) return p;\n'
    '    }\n'
    '    return null;\n'
    '}\n'
    'def main() -> Null! {\n'
    '    players := [Player("Zoe"), Player("Sam")];\n'
    '    if (sam := find(players, "Sam")) sam.health -= 30;\n'
    '    io.print(players[1]);\n'
    '    level := try "12".to_int();\n'
    '    io.print(f"level {level}");\n'
    '    bad := "x2".to_int() catch 0;\n'
    '    io.print(bad);\n'
    '}\n'
)

_MFOX_2 = (
    'import io;\n'
    'def score(word: str, bonus: int = 0) -> int {\n'
    '    return word.len * 10 + bonus;\n'
    '}\n'
    'def main() -> Null! {\n'
    '    io.print(score("XX"));\n'
    '    io.print(score("XX", bonus: 5));\n'
    '}\n'
)

_MFOX_3 = (
    'import io;\n'
    'def main() -> Null! {\n'
    '    i := 1;\n'
    '    acc := 1;\n'
    '    while (i <= 6) {\n'
    '        acc *= i;\n'
    '        i += 1;\n'
    '    }\n'
    '    io.print(acc);\n'
    '}\n'
)

_GORTH_1 = (
    'include "std.gorth"\n'
    'func factorial int : int do\n'
    '  if dup 2 < do\n'
    '    drop\n'
    '    1 return\n'
    '  end\n'
    '  dup 1 - factorial\n'
    '  *\n'
    'end\n'
    'func main : int do\n'
    '  5 factorial puti\n'
    '  10 putc\n'
    '  0\n'
    'end\n'
)

_GORTH_2 = (
    'include "std.gorth"\n'
    'const N 16 end\n'
    'alloc buf N end\n'
    'func main : int do\n'
    '  65 buf !8\n'
    '  66 buf 1 + !8\n'
    '  0 buf 2 + !8\n'
    '  buf dup strlen puts\n'
    '  2\n'
    '  if dup 1 = do 10\n'
    '  elif dup 2 = do 20\n'
    '  else 50\n'
    '  end puti\n'
    '  drop 0\n'
    'end\n'
)

_GORTH_3 = (
    'include "std.gorth"\n'
    'inline func double int : int do 2 * end\n'
    'func sig int : int do dup * end\n'
    'func main : int do\n'
    '  1 2\n'
    '  capture x int y int do\n'
    '    x y + puti\n'
    '  end drop drop\n'
    '  7 fptr-of double call-like sig puti\n'
    '  0\n'
    'end\n'
)

_BISAYA_1 = (
    '-- Example: Arithmetic operations and output\n'
    'SUGOD\n'
    '    MUGNA NUMERO x, y, z=5\n'
    "    MUGNA LETRA a_1='n'\n"
    '    MUGNA TINUOD t="OO"\n'
    '    x=y=4\n'
    "    a_1='c'\n"
    '    IPAKITA: x & t & z & $ & a_1 & [#] & "last"\n'
    'KATAPUSAN\n'
)

_BISAYA_2 = (
    'SUGOD\n'
    '    MUGNA NUMERO a=10, b=3\n'
    '    KUNG (a > b UG b != 0) PUNDOK {\n'
    '        IPAKITA: (a * b + 1) & $ \n'
    '    } KUNG WALA PUNDOK {\n'
    '        IPAKITA: 0 & $\n'
    '    }\n'
    'KATAPUSAN\n'
)

_BISAYA_3 = (
    'SUGOD\n'
    '    MUGNA NUMERO i=1, sum=0\n'
    '    ALANG SA (i=1; i <= 5; i=i+1) PUNDOK {\n'
    '        sum = sum + i\n'
    '    }\n'
    '    IPAKITA: "sum=" & sum & $\n'
    'KATAPUSAN\n'
)

SPECS = {
    'nadra82056': (
        'nadra',
        'Procedural language transpiled to Python 3 (def/enddef, if/then/endif, for/do/done, struct/enum) / CPython WASI',
        'https://github.com/brayner05/nadra',
        [
            (_NADRA_1, '120\n'),
            (_NADRA_2, '[3,4] 39\n'),
            (_NADRA_3, 'Even\n'),
            (emit_nadra('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'if 1 == 1 then\n    print("unclosed")\n',
            'def foo(x)\n    return x\n',
            'print(unknown_var)\n',
        ],
    ),
    'sabalang82056': (
        'sabalang',
        'Bot scripting language (bot/intents/on ready/let/if-else/while/string interpolation/log/stop) / CPython WASI',
        'https://github.com/i-mabu/sabalang',
        [
            (_SABA_1, 'sum=11\n'),
            (_SABA_2, 'bot=interp v=42\n'),
            (_SABA_3, 'Saba:15\n'),
            (emit_sabalang('a"b{c}\\d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b{c}\\d\nZ\n'),
        ],
        [
            'on ready { log "missing bot decl" }\n',
            'bot "x" { intents guilds }\non ready { log "unclosed"\n',
            'bot "x" { intents guilds }\non ready { log undefined_var }\n',
        ],
    ),
    'oren82056': (
        'oren-lang',
        'Self-hosted imperative/VM language (fn/var/if-else/while/for/import/closures/print/exit) / CPython WASI',
        'https://github.com/lzbgt/oren-lang',
        [
            (_OREN_1, '2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824\n'),
            (_OREN_2, '13 60\n'),
            (_OREN_3, '42\n'),
            (emit_oren('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn main() {\n    print("unclosed")\n',
            'fn main() {\n    print(1 / 0)\n}\nmain()\n',
            'fn main() {\n    exit(1)\n}\nmain()\n',
        ],
    ),
    'mfox82056': (
        'mfox',
        'Statically typed brace-syntax language (import/class/def/null-safety/try-catch/f-strings/io.print) / CPython WASI',
        'https://github.com/maximegg/mfox',
        [
            (_MFOX_1, 'Sam (70 HP)\nlevel 12\n0\n'),
            (_MFOX_2, '20\n25\n'),
            (_MFOX_3, '720\n'),
            (emit_mfox('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'import io;\ndef main() -> Null! { io.print("missing semi") }\n',
            'import io;\ndef helper() -> int { return 1; }\n',
            'import io;\ndef main() -> Null! { x := try "abc".to_int(); io.print(x); }\n',
        ],
    ),
    'gorth82056': (
        'gorth',
        'Concatenative stack-oriented language (func/inline/const/alloc/if-elif-else-end/while/capture/puts) / CPython WASI',
        'https://github.com/countMonteCristo/gorth',
        [
            (_GORTH_1, '120\n'),
            (_GORTH_2, 'AB20'),
            (_GORTH_3, '314'),
            (emit_gorth('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'func main : int do\n  "unclosed"\n',
            'func helper do 1 drop end\n',
            'include "std.gorth"\nfunc main : int do\n  0 "fail" assert\n  0\nend\n',
        ],
    ),
    'bisaya82056': (
        'bisaya-prog-language',
        'Cebuano-keyword programming language (SUGOD/KATAPUSAN/MUGNA/KUNG/ALANG SA/IPAKITA:/$/[c]/&) / CPython WASI',
        'https://github.com/Jethrr/bisaya-prog-language',
        [
            (_BISAYA_1, '4OO5\nc#last'),
            (_BISAYA_2, '31\n'),
            (_BISAYA_3, 'sum=15\n'),
            (emit_bisaya('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'IPAKITA: "no sugod"\nKATAPUSAN\n',
            'SUGOD\nIPAKITA: "no katapusan"\n',
            'SUGOD\nIPAKITA: undeclared_var\nKATAPUSAN\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82056a.py', k], tests, ref)

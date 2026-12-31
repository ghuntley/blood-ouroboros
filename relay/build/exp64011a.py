D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_dq(s, esc_dollar=False, esc_hash=False):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif esc_dollar and ch == "$":
            out.append("\\$")
        elif esc_hash and ch == "#":
            out.append("\\#")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _make_source(raw, text):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    return res


def emit_elixir(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('IO.write("' + _esc_dq(ch, esc_hash=True) + '")\n')
    parts.append('IO.write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('IO.write("' + _esc_dq(ch, esc_hash=True) + '")\n')
    return _make_source(raw, "".join(parts))


def emit_roc(raw):
    left, right = raw.split(D)
    parts = ["main! = |_| {\n"]
    for ch in _chunk(left):
        parts.append('  _ = Stdout.write!("' + _esc_dq(ch, esc_dollar=True) + '")\n')
    parts.append('  _ = Stdout.write!("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  _ = Stdout.write!("' + _esc_dq(ch, esc_dollar=True) + '")\n')
    parts.append("  Ok({})\n}\n")
    return _make_source(raw, "".join(parts))


def emit_unison(raw):
    left, right = raw.split(D)
    parts = ["main =\n"]
    for ch in _chunk(left):
        parts.append('  putBytes (stdHandle StdOut) (Text.toUtf8 "' + _esc_dq(ch) + '")\n')
    parts.append('  putBytes (stdHandle StdOut) (Text.toUtf8 "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  putBytes (stdHandle StdOut) (Text.toUtf8 "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, "".join(parts))


def emit_dg(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write "' + _esc_dq(ch) + '"\n')
    parts.append('write "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('write "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, "".join(parts))


def emit_neon(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('io.write("' + _esc_dq(ch) + '")\n')
    parts.append('io.write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('io.write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, "".join(parts))


def emit_star(raw):
    left, right = raw.split(D)
    parts = ["module Main {\n  on [main] {\n"]
    for ch in _chunk(left):
        parts.append('    Core[write: "' + _esc_dq(ch) + '"]\n')
    parts.append('    Core[write: "' + D + '"]\n')
    for ch in _chunk(right):
        parts.append('    Core[write: "' + _esc_dq(ch) + '"]\n')
    parts.append("  }\n}\n")
    return _make_source(raw, "".join(parts))


def emit_ddlog(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, "".join(parts))


def emit_ecl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('OUTPUT("' + _esc_dq(ch) + '");\n')
    parts.append('OUTPUT("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('OUTPUT("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, "".join(parts))


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    while marker in left or marker in right:
        marker += "#"
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        s = (
            s.replace("\\", marker + "b")
            .replace("'", marker + "q")
            .replace('"', marker + "d")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "String.fromCharCode(34)"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"String.fromCharCode({o})"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "'\"'"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"'\\x{o:02x}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    "elixir64011": (
        "Elixir",
        "Elixir functional language (defmodule, pattern-matched def/when, |>, fn, Enum, IO) / CPython WASI",
        "https://elixir-lang.org/",
        emit_elixir,
        [
            (
                "defmodule Math do\n"
                "  def fib(0), do: 0\n"
                "  def fib(1), do: 1\n"
                "  def fib(n) when n > 1 do\n"
                "    fib(n - 1) + fib(n - 2)\n"
                "  end\n"
                "  def main() do\n"
                '    res = [1, 2, 3, 4] |> Enum.map(fn x -> x * x end) |> Enum.sum()\n'
                '    IO.write("#{fib(7)}:#{res}")\n'
                "  end\n"
                "end\n",
                "13:30",
            ),
            (
                "[h | t] = [10, 20, 30]\n"
                "s = case {h, length(t)} do\n"
                "  {10, 2} -> \"PAIR\"\n"
                "  _ -> \"NO\"\n"
                "end\n"
                'IO.write(s <> ":" <> Integer.to_string(Enum.reduce(t, 0, fn x, acc -> x + acc end)))\n',
                "PAIR:50",
            ),
            (
                "m = %{a: 6, b: 7}\n"
                "if m.a < m.b do\n"
                '  IO.puts("OK=" <> Integer.to_string(m.a * m.b))\n'
                "else\n"
                '  IO.puts("NO")\n'
                "end\n",
                "OK=42\n",
            ),
        ],
        [
            "1 = 2\n",
            "IO.write(1 / 0)\n",
            "defmodule Bad do\n",
        ],
    ),
    "roc64011": (
        "Roc",
        "Roc functional language (app header, |>, when..is, List.map/walk, records, tags, Stdout.write!) / CPython WASI",
        "https://github.com/roc-lang/roc",
        emit_roc,
        [
            (
                'app [main!] { pf: platform "cli" }\n'
                "import pf.Stdout\n"
                "classify = |n| when n is\n"
                '  0 -> "zero"\n'
                '  _ -> if n > 5 then "big" else "small"\n'
                "main! = |_| {\n"
                "  total = [1, 2, 3, 4]\n"
                "    |> List.map(|x| x * 2)\n"
                "    |> List.walk(0, |acc, x| acc + x)\n"
                '  _ = Stdout.write!("${classify(9)}:${Num.toStr(total)}")\n'
                "  Ok({})\n"
                "}\n",
                "big:20",
            ),
            (
                "res = Ok(42)\n"
                "main! = |_| {\n"
                "  v = res?\n"
                "  rec = { label: \"ANS\", val: v }\n"
                '  _ = Stdout.write!(Str.concat(rec.label, ":${Num.toStr(rec.val)}"))\n'
                "  Ok({})\n"
                "}\n",
                "ANS:42",
            ),
            (
                "main! = |_| {\n"
                '  xs = List.keepIf([3, 8, 2, 9], |n| n > 4)\n'
                '  _ = Stdout.line!(Num.toStr(List.len(xs)))\n'
                "  Ok({})\n"
                "}\n",
                "2\n",
            ),
        ],
        [
            'main! = |_| {\n  x = Err("boom")?\n  Ok({})\n}\n',
            "main! = |_| {\n  _ = Stdout.write!(Num.toStr(1 / 0))\n  Ok({})\n}\n",
            "when 5 is\n",
        ],
    ),
    "unison64011": (
        "Unison",
        "Unison functional language (abilities, match..with, cases, currying, List.foldLeft, putBytes) / CPython WASI",
        "https://rosettacode.org/wiki/Category:Unison",
        emit_unison,
        [
            (
                "use IO stdHandle StdOut\n"
                "describe : Nat -> Text\n"
                "describe n = match n with\n"
                '  0 -> "Z"\n'
                '  _ -> if n > 10 then "HI" else "LO"\n'
                "main =\n"
                "  xs = List.map (x -> x * 3) [1, 2, 3, 4]\n"
                "  tot = List.foldLeft Nat.+ 0 xs\n"
                '  putBytes (stdHandle StdOut) (Text.toUtf8 (describe 15 ++ ":" ++ Nat.toText tot))\n',
                "HI:30",
            ),
            (
                "tag = cases\n"
                '  "y" -> "YES"\n'
                '  _ -> "NO"\n'
                "main =\n"
                '  printLine (tag "y" ++ "/" ++ tag "x")\n',
                "YES/NO\n",
            ),
            (
                "main =\n"
                "  big = List.filter (x -> x > 2) [1, 2, 3, 4, 5]\n"
                "  putBytes (stdHandle StdOut) (Text.toUtf8 (Nat.toText (List.size big)))\n",
                "3",
            ),
        ],
        [
            "main = putBytes (stdHandle StdOut) (Text.toUtf8 (Nat.toText (1 / 0)))\n",
            "main = missingFn 1\n",
            "main = if true then 1\n",
        ],
    ),
    "dg64011": (
        "dg",
        "dg Python-VM functional language (x -> body, where bindings, if/=>/otherwise, |> / $, ranges) / CPython WASI",
        "https://pyos.github.io/dg/",
        emit_dg,
        [
            (
                "grade = score -> if\n"
                '  score >= 50 => "Pass"\n'
                '  otherwise => "Fail"\n'
                "ans = a + b where a = 19; b = 23\n"
                'write $ (grade 75) + ":" + (str ans)\n',
                "Pass:42",
            ),
            (
                "sq = x -> x * x\n"
                "tot = 1..4 |> map sq |> sum\n"
                'print $ "S=" + (str tot)\n',
                "S=30\n",
            ),
            (
                "add = x y -> x + y\n"
                "evens = filter (x -> x % 2 == 0) 1..6\n"
                "write $ str $ foldl add 0 evens\n",
                "12",
            ),
        ],
        [
            "print $ 1 // 0\n",
            "print unknown_name\n",
            "x = (\n",
        ],
    ),
    "neon64011": (
        "Neon",
        "Greg Hewgill Neon safety-oriented language (:=, Decimal128 numbers, ^, FUNCTION, IF/WHILE/FOR, io.write) / CPython WASI",
        "https://github.com/ghewgill/neon-lang",
        emit_neon,
        [
            (
                "FUNCTION checkNumber(x: Number) -> String\n"
                '  VAR result: String := ""\n'
                "  IF x > 10 THEN\n"
                '    result := "GT10"\n'
                "  ELSIF x = 10 THEN\n"
                '    result := "EQ10"\n'
                "  ELSE\n"
                '    result := "LT10"\n'
                "  END IF\n"
                "  RETURN result\n"
                "END FUNCTION\n"
                "VAR acc: Number := 0\n"
                "FOR i := 1 TO 4 DO\n"
                "  acc := acc + i ^ 2\n"
                "END FOR\n"
                'io.write(checkNumber(15) & ":" & str(acc))\n',
                "GT10:30",
            ),
            (
                "VAR a: Number := 0.1\n"
                "VAR b: Number := 0.2\n"
                'IF a + b = 0.3 THEN\n'
                '  print("EXACT")\n'
                "ELSE\n"
                '  print("DRIFT")\n'
                "END IF\n",
                "EXACT\n",
            ),
            (
                "VAR k: Number := 3\n"
                "WHILE k > 0 DO\n"
                '  io.write("\\(k)")\n'
                "  DEC k\n"
                "END WHILE\n",
                "321",
            ),
        ],
        [
            "FUNCTION f() -> Number\n  RETURN 5\nEND FUNCTION\nf()\n",
            "VAR x: Number := 1\nIF x THEN\n  print(1)\nEND IF\n",
            "VAR x: Number := 1 / 0\n",
        ],
    ),
    "star64011": (
        "Star",
        "ALANVF Star language (module, class/methods, func, my, #{...} tuples, ?=, Core[write:/say:]) / CPython WASI",
        "https://github.com/ALANVF/star",
        emit_star,
        [
            (
                "module Main {\n"
                "  class Box {\n"
                "    my val: Int = 0\n"
                "    func doubled() -> Int {\n"
                "      return self.val * 2\n"
                "    }\n"
                "  }\n"
                "  on [main] {\n"
                "    my b = Box[val: 21]\n"
                "    if b.doubled() ?= 42 {\n"
                '      Core[write: "OK=" + b.doubled()]\n'
                "    }\n"
                "  }\n"
                "}\n",
                "OK=42",
            ),
            (
                "module Main {\n"
                "  func sumTo(n: Int) -> Int {\n"
                "    my i = 1\n"
                "    my s = 0\n"
                "    while i <= n {\n"
                "      s = s + i\n"
                "      i = i + 1\n"
                "    }\n"
                "    return s\n"
                "  }\n"
                "  on [main] {\n"
                '    Core[say: sumTo(5)]\n'
                "  }\n"
                "}\n",
                "15\n",
            ),
            (
                "module Main {\n"
                "  on [main] {\n"
                "    my t1 = #{1, 2}\n"
                "    my t2 = #{1, 2}\n"
                "    if (t1 ?= t2) and not (false xor false) {\n"
                '      Core[write: "TUP"]\n'
                "    }\n"
                "  }\n"
                "}\n",
                "TUP",
            ),
        ],
        [
            "module Bad { on [main] { x = 1 } }\n",
            "module Bad { on [main] { Core[write: 1 / 0] } }\n",
            "func orphan() {}\n",
        ],
    ),
    "ddlog64011": (
        "Differential Datalog",
        "VMware DDlog incremental relational language (input/output relations, rules, ++, Aggregate, commit) / CPython WASI",
        "https://github.com/vmware/differential-datalog",
        emit_ddlog,
        [
            (
                "typedef Cat = StarWars | Other\n"
                "input relation Word1(w: string, c: Cat)\n"
                "input relation Word2(w: string, c: Cat)\n"
                "output relation Phrases(p: string)\n"
                'Phrases(w1 ++ " " ++ w2) :- Word1(w1, c), Word2(w2, c).\n'
                'insert Word1("Luke", StarWars);\n'
                'insert Word2("Skywalker", StarWars);\n'
                'insert Word2("Solo", Other);\n'
                "commit;\n"
                "dump Phrases;\n",
                "Phrases(Luke Skywalker)\n",
            ),
            (
                "input relation Sale(dept: string, amt: signed)\n"
                "output relation Total(dept: string, s: signed)\n"
                "Total(d, s) :- Sale(d, v), Aggregate((d), sum(v)), s = v.\n"
                'insert Sale("eng", 10);\n'
                'insert Sale("eng", 25);\n'
                "commit;\n"
                "dump Total;\n",
                "Total(eng, 35)\n",
            ),
            (
                "input relation Node(x: string)\n"
                "input relation Blocked(x: string)\n"
                "output relation Active(x: string)\n"
                "Active(x) :- Node(x), not Blocked(x).\n"
                'insert Node("a");\n'
                'insert Node("b");\n'
                'insert Blocked("a");\n'
                "commit;\n"
                'delete Blocked("a");\n'
                "commit;\n"
                "dump Active;\n",
                "Active(a)\nActive(b)\n",
            ),
        ],
        [
            'insert Missing("x");\n',
            "input relation A(x: int)\ninsert A(1, 2);\n",
            "print(1 / 0);\n",
        ],
    ),
    "ecl64011": (
        "ECL",
        "HPCC Systems Enterprise Control Language (RECORD, DATASET, TRANSFORM, PROJECT, SORT, COUNT/SUM, OUTPUT) / CPython WASI",
        "https://github.com/hpcc-systems/HPCC-Platform",
        emit_ecl,
        [
            (
                "PersonRec := RECORD\n"
                "  STRING50 FirstName;\n"
                "  UNSIGNED1 Age;\n"
                "END;\n"
                "Raw := DATASET([{'ada', 30}, {'bob', 20}], PersonRec);\n"
                "PersonRec UpCase(PersonRec L) := TRANSFORM\n"
                "  SELF.FirstName := STD.Str.ToUpper(L.FirstName);\n"
                "  SELF.Age := L.Age + 1;\n"
                "END;\n"
                "Out := SORT(PROJECT(Raw(Age > 25), UpCase(LEFT)), FirstName);\n"
                "OUTPUT(Out);\n",
                "ADA|31\n",
            ),
            (
                "Item := RECORD\n"
                "  STRING k;\n"
                "  INTEGER v;\n"
                "END;\n"
                "Ds := DATASET([{'x', 10}, {'y', 25}, {'z', 5}], Item);\n"
                'OUTPUT(COUNT(Ds(v >= 10)));\n'
                'OUTPUT(":");\n'
                "OUTPUT(SUM(Ds, v));\n",
                "2:40",
            ),
            (
                's := STD.Str.ToUpper("ecl");\n'
                'OUTPUT(s + ":" + IF(STD.Str.Length(s) = 3, "OK", "NO"));\n',
                "ECL:OK",
            ),
        ],
        [
            "Ds := DATASET([{'a'}], MissingRec);\n",
            "OUTPUT(1 / 0);\n",
            "BadRec := RECORD INTEGER x;\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp64011a.py", k], tests, ref)

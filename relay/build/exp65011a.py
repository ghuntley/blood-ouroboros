"""Wave 650 Lane 11 Batch A — 5 languages on QuickJS WASI."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw: str, prog: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    assert prog.isascii() and prog.count(D) == 1
    t = Source(prog)
    t.raw = raw
    return t


def py_wrap(t: str) -> str:
    m = "@@TBL@@"
    while m in t:
        m = "@" + m + "@"
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"


def js_wrap(t: str) -> str:
    m = "@@TBL@@"
    while m in t:
        m = "@" + m + "@"
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"


# 1. Batchfile
_BAT_TRANS = str.maketrans({
    "^": "^^",
    "%": "%%",
    "&": "^&",
    "|" : "^|",
    "<": "^<",
    ">": "^>",
    "(": "^(",
    ")": "^)",
})


def _bat_emit_lines(chunk: str, lines_out: list[str]) -> None:
    parts = chunk.split("\n")
    for ln in parts[:-1]:
        if ln == "":
            lines_out.append("echo.")
        elif ln.strip().lower() in ("on", "off"):
            lines_out.append(f"<nul set /p _={ln.translate(_BAT_TRANS)}")
            lines_out.append("echo.")
        else:
            lines_out.append("echo " + ln.translate(_BAT_TRANS))
    tail = parts[-1]
    if tail != "":
        lines_out.append("<nul set /p _=" + tail.translate(_BAT_TRANS))


def emit_batchfile(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    lines = ["@echo off"]
    _bat_emit_lines(a, lines)
    if b.startswith("\n"):
        lines.append(f"echo {D}")
        b = b[1:]
    else:
        lines.append(f"<nul set /p _={D}")
    _bat_emit_lines(b, lines)
    return _make_source(raw, "\n".join(lines) + "\n")


# 2. Oberon+
def _oberon_args(seg: str) -> list[str]:
    args = []
    cur = []
    for ch in seg:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            if cur:
                args.append('"' + "".join(cur) + '"')
                cur = []
            args.append(f"chr({o})")
        else:
            cur.append(ch)
    if cur:
        args.append('"' + "".join(cur) + '"')
    return args


def _oberon_emit_chunk(chunk: str, stmts: list[str]) -> None:
    parts = chunk.split("\n")
    for ln in parts[:-1]:
        args = _oberon_args(ln)
        stmts.append(f"println({', '.join(args)})" if args else "println()")
    tail = parts[-1]
    if tail:
        args = _oberon_args(tail)
        stmts.append(f"print({', '.join(args)})")


def emit_oberonp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    stmts = []
    _oberon_emit_chunk(a, stmts)
    if b.startswith("\n"):
        stmts.append(f'println("{D}")')
        b = b[1:]
    else:
        stmts.append(f'print("{D}")')
    _oberon_emit_chunk(b, stmts)
    prog = "module Wrap;\nbegin\n  " + ";\n  ".join(stmts) + "\nend Wrap.\n"
    return _make_source(raw, prog)


# 3. Pascal-FC
def _pascal_args(seg: str) -> list[str]:
    args = []
    cur = []
    for ch in seg:
        o = ord(ch)
        if o < 32 or o >= 127:
            if cur:
                args.append("'" + "".join(cur).replace("'", "''") + "'")
                cur = []
            args.append(f"chr({o})")
        else:
            cur.append(ch)
    if cur:
        args.append("'" + "".join(cur).replace("'", "''") + "'")
    return args


def _pascal_emit_chunk(chunk: str, stmts: list[str]) -> None:
    parts = chunk.split("\n")
    for ln in parts[:-1]:
        args = _pascal_args(ln)
        stmts.append(f"writeln({', '.join(args)})" if args else "writeln")
    tail = parts[-1]
    if tail:
        args = _pascal_args(tail)
        stmts.append(f"write({', '.join(args)})")


def emit_pascalfc(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    stmts = []
    _pascal_emit_chunk(a, stmts)
    if b.startswith("\n"):
        stmts.append(f"writeln('{D}')")
        b = b[1:]
    else:
        stmts.append(f"write('{D}')")
    _pascal_emit_chunk(b, stmts)
    prog = "program Wrap;\nbegin\n  " + ";\n  ".join(stmts) + "\nend.\n"
    return _make_source(raw, prog)


# 4. Rocq
def _rocq_str(s: str) -> str:
    return '"' + s.replace('"', '""') + '"'


def emit_rocq(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    parts = []
    if a:
        parts.append(_rocq_str(a))
    parts.append(_rocq_str(D))
    if b:
        parts.append(_rocq_str(b))
    prog = (
        "From Stdlib Require Import String.\n"
        "Open Scope string_scope.\n"
        f"Compute ({' ++ '.join(parts)}).\n"
    )
    return _make_source(raw, prog)


# 5. Topaz
_TOPAZ_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "{": "\\{",
    "}": "\\}",
})


def emit_topaz(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    parts = []
    if a:
        parts.append(f'io.write("{a.translate(_TOPAZ_TRANS)}");')
    parts.append(f'io.write("{D}");')
    if b:
        parts.append(f'io.write("{b.translate(_TOPAZ_TRANS)}");')
    prog = "import std.io;\n" + "\n".join(parts) + "\n"
    return _make_source(raw, prog)


labels = {
    "batchfile65011": ["Batchfile", "Windows / MS-DOS CMD Batch scripting / QuickJS WASI"],
    "oberonp65011": ["Oberon+", "Rochus Keller Oberon+ generic module & proc language / QuickJS WASI"],
    "pascalfc65011": ["Pascal-FC", "Burns & Davies concurrent Pascal-FC (process/semaphore/channel/monitor) / QuickJS WASI"],
    "rocq65011": ["Rocq", "The Rocq Prover (Gallina Inductive/Fixpoint/match/Compute) / QuickJS WASI"],
    "topaz65011": ["Topaz", "m-schm Topaz functional-match & string-interpolation language / QuickJS WASI"],
}

wrap = {
    "batchfile65011": emit_batchfile,
    "oberonp65011": emit_oberonp,
    "pascalfc65011": emit_pascalfc,
    "rocq65011": emit_rocq,
    "topaz65011": emit_topaz,
}

bad = {
    "batchfile65011": [
        "",
        "@echo off\ngoto :missing_label\n",
        "@echo off\nboguscmd 123\n",
        "@echo off\nset /a x=10/0\n",
    ],
    "oberonp65011": [
        "",
        "module Bad; begin println(\"unclosed) end Bad.",
        "module Bad; begin println(unknownVar) end Bad.",
        "module A; begin println(1 div 0) end B.",
    ],
    "pascalfc65011": [
        "",
        "program Bad; begin write('unclosed); end.",
        "program Bad; var s: semaphore; process P; begin wait(s); end; begin initial(s,0); cobegin P; coend; end.",
        "program Bad; begin writeln(10 div 0); end.",
    ],
    "rocq65011": [
        "",
        "Compute \"unclosed.",
        "Compute undefined_symbol.",
        "Inductive t := | A. Compute match A with | true => 1 end.",
    ],
    "topaz65011": [
        "",
        "import std.io;\nio.write(\"unclosed);",
        "import std.io;\nio.writeLine(missingVar);",
        "import std.io;\nlet x = 10 / 0;",
    ],
}

_TESTS = {
    "batchfile65011": (
        [
            (
                "@echo off\nsetlocal enabledelayedexpansion\nset /a sum=0\nfor /l %%i in (1,1,5) do (\n  set /a sum+=%%i\n)\necho sum=!sum!\nendlocal\n",
                "sum=15\n",
            ),
            (
                "@echo off\ncall :greet World 3\ngoto :eof\n:greet\nif %2 gtr 2 (\n  echo hi %1 %2\n) else (\n  echo bye\n)\nexit /b 0\n",
                "hi World 3\n",
            ),
            (
                "@echo off\nset a=7\nset b=4\nset /a c=(a*b)+2\nif %c% equ 30 echo ok:%c%\n",
                "ok:30\n",
            ),
            (
                emit_batchfile("alpha\n__INSERT_TABLE__\nomega\n"),
                "alpha\n__INSERT_TABLE__\nomega\n",
            ),
        ],
        "en.wikipedia.org/wiki/Batch_file",
    ),
    "oberonp65011": (
        [
            (
                "module Box(T);\nvar val*: T;\nproc Set*(v: T);\nbegin val := v end Set;\nproc Show*();\nbegin println(val) end Show;\nend Box;\n"
                "module Main;\nimport B := Box(integer);\nbegin B.Set(42); B.Show() end Main.",
                "42\n",
            ),
            (
                "module Flow;\nvar i, acc: integer;\nbegin\n  acc := 0;\n  for i := 1 to 6 do\n    case i of\n      1, 2: acc := acc + 10\n    | 3..5: acc := acc + i\n    else acc := acc + 100\n    end\n  end;\n  println(acc)\nend Flow.",
                "132\n",
            ),
            (
                "module Rec;\nproc Fact(n: integer): integer;\nbegin\n  if n <= 1 then return 1 else return n * Fact(n - 1) end\nend Fact;\nbegin println(Fact(5)) end Rec.",
                "120\n",
            ),
            (
                emit_oberonp("head\n__INSERT_TABLE__\ntail\n"),
                "head\n__INSERT_TABLE__\ntail\n",
            ),
        ],
        "github.com/oberon-lang/specification",
    ),
    "pascalfc65011": (
        [
            (
                "program SemDemo;\nvar s1, s2: semaphore; x: integer;\n"
                "process P1; begin wait(s1); x := x + 10; signal(s2); end;\n"
                "process P2; begin x := 5; signal(s1); wait(s2); writeln(x * 2); end;\n"
                "begin initial(s1, 0); initial(s2, 0); cobegin P1; P2; coend; end.",
                "30\n",
            ),
            (
                "program ChanDemo;\nvar ch: channel of integer;\n"
                "process Prod; var i: integer; begin for i := 1 to 3 do ch ! (i * 10); end;\n"
                "process Cons; var i, v, s: integer; begin s := 0; for i := 1 to 3 do begin ch ? v; s := s + v; end; writeln(s); end;\n"
                "begin cobegin Prod; Cons; coend; end.",
                "60\n",
            ),
            (
                "program MonDemo;\nmonitor Acc;\nexport Add, Get;\nvar total: integer;\n"
                "procedure Add(v: integer); begin total := total + v; end;\n"
                "procedure Get; begin writeln(total); end;\n"
                "begin total := 1; end;\n"
                "process A; begin Acc.Add(4); end;\n"
                "process B; begin Acc.Add(7); end;\n"
                "begin cobegin A; B; coend; Acc.Get; end.",
                "12\n",
            ),
            (
                emit_pascalfc("P1\n__INSERT_TABLE__\nP2\n"),
                "P1\n__INSERT_TABLE__\nP2\n",
            ),
        ],
        "pldb.io/concepts/pascal-fc.html",
    ),
    "rocq65011": (
        [
            (
                "Inductive mynat : Type := | Z : mynat | Succ : mynat -> mynat.\n"
                "Fixpoint myadd (n m : mynat) : mynat :=\n"
                "  match n with | Z => m | Succ p => Succ (myadd p m) end.\n"
                "Compute (myadd (Succ (Succ Z)) (Succ Z)).\n",
                "Succ (Succ (Succ Z))\n",
            ),
            (
                "Fixpoint fact (n : nat) : nat :=\n"
                "  match n with | O => 1 | S p => n * fact p end.\n"
                "Compute (fact 5).\n",
                "120\n",
            ),
            (
                "From Stdlib Require Import String.\nOpen Scope string_scope.\n"
                "Definition tag (b : bool) : string := if b then \"yes\" else \"no\".\n"
                "Eval compute in ((tag true) ++ \"-\" ++ (tag false) ++ \"\n\").\n",
                "yes-no\n",
            ),
            (
                emit_rocq("R0\n__INSERT_TABLE__\nR1\n"),
                "R0\n__INSERT_TABLE__\nR1\n",
            ),
        ],
        "en.wikipedia.org/wiki/Rocq",
    ),
    "topaz65011": (
        [
            (
                "import std.io;\nfunction greet(lang: string) -> string {\n"
                "  return match (lang) { case \"kr\" => \"annyeong\" case \"en\" => \"hello\" case _ => \"hi\" };\n"
                "}\nlet target = \"en\";\nio.writeLine(\"{greet(target)}, Topaz!\");\n",
                "hello, Topaz!\n",
            ),
            (
                "import std.io;\nfunction fib(n: int) -> int {\n"
                "  if (n <= 1) { return n; }\n  return fib(n - 1) + fib(n - 2);\n"
                "}\nlet res = fib(8);\nio.writeLine(\"fib={res}\");\n",
                "fib=21\n",
            ),
            (
                "import std.io;\nlet mut sum = 0;\nfor (i in 1..6) { sum = sum + i; }\nio.writeLine(sum);\n",
                "15\n",
            ),
            (
                emit_topaz("T0\n__INSERT_TABLE__\nT1\n"),
                "T0\n__INSERT_TABLE__\nT1\n",
            ),
        ],
        "github.com/m-schm/topaz",
    ),
}


def register(reg):
    for k, (tests, ref) in _TESTS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp65011a_{k}.js"], tests, ref)

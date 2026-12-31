import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def _pascal_chunks(s, chr_fn):
    parts = []
    cur = []
    for c in s:
        o = ord(c)
        if c == "'" or o < 32 or o >= 127:
            if cur:
                parts.append("'" + "".join(cur) + "'")
                cur = []
            parts.append(f"{chr_fn}({o})")
        else:
            cur.append(c)
    if cur:
        parts.append("'" + "".join(cur) + "'")
    return parts


def emit_clascal(raw):
    a, b = _check_raw(raw)
    args = _pascal_chunks(a, "Chr") + [f"'{D}'"] + _pascal_chunks(b, "Chr")
    code = "program Out;\nbegin\nWrite(" + ", ".join(args) + ");\nend.\n"
    t = Source(code)
    t.raw = raw
    return t


def emit_dbpl(raw):
    a, b = _check_raw(raw)
    stmts = ["MODULE Out;", "BEGIN"]
    for ch in _pascal_chunks(a, "CHR"):
        stmts.append(f"WriteString({ch});")
    stmts.append(f"WriteString('{D}');")
    for ch in _pascal_chunks(b, "CHR"):
        stmts.append(f"WriteString({ch});")
    stmts.append("END Out.\n")
    t = Source("\n".join(stmts))
    t.raw = raw
    return t


def _dfns_chunks(s):
    parts = []
    cur = []
    for c in s:
        o = ord(c)
        if c == "\n":
            if cur:
                parts.append("'" + "".join(cur) + "'")
                cur = []
            parts.append("nl")
        elif c == "'":
            if cur:
                parts.append("'" + "".join(cur) + "'")
                cur = []
            parts.append("''''")
        elif o < 32 or o >= 127:
            if cur:
                parts.append("'" + "".join(cur) + "'")
                cur = []
            parts.append(f"(ucs {o})")
        else:
            cur.append(c)
    if cur:
        parts.append("'" + "".join(cur) + "'")
    return parts


def emit_dfns(raw):
    a, b = _check_raw(raw)
    parts = _dfns_chunks(a) + [f"'{D}'"] + _dfns_chunks(b)
    code = " , ".join(parts) + "\n"
    t = Source(code)
    t.raw = raw
    return t


def emit_ecapii(raw):
    a, b = _check_raw(raw)
    body = a.replace("'", "''") + D + b.replace("'", "''")
    code = f"C1 DATA\nPRINT('{body}')\nEXECUTE\n"
    t = Source(code)
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP610_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "clascal61013": emit_clascal,
    "dbpl61013": emit_dbpl,
    "dfns61013": emit_dfns,
    "ecapii61013": emit_ecapii,
}

labels = {
    "clascal61013": [
        "Clascal",
        "1983 Apple Lisa object-oriented Pascal with class/method blocks / CPython WASI",
    ],
    "dbpl61013": [
        "DBPL",
        "Modula-2 persistent relational database programming language / CPython WASI",
    ],
    "dfns61013": [
        "dfns",
        "Dyalog APL direct functions with guards and recursion / CPython WASI",
    ],
    "ecapii61013": [
        "ECAP II",
        "IBM 1971 circuit analysis netlist and DC nodal solver / CPython WASI",
    ],
}

tests = {
    "clascal61013": [
        (
            "program Demo;\n"
            "type TPoint = class\n  x, y: Integer;\n"
            "  procedure Init(nx, ny: Integer);\n  function Sum: Integer;\nend;\n"
            "method TPoint.Init(nx, ny: Integer); begin x := nx; y := ny; end;\n"
            "method TPoint.Sum: Integer; begin Sum := x + y; end;\n"
            "var p: TPoint;\n"
            "begin New(p); p.Init(19, 23); WriteLn(p.Sum); end.",
            "42\n",
        ),
        (
            "program Inherit;\n"
            "type TBase = class\n  v: Integer;\n  function Val: Integer;\nend;\n"
            "TSub = class(TBase)\n  function Val: Integer;\nend;\n"
            "method TBase.Val: Integer; begin Val := v * 2; end;\n"
            "method TSub.Val: Integer; begin Val := inherited Val + 1; end;\n"
            "var s: TSub;\n"
            "begin New(s); s.v := 10; Write(s.Val); end.",
            "21",
        ),
        (
            "program Loops;\nvar i, acc: Integer;\n"
            "begin acc := 0; for i := 1 to 5 do acc := acc + i; Write('S=', acc); end.",
            "S=15",
        ),
    ],
    "dbpl61013": [
        (
            "DATABASE MODULE Staff;\n"
            "TYPE Person = RECORD id: INTEGER; age: CARDINAL; END;\n"
            "     PRel = RELATION id OF Person;\n"
            "VAR pool, seniors: PRel; p: Person;\n"
            "BEGIN\n"
            "  INSERT(pool, Person{id: 1, age: 30});\n"
            "  INSERT(pool, Person{id: 2, age: 55});\n"
            "  INSERT(pool, Person{id: 3, age: 62});\n"
            "  seniors := RELATION [ e IN pool : e.age > 50 ];\n"
            "  WriteInt(COUNT(seniors));\n"
            "END Staff.",
            "2",
        ),
        (
            "MODULE Quant;\n"
            "TYPE Item = RECORD k: INTEGER; v: INTEGER; END;\n"
            "     IRel = RELATION k OF Item;\n"
            "VAR r: IRel; sum: INTEGER; x: Item;\n"
            "BEGIN\n"
            "  INSERT(r, Item{k: 1, v: 10});\n"
            "  INSERT(r, Item{k: 2, v: 20});\n"
            "  sum := 0;\n"
            "  FOR EACH x IN r DO sum := sum + x.v; END;\n"
            "  IF SOME x IN r (x.v = 20) AND ALL x IN r (x.v >= 10) THEN\n"
            "    WriteString('OK:'); WriteInt(sum);\n"
            "  END;\n"
            "END Quant.",
            "OK:30",
        ),
        (
            "MODULE Msg;\nBEGIN WriteString('DBPL'); WriteLn; END Msg.",
            "DBPL\n",
        ),
    ],
    "dfns61013": [
        ("fact ← {⍵≤1:1 ⋄ ⍵×∇ ⍵-1} ⋄ fact 5", "120"),
        ("+/⍳6", "21"),
        ("3 {⍺×⍵+2} 4", "18"),
        ("⎕←'APL' , '!'", "APL!"),
    ],
    "ecapii61013": [
        (
            "* Voltage divider 10V across 100 + 100 ohms\n"
            "C1 DATA\nB1 N(0,1), E=10, R=100\nB2 N(1,0), R=100\nDC\nPRINT\nEXECUTE\n",
            "V(1)=5 | I(B1)=0.05 I(B2)=0.05\n",
        ),
        (
            "C1 DATA\nB1 N(0,1), E=12, R=0\nB2 N(1,2), R=2K\nB3 N(2,0), R=4K\nDC\nPRINT\nEXECUTE\n",
            "V(1)=12 V(2)=8 | I(B1)=0.002 I(B2)=0.002 I(B3)=0.002\n",
        ),
        (
            "C1 DATA\nPRINT('ECAP-II READY\n')\nEXECUTE\n",
            "ECAP-II READY\n",
        ),
    ],
}

bad = {
    "clascal61013": [
        "program Bad; begin Write(1); end",
        "program Bad; begin x := 1; end.",
        "program Bad; begin Write(1 div 0); end.",
    ],
    "dbpl61013": [
        "MODULE A; BEGIN WriteInt(1); END B.",
        "MODULE Dup;\nTYPE R = RECORD id: INTEGER; END; T = RELATION id OF R;\nVAR x: T;\nBEGIN INSERT(x, R{id: 1}); INSERT(x, R{id: 1}); END Dup.",
        "MODULE Unk; BEGIN WriteInt(missing); END Unk.",
    ],
    "dfns61013": [
        "1 ÷ 0",
        "unknown_name + 1",
        "{⍵+1",
    ],
    "ecapii61013": [
        "C1 DATA\nB1 N(0,1), R=100\nDC\nPRINT\n",
        "C1 DATA\nB1 N(1,2), R=100\nDC\nPRINT\nEXECUTE\n",
        "C1 DATA\nB1 N(0,1), E=10, R=0\nB2 N(0,1), E=5, R=0\nDC\nEXECUTE\n",
    ],
}

refs = {
    "clascal61013": "pldb.io/concepts/clascal.html",
    "dbpl61013": "dblp.org/rec/conf/dbpl/1987",
    "dfns61013": "pldb.io/concepts/dfns.html",
    "ecapii61013": "en.wikipedia.org/wiki/ECAP",
}


def register(reg):
    for k in ("clascal61013", "dbpl61013", "dfns61013", "ecapii61013"):
        reg(k, "python", ["-B", "/tools/exp61013a.py", k], tests[k], refs[k])

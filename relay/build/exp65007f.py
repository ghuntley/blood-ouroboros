import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _ada_parts(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127:
            if c == '"':
                buf.append('""')
            else:
                buf.append(c)
        else:
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf = []
            parts.append(f"Character'Val({o})")
    if buf:
        parts.append('"' + "".join(buf) + '"')
    return parts


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    pa = _ada_parts(a)
    pb = _ada_parts(b)
    if pa and pa[-1].startswith('"') and pb and pb[0].startswith('"'):
        mid = pa[-1][:-1] + D + pb[0][1:]
        terms = pa[:-1] + [mid] + pb[1:]
    elif pa and pa[-1].startswith('"'):
        terms = pa[:-1] + [pa[-1][:-1] + D + '"'] + pb
    elif pb and pb[0].startswith('"'):
        terms = pa + ['"' + D + pb[0][1:]] + pb[1:]
    else:
        terms = pa + [f'"{D}"'] + pb
    expr = " & ".join(terms) if terms else f'"{D}"'
    t = Source(
        "with Ada.Text_IO; use Ada.Text_IO;\n"
        "procedure Main is\n"
        "begin\n"
        f"  Put({expr});\n"
        "end Main;\n"
    )
    t.raw = raw
    t.k = "spark65007"
    return t


def _pick_tag(s, base):
    tag = base
    while tag in s:
        tag = "_" + tag + "_"
    return tag


def js_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__JS_D__")
    return (
        f"let d='{D}';"
        f"std.out.puts({json.dumps(s.replace(D, tag))}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__PY_D__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, tag))}.replace({repr(tag)}, d), end='')\n"
    )


wrap = {"spark65007": emit}
labels = {
    "spark65007": [
        "SPARK",
        "High-integrity Ada subset with Global dataflow and Pre/Post contracts / QuickJS",
    ]
}

tests = [
    (
        "with Ada.Text_IO; use Ada.Text_IO;\n"
        "procedure Main is\n"
        "  Total : Integer := 10;\n"
        "  procedure Add_Safe (Step : in Integer)\n"
        "    with Global => (In_Out => Total),\n"
        "         Pre  => Step > 0,\n"
        "         Post => Total = Total'Old + Step\n"
        "  is\n"
        "  begin\n"
        "    Total := Total + Step;\n"
        "  end Add_Safe;\n"
        "begin\n"
        "  Add_Safe(32);\n"
        "  Put(Integer'Image(Total));\n"
        "end Main;\n",
        " 42",
    ),
    (
        "with Ada.Text_IO; use Ada.Text_IO;\n"
        "procedure Main is\n"
        "  function Fact (N : Integer) return Integer\n"
        "    with Global => null,\n"
        "         Pre  => N >= 0 and then N <= 10,\n"
        "         Post => Fact'Result >= 1\n"
        "  is\n"
        "    Acc : Integer := 1;\n"
        "  begin\n"
        "    for I in 1 .. N loop\n"
        "      Acc := Acc * I;\n"
        "    end loop;\n"
        "    return Acc;\n"
        "  end Fact;\n"
        "begin\n"
        "  Put(Integer'Image(Fact(5)));\n"
        "end Main;\n",
        " 120",
    ),
    (
        "with Ada.Text_IO; use Ada.Text_IO;\n"
        "procedure Main is\n"
        "  X : Integer := 7;\n"
        "begin\n"
        "  if X mod 2 = 1 then\n"
        '    Put("odd");\n'
        "  else\n"
        '    Put("even");\n'
        "  end if;\n"
        "end Main;\n",
        "odd",
    ),
]

bad = [
    (
        "procedure Main is\n"
        "  G : Integer := 1;\n"
        "  procedure Bad_Write\n"
        "    with Global => (Input => G)\n"
        "  is\n"
        "  begin\n"
        "    G := 2;\n"
        "  end Bad_Write;\n"
        "begin\n"
        "  Bad_Write;\n"
        "end Main;\n"
    ),
    (
        "procedure Main is\n"
        "  function Pos (N : Integer) return Integer\n"
        "    with Pre => N > 0\n"
        "  is\n"
        "  begin\n"
        "    return N;\n"
        "  end Pos;\n"
        "  R : Integer;\n"
        "begin\n"
        "  R := Pos(0);\n"
        "end Main;\n"
    ),
    "procedure Main is begin Put(1; end Main;",
]


def register(reg):
    reg(
        "spark65007",
        "qjs",
        ["--std", "--script", "/tools/exp65007f_spark65007.js"],
        tests,
        "en.wikipedia.org/wiki/SPARK_(programming_language)",
    )

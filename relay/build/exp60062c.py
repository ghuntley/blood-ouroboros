import json

D = "__INSERT_TABLE__"
KEY = "bgraf260062"
NAME = "BGRAF2"
REF = "pldb.io/concepts/bgraf2.html"


class Source(str):
    pass


def _bgraf_str(s):
    return "'" + s.replace("'", "''") + "'"


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "procedure MAIN;\n"
        f"  write({_bgraf_str(left)});\n"
        f"  write('{D}');\n"
        f"  write({_bgraf_str(right)});\n"
        "end MAIN;\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@BGRAF2_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)}.split(\"'\").join(\"''\");"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@BGRAF2_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}.replace(\"'\", \"''\")\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "1975 Ben-Gurion real-time 2D graphics language with clocks, prototypes and vectors / C17 WASI"]
}
wrap = {KEY: emit}
bad = [
    "procedure A; write('x');",
    "procedure A; x := unknown_var; end A;",
    "procedure A; write(10 / 0); end A;",
    'procedure A; "unterminated comment end A;',
    "procedure A; for i := 1 to 5 do; write(i); end A;",
]
tests = [
    (
        "procedure DESCEND;\n"
        '  clock K(10); "K ticks every 10 basic time units"\n'
        "  tick K;\n"
        "  ?(0, -0.4*K);\n"
        "  CHUTE, angle: 0.5*sin(0.1*K);\n"
        "  write('strokes=', strokes, ' bx=', beam_x, ' by=', beam_y);\n"
        "end DESCEND;\n"
        "procedure CHUTE;\n"
        "  real J, Y; clock C(5);\n"
        "  Y = -300+10*sin(0.17*C);\n"
        "  <100,0>; ARC( (0,500), (-100,0) ); <100,0>;\n"
        "  for J := -100 to 100 by 20 do;\n"
        "    ?(#J,0); (0,Y) od;\n"
        "  PAYLOAD(50);\n"
        "end CHUTE;\n"
        "procedure PAYLOAD(L); integer L;\n"
        "  <L/2,0>; <0,-L>;\n"
        "  <-L,0>; <0,L>; <L/2,0>;\n"
        "end PAYLOAD;\n",
        "strokes=19 bx=0 by=-300",
    ),
    (
        "procedure BOX(W, H); integer W, H;\n"
        "  <W, 0>; <0, H>; <-W, 0>; <0, -H>;\n"
        "end BOX;\n"
        "procedure MAIN;\n"
        "  integer I;\n"
        "  ?(10, 20);\n"
        "  for I := 1 to 3 do;\n"
        "    BOX(I * 5, 4);\n"
        "  od;\n"
        "  writeln('done:', strokes, ',', beam_x, ',', beam_y);\n"
        "end MAIN;\n",
        "done:12,10,20\n",
    ),
    (
        "procedure MAIN;\n"
        "  integer N, ACC;\n"
        "  ACC := 0;\n"
        "  for N := 1 to 6 do;\n"
        "    if N > 3 then ACC := ACC + N else ACC := ACC + 1 fi;\n"
        "  od;\n"
        "  write('acc=', ACC);\n"
        "end MAIN;\n",
        "acc=18",
    ),
]


def register(reg):
    reg(KEY, "exp60062c", [], tests, REF)

import json
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code: str, raw: str) -> Source:
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "must be pure ASCII"
    return t


_C_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\0": "\\x00",
})


def _c_str(s: str) -> str:
    out = []
    for seg in re.findall(r"[^\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", s):
        o = ord(seg[0])
        if len(seg) == 1 and (o < 32 or o == 127) and seg not in "\n\r\t":
            out.append(f"\\x{o:02x}")
        else:
            out.append(seg.translate(_C_TRANS))
    return '"' + "".join(out) + '"'


def _ca65_items(s: str) -> list[str]:
    items = []
    for seg in re.findall(r"[^\x00-\x1f\x7f\"\\]+|[\x00-\x1f\x7f\"\\]", s):
        if len(seg) == 1 and (ord(seg) < 32 or ord(seg) == 127 or seg in '"\\'):
            items.append(f"${ord(seg):02X}")
        else:
            items.append('"' + seg + '"')
    return items


def emit_ca65(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = _ca65_items(left) + [f'"{D}"'] + _ca65_items(right) + ["0"]
    code = (
        '.segment "CODE"\n'
        ".proc main\n"
        "  lda #<MSG\n"
        "  ldx #>MSG\n"
        "  ldy #^MSG\n"
        "  jsr $FFF0\n"
        "  rts\n"
        ".endproc\n"
        '.segment "RODATA"\n'
        "MSG:\n"
        f"  .byte {', '.join(parts)}\n"
    )
    return _make_source(code, raw)


def emit_rlisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'prin2 {_c_str(left)};\nprin2 "{D}";\nprin2 {_c_str(right)};\n'
    return _make_source(code, raw)


def dyn(d: str, k: str = "") -> str:
    return d


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "let s = " + json.dumps(a + mark + b) + ";\n"
        + "const p = s.indexOf(" + json.dumps(mark) + ");\n"
        + "std.out.puts(s.slice(0, p) + d + s.slice(p + " + str(len(mark)) + "));\n"
    )


SPECS = {
    "ca6567015": (
        "ca65 Assembly",
        "cc65 6502/65C02/65816 macro assembler (.segment, .proc, .macro, .asciiz, LDA/STA/ADC/INX/JSR/RTS, CHROUT) / QuickJS WASI",
        "https://cc65.github.io/doc/ca65.html",
        emit_ca65,
        [
            (
                '.segment "CODE"\n'
                ".proc main\n"
                "  ldx #$00\n"
                "@loop:\n"
                "  lda hello,X\n"
                "  beq @done\n"
                "  jsr $FFD2\n"
                "  inx\n"
                "  bne @loop\n"
                "@done:\n"
                "  rts\n"
                ".endproc\n"
                '.segment "RODATA"\n'
                'hello: .asciiz "CA65_OK\\n"\n',
                "CA65_OK\n",
            ),
            (
                ".macro ADDN val\n"
                "  clc\n"
                "  adc #val\n"
                ".endmacro\n"
                ".proc main\n"
                "  lda #$00\n"
                "  ldx #$05\n"
                "@sum:\n"
                "  ADDN 3\n"
                "  dex\n"
                "  bne @sum\n"
                "  cmp #15\n"
                "  bne @fail\n"
                "  lda #$4F\n"
                "  jsr $FFD2\n"
                "  lda #$4B\n"
                "  jsr $FFD2\n"
                "@fail:\n"
                "  rts\n"
                ".endproc\n",
                "OK",
            ),
            (
                "PORT = $F001\n"
                ".proc main\n"
                "  lda #'A'\n"
                "  sta PORT\n"
                "  clc\n"
                "  adc #1\n"
                "  sta PORT\n"
                "  lda #$0A\n"
                "  sta PORT\n"
                "  brk\n"
                ".endproc\n",
                "AB\n",
            ),
        ],
        [
            ".proc main\n  BOGUS 1\n  rts\n.endproc\n",
            ".proc main\n  jmp MISSING_LABEL\n.endproc\n",
        ],
    ),
    "rlisp67015": (
        "RLISP",
        "1970 Hearn & Marti REDUCE Algol-syntax surface language over Standard Lisp (procedure, begin scalar, << >>, for..sum/collect, write/prin2) / QuickJS WASI",
        "https://pldb.io/concepts/rlisp.html",
        emit_rlisp,
        [
            (
                "symbolic procedure fact(n);\n"
                "  if n <= 1 then 1 else n * fact(n - 1);\n"
                "begin scalar s;\n"
                "  s := for i := 1:5 sum i * 2;\n"
                '  prin2 "F=";\n'
                "  prin2 fact(5);\n"
                '  prin2 ",S=";\n'
                "  write s\n"
                "end;\n",
                "F=120,S=30\n",
            ),
            (
                "procedure doublelist(xs);\n"
                "  for each x in xs collect x * 2;\n"
                "begin scalar res;\n"
                "  res := doublelist(list(3, 7, 11));\n"
                "  write res\n"
                "end;\n",
                "(6 14 22)\n",
            ),
            (
                "<<\n"
                "  a := car(cdr('(alpha beta gamma)));\n"
                "  prin2 a\n"
                ">>;\n",
                "beta",
            ),
        ],
        [
            "write unknownVar;\n",
            "symbolic procedure f(x); x; f(1, 2);\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp67015a_{k}.js"], tests, ref)

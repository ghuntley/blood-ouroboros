import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s: str) -> str:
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
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _esc_tasm_items(s: str) -> list[str]:
    items = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != "'":
            buf.append(ch)
        else:
            if buf:
                items.append("'" + "".join(buf) + "'")
                buf = []
            items.append(str(o))
    if buf:
        items.append("'" + "".join(buf) + "'")
    return items


def emit_tasm(raw: str) -> Source:
    if not raw.isascii():
        raise ValueError("raw must be ASCII")
    if raw.count(D) != 1:
        raise ValueError("raw must contain __INSERT_TABLE__ exactly once")
    left, right = raw.split(D)
    items = _esc_tasm_items(left) + [f"'{D}'"] + _esc_tasm_items(right)
    prog = (
        ".MODEL small\n"
        ".STACK 100h\n"
        ".DATA\n"
        f"msg DB {', '.join(items)}\n"
        "msg_end EQU $\n"
        ".CODE\n"
        "main PROC\n"
        "  mov ax, @data\n"
        "  mov ds, ax\n"
        "  mov ah, 40h\n"
        "  mov bx, 1\n"
        "  mov cx, msg_end - msg\n"
        "  mov dx, OFFSET msg\n"
        "  int 21h\n"
        "  mov ah, 4Ch\n"
        "  mov al, 0\n"
        "  int 21h\n"
        "main ENDP\n"
        "END main\n"
    )
    src = Source(prog)
    src.raw = raw
    return src


def _make_emit(prefix: str, suffix: str):
    def emit_fn(raw: str) -> Source:
        if not raw.isascii():
            raise ValueError("raw must be ASCII")
        if raw.count(D) != 1:
            raise ValueError("raw must contain __INSERT_TABLE__ exactly once")
        left, right = raw.split(D)
        prog = prefix + _esc_c(left) + D + _esc_c(right) + suffix
        src = Source(prog)
        src.raw = raw
        return src

    return emit_fn


def _find_mark(s: str) -> str:
    for i in range(1000):
        m = f"@@M{i}@@"
        if m not in s:
            return m
    raise RuntimeError("no marker found")


def py_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"print(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".replace({json.dumps(mark)}, {json.dumps(D)}), end='')\n"
    )


def js_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"std.out.puts(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".split({json.dumps(mark)}).join({json.dumps(D)}));\n"
    )


SPECS = {
    "tasm63013": (
        "Turbo Assembler",
        "Borland TASM x86 MS-DOS assembler (.MODEL/.DATA/.CODE/PROC/INT 21h) / QuickJS",
        "en.wikipedia.org/wiki/Turbo_Assembler",
        emit_tasm,
        [
            (
                ".MODEL small\n.STACK 100h\n.DATA\n"
                "msg DB 'Hi!', 10, '$'\n"
                ".CODE\nmain PROC\n"
                "  mov ax, @data\n  mov ds, ax\n"
                "  mov ah, 09h\n  mov dx, OFFSET msg\n  int 21h\n"
                "  mov ah, 4Ch\n  mov al, 0\n  int 21h\n"
                "main ENDP\nEND main\n",
                "Hi!\n",
            ),
            (
                ".MODEL small\n.CODE\nmain PROC\n"
                "  mov ax, 0\n  mov cx, 6\n"
                "sum_lp:\n  add ax, cx\n  loop sum_lp\n"
                "  add ax, 44\n"
                "  mov dl, al\n  mov ah, 02h\n  int 21h\n"
                "  mov ah, 4Ch\n  mov al, 0\n  int 21h\n"
                "main ENDP\nEND main\n",
                "A",
            ),
            (
                ".MODEL small\n.DATA\n"
                "ok DB '42$'\n"
                ".CODE\n"
                "emit PROC\n  mov ah, 09h\n  int 21h\n  ret\nemit ENDP\n"
                "main PROC\n"
                "  mov ax, 6\n  mov bx, 7\n  mul bx\n  cmp ax, 42\n  jne bad\n"
                "  mov dx, OFFSET ok\n  call emit\n"
                "bad:\n  mov ah, 4Ch\n  mov al, 0\n  int 21h\n"
                "main ENDP\nEND main\n",
                "42",
            ),
            (
                emit_tasm("TASM\n__INSERT_TABLE__\nOK\n").replace(D, "0123abcdX"),
                "TASM\n0123abcdX\nOK\n",
            ),
        ],
        [
            ".CODE\nmain PROC\n  jmp nowhere\nmain ENDP\nEND main",
            ".CODE\nmain PROC\n  mov ax, 1\n  mov bx, 0\n  div bx\nmain ENDP\nEND main",
            ".CODE\nmain PROC\n  bogusop ax, bx\nmain ENDP\nEND main",
            ".DATA\nmsg DB 'unterminated",
        ],
    ),
    "sidopsp63013": (
        "SIDOPS+",
        "20-sim equation modeling language (parameters/variables/equations/int) / QuickJS",
        "pldb.io/concepts/sidopsp.html",
        _make_emit('constants string msg = "', '";\nfinalequations write(msg);\n'),
        [
            (
                "parameters\n"
                "  real t_end = 1.0 {s};\n"
                "  real dt = 0.25 {s};\n"
                "  real a = 4.0;\n"
                "variables\n"
                "  real x;\n"
                "  real v;\n"
                "equations\n"
                "  x = int(v, 0.0);\n"
                "  v = a;\n"
                "finalequations\n"
                "  write(round(x));\n",
                "4",
            ),
            (
                "constants\n"
                "  real g = 9.0;\n"
                "parameters\n"
                "  integer k = 3;\n"
                "variables\n"
                "  integer res;\n"
                "equations\n"
                "  res = k * 11 + g;\n"
                "finalequations\n"
                '  write("R=", res);\n',
                "R=42",
            ),
            (
                "parameters\n"
                "  integer n = 7;\n"
                "variables\n"
                "  string tag;\n"
                "code\n"
                '  tag = if n > 5 then "HIGH" else "LOW";\n'
                "finalequations\n"
                "  write(tag);\n",
                "HIGH",
            ),
            (
                _make_emit('constants string msg = "', '";\nfinalequations write(msg);\n')(
                    "SID\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "cafe09X"),
                "SID\ncafe09X\nOK\n",
            ),
        ],
        [
            "variables real a; real b; equations a = b + 1; b = a + 1;",
            "equations x = 1 / 0;",
            "unknownsection x = 1;",
            'constants string s = "unclosed;',
        ],
    ),
    "wafl63013": (
        "WAFL",
        "Functional expression language with where clauses, tuples, lists and recursion / QuickJS",
        "malkov.dev/wafl/",
        _make_emit('"', '"\n'),
        [
            (
                "fact(n) = if n <= 1 then 1 else n * fact(n - 1);\n"
                "fact(5)\n",
                "120",
            ),
            (
                "res = {# f(6), len([10, 20, 30]) #}\n"
                "where {\n"
                "  f(x) = x * 7;\n"
                "};\n"
                'str(res[0]) + ":" + str(res[1])\n',
                "42:3",
            ),
            (
                "fold(fn(a, b) => a + b, 0, map(fn(x) => x * x, [1, 2, 3, 4]))\n",
                "30",
            ),
            (
                _make_emit('"', '"\n')("WAFL\n__INSERT_TABLE__\nOK\n").replace(D, "dead01X"),
                "WAFL\ndead01X\nOK\n",
            ),
        ],
        [
            "missing_ident",
            "1 / 0",
            "head([])",
            '"unclosed',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, *_) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: bad_list for k, (*_, bad_list) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp63013a_{k}.js"], tests, ref)

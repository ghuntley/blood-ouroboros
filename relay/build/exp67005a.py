"""Module contract for exp670 lane 05: objective-modula-2, RISC-V Assembly, Stackish, Coco/R."""

import json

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
})


def _c_str(s: str) -> str:
    return '"' + s.translate(_C_TRANS) + '"'


# --- 1. objective-modula-2 ---
def emit_objm2(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "MODULE Emitter;\n"
        "BEGIN\n"
        f"  WriteString({_c_str(left)});\n"
        f'  WriteString("{D}");\n'
        f"  WriteString({_c_str(right)});\n"
        "END Emitter.\n"
    )
    return _make_source(code, raw)


# --- 2. RISC-V Assembly ---
def emit_riscv(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Build .data segment cleanly with left, D, right
    code = (
        ".data\n"
        f"s_left: .ascii {_c_str(left)}\n"
        f's_tbl:  .ascii "{D}"\n'
        f"s_right:.ascii {_c_str(right)}\n"
        ".text\n"
        ".globl _start\n"
        "_start:\n"
        "  li a7, 64\n"
        "  li a0, 1\n"
        "  la a1, s_left\n"
        f"  li a2, {len(left)}\n"
        "  ecall\n"
        "  li a0, 1\n"
        "  la a1, s_tbl\n"
        "  la a2, s_right\n"
        "  sub a2, a2, a1\n"
        "  ecall\n"
        "  li a0, 1\n"
        "  la a1, s_right\n"
        f"  li a2, {len(right)}\n"
        "  ecall\n"
        "  li a7, 93\n"
        "  li a0, 0\n"
        "  ecall\n"
    )
    return _make_source(code, raw)


# --- 3. Stackish ---
def _stackish_push_rev(s: str) -> str:
    # Push characters of s in reverse order without using '"' inside "..."
    rev = s[::-1]
    out = []
    for part in rev.split('"'):
        if part:
            out.append('"' + part + '"')
        out.append("99+9+7+")
    if out:
        out.pop()
    return "".join(out)


def _stackish_push_num(n: int) -> str:
    # Push non-negative integer n using digits 0-9 and '+' (compact base-9/9s)
    if n <= 9:
        return str(n)
    # Build via repeated chunks of 9s and powers? Simpler: stackish digits + '+' for small M (~150)
    parts = []
    rem = n
    while rem > 9:
        parts.append("9")
        rem -= 9
    if rem > 0:
        parts.append(str(rem))
    return "".join(parts) + ("+" * (len(parts) - 1))


def _emit_stackish_print_literal(s: str, buf: list):
    if not s:
        return
    base = sum(len(x) for x in buf)
    buf.append("0")
    buf.append(_stackish_push_rev(s))
    loop_idx = sum(len(x) for x in buf)
    # Loop: duplicate top, compare with 0 -> if equal jump to end; else ',', loop
    # Placeholder width 4 digits for end_idx is plenty (prefix < 1000 chars)
    loop_body_prefix = f"d0i=l"
    # Calculate exact length: loop_body_prefix + end_idx + "'" + "," + "l" + str(loop_idx) + "'"
    # Wait: compute fixed-point for end_idx digits
    for width in (2, 3, 4):
        end_idx = loop_idx + len(loop_body_prefix) + width + 1 + 1 + 1 + len(str(loop_idx)) + 1
        if len(str(end_idx)) == width:
            buf.append(f"{loop_body_prefix}{end_idx}',l{loop_idx}'")
            return
    raise RuntimeError("failed fixed-point label layout")


def emit_stackish(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    # Build prefix with fixed label offsets (< M):
    #   1. print left
    #   2. 0p       (popped gets 0_sent; main is [])
    #   3. l<M>'    (jump to M, right before l<after>'?"__INSERT_TABLE__"kl<drain>')
    #   4. drain:   kl<drain>'  (pops D into popped, then pops pf_idx and jumps to pf_idx!)
    #   5. after:   q 01- qq / \ 0  (restores main=[c=0, -1, 1, pf_idx, 0], popped clean!)
    #   6. pf:      qd0i=l<rs>',
    #   7. pr:      qqqqd0i=l<rs>',l<pr>'
    #   8. rs:      p
    #   9. cnt:     d01-i=l<right>'ppp\1+\l<cnt>'
    #  10. right:   print right; p \ <72-char padded (eof_offset - 1)> + j
    buf = []
    _emit_stackish_print_literal(left, buf)
    if left:
        buf.append("p")

    for w_m in (2, 3, 4):
        b = list(buf)
        b.append("l" + ("0" * w_m) + "'")
        drain_idx = sum(len(x) for x in b)
        drain_str = f"kl{drain_idx}'"
        b.append(drain_str)
        after_idx = sum(len(x) for x in b)
        # Setup main=[0, -1, after_idx, 1, 0] keeping popped untouched (no '/')
        b.append("q01-q\\q0")
        pf_idx = sum(len(x) for x in b)

        rs_added = False
        for w_rs1 in (2, 3, 4):
            for w_rs2 in (2, 3, 4):
                pf_str = f"qd0i=l{'0'*w_rs1}',"
                pr_idx = pf_idx + len(pf_str)
                pr_str = f"qqqqd0i=l{'0'*w_rs2}',l{pr_idx}'"
                rs_idx = pr_idx + len(pr_str)
                if len(str(rs_idx)) == w_rs1 and len(str(rs_idx)) == w_rs2:
                    b.append(f"qd0i=l{rs_idx}',")
                    b.append(f"qqqqd0i=l{rs_idx}',l{pr_idx}'")
                    assert sum(len(x) for x in b) == rs_idx
                    rs_added = True
                    break
            if rs_added:
                break
        if not rs_added:
            continue

        b.append("p")
        cnt_idx = sum(len(x) for x in b)
        cnt_added = False
        for w_rt in (2, 3, 4):
            # d01-i=l<rt>'ppp\1+\l<cnt_idx>'
            rt_idx = cnt_idx + 7 + w_rt + 9 + len(str(cnt_idx)) + 1
            if len(str(rt_idx)) == w_rt:
                b.append(f"d01-i=l{rt_idx}'ppp\\1+\\l{cnt_idx}'")
                assert sum(len(x) for x in b) == rt_idx
                cnt_added = True
                break
        if not cnt_added:
            continue

        _emit_stackish_print_literal(right, b)
        if right:
            b.append("p")
        push_after = _stackish_push_num(after_idx)
        jump_back = f"kl{drain_idx}'"
        HALT_WIDTH = 90
        m_guess = sum(len(x) for x in b) + HALT_WIDTH
        if len(str(m_guess)) == w_m:
            # At EOF: prefix (m_guess) + push_after + '0p"' + D + '"' + jump_back
            eof_offset = m_guess + len(push_after) + 4 + len(jump_back)
            core_halt = "p\\" + _stackish_push_num(eof_offset - 1) + "+j"
            assert len(core_halt) <= HALT_WIDTH, f"halt too long: {len(core_halt)}"
            halt_code = (" " * (HALT_WIDTH - len(core_halt))) + core_halt
            b[len(buf)] = f"l{m_guess}'"
            b.append(halt_code)
            prefix = "".join(b)
            assert len(prefix) == m_guess
            code = prefix + f'{push_after}0p"{D}"{jump_back}'
            return _make_source(code, raw)
    raise RuntimeError("Stackish layout failed")


# --- 4. Coco/R ---
def emit_cocor(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "COMPILER Emitter\n"
        "PRODUCTIONS\n"
        "  Emitter = (.\n"
        f"    Write({_c_str(left)});\n"
        f'    Write("{D}");\n'
        f"    Write({_c_str(right)});\n"
        "  .) .\n"
        "END Emitter.\n"
    )
    return _make_source(code, raw)


def _make_dq_wrappers(tag: str):
    def js_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        return (
            f"const d={json.dumps(D)}"
            ".split('\\\\').join('\\\\\\\\')"
            ".split('\"').join('\\\\\"')"
            ".split('\\n').join('\\\\n')"
            ".split('\\r').join('\\\\r')"
            ".split('\\t').join('\\\\t');"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
        )

    def py_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        return (
            f"d = ({json.dumps(D)}.replace('\\\\', '\\\\\\\\')"
            ".replace('\"', '\\\\\"')"
            ".replace('\\n', '\\\\n')"
            ".replace('\\r', '\\\\r')"
            ".replace('\\t', '\\\\t'))\n"
            f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
        )

    return js_w, py_w


_objm2_js, _objm2_py = _make_dq_wrappers("OBJM2")
_riscv_js, _riscv_py = _make_dq_wrappers("RISCV")
_cocor_js, _cocor_py = _make_dq_wrappers("COCOR")


def _stackish_js(t: str) -> str:
    assert t.count(D) == 1
    slot = "@@STACKISH_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    # D is arbitrary ASCII (without '"' for probe tables, or split on '"')
    return (
        f"const d={json.dumps(D)}.split('\"').join('\"99+9+7+\"');"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def _stackish_py(t: str) -> str:
    assert t.count(D) == 1
    slot = "@@STACKISH_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}.replace('\"', '\"99+9+7+\"')\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


def js_wrap(t: str, k: str = None) -> str:
    if k is None:
        if "MODULE Emitter;" in t:
            return _objm2_js(t)
        if ".globl _start" in t:
            return _riscv_js(t)
        if "COMPILER Emitter" in t:
            return _cocor_js(t)
        return _stackish_js(t)
    return {
        "objm267005": _objm2_js,
        "riscv67005": _riscv_js,
        "stackish67005": _stackish_js,
        "cocor67005": _cocor_js,
    }[k](t)


def py_wrap(t: str, k: str = None) -> str:
    if k is None:
        if "MODULE Emitter;" in t:
            return _objm2_py(t)
        if ".globl _start" in t:
            return _riscv_py(t)
        if "COMPILER Emitter" in t:
            return _cocor_py(t)
        return _stackish_py(t)
    return {
        "objm267005": _objm2_py,
        "riscv67005": _riscv_py,
        "stackish67005": _stackish_py,
        "cocor67005": _cocor_py,
    }[k](t)


labels = {
    "objm267005": ["objective-modula-2", "Kowarsch OOP hybrid of Modula-2 + Objective-C messaging & protocols / QuickJS"],
    "riscv67005": ["RISC-V Assembly", "RV32I/RV64I instruction set & Linux ecall stdout ABI / QuickJS"],
    "stackish67005": ["Stackish", "28-command dual-stack Turing-complete esolang (main + popped) / QuickJS"],
    "cocor67005": ["Coco/R", "Mossenbock L-attributed EBNF compiler generator with semantic actions / QuickJS"],
}

wrap = {
    "objm267005": emit_objm2,
    "riscv67005": emit_riscv,
    "stackish67005": emit_stackish,
    "cocor67005": emit_cocor,
}

refs = {
    "objm267005": "pldb.io/concepts/objective-modula-2.html",
    "riscv67005": "rosettacode.org/wiki/Category:RISC-V_Assembly",
    "stackish67005": "esolangs.org/wiki/Stackish",
    "cocor67005": "pldb.io/concepts/coco-r.html",
}

tests = {
    "objm267005": [
        (
            "MODULE Geometry;\n"
            "PROTOCOL Movable;\n"
            "  METHOD (self: *) moveBy: (INTEGER) dx;\n"
            "END Movable;\n"
            "CLASS Point (Object, Movable);\n"
            "VAR x, y: INTEGER;\n"
            "METHOD - (self: Point) setX: (INTEGER) nx y: (INTEGER) ny;\n"
            "BEGIN\n"
            "  x := nx; y := ny;\n"
            "END setX;\n"
            "METHOD - (self: Point) moveBy: (INTEGER) dx;\n"
            "BEGIN\n"
            "  x := x + dx;\n"
            "END moveBy;\n"
            "METHOD - (self: Point) show;\n"
            "BEGIN\n"
            '  WriteString("P("); WriteInt(x); WriteString(","); WriteInt(y); WriteString(")");\n'
            "END show;\n"
            "END Point;\n"
            "VAR p: Point;\n"
            "BEGIN\n"
            "  p := [Point alloc];\n"
            "  [p setX: 10 y: 20];\n"
            "  [p moveBy: 5];\n"
            "  [p show];\n"
            "END Geometry.\n",
            "P(15,20)",
        ),
        (
            "MODULE Loops;\n"
            "PROCEDURE Fact(n: INTEGER): INTEGER;\n"
            "BEGIN\n"
            "  IF n <= 1 THEN RETURN 1; ELSE RETURN n * Fact(n - 1); END;\n"
            "END Fact;\n"
            "VAR i, s: INTEGER;\n"
            "BEGIN\n"
            "  s := 0;\n"
            "  FOR i := 1 TO 4 DO s := s + i; END;\n"
            "  WriteInt(s); WriteString(\":\"); WriteInt(Fact(5));\n"
            "END Loops.\n",
            "10:120",
        ),
        (
            "MODULE ArrTest;\n"
            "VAR a: ARRAY 1..3 OF INTEGER;\n"
            "    i: INTEGER;\n"
            "BEGIN\n"
            "  i := 1;\n"
            "  WHILE i <= 3 DO a[i] := i * i; i := i + 1; END;\n"
            "  WriteInt(a[1] + a[2] + a[3]);\n"
            "END ArrTest.\n",
            "14",
        ),
    ],
    "riscv67005": [
        (
            ".data\n"
            'msg: .ascii "RV64!"\n'
            ".text\n"
            ".globl _start\n"
            "_start:\n"
            "  li a7, 64\n"
            "  li a0, 1\n"
            "  la a1, msg\n"
            "  li a2, 5\n"
            "  ecall\n"
            "  li a7, 93\n"
            "  li a0, 0\n"
            "  ecall\n",
            "RV64!",
        ),
        (
            ".text\n"
            ".globl _start\n"
            "_start:\n"
            "  li t0, 1\n"
            "  li t1, 0\n"
            "  li t2, 6\n"
            "loop:\n"
            "  beq t0, t2, done\n"
            "  add t1, t1, t0\n"
            "  addi t0, t0, 1\n"
            "  j loop\n"
            "done:\n"
            "  mv a0, t1\n"
            "  li a7, 1\n"
            "  ecall\n"
            "  li a7, 93\n"
            "  li a0, 0\n"
            "  ecall\n",
            "15",
        ),
        (
            ".text\n"
            ".globl _start\n"
            "_start:\n"
            "  li a0, 5\n"
            "  jal fact\n"
            "  li a7, 1\n"
            "  ecall\n"
            "  li a7, 93\n"
            "  li a0, 0\n"
            "  ecall\n"
            "fact:\n"
            "  li t0, 1\n"
            "  blez a0, base\n"
            "  addi sp, sp, -8\n"
            "  sw ra, 0(sp)\n"
            "  sw a0, 4(sp)\n"
            "  addi a0, a0, -1\n"
            "  jal fact\n"
            "  lw t1, 4(sp)\n"
            "  lw ra, 0(sp)\n"
            "  addi sp, sp, 8\n"
            "  mul a0, a0, t1\n"
            "  ret\n"
            "base:\n"
            "  li a0, 1\n"
            "  ret\n",
            "120",
        ),
    ],
    "stackish67005": [
        (
            '0"!dlroW ,olleH"d0i=l29\',l16\'',
            "Hello, World!",
        ),
        (
            "34+5-.",
            "2",
        ),
        (
            "12/..94i>91+.'",
            "1210",
        ),
    ],
    "cocor67005": [
        (
            "COMPILER Calc\n"
            "TOKENS\n"
            "  number = digit {digit}.\n"
            "PRODUCTIONS\n"
            "  Calc (. int v = 0; .) = Expr<out v> (. Write(\"ans=\", v); .) .\n"
            "  Expr<out int val> (. int t = 0; .) =\n"
            "    Term<out val>\n"
            "    { '+' Term<out t> (. val += t; .)\n"
            "    | '-' Term<out t> (. val -= t; .)\n"
            "    } .\n"
            "  Term<out int val> (. int f = 0; .) =\n"
            "    Factor<out val>\n"
            "    { '*' Factor<out f> (. val = val * f; .)\n"
            "    } .\n"
            "  Factor<out int val> = number (. val = Int(t); .) | '(' Expr<out val> ')' .\n"
            "END Calc.\n"
            'INPUT "2 + 3 * (4 + 5) - 1"\n',
            "ans=28",
        ),
        (
            "COMPILER Greet\n"
            "PRODUCTIONS\n"
            '  Greet = { "hi" (. Write("!"); .) } .\n'
            "END Greet.\n"
            'INPUT "hi hi hi"\n',
            "!!!",
        ),
        (
            "COMPILER SumList\n"
            "PRODUCTIONS\n"
            "  SumList (. int s = 0; .) =\n"
            "    number (. s += Int(t); .)\n"
            "    { ',' number (. s += Int(t); .) }\n"
            "    (. Write(s); .) .\n"
            "END SumList.\n"
            'INPUT "10, 20, 12"\n',
            "42",
        ),
    ],
}

bad = {
    "objm267005": [
        "MODULE M; BEGIN WriteInt(missing); END M.\n",
        "MODULE M; BEGIN WriteInt(1 DIV 0); END M.\n",
        "MODULE M; BEGIN [missing alloc]; END M.\n",
        "MODULE M; BEGIN WriteInt(1); END Wrong.\n",
    ],
    "riscv67005": [
        ".text\n_start:\n  badop a0, 1\n",
        ".text\n_start:\n  li t0, 0\n  div a0, a0, t0\n",
        ".text\n_start:\n  j missing_label\n",
        ".text\n_start:\n  li a7, 93\n  li a0, 1\n  ecall\n",
    ],
    "stackish67005": [
        "+",
        '"unterminated',
        "i=12",
        "@",
    ],
    "cocor67005": [
        "COMPILER G PRODUCTIONS G = 'a' . END G. INPUT \"b\"\n",
        "COMPILER G PRODUCTIONS G = (. Write(1 / 0); .) . END G.\n",
        "COMPILER G PRODUCTIONS G = (. Write(missing); .) . END G.\n",
        "COMPILER G PRODUCTIONS G = . END Wrong.\n",
    ],
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp67005a_{k}.js"], tests[k], refs[k])

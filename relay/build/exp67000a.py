"""Wave 670 Lane 00 language definitions and Ouroboros wrappers (exp67000)."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s):
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def emit_jocaml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'let () = print_string ("{_esc_c(left)}" ^ "{D}" ^ "{_esc_c(right)}");;\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_powerisa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        ".data\n"
        "msg:\n"
        f'  .ascii "{_esc_c(left)}"\n'
        f'  .ascii "{D}"\n'
        f'  .ascii "{_esc_c(right)}"\n'
        "msg_end:\n"
        ".text\n"
        ".globl _start\n"
        "_start:\n"
        "  li r0, 4\n"
        "  li r3, 1\n"
        "  lis r4, msg@ha\n"
        "  addi r4, r4, msg@l\n"
        "  lis r5, (msg_end - msg)@h\n"
        "  ori r5, r5, (msg_end - msg)@l\n"
        "  sc\n"
        "  li r0, 1\n"
        "  li r3, 0\n"
        "  sc\n"
    )
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "jocaml67000": emit_jocaml,
    "powerisa67000": emit_powerisa,
}


def dyn(d, k):
    return d


def _split_marker(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    tok = "__EXP67000_SLOT__"
    while tok in a or tok in b:
        tok = "_" + tok + "_"
    return a, b, tok


def py_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        "import sys\n"
        f'd = "{D}"\n'
        f"sys.stdout.write({json.dumps(a + tok + b)}.replace({json.dumps(tok)}, d))\n"
    )


def js_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        f'var d = "{D}";\n'
        f"std.out.puts({json.dumps(a + tok + b)}.split({json.dumps(tok)}).join(d));\n"
    )


labels = {
    "jocaml67000": [
        "JoCaml",
        "INRIA JoCaml concurrent join-calculus + OCaml: def c1 & c2, spawn, reply ... to ..., pattern matching / CPython WASI",
    ],
    "powerisa67000": [
        "IBM POWER Instruction Set Architecture",
        "IBM POWER RISC ISA: 32 GPRs (r0-r31), CR/LR/CTR, @ha/@l addressing, subf/bdnz/bl/sc syscalls / CPython WASI",
    ],
}

refs = {
    "jocaml67000": "https://jocaml.inria.fr/",
    "powerisa67000": "https://openpowerfoundation.org/specifications/isa/",
}

tests = {
    "jocaml67000": [
        (
            "def put(v) & state(cur) = reply () to put & state(v)\n"
            "or get() & state(cur) = reply cur to get & state(cur)\n"
            "in\n"
            "spawn state(10);\n"
            "let a = get() in\n"
            "let () = put(42) in\n"
            'Printf.printf "%d->%d" a (get());;\n',
            "10->42",
        ),
        (
            'def ping(x) & pong(y) = Printf.printf "join=%d" (x * y)\n'
            "in\n"
            "spawn (ping(6));\n"
            "spawn (pong(7));;\n",
            "join=42",
        ),
        (
            "let rec fact n = if n <= 1 then 1 else n * fact (n - 1) in\n"
            "let xs = List.map (fun k -> fact k) [3; 4; 5] in\n"
            "let total = List.fold_left (fun a b -> a + b) 0 xs in\n"
            'print_string ("sum=" ^ string_of_int total);;\n',
            "sum=150",
        ),
    ],
    "powerisa67000": [
        (
            ".data\n"
            'buf: .ascii "000"\n'
            ".text\n"
            ".globl _start\n"
            "_start:\n"
            "  li r3, 0\n"
            "  li r4, 1\n"
            "  li r5, 5\n"
            "  mtctr r5\n"
            "loop:\n"
            "  add r3, r3, r4\n"
            "  addi r4, r4, 1\n"
            "  bdnz loop\n"
            "  # r3 = 15; convert tens & ones dynamically via divw/mullw/subf\n"
            "  li r8, 10\n"
            "  divw r9, r3, r8\n"
            "  mullw r10, r9, r8\n"
            "  subf r11, r10, r3\n"
            "  addi r9, r9, 48\n"
            "  addi r11, r11, 48\n"
            "  lis r6, buf@ha\n"
            "  addi r6, r6, buf@l\n"
            "  stb r9, 0(r6)\n"
            "  stb r11, 1(r6)\n"
            "  li r0, 4\n"
            "  li r3, 1\n"
            "  mr r4, r6\n"
            "  li r5, 2\n"
            "  sc\n"
            "  li r0, 1\n"
            "  li r3, 0\n"
            "  sc\n",
            "15",
        ),
        (
            ".data\n"
            'out: .ascii "X"\n'
            ".text\n"
            ".globl _start\n"
            "_start:\n"
            "  li r3, 50\n"
            "  li r4, 9\n"
            "  bl calc\n"
            "  lis r6, out@ha\n"
            "  addi r6, r6, out@l\n"
            "  stb r3, 0(r6)\n"
            "  li r0, 4\n"
            "  li r3, 1\n"
            "  mr r4, r6\n"
            "  li r5, 1\n"
            "  sc\n"
            "  b done\n"
            "calc:\n"
            "  # POWER subf rD, rA, rB => rB - rA (50 - 9 = 41 -> '+' or +24 = 'A')\n"
            "  subf r3, r4, r3\n"
            "  addi r3, r3, 24\n"
            "  blr\n"
            "done:\n"
            "  li r0, 1\n"
            "  li r3, 0\n"
            "  sc\n",
            "A",
        ),
        (
            ".data\n"
            'txt: .asciz "hello"\n'
            ".text\n"
            ".globl _start\n"
            "_start:\n"
            "  la r6, txt\n"
            "  mr r7, r6\n"
            "up:\n"
            "  lbz r8, 0(r7)\n"
            "  cmpwi cr0, r8, 0\n"
            "  beq emit\n"
            "  addi r8, r8, -32\n"
            "  stb r8, 0(r7)\n"
            "  addi r7, r7, 1\n"
            "  b up\n"
            "emit:\n"
            "  li r0, 4\n"
            "  li r3, 1\n"
            "  mr r4, r6\n"
            "  li r5, 5\n"
            "  sc\n"
            "  li r0, 1\n"
            "  li r3, 0\n"
            "  sc\n",
            "HELLO",
        ),
    ],
}

bad = {
    "jocaml67000": "def join_ab() & missing_partner() = reply 1 to join_ab in print_int (join_ab());;",
    "powerisa67000": ".text\n_start:\n  invalid_ppc_op r1, r2\n",
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp67000a.py", k], tests[k], refs[k])

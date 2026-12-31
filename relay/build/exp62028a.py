import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s):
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
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def emit_rtl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    seq = 1
    if a:
        parts.append(f'(call_insn {seq} {seq-1} {seq+1} 1 (call (mem (symbol_ref "printf")) (const_string "%s") (const_string "{_c_esc(a)}")) -1 (nil))\n')
        seq += 1
    parts.append(f'(call_insn {seq} {seq-1} {seq+1} 1 (call (mem (symbol_ref "printf")) (const_string "%s") (const_string "{D}")) -1 (nil))\n')
    seq += 1
    if b:
        parts.append(f'(call_insn {seq} {seq-1} {seq+1} 1 (call (mem (symbol_ref "printf")) (const_string "%s") (const_string "{_c_esc(b)}")) -1 (nil))\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_lefun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    if a:
        args.append('"' + _c_esc(a) + '"')
    args.append('"' + D + '"')
    if b:
        args.append('"' + _c_esc(b) + '"')
    t = Source(":- " + ", ".join("write(" + x + ")" for x in args) + ".\n")
    t.raw = raw
    return t


def emit_metatem(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    if a:
        args.append('"' + _c_esc(a) + '"')
    args.append('"' + D + '"')
    if b:
        args.append('"' + _c_esc(b) + '"')
    t = Source("start => write(" + ", ".join(args) + ");\nrun(1);\n")
    t.raw = raw
    return t


def emit_scale(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["int main() {\n"]
    if a:
        parts.append('  printf("%s", "' + _c_esc(a) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    if b:
        parts.append('  printf("%s", "' + _c_esc(b) + '");\n')
    parts.append("  return 0;\n}\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "rtl62028": [
        "RTL",
        "GCC Register Transfer Language S-expression IR (insn, jump_insn, code_label, set, reg:SI, const_int) / CPython WASI",
    ],
    "lefun62028": [
        "LeFun",
        "Ait-Kaci logic+functional language with residuation (Horn clauses, equations, suspended constraints) / CPython WASI",
    ],
    "metatem62028": [
        "METATEM",
        "Barringer/Fisher/Gabbay 1989 single-agent executable temporal logic (previous, sometime, always, next) / CPython WASI",
    ],
    "scale62028": [
        "Scale",
        "Spectral Compute SCALE CUDA C++ superset (__global__ kernels, <<<B, T>>>, threadIdx/blockIdx, unroll) / CPython WASI",
    ],
}

wrap = {
    "rtl62028": emit_rtl,
    "lefun62028": emit_lefun,
    "metatem62028": emit_metatem,
    "scale62028": emit_scale,
}

tests = {
    "rtl62028": [
        (
            "(insn 1 0 2 1 (set (reg:SI 133 [y]) (const_int 42)) -1 (nil))\n"
            "(insn 2 1 3 1 (set (reg:SI 134 [x]) (plus:SI (reg:SI 133 [y]) (const_int 4 [0x4]))) -1 (nil))\n"
            '(call_insn 3 2 4 1 (call (mem (symbol_ref "printf")) (const_string "%d\\n") (reg:SI 134)) -1 (nil))\n',
            "46\n",
        ),
        (
            "(insn 1 0 2 1 (set (reg:SI 1) (const_int 1)) -1 (nil))\n"
            "(insn 2 1 3 1 (set (reg:SI 2) (const_int 0)) -1 (nil))\n"
            "(code_label 3 2 4 2 100)\n"
            "(insn 4 3 5 2 (set (reg:SI 2) (plus:SI (reg:SI 2) (reg:SI 1))) -1 (nil))\n"
            "(insn 5 4 6 2 (set (reg:SI 1) (plus:SI (reg:SI 1) (const_int 1))) -1 (nil))\n"
            "(jump_insn 6 5 7 2 (set (pc) (if_then_else (lt:SI (reg:SI 1) (const_int 5)) (label_ref 100) (pc))) -1 (nil))\n"
            '(call_insn 7 6 8 3 (call (mem (symbol_ref "printf")) (const_string "%d") (reg:SI 2)) -1 (nil))\n',
            "10",
        ),
        (
            "(insn 1 0 2 1 (set (reg:SI 1) (ior:SI (ashift:SI (const_int 4) (const_int 2)) (const_int 3))) -1 (nil))\n"
            '(call_insn 2 1 3 1 (call (mem (symbol_ref "printf")) (const_string "%d") (reg:SI 1)) -1 (nil))\n',
            "19",
        ),
    ],
    "lefun62028": [
        (
            "sq(X) = X * X.\n"
            ":- Z = sq(X), X = 6, write(Z).\n",
            "36",
        ),
        (
            "member(X, cons(X, T)).\n"
            "member(X, cons(H, T)) :- member(X, T).\n"
            "double(N) = N + N.\n"
            ":- member(A, cons(3, cons(7, nil))), B = double(A), A = 7, writeln(B).\n",
            "14\n",
        ),
        (
            "fact(N) = if N <= 1 then 1 else N * fact(N - 1).\n"
            ":- write(fact(5)).\n",
            "120",
        ),
    ],
    "metatem62028": [
        (
            'start => hungry;\nhungry => sometime(eat);\neat => write("ate");\nrun(3);\n',
            "ate",
        ),
        (
            'start => step0;\nprevious(step0) => step1, write("1");\nprevious(step1) => step2, write("2");\nrun(3);\n',
            "12",
        ),
        (
            'start => always(tick);\ntick and not start => write(".");\nrun(4);\n',
            "...",
        ),
    ],
    "scale62028": [
        (
            "__global__ void fillIdx(int *out) {\n"
            "  int idx = threadIdx.x + blockIdx.x * blockDim.x;\n"
            "  out[idx] = idx;\n"
            "}\n"
            "int main() {\n"
            "  int out[6];\n"
            "  fillIdx<<<2, 3>>>(out);\n"
            "  int s = 0;\n"
            "  [[clang::loop_unroll 6]]\n"
            "  for (int i = 0; i < 6; i++) s += out[i];\n"
            "  std::cout << s << std::endl;\n"
            "  return 0;\n"
            "}\n",
            "15\n",
        ),
        (
            "__global__ void scale10(int *arr) {\n"
            "  int i = threadIdx.x;\n"
            "  arr[i] = (i + 1) * 10;\n"
            "}\n"
            "int main() {\n"
            "  int a[3];\n"
            "  scale10<<<1, 3>>>(a);\n"
            '  std::cout << a[0] << " " << a[1] << " " << a[2] << std::endl;\n'
            "  return 0;\n"
            "}\n",
            "10 20 30\n",
        ),
        (
            "int fact(int n) { if (n <= 1) return 1; return n * fact(n - 1); }\n"
            'int main() { printf("%d", fact(6)); return 0; }\n',
            "720",
        ),
    ],
}

bad = {
    "rtl62028": [
        "(insn 1 0 2 1 (set (reg:SI 1) (const_int 1))",
        "(jump_insn 1 0 2 1 (set (pc) (label_ref 999)) -1 (nil))",
        "(insn 1 0 2 1 (set (reg:SI 1) (div:SI (const_int 1) (const_int 0))) -1 (nil))",
    ],
    "lefun62028": [
        "f(X) = X + 1.\n:- Z = f(Y), write(Z).\n",
        ":- unknown_pred(1).\n",
        "f(X) = X / 0.\n:- Z = f(1).\n",
    ],
    "metatem62028": [
        "start => badop(x);\nrun(1);\n",
        "start => ;\n",
        "run(1)\n",
    ],
    "scale62028": [
        "int foo() { return 1; }",
        "int main() { missingKernel<<<1, 1>>>(); return 0; }",
        "int main() { return 1 / 0; }",
    ],
}

refs = {
    "rtl62028": "en.wikipedia.org/wiki/Register_transfer_language",
    "lefun62028": "pldb.io/concepts/lefun.html",
    "metatem62028": "pldb.io/concepts/metatem.html",
    "scale62028": "scale-lang.com",
}


def register(reg):
    for k, ref in refs.items():
        reg(k, "python", ["-B", "/tools/exp62028a.py", k], tests[k], ref)

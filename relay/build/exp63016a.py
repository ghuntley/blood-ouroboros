import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif ord(c) < 32 or ord(c) == 127:
            out.append(f"\\x{ord(c):02x}")
        else:
            out.append(c)
    return "".join(out)


def _esc_xml(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def emit_stl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f"L '{left.replace(chr(39), chr(39)*2)}'\nOUTS\n"
        f"L '{D}'\nOUTS\n"
        f"L '{right.replace(chr(39), chr(39)*2)}'\nOUTS\n"
        "BE\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_wddx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "<wddxPacket version='1.0'><header/><data><string>"
        + _esc_xml(left)
        + f"<![CDATA[{D}]]>"
        + _esc_xml(right)
        + "</string></data></wddxPacket>\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_spar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "int main() {\n"
        f'  std::cout << "{_esc_c(left)}" << "{D}" << "{_esc_c(right)}";\n'
        "  return 0;\n"
        "}\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_symbolang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'PRINT("{_esc_c(left)}", "{D}", "{_esc_c(right)}")\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_ten15(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f'put_string("{_esc_c(left)}");\n'
        f'put_string("{D}");\n'
        f'put_string("{_esc_c(right)}")\n'
    )
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "stl63016": emit_stl,
    "wddx63016": emit_wddx,
    "spar63016": emit_spar,
    "symbolang63016": emit_symbolang,
    "ten1563016": emit_ten15,
}


def dyn(d, k):
    return d


def _split_marker(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    tok = "__EXP63016_SLOT__"
    while tok in a or tok in b:
        tok = "_" + tok + "_"
    return a, b, tok


def py_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        f'd = "{D}"\n'
        f"print({json.dumps(a + tok + b)}.replace({json.dumps(tok)}, d), end='')\n"
    )


def js_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        f'var d = "{D}";\n'
        f"std.out.puts({json.dumps(a + tok + b)}.split({json.dumps(tok)}).join(d));\n"
    )


labels = {
    "stl63016": [
        "Statement List",
        "Siemens SIMATIC S7 STL: ACCU1/ACCU2, RLO bit logic, integer math, jumps and LOOP / CPython WASI",
    ],
    "wddx63016": [
        "WDDX",
        "Web Distributed Data Exchange XML packet parser (<struct>, <array>, <recordset>, CDATA) / CPython WASI",
    ],
    "spar63016": [
        "SPAR",
        "SPar C++ stream-parallelism DSL with [[spar::ToStream]], Stage and Replicate pipelines / CPython WASI",
    ],
    "symbolang63016": [
        "SYMBOLANG",
        "Lapidus-Goldstein 1965 symbolic polynomial manipulation, DIFF, EVAL and SIMP / CPython WASI",
    ],
    "ten1563016": [
        "Ten15",
        "RSRE Ten15 strongly typed algebraic abstract machine notation / CPython WASI",
    ],
}

refs = {
    "stl63016": "pldb.io/concepts/stl.html",
    "wddx63016": "en.wikipedia.org/wiki/WDDX",
    "spar63016": "github.com/gmap/spar",
    "symbolang63016": "dl.acm.org/doi/10.1145/365474.365515",
    "ten1563016": "en.wikipedia.org/wiki/Ten15",
}

tests = {
    "stl63016": [
        (
            "      L 0\n"
            "      T MW10\n"
            "      L 5\n"
            "LP:   T MW12\n"
            "      L MW10\n"
            "      L MW12\n"
            "      +I\n"
            "      T MW10\n"
            "      L MW12\n"
            "      LOOP LP\n"
            "      L MW10\n"
            "      OUTI\n"
            "      BE\n",
            "15",
        ),
        (
            "      SET\n"
            "      = M0.0\n"
            "      A M0.0\n"
            "      JC YES\n"
            "      L 'no'\n"
            "      OUTS\n"
            "      BE\n"
            "YES:  L 6\n"
            "      L 7\n"
            "      *I\n"
            "      OUTI\n"
            "      BE\n",
            "42",
        ),
        (
            "      L 10\n"
            "      L 20\n"
            "      >I\n"
            "      JCN LESS\n"
            "      L 'gt'\n"
            "      OUTS\n"
            "      BE\n"
            "LESS: L 'lt'\n"
            "      OUTS\n"
            "      BE\n",
            "lt",
        ),
    ],
    "wddx63016": [
        (
            "<wddxPacket version='1.0'><header/><data>"
            "<struct><var name='n'><number>42</number></var>"
            "<var name='ok'><boolean value='true'/></var></struct>"
            "</data></wddxPacket>",
            '{"n":42,"ok":true}',
        ),
        (
            "<wddxPacket version='1.0'><header/><data>"
            "<recordset rowCount='2' fieldNames='k,v'>"
            "<field name='k'><string>a</string><string>b</string></field>"
            "<field name='v'><number>1</number><number>2</number></field>"
            "</recordset></data></wddxPacket>",
            '[{"__row__":0,"k":"a","v":1},{"__row__":1,"k":"b","v":2}]',
        ),
        (
            "<wddxPacket version='1.0'><header/><data>"
            "<string>hi<char code='20'/>&amp;<![CDATA[<>]]></string>"
            "</data></wddxPacket>",
            "hi &<>",
        ),
    ],
    "spar63016": [
        (
            "int compute(int x) { return x * 2; }\n"
            "int main() {\n"
            "  vector<int> in = {1, 2, 3, 4};\n"
            "  size_t i = 0;\n"
            "  [[spar::ToStream]]\n"
            "  while (i < in.size()) {\n"
            "    int item = 0;\n"
            "    [[spar::Stage, spar::Output(item)]]\n"
            "    { item = in[i]; i++; }\n"
            "    [[spar::Stage, spar::Input(item), spar::Output(item), spar::Replicate(2)]]\n"
            "    { item = compute(item); }\n"
            "    [[spar::Stage, spar::Input(item)]]\n"
            '    { std::cout << item << ","; }\n'
            "  }\n"
            "  return 0;\n"
            "}\n",
            "2,4,6,8,",
        ),
        (
            "int main() {\n"
            "  int s = 0;\n"
            "  int k = 1;\n"
            "  while (k <= 6) { s += k; k++; }\n"
            '  std::cout << "sum=" << s;\n'
            "  return 0;\n"
            "}\n",
            "sum=21",
        ),
        (
            "int fib(int n) { if (n <= 1) return n; return fib(n - 1) + fib(n - 2); }\n"
            "int main() { std::cout << fib(8); return 0; }\n",
            "21",
        ),
    ],
    "symbolang63016": [
        (
            "LET P = POLY(3*x^3 + 2*x + 5)\n"
            "LET D = DIFF(P, x)\n"
            "PRINT(SIMP(D))\n",
            "9*x^2 + 2",
        ),
        (
            "LET P = POLY((x + 1)^2)\n"
            "PRINT(SIMP(P), \"=\", EVAL(P, x, 5))\n",
            "x^2 + 2*x + 1=36",
        ),
        (
            "LET A = POLY(x*y + y^2)\n"
            "PRINT(SIMP(DIFF(A, y)))\n",
            "x + 2*y",
        ),
    ],
    "ten1563016": [
        (
            "fun fact(n : Int) : Int =\n"
            "  if n <= 1 then 1 else n * fact(n - 1)\n"
            "in\n"
            "  put_string(int_to_str(fact(6)))\n",
            "720",
        ),
        (
            'let p : (String, Int) = ("ok", 42) in\n'
            'put_string(fst(p) + ":" + int_to_str(snd(p)))\n',
            "ok:42",
        ),
        (
            "let inc = fn x : Int => x + 1 in\n"
            "put_string(int_to_str(inc(inc(40))))\n",
            "42",
        ),
    ],
}

bad = {
    "stl63016": "JU MISSING_LBL\n",
    "wddx63016": "<wddxPacket version='1.0'><header/><data><array length='3'><number>1</number></array></data></wddxPacket>",
    "spar63016": "int main() { std::cout << missing_var; return 0; }",
    "symbolang63016": "PRINT(BADFUNC(1))",
    "ten1563016": 'let x : Int = "wrong" in put_string("no")',
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp63016a.py", k], tests[k], refs[k])

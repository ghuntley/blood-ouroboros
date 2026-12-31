import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s: str) -> str:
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
        elif ch == "\0":
            out.append("\\0")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _glicol_esc(s: str) -> str:
    return _c_esc(s).replace("`", "\\u0060")


def _cdata_esc(s: str) -> str:
    return s.replace("]]>", "]]]]><![CDATA[>")


def emit_sham(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        "(dmodule emit_tbl\n"
        "  (dfunction main () void\n"
        "    (block\n"
        f'      (expr (app (external libc fputs (tptr i8) -> i32) (const string "{_c_esc(a)}{D}{_c_esc(b)}")))\n'
        "      (return (void)))))\n"
    )
    t = Source(code)
    t.raw = raw
    t.k = "sham66023"
    return t


def emit_glicol(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'out: constsig 0.0 >> meta `print("{_glicol_esc(a)}{D}{_glicol_esc(b)}")`\n'
    t = Source(code)
    t.raw = raw
    t.k = "glicol66023"
    return t


def emit_soarml(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        '<sml doctype="call" smlversion="9.6.0" id="1">'
        '<command name="cmdline" output="raw">'
        f'<arg param="line"><![CDATA[echo -n {_cdata_esc(a)}{D}{_cdata_esc(b)}]]></arg>'
        "</command></sml>\n"
    )
    t = Source(code)
    t.raw = raw
    t.k = "soarml66023"
    return t


def _marker(s: str) -> str:
    i = 0
    while f"@@MK{i}@@" in s:
        i += 1
    return f"@@MK{i}@@"


def py_wrap(t: str) -> str:
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t: str) -> str:
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    "sham66023": ["sham", "Walia/Shan/Tobin-Hochstadt Racket-embedded JIT DSL (dmodule, dfunction, set!, while, let, app) / Python"],
    "glicol66023": ["Glicol", "Qichao Lan graph-oriented live coding music language (~ref >> chains, DSP nodes, seq, eval, meta) / Python"],
    "soarml66023": ["Soar Markup Language", "Univ. of Michigan Soar SML XML command & working-memory language (<sml>, <command>, <wme>, <rhs_write>) / Python"],
}

wrap = {
    "sham66023": emit_sham,
    "glicol66023": emit_glicol,
    "soarml66023": emit_soarml,
}

tests = {
    "sham66023": [
        (
            "(dmodule fact_mod\n"
            "  (dfunction fact ((n i64)) i64\n"
            "    (if (app (intrinsic icmp-sle i64) (var n) (si64 1))\n"
            "      (return (si64 1))\n"
            "      (return (app (intrinsic mul i64) (var n)\n"
            "        (app (rs fact) (app (intrinsic sub i64) (var n) (si64 1)))))))\n"
            "  (dfunction main () void\n"
            "    (block\n"
            '      (expr (app (external libc printf (tptr i8) -> i32) (const string "fact(6)=%d\\n") (app (rs fact) (si64 6))))\n'
            "      (return (void)))))\n",
            "fact(6)=720\n",
        ),
        (
            "(dmodule loop_mod\n"
            '  (dg-string title "SUM")\n'
            "  (dfunction main () void\n"
            "    (block\n"
            "      (expr (let ((i (si64 1) i64) (acc (si64 0) i64))\n"
            "        (while (app (intrinsic icmp-sle i64) (var i) (si64 5))\n"
            "          (block\n"
            "            (set! acc (app (intrinsic add i64) (var acc) (var i)))\n"
            "            (set! i (app (intrinsic add i64) (var i) (si64 1)))))\n"
            '        (app (external libc printf (tptr i8) -> i32) (const string "%s=%d\\n") (global title) (var acc))))\n'
            "      (return (void)))))\n",
            "SUM=15\n",
        ),
        (
            "(dmodule switch_mod\n"
            "  (dfunction classify ((x i32)) i32\n"
            "    (block\n"
            "      (switch (var x)\n"
            "        ((si32 1) (return (si32 100)))\n"
            "        ((si32 2) (return (si32 200)))\n"
            "        (default (return (si32 999))))))\n"
            "  (dfunction main () void\n"
            "    (block\n"
            '      (expr (app (external libc printf (tptr i8) -> i32) (const string "c=%d") (app (rs classify) (si32 2))))\n'
            "      (return (void)))))\n",
            "c=200",
        ),
        (
            emit_sham('SH1\n"__INSERT_TABLE__"\\SH2\n').replace(D, "a9X"),
            'SH1\n"a9X"\\SH2\n',
        ),
    ],
    "glicol66023": [
        (
            "// Additive synth graph\n"
            "~pit: speed 2.0 >> seq 69 72;\n"
            "~osc: sin ~pit >> mul 0.5;\n"
            "out: ~osc >> lpf 1200 1.0;\n",
            "samples=128 rms=0.1508 peak=0.2585 head=[0.0000,0.0009,0.0025,0.0050]\n",
        ),
        (
            "~a: constsig 2.0 >> mul 3.0;\n"
            "~b: constsig 4.0;\n"
            "out: mix ~a ~b >> add 0.5;\n",
            "samples=128 rms=10.5000 peak=10.5000 head=[10.5000,10.5000,10.5000,10.5000]\n",
        ),
        (
            "~val: eval `a := 6; b := 7; a * b`;\n"
            "out: ~val >> add 8;\n",
            "samples=128 rms=50.0000 peak=50.0000 head=[50.0000,50.0000,50.0000,50.0000]\n",
        ),
        (
            emit_glicol('GL1\n"`__INSERT_TABLE__`"\\GL2\n').replace(D, "b8X"),
            'GL1\n"`b8X`"\\GL2\n',
        ),
    ],
    "soarml66023": [
        (
            '<sml doctype="call" smlversion="9.6.0" id="10">\n'
            '  <command name="create_agent"><arg param="name">rover</arg></command>\n'
            '  <command name="input">\n'
            '    <arg param="agent">rover</arg>\n'
            '    <wme id="I2" attr="status" value="ready" valtype="string" action="add"/>\n'
            '    <wme id="I2" attr="battery" value="95" valtype="int" action="add"/>\n'
            '  </command>\n'
            '  <command name="cmdline"><arg param="line">print I2</arg></command>\n'
            "</sml>\n",
            '<result name="rover" status="created"/>\n(I2 ^battery 95 ^status ready)\n',
        ),
        (
            '<sml doctype="call" id="11">\n'
            '  <command name="create_agent"><arg param="name">a1</arg></command>\n'
            '  <command name="input">\n'
            '    <wme id="S1" attr="x" value="10" valtype="int" action="add"/>\n'
            '    <wme id="S1" attr="tmp" value="drop" valtype="string" action="add"/>\n'
            '    <wme id="S1" attr="tmp" action="remove"/>\n'
            "  </command>\n"
            '  <command name="get_all_input"/>\n'
            "</sml>\n",
            '<result name="a1" status="created"/>\n(S1 ^x 10 :int)\n',
        ),
        (
            '<sml doctype="notify" smlversion="9.6.0">\n'
            '  <rhs_write string="SML-OK:"/>\n'
            '  <command name="version"/>\n'
            "</sml>\n",
            "SML-OK:Soar SML 9.6.0\n",
        ),
        (
            emit_soarml('SM1\n"<__INSERT_TABLE__>"&SM2\n').replace(D, "c7X"),
            'SM1\n"<c7X>"&SM2\n',
        ),
    ],
}

bad = {
    "sham66023": [
        "(dmodule broken (dfunction main () void",
        "(dmodule badfn (dfunction main () void (expr (app (rs missing_fn) (si64 1)))))",
        "(dmodule badop (dfunction main () void (expr (app (intrinsic nope i64) (si64 1)))))",
    ],
    "glicol66023": [
        "~a: sin 440;",  # missing out:
        "out: unknown_dsp_node 123;",  # unknown node
        "~a: ~b >> add 1; ~b: ~a >> mul 2; out: ~a;",  # cycle
    ],
    "soarml66023": [
        "<not_sml><command name='version'/></not_sml>",
        '<sml doctype="call"><command name="unknown_cmd"/></sml>',
        '<sml doctype="call"><command name="create_agent"></command></sml>',
    ],
}

refs = {
    "sham66023": "https://arxiv.org/abs/2005.09028",
    "glicol66023": "https://glicol.org/",
    "soarml66023": "https://github.com/SoarGroup/Soar/blob/master/Core/ConnectionSML/src/sml_Names.cpp",
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp66023a.py", k], tests[k], refs[k])

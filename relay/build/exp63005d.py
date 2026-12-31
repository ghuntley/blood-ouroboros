import json

D = "__INSERT_TABLE__"
KEY = "xdl63005"
NAME = "XDL"
REF = "sourceforge.net/projects/rapidsmith/"


class Source(str):
    pass


def _esc_dquote(s):
    out = ['"']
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
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'design "relay" "xc6slx16csg324-3" ;\n'
        f'inst "p1" "IOB", unplaced, cfg {_esc_dquote("TEXT:" + left)} ;\n'
        f'inst "p2" "IOB", unplaced, cfg "TEXT:{D}" ;\n'
        f'inst "p3" "IOB", unplaced, cfg {_esc_dquote("TEXT:" + right)} ;\n'
        "enddesign ;\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@XDL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@XDL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Xilinx Design Language FPGA physical netlist & LUT HDL / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            'design "full_adder" "xc6slx16csg324-3" ;\n'
            'inst "a_in" "IOB", placed PAD_X0Y1 IOB_X0Y1, cfg "INIT:1" ;\n'
            'inst "b_in" "IOB", placed PAD_X0Y2 IOB_X0Y2, cfg "INIT:1" ;\n'
            'inst "c_in" "IOB", placed PAD_X0Y3 IOB_X0Y3, cfg "INIT:0" ;\n'
            'inst "adder" "SLICEL", placed CLB_X1Y1 SLICE_X2Y2,\n'
            '  cfg "F:sum_lut:#LUT:O6=((A1@A2)@A3) G:cout_lut:#LUT:O5=((A1*A2)+(A3*(A1@A2)))" ;\n'
            'inst "sum_out" "IOB", placed PAD_X2Y1 IOB_X2Y1, cfg "PROBE:sum" ;\n'
            'inst "cout_out" "IOB", placed PAD_X2Y2 IOB_X2Y2, cfg "PROBE:cout" ;\n'
            'net "na", outpin "a_in" O, inpin "adder" A1, pip INT_X0Y1 W1 -> E1 ;\n'
            'net "nb", outpin "b_in" O, inpin "adder" A2 ;\n'
            'net "nc", outpin "c_in" O, inpin "adder" A3 ;\n'
            'net "nsum", outpin "adder" O6, inpin "sum_out" I ;\n'
            'net "ncout", outpin "adder" O5, inpin "cout_out" I ;\n'
            "enddesign ;\n",
            "sum=0\ncout=1\n",
        ),
        (
            "# 2-to-1 MUX using TIEOFF/GND and SLICEL LUT\n"
            'design "mux2" "xc6slx16csg324-3" ;\n'
            'inst "hi" "TIEOFF", unplaced, cfg "" ;\n'
            'inst "lo" "GND", unplaced, cfg "" ;\n'
            'inst "sel" "IOB", placed PAD_X1Y0 IOB_X1Y0, cfg "INIT:0" ;\n'
            'inst "mux" "SLICEL", placed CLB_X2Y2 SLICE_X4Y4,\n'
            '  cfg "F:m:#LUT:D=((~A3*A1)+(A3*A2))" ;\n'
            'inst "q" "IOB", placed PAD_X2Y0 IOB_X2Y0, cfg "PROBE:out" ;\n'
            'net "n1", outpin "hi" P, inpin "mux" A1 ;\n'
            'net "n2", outpin "lo" G, inpin "mux" A2 ;\n'
            'net "n3", outpin "sel" O, inpin "mux" A3 ;\n'
            'net "nq", outpin "mux" D, inpin "q" I ;\n'
            "enddesign ;\n",
            "out=1\n",
        ),
        (
            '  design "chain" "xc6slx16csg324-3" ;\n'
            'inst "x" "IOB", unplaced, cfg "INIT:1" ;\n'
            'inst "inv" "SLICEM", unplaced, cfg "#LUT:O6=(~A1)" ;\n'
            'inst "buf" "BUFG", unplaced, cfg "" ;\n'
            'inst "y" "IOB", unplaced, cfg "PROBE:inv_x" ;\n'
            'net "n0", outpin "x" O, inpin "inv" A1 ;\n'
            'net "n1", outpin "inv" O6, inpin "buf" I ;\n'
            'net "n2", outpin "buf" O, inpin "y" I ;\n'
            "enddesign ;\n",
            "inv_x=0\n",
        ),
    ]
}

bad = {
    KEY: [
        'design "cyc" "xc6" ; inst "a" "SLICEL", unplaced, cfg "#LUT:O6=(~A1)" ; net "n", outpin "a" O6, inpin "a" A1 ; enddesign ;',
        'design "badref" "xc6" ; inst "a" "IOB", unplaced, cfg "INIT:1" ; net "n", outpin "a" O, inpin "missing" A1 ; enddesign ;',
        'inst "orphan" "IOB", unplaced, cfg "INIT:1" ;',
    ]
}


def register(reg):
    reg(
        KEY,
        "qjs",
        ["--std", "--script", "/tools/exp63005d_xdl.js"],
        tests[KEY],
        REF,
    )

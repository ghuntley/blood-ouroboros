import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
    out = []
    for c in s:
        o = ord(c)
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(
        "(edif Wrap\n"
        "  (edifVersion 2 0 0)\n"
        "  (edifLevel 0)\n"
        f'  (property stdout (string "{_esc(a)}{D}{_esc(b)}"))\n'
        ")\n"
    )
    t.raw = raw
    t.k = "edif61021"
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


wrap = {"edif61021": emit}
labels = {
    "edif61021": [
        "EDIF",
        "Electronic Design Interchange Format S-expression netlist & logic simulator / QuickJS",
    ]
}

tests = [
    (
        "(edif HalfAdder\n"
        "  (edifVersion 2 0 0)\n"
        "  (edifLevel 0)\n"
        "  (library stdlib\n"
        "    (cell XOR2 (view sym (interface (port A (direction INPUT)) (port B (direction INPUT)) (port Y (direction OUTPUT)))))\n"
        "    (cell AND2 (view sym (interface (port A (direction INPUT)) (port B (direction INPUT)) (port Y (direction OUTPUT)))))\n"
        "    (cell Top (view net\n"
        "      (interface (port X (direction INPUT)) (port Z (direction INPUT)) (port SUM (direction OUTPUT)) (port CRY (direction OUTPUT)))\n"
        "      (contents\n"
        "        (instance u1 (viewRef sym (cellRef XOR2 (libraryRef stdlib))))\n"
        "        (instance u2 (viewRef sym (cellRef AND2 (libraryRef stdlib))))\n"
        "        (net nX (joined (portRef X) (portRef A (instanceRef u1)) (portRef A (instanceRef u2))))\n"
        "        (net nZ (joined (portRef Z) (portRef B (instanceRef u1)) (portRef B (instanceRef u2))))\n"
        "        (net nSUM (joined (portRef Y (instanceRef u1)) (portRef SUM)))\n"
        "        (net nCRY (joined (portRef Y (instanceRef u2)) (portRef CRY)))\n"
        "      ))))\n"
        "  (design top (cellRef Top (libraryRef stdlib)))\n"
        "  (stimulus X 1)\n"
        "  (stimulus Z 1)\n"
        "  (probe nSUM)\n"
        "  (probe nCRY)\n"
        ")\n",
        "nSUM=0\nnCRY=1\n",
    ),
    (
        "(edif InverterChain\n"
        "  (edifVersion 2 0 0)\n"
        "  (library work\n"
        "    (cell INV (view v (interface (port A) (port Y))))\n"
        "    (cell Chain (view v\n"
        "      (interface (port IN) (port OUT))\n"
        "      (contents\n"
        "        (instance g1 (viewRef v (cellRef INV)))\n"
        "        (instance g2 (viewRef v (cellRef INV)))\n"
        "        (net a (joined (portRef IN) (portRef A (instanceRef g1))))\n"
        "        (net mid (joined (portRef Y (instanceRef g1)) (portRef A (instanceRef g2))))\n"
        "        (net b (joined (portRef Y (instanceRef g2)) (portRef OUT)))\n"
        "      ))))\n"
        "  (design top (cellRef Chain (libraryRef work)))\n"
        "  (stimulus IN 0)\n"
        "  (probe mid)\n"
        "  (probe b)\n"
        ")\n",
        "mid=1\nb=0\n",
    ),
    (
        "(edif Inventory\n"
        "  (edifVersion 2 0 0)\n"
        "  (library libA (cell C1) (cell C2))\n"
        "  (library libB (cell C3))\n"
        "  (report libraries)\n"
        "  (report cells)\n"
        ")\n",
        "libraries=2\ncells=3\n",
    ),
]

bad = [
    "(not_edif foo)",
    "(edif Unclosed (library libA)",
    "(edif BadProbe (library w (cell T (view v (contents)))) (design d (cellRef T (libraryRef w))) (probe missing))",
]


def register(reg):
    reg(
        "edif61021",
        "qjs",
        ["--std", "--script", "/tools/exp61021b_edif61021.js"],
        tests,
        "en.wikipedia.org/wiki/EDIF",
    )

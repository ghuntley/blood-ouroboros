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
    t = Source(f'printf("%s", "{_esc(a)}{D}{_esc(b)}");\n')
    t.raw = raw
    t.k = "gnupoke65007"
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


wrap = {"gnupoke65007": emit}
labels = {
    "gnupoke65007": [
        "GNU Poke",
        "Structured binary data types, field constraints, struct methods, fun and printf / QuickJS",
    ]
}

tests = [
    (
        "fun checksum = (byte[] data) int:\n"
        "{\n"
        "  var sum = 0;\n"
        "  for (b in data)\n"
        "    sum += b;\n"
        "  return sum & 0xff;\n"
        "}\n"
        "type Packet = struct\n"
        "{\n"
        "  byte magic == 0xab;\n"
        "  byte size;\n"
        "  byte[size] payload;\n"
        "  fun get_info = string:\n"
        "  {\n"
        "    return format(\"size=%u\", size);\n"
        "  }\n"
        "  int csum = checksum(payload);\n"
        "};\n"
        "var pkt = Packet { magic = 0xab, size = 3, payload = [10, 20, 30] };\n"
        "printf(\"%s;csum=%u\\n\", pkt.get_info(), pkt.csum);\n",
        "size=3;csum=60\n",
    ),
    (
        "type Pair = struct { int x : x > 0; int y; };\n"
        "var p = Pair { x = 6, y = 7 };\n"
        "printf(\"%v\", p);\n",
        "Pair {x=6,y=7}",
    ),
    (
        "fun fact = (int n) int:\n"
        "{\n"
        "  if (n <= 1) return 1;\n"
        "  return n * fact(n - 1);\n"
        "}\n"
        "printf(\"0x%x\", fact(5));\n",
        "0x78",
    ),
]

bad = [
    "type P = struct { byte magic == 0xab; }; var p = P { magic = 0x00 };",
    "type P = struct { byte sz; byte[sz] buf; }; var p = P { sz = 3, buf = [1] };",
    "printf(\"%d\", 1 / 0);",
]


def register(reg):
    reg(
        "gnupoke65007",
        "qjs",
        ["--std", "--script", "/tools/exp65007a_gnupoke65007.js"],
        tests,
        "pldb.io/concepts/poke.html",
    )

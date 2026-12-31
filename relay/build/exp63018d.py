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
    t = Source(f'@emit("{_esc(a)}{D}{_esc(b)}")\n;\n')
    t.raw = raw
    t.k = "typespec63018"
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


wrap = {"typespec63018": emit}
labels = {
    "typespec63018": [
        "TypeSpec",
        "API/schema definition language with models, inheritance, spreads, interfaces and ops / QuickJS",
    ]
}

tests = [
    (
        "namespace Api;\n"
        "model Base { id: int32; }\n"
        "model User extends Base { name: string; tag?: string; }\n",
        '{"models":{"Api.Base":{"type":"object","properties":{"id":{"ref":"int32"}},"required":["id"]},"Api.User":{"type":"object","properties":{"id":{"ref":"int32"},"name":{"ref":"string"},"tag":{"ref":"string"}},"required":["id","name"]}}}\n',
    ),
    (
        "model Err { code: 404; }\n"
        "model Item { title: string; }\n"
        "@route(\"/items\")\n"
        "interface Items {\n"
        "  @get list(): Item[];\n"
        "  @post create(item: Item): Item | Err;\n"
        "}\n",
        '{"models":{"Err":{"type":"object","properties":{"code":{"const":404}},"required":["code"]},"Item":{"type":"object","properties":{"title":{"ref":"string"}},"required":["title"]}},"operations":{"Items.list":{"method":"GET","route":"/items","params":0,"returns":{"type":"array","items":{"ref":"Item"}}},"Items.create":{"method":"POST","route":"/items","params":1,"returns":{"anyOf":[{"ref":"Item"},{"ref":"Err"}]}}}}\n',
    ),
    (
        "alias ID = string;\n"
        "model Meta { v: int32; }\n"
        "model Box { id: ID; ...Meta; }\n",
        '{"models":{"Meta":{"type":"object","properties":{"v":{"ref":"int32"}},"required":["v"]},"Box":{"type":"object","properties":{"v":{"ref":"int32"},"id":{"ref":"string"}},"required":["v","id"]}}}\n',
    ),
]

bad = [
    "model A extends B { x: int32; } model B extends A { y: int32; }",
    "model Bad { x: UnknownType; }",
    "model Unclosed { x: int32;",
]


def register(reg):
    reg(
        "typespec63018",
        "qjs",
        ["--std", "--script", "/tools/exp63018d_typespec63018.js"],
        tests,
        "typespec.io",
    )

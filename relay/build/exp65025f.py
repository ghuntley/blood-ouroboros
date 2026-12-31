import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "nice65025": [
        "Nice",
        "Bonniot multi-method & option-type language: external multimethod dispatch, ?T optionals, lambdas / QuickJS",
    ]
}


def _esc(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'void main(String[] args) {{\n  print("{_esc(left)}{D}{_esc(right)}");\n}}\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="nice65025"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"nice65025": emit}

tests = [
    (
        "class Shape { }\nclass Circle extends Shape { int r; }\nclass Rect extends Shape { int w; int h; }\nint area(Shape s);\narea(Circle c) = 3 * c.r * c.r;\narea(Rect r) = r.w * r.h;\nvoid main(String[] args) {\n  Shape c = new Circle(r: 2);\n  Shape r = new Rect(w: 5, h: 6);\n  print(area(c) + area(r));\n}\n",
        "42",
    ),
    (
        'String hit(Shape a, Shape b) = "generic";\nclass Shape {}\nclass Circle extends Shape {}\nclass Rect extends Shape {}\nhit(Circle a, Rect b) = "circle-rect";\nvoid main(String[] args) {\n  Shape c = new Circle();\n  Shape r = new Rect();\n  println(hit(c, r));\n}\n',
        "circle-rect\n",
    ),
    (
        "void main(String[] args) {\n  ?int opt = null;\n  int[] xs = [1, 2, 3];\n  int sum = xs.map((int x) => x * 10).reduce((int a, int b) => a + b, 0);\n  print(opt == null ? sum : 0);\n}\n",
        "60",
    ),
]

bad = {
    "nice65025": [
        'int foo(int x); void main(String[] args) { print(foo("bad")); }\n',
        "void main(String[] args) { print(missingVar); }\n",
        "class Broken {\n",
    ]
}


def register(reg):
    reg(
        "nice65025",
        "qjs",
        ["--std", "--script", "/tools/exp65025f_nice65025.js"],
        tests,
        "en.wikipedia.org/wiki/Nice_(programming_language)",
    )

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "blue65025": [
        "Blue",
        "Univ. of Sydney pure OO Design-by-Contract language: class/internal/interface, pre/post assertions / Python WASI",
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
    code = (
        "class Main is\n  interface\n    main is\n      do\n"
        f'        out.write("{_esc(left)}{D}{_esc(right)}");\n'
        "      end main\nend Main\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="blue65025"):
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


wrap = {"blue65025": emit}

tests = [
    (
        "class Main is\n  internal\n    acc: Integer := 0;\n  interface\n    add(x: Integer) -> Integer is\n      pre x > 0\n      do\n        acc := acc + x;\n        result := acc;\n      post result > 0\n    end add\n    main is\n      do\n        out.write(add(20) + add(2));\n      end main\nend Main\n",
        "42",
    ),
    (
        "class Main is\n  interface\n    main is\n      var i: Integer := 0;\n          s: Integer := 0;\n      do\n        for i := 1 to 5 do\n          s := s + i * i;\n        end for;\n        out.writeln(s);\n      end main\nend Main\n",
        "55\n",
    ),
    (
        'class Main is\n  interface\n    main is\n      var n: Integer := 7;\n      do\n        if n > 5 then\n          out.write("ok");\n        else\n          out.write("no");\n        end if;\n      end main\nend Main\n',
        "ok",
    ),
]

bad = {
    "blue65025": [
        "class Main is interface f(x: Integer) is pre x > 0 do out.write(x); end f main is do f(0); end main end Main\n",
        "class Main is interface f(x: Integer) -> Integer is do result := x; post result > 10 end f main is do out.write(f(3)); end main end Main\n",
        "not a class\n",
    ]
}


def register(reg):
    reg(
        "blue65025",
        "python",
        ["-B", "/tools/exp65025e.py", "blue65025"],
        tests,
        "en.wikipedia.org/wiki/Blue_(programming_language)",
    )

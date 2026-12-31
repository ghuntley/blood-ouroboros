import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        'filter "Wrap";\n'
        'group "System";\n'
        "code\n"
        f'  print({_q(left)}, "{D}", {_q(right)});\n'
        "end;\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "fxscript61030": [
        "FXScript",
        "Apple Final Cut Pro effects scripting (filter, input sliders/colors, image buffers, code..end) / CPython WASI",
    ]
}

wrap = {"fxscript61030": emit}

tests = [
    (
        'filter "Brightness";\n'
        'group "Video";\n'
        'input gain, "Gain", Slider, 25, -100, 100;\n'
        "code\n"
        "  offset(input, dest, gain, gain, gain);\n"
        "  print(getPixel(dest, 0, 0));\n"
        "end;\n",
        "125",
    ),
    (
        'generator "Grid";\n'
        'group "Video";\n'
        "code\n"
        "  point dim;\n"
        "  integer s;\n"
        "  dimensionsOf(dest, dim);\n"
        "  s = 0;\n"
        "  for i = 1 to dim.x\n"
        "    s = s + i;\n"
        "  next;\n"
        "  print(s * dim.y);\n"
        "end;\n",
        "40",
    ),
    (
        'filter "TintCheck";\n'
        'group "Color";\n'
        'input tintColor, "Tint", Color, 128, 255, 255;\n'
        "code\n"
        "  tint(input, dest, tintColor, 100);\n"
        "  print(getPixel(dest, 1, 1));\n"
        "end;\n",
        "50",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "fxscript61030": [
        "code\n  print(1);\nend;\n",
        'filter "Bad";\ncode\n  print(1 / 0);\nend;\n',
        'filter "Bad";\ncode\n  print("unclosed);\nend;\n',
    ]
}

ref = "en.wikipedia.org/wiki/FXScript"


def register(reg):
    reg("fxscript61030", "python", ["-B", "/tools/exp61030g.py", "fxscript61030"], tests, ref)

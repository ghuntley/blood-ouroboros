import json

D = "__INSERT_TABLE__"
K = "ughh80005"
SPECIAL = set("!;~:@`^%$#[]()|*&\\")


class Source(str):
    pass


def _build_lut():
    lut = []
    for o in range(128):
        ch = chr(o)
        if ch in SPECIAL:
            lut.append("\\" + ch)
        elif (o < 32 and ch not in "\n\r\t") or o == 127:
            lut.append(f"*{o}*%")
        else:
            lut.append(ch)
    return lut


_LUT = _build_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return "".join(lut[ord(c)] for c in d)


def emit_ughh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = "@@UGHH_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        f'const d = "{D}";\n'
        f"const lut = {lut_json};\n"
        "const parts = new Array(d.length);\n"
        "for (let i = 0; i < d.length; i++) parts[i] = lut[d.charCodeAt(i)];\n"
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        f'd = "{D}"\n'
        f"lut = {lut_json}\n"
        'enc = "".join(lut[ord(c)] for c in d)\n'
        f'print({body!r}.replace({slot!r}, enc), end="")\n'
    )


labels = {
    K: [
        "Ughh",
        "Double-precision stack & return-stack Turing tarpit (functions, labels, if-else, arithmetic, escapes) / QuickJS",
    ]
}

wrap = {K: emit_ughh}

bad = {
    K: [
        "(0)",
        "](missing_fn)",
        "@+",
        "*0*@/",
        "&&unclosed",
    ]
}


def register(reg):
    tests = [
        (
            "[(fact)(!*1*@-@+()|(!*1*@-@+](fact)@*))*5*](fact)`*10*%",
            "120\n",
        ),
        (
            "*65*$(loop)!%!*69*@-@+()|(*1*@+#(loop))",
            "ABCDE",
        ),
        (
            "*10**20*:*2*@/&& ignore *99* &&*1*;@**10.6*@>*99**1*~`\\,`\\,`\\,`\\*\\&",
            "11,99,10,20*&",
        ),
        (
            "hi&comment\n\\!\\*\\**65*%",
            "hi!**A",
        ),
    ]
    reg(
        K,
        "qjs",
        ["--std", "--script", "/tools/exp80005a_ughh.js"],
        tests,
        "https://esolangs.org/wiki/Ughh",
    )

import json

D = "__INSERT_TABLE__"
KEY = "uniconadl63005"
NAME = "unicon-adl"
REF = "cs.cmu.edu/afs/cs/project/vit/www/unicon/index.html"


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
        "COMPONENT Relay\n"
        "  INTERFACE IS TYPE Filter\n"
        "    PLAYER out IS StreamOut\n"
        "  END INTERFACE\n"
        "  IMPLEMENTATION IS\n"
        f"    EMIT {_esc_dquote(left)}\n"
        f'    EMIT "{D}"\n'
        f"    EMIT {_esc_dquote(right)}\n"
        "  END IMPLEMENTATION\n"
        "END Relay\n"
        "CONFIGURATION Main\n"
        "  USES r INTERFACE Relay\n"
        "END Main\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@UNICONADL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@UNICONADL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "CMU UniCon Architecture Description Language / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "COMPONENT Gen\n"
            "  INTERFACE IS TYPE Computation\n"
            "    PLAYER out IS StreamOut\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            "    PRODUCE [1, 2, 3, 4, 5, 6]\n"
            "  END IMPLEMENTATION\n"
            "END Gen\n"
            "COMPONENT ScaleEven\n"
            "  INTERFACE IS TYPE Filter\n"
            "    PLAYER inp IS StreamIn\n"
            "    PLAYER out IS StreamOut\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            "    FILTER (even)\n"
            "    MAP (* 10)\n"
            "    FOLD (+)\n"
            "  END IMPLEMENTATION\n"
            "END ScaleEven\n"
            "COMPONENT OutFile\n"
            "  INTERFACE IS TYPE SeqFile\n"
            "    PLAYER inp IS StreamIn\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            "    SINK total\n"
            "  END IMPLEMENTATION\n"
            "END OutFile\n"
            "CONNECTOR DataPipe\n"
            "  PROTOCOL IS TYPE Pipe\n"
            "    ROLE src IS Source\n"
            "    ROLE dst IS Sink\n"
            "  END PROTOCOL\n"
            "END DataPipe\n"
            "CONFIGURATION Demo\n"
            "  USES g INTERFACE Gen\n"
            "  USES f INTERFACE ScaleEven\n"
            "  USES o INTERFACE OutFile\n"
            "  USES p1 PROTOCOL DataPipe\n"
            "  USES p2 PROTOCOL DataPipe\n"
            "  CONNECT g.out TO p1.src\n"
            "  CONNECT p1.dst TO f.inp\n"
            "  CONNECT f.out TO p2.src\n"
            "  CONNECT p2.dst TO o.inp\n"
            "END Demo\n",
            "total=120\n",
        ),
        (
            "CONNECTOR FastPipe\n"
            "  PROTOCOL IS TYPE Pipe\n"
            "    ROLE src IS Source\n"
            "    ROLE dst IS Sink\n"
            "  END PROTOCOL\n"
            "END FastPipe\n"
            "COMPONENT Words\n"
            "  INTERFACE IS TYPE Computation\n"
            "    PLAYER out IS StreamOut\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            '    PRODUCE ["cmu", "-", "adl"]\n'
            "    MAP (UPPER)\n"
            "    FOLD (++)\n"
            "  END IMPLEMENTATION\n"
            "END Words\n"
            "COMPONENT Printer\n"
            "  INTERFACE IS TYPE General\n"
            "    PLAYER inp IS StreamIn\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            "    SINK banner\n"
            "  END IMPLEMENTATION\n"
            "END Printer\n"
            "CONFIGURATION TextPipe\n"
            "  USES w INTERFACE Words\n"
            "  USES p INTERFACE Printer\n"
            "  USES fp PROTOCOL FastPipe\n"
            "  CONNECT w.out TO fp.src\n"
            "  CONNECT fp.dst TO p.inp\n"
            "END TextPipe\n",
            "banner=CMU-ADL\n",
        ),
        (
            "-- Filter and multiply pipeline\n"
            "COMPONENT Src\n"
            "  INTERFACE IS TYPE Computation\n"
            "    PLAYER out IS StreamOut\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            "    PRODUCE [3, 7, 11, 2]\n"
            "    FILTER (> 5)\n"
            "    MAP (+ 1)\n"
            "    FOLD (*)\n"
            "  END IMPLEMENTATION\n"
            "END Src\n"
            "COMPONENT Dest\n"
            "  INTERFACE IS TYPE SeqFile\n"
            "    PLAYER inp IS StreamIn\n"
            "  END INTERFACE\n"
            "  IMPLEMENTATION IS\n"
            "    SINK prod\n"
            "  END IMPLEMENTATION\n"
            "END Dest\n"
            "CONFIGURATION MulSys\n"
            "  USES s INTERFACE Src\n"
            "  USES d INTERFACE Dest\n"
            "  CONNECT s.out TO d.inp\n"
            "END MulSys\n",
            "prod=96\n",
        ),
    ]
}

bad = {
    KEY: [
        "COMPONENT A INTERFACE IS TYPE Filter PLAYER inp IS StreamIn END INTERFACE IMPLEMENTATION IS BUILTIN END IMPLEMENTATION END A\n"
        "COMPONENT B INTERFACE IS TYPE Filter PLAYER out IS StreamOut END INTERFACE IMPLEMENTATION IS BUILTIN END IMPLEMENTATION END B\n"
        "CONFIGURATION Bad USES a INTERFACE A USES b INTERFACE B CONNECT a.inp TO b.out END Bad\n",
        "CONFIGURATION Missing USES x INTERFACE NoSuchComp END Missing\n",
        "COMPONENT EmptyOnly INTERFACE IS TYPE General END INTERFACE IMPLEMENTATION IS BUILTIN END IMPLEMENTATION END EmptyOnly\n",
    ]
}


def register(reg):
    reg(
        KEY,
        "qjs",
        ["--std", "--script", "/tools/exp63005b_uniconadl.js"],
        tests[KEY],
        REF,
    )

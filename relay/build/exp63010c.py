import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _dax_str(s):
    if not s:
        return '""'
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if o < 32 or o == 127:
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf = []
            parts.append(f"UNICHAR({o})")
        elif ch == '"':
            buf.append('""')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + "".join(buf) + '"')
    return " & ".join(parts)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        "table Wrap\n"
        f"\tmeasure 'Out' = {_dax_str(left)} & \"{D}\" & {_dax_str(right)}\n"
        "EVALUATE 'Wrap'[Out]\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP630_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP630_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "tmdl63010": [
        "TMDL",
        "Microsoft Tabular Model Definition Language (tables, columns, DAX measures, EVALUATE) / CPython WASI",
    ]
}

wrap = {"tmdl63010": emit}

tests = [
    (
        "model SalesModel\n"
        "\ttable Sales\n"
        "\t\tcolumn Item\n"
        "\t\t\tdataType: string\n"
        "\t\tcolumn Qty\n"
        "\t\t\tdataType: int64\n"
        "\t\tcolumn Price\n"
        "\t\t\tdataType: int64\n"
        '\t\trow "Widget", 4, 25\n'
        '\t\trow "Gadget", 6, 40\n'
        "\t\trow Item=\"Bolt\", Qty=10, Price=20\n"
        "\t\tmeasure 'Total Revenue' = SUMX(Sales, Sales[Qty] * Sales[Price])\n"
        "EVALUATE \"rev=\" & [Total Revenue] & UNICHAR(10)\n",
        "rev=540\n",
    ),
    (
        "table Metrics\n"
        "\tcolumn Score\n"
        "\t\tdataType: int64\n"
        "\trow 55\n"
        "\trow 80\n"
        "\trow 90\n"
        "\tmeasure 'AvgScore' = AVERAGE(Metrics[Score])\n"
        "\tmeasure 'HighCount' = COUNTROWS(FILTER(Metrics, Metrics[Score] >= 80))\n"
        "EVALUATE VAR a = [AvgScore] VAR h = [HighCount] RETURN \"avg=\" & a & \";hi=\" & h & UNICHAR(10)\n",
        "avg=75;hi=2\n",
    ),
    (
        "table Items\n"
        "\tcolumn Cost\n"
        "\t\tdataType: int64\n"
        "\trow 10\n"
        "\trow 95\n"
        "\trow 45\n"
        "\tmeasure 'Spread' = ```\n"
        "\t\tVAR lo = MIN(Items[Cost])\n"
        "\t\tVAR hi = MAX(Items[Cost])\n"
        "\t\tRETURN IF(DIVIDE(hi, lo, 0) > 5, CONCATENATE(\"lo=\", lo & \";hi=\" & hi), \"narrow\")\n"
        "\t\t```\n"
        "EVALUATE 'Items'[Spread] & UNICHAR(10)\n",
        "lo=10;hi=95\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "alpha,beta,gamma"),
        "PREFIX\nalpha,beta,gamma\nSUFFIX\n",
    ),
]

bad = {
    "tmdl63010": [
        "table Sales\n\tcolumn X\n\t\tdataType: int64\n",
        "table Sales\n\tcolumn X\n\t\tdataType: int64\nEVALUATE SUM(Sales[Missing])\n",
        "table Sales\n\tmeasure 'Bad' = \"unclosed\nEVALUATE [Bad]\n",
    ]
}


def register(reg):
    reg(
        "tmdl63010",
        "python",
        ["-B", "/tools/exp63010c.py", "tmdl63010"],
        tests,
        "learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview",
    )

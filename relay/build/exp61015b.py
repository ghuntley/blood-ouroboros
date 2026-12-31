import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _fcode_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o == 127:
            out.append('"(%02x)' % o)
        else:
            out.append(ch)
    return "".join(out)


def emit_fcode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["fcode-version3\n"]
    if a:
        parts.append('" ' + _fcode_esc(a) + '" type\n')
    parts.append('" ' + D + '" type\n')
    if b:
        parts.append('" ' + _fcode_esc(b) + '" type\n')
    parts.append("fcode-end\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def _empl_lines(s):
    # Split on \n so multi-line text stays O(N) without deep concatenation chains
    segs = s.split("\n")
    out = []
    for idx, seg in enumerate(segs):
        if seg:
            out.append("WRITE '" + seg.replace("'", "''") + "'")
        if idx + 1 < len(segs):
            out.append("WRITE char 10")
    return out


def emit_empl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = []
    if a:
        lines.extend(_empl_lines(a))
    lines.append("WRITE '" + D + "'")
    if b:
        lines.extend(_empl_lines(b))
    t = Source("\n".join(lines) + "\n")
    t.raw = raw
    return t


def _ecma_expr(s):
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            cur.append('""')
        elif o < 32 or o == 127:
            if cur:
                parts.append('"' + "".join(cur) + '"')
                cur = []
            parts.append("CHR$(%d)" % o)
        else:
            cur.append(ch)
    if cur:
        parts.append('"' + "".join(cur) + '"')
    return ";".join(parts) if parts else '""'


def emit_ecma(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = []
    ln = 10
    if a:
        lines.append(f"{ln} PRINT {_ecma_expr(a)};")
        ln += 10
    lines.append(f'{ln} PRINT "{D}";')
    ln += 10
    if b:
        lines.append(f"{ln} PRINT {_ecma_expr(b)};")
        ln += 10
    lines.append(f"{ln} END\n")
    t = Source("\n".join(lines))
    t.raw = raw
    return t


def emit_jamesca(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)

    def cdata(s):
        return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"

    rep = []
    if a:
        rep.append(cdata(a))
    rep.append("<![CDATA[" + D + "]]>")
    if b:
        rep.append(cdata(b))
    src = (
        "<cellular-automaton-model>\n"
        "  <dimensions>2</dimensions>\n"
        "  <neighborhood>Moore</neighborhood>\n"
        "  <states><state>0</state><state>1</state></states>\n"
        "  <rules><rule><current-state>0</current-state><condition>neighbors(1) == 3</condition><next-state>1</next-state></rule></rules>\n"
        "  <report>" + "".join(rep) + "</report>\n"
        "</cellular-automaton-model>\n"
    )
    t = Source(src)
    t.raw = raw
    return t


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "fcode61015": [
        "F-code",
        "IEEE 1275 Open Firmware FCode stack-based Forth (fcode-version3, new-device, property, : ;, do..loop) / QuickJS WASI",
    ],
    "empl61015": [
        "EMPL",
        "Erik Mueller 1977 8080 ASCII micro-APL (right-to-left evaluation, 1D vectors, iota, rho, +/ reduce) / QuickJS WASI",
    ],
    "ecma61015": [
        "ECMA",
        "ECMA-55 Minimal BASIC (line numbers, LET, PRINT zones/; suppression, FOR..NEXT, IF..THEN line, GOSUB) / QuickJS WASI",
    ],
    "jamesca61015": [
        "JAMES II/Rule-based Cellular Automata",
        "JAMES II XML rule-based cellular automata simulation formalism (Moore/VonNeumann neighborhoods, state rules) / QuickJS WASI",
    ],
}

wrap = {
    "fcode61015": emit_fcode,
    "empl61015": emit_empl,
    "ecma61015": emit_ecma,
    "jamesca61015": emit_jamesca,
}

tests = {
    "fcode61015": [
        (
            'fcode-version3\nnew-device\n" my-dev" encode-string " name" property\n'
            '" name" get-property type cr\nfinish-device\nfcode-end\n',
            "my-dev\n",
        ),
        (
            "fcode-version3\n: sq dup * ;\n6 sq . cr\n4 0 do i . loop\nfcode-end\n",
            "36 \n0 1 2 3 ",
        ),
        (
            'fcode-version3\n3 5 < if ." LT" else ." GE" then\nfcode-end\n',
            "LT",
        ),
    ],
    "empl61015": [
        (
            "2-6-3\n",
            "-1\n",
        ),
        (
            "SPEED:=2059\nSPEED-59\n+/iota 5\n",
            "2000\n15\n",
        ),
        (
            "3 rho 7 9\nWRITE 'hi'\n",
            "7 9 7\nhi",
        ),
    ],
    "ecma61015": [
        (
            "10 LET S = 0\n20 FOR I = 1 TO 5\n30 LET S = S + I * I\n40 NEXT I\n50 PRINT S\n60 END\n",
            "55\n",
        ),
        (
            '10 LET A$ = "OK"\n20 GOSUB 50\n30 GOTO 70\n50 PRINT A$;"!";\n60 RETURN\n70 END\n',
            "OK!",
        ),
        (
            "10 LET X = 1\n20 PRINT X;\n30 LET X = X + 1\n40 IF X <= 4 THEN 20\n50 END\n",
            "1234",
        ),
    ],
    "jamesca61015": [
        (
            "<cellular-automaton-model>\n"
            "  <dimensions>2</dimensions>\n"
            "  <neighborhood>Moore</neighborhood>\n"
            "  <states><state>0</state><state>1</state></states>\n"
            "  <rules>\n"
            "    <rule><current-state>1</current-state><condition>neighbors(1) == 2 || neighbors(1) == 3</condition><next-state>1</next-state></rule>\n"
            "    <rule><current-state>1</current-state><condition>neighbors(1) &lt; 2 || neighbors(1) &gt; 3</condition><next-state>0</next-state></rule>\n"
            "    <rule><current-state>0</current-state><condition>neighbors(1) == 3</condition><next-state>1</next-state></rule>\n"
            "  </rules>\n"
            "  <steps>1</steps>\n"
            "  <grid>\n"
            "    0 1 0\n"
            "    0 1 0\n"
            "    0 1 0\n"
            "  </grid>\n"
            "</cellular-automaton-model>\n",
            "0 0 0\n1 1 1\n0 0 0\n",
        ),
        (
            "<cellular-automaton-model>\n"
            "  <dimensions>2</dimensions>\n"
            "  <neighborhood>VonNeumann</neighborhood>\n"
            "  <states><state>0</state><state>1</state></states>\n"
            "  <rules>\n"
            "    <rule><current-state>0</current-state><condition>neighbors(1) &gt;= 2</condition><next-state>1</next-state></rule>\n"
            "  </rules>\n"
            "  <steps>1</steps>\n"
            "  <grid>\n"
            "    0 1 0\n"
            "    1 0 1\n"
            "    0 0 0\n"
            "  </grid>\n"
            "</cellular-automaton-model>\n",
            "1 1 1\n1 1 1\n0 0 0\n",
        ),
        (
            "<cellular-automaton-model>\n"
            "  <dimensions>2</dimensions>\n"
            "  <neighborhood>Moore</neighborhood>\n"
            "  <states><state>0</state><state>1</state></states>\n"
            "  <rules><rule><current-state>0</current-state><condition>neighbors(1) == 3</condition><next-state>1</next-state></rule></rules>\n"
            "  <report><![CDATA[CA-OK]]></report>\n"
            "</cellular-automaton-model>\n",
            "CA-OK",
        ),
    ],
}

bad = {
    "fcode61015": [
        "fcode-version3\n: broken 1 2\nfcode-end\n",
        "fcode-version3\nfinish-device\nfcode-end\n",
        "fcode-version3\n1 0 /\nfcode-end\n",
    ],
    "empl61015": [
        "UNKNOWN_VAR + 1\n",
        "1 2 + 1 2 3\n",
        "5 / 0\n",
    ],
    "ecma61015": [
        "PRINT 1\n",
        "10 PRINT 1\n",
        "10 GOTO 99\n20 END\n",
    ],
    "jamesca61015": [
        "<cellular-automaton-model><dimensions>3</dimensions></cellular-automaton-model>",
        "<bad-xml/>",
        "<cellular-automaton-model><dimensions>2</dimensions><neighborhood>Moore</neighborhood><states><state>0</state></states><rules><rule><current-state>9</current-state><condition>0</condition><next-state>0</next-state></rule></rules></cellular-automaton-model>",
    ],
}

refs = {
    "fcode61015": "en.wikipedia.org/wiki/FCode",
    "empl61015": "foldoc.org/EMPL",
    "ecma61015": "ecma-international.org/publications-and-standards/standards/ecma-55/",
    "jamesca61015": "rosettacode.org/wiki/Category:JAMES_II/Rule-based_Cellular_Automata",
}


def register(reg):
    for k, ref in refs.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp61015b_{k}.js"], tests[k], ref)

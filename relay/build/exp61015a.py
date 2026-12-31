import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s):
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
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def _cdata(s):
    return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def emit_hopeplus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append('write "' + _c_esc(a) + '";\n')
    parts.append('write "' + D + '";\n')
    if b:
        parts.append('write "' + _c_esc(b) + '";\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_flexml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    doc_parts = []
    if a:
        doc_parts.append("<chunk>" + _cdata(a) + "</chunk>")
    doc_parts.append("<chunk><![CDATA[" + D + "]]></chunk>")
    if b:
        doc_parts.append("<chunk>" + _cdata(b) + "</chunk>")
    src = (
        '<!DOCTYPE actions SYSTEM "flexml-act.dtd">\n'
        "<actions>\n"
        '  <end tag="chunk"><![CDATA[printf("%s", {#PCDATA});]]></end>\n'
        "</actions>\n"
        "<document>" + "".join(doc_parts) + "</document>\n"
    )
    t = Source(src)
    t.raw = raw
    return t


def emit_dpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append('(princ "' + _c_esc(a) + '")')
    parts.append('(princ "' + D + '")')
    if b:
        parts.append('(princ "' + _c_esc(b) + '")')
    t = Source("".join(parts) + "\n")
    t.raw = raw
    return t


def emit_keylist(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = ["database Relay", "1", '10001, text, "Payload"']
    if a:
        lines.append('record "' + _c_esc(a) + '"')
    lines.append('record "' + D + '"')
    if b:
        lines.append('record "' + _c_esc(b) + '"')
    lines.append("export raw\n")
    t = Source("\n".join(lines))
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
    "hopeplus61015": [
        "Hope+",
        "Imperial College / ICL equational pattern-matching functional language (dec, --- <=, data, lambda) / CPython WASI",
    ],
    "flexml61015": [
        "FleXML",
        "Kristoffer Rose DTD-driven action XML processor (<actions>, <start>, <end>, {#PCDATA}, {attr}) / CPython WASI",
    ],
    "dpl61015": [
        "DPL",
        "MIT Design Procedure Language (defpart, call-by-keyword :key args, rect, princ) / CPython WASI",
    ],
    "keylist61015": [
        "KeyList Databasing",
        "BrailleNote KeyList (.klt) database schema, autocap/allcaps/autonum formatting and export / CPython WASI",
    ],
}

wrap = {
    "hopeplus61015": emit_hopeplus,
    "flexml61015": emit_flexml,
    "dpl61015": emit_dpl,
    "keylist61015": emit_keylist,
}

tests = {
    "hopeplus61015": [
        (
            "dec fact : num -> num;\n--- fact 0 <= 1;\n--- fact n <= n * fact(n - 1);\nfact 6;\n",
            "720\n",
        ),
        (
            "data tree(alpha) == null ++ node(alpha x tree(alpha) x tree(alpha));\n"
            "dec depth : tree(alpha) -> num;\n"
            "--- depth(null) <= 0;\n"
            "--- depth(node(v, l, r)) <= 1 + max(depth(l), depth(r));\n"
            "depth(node(1, node(2, null, null), null));\n",
            "2\n",
        ),
        (
            "dec twice : (alpha -> alpha) -> (alpha -> alpha);\n"
            "--- twice(f) <= lambda(x) => f(f(x));\n"
            "dec sq : num -> num;\n--- sq(x) <= x * x;\n"
            'write (twice(sq)(3));\nwrite ("!");\n',
            "81!",
        ),
    ],
    "flexml61015": [
        (
            '<!DOCTYPE actions SYSTEM "flexml-act.dtd">\n'
            "<actions>\n"
            '  <start tag="item"><![CDATA[printf("Found:%s;", {id});if ({!href}) { printf("none;"); } else { printf("%s;", {href}); }]]></start>\n'
            '  <end tag="item"><![CDATA[printf("txt=%s\\n", {#PCDATA});]]></end>\n'
            "</actions>\n"
            '<catalog><item id="i1" href="ok">A</item><item id="i2">B</item></catalog>\n',
            "Found:i1;ok;txt=A\nFound:i2;none;txt=B\n",
        ),
        (
            '<!DOCTYPE actions SYSTEM "flexml-act.dtd">\n'
            "<actions>\n"
            '  <start tag="row"><![CDATA[printf("[%s=", {k});]]></start>\n'
            '  <end tag="row"><![CDATA[printf("%s]", {#PCDATA});]]></end>\n'
            "</actions>\n"
            '<tbl><row k="x">42</row><row k="y">7</row></tbl>\n',
            "[x=42][y=7]",
        ),
        (
            '<!DOCTYPE actions SYSTEM "flexml-act.dtd">\n'
            "<actions>\n"
            '  <end tag="p"><![CDATA[printf("%s\\n", {#PCDATA});]]></end>\n'
            "</actions>\n"
            "<doc><p><![CDATA[hello <xml>]]></p></doc>\n",
            "hello <xml>\n",
        ),
    ],
    "dpl61015": [
        (
            "(defpart cell ((:width 4) (:length 5))\n"
            "  (rect (:width width) (:length length)))\n"
            "(print (area (cell (:width 6))))\n",
            "30\n",
        ),
        (
            "(defpart fib (n)\n"
            "  (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))\n"
            "(print (fib 8))\n",
            "21\n",
        ),
        (
            '(let ((x 3) (y 4)) (princ "res=" (+ (* x x) (* y y))))\n',
            "res=25",
        ),
    ],
    "keylist61015": [
        (
            "database Contacts\n3\n"
            '10001, name, autocap, "First"\n'
            '10002, text, allcaps, "State"\n'
            '10003, phone, autonum, "Tel"\n'
            'record "ada lovelace", "uk", "020-7946"\n'
            "export csv\n",
            "First,State,Tel\nAda Lovelace,UK,020-7946\n",
        ),
        (
            "database Log\n2\n"
            '10001, text, allcaps, "Tag"\n'
            '10002, text, "Msg"\n'
            'record "ok", "ready"\n'
            'record "go", "run"\n'
            "export csv\n",
            "Tag,Msg\nOK,ready\nGO,run\n",
        ),
        (
            "database Raw\n1\n"
            '10001, text, "Data"\n'
            'record "alpha"\n'
            'record "-beta"\n'
            "export raw\n",
            "alpha-beta",
        ),
    ],
}

bad = {
    "hopeplus61015": [
        "dec f : num -> num;\n--- f 0 <= 1;\nf 5;\n",
        "write (1 / 0);",
        "dec g : num -> num;",
    ],
    "flexml61015": [
        "<actions></actions>",
        "<actions><start></start></actions><doc/>",
        "<actions></actions><doc><unclosed></doc>",
    ],
    "dpl61015": [
        "(defpart p ((:w 1)) w)\n(p (:unknown 2))\n",
        "(+ 1 2",
        "(/ 5 0)",
    ],
    "keylist61015": [
        "database Bad\n2\n10001, text, \"OnlyOne\"\nexport csv\n",
        'record "orphan"\nexport csv\n',
        "unknowncmd\n",
    ],
}

refs = {
    "hopeplus61015": "en.wikipedia.org/wiki/Hope_(programming_language)",
    "flexml61015": "en.wikipedia.org/wiki/FleXML",
    "dpl61015": "dspace.mit.edu/handle/1721.1/6328",
    "keylist61015": "rosettacode.org/wiki/Category:KeyList_Databasing",
}


def register(reg):
    for k, ref in refs.items():
        reg(k, "python", ["-B", "/tools/exp61015a.py", k], tests[k], ref)

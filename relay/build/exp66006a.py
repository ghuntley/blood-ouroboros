"""Wave 660 Lane 06 language roster, wrappers, and verification fixtures."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw: str, text: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    return res


def _esc_dq(s: str) -> str:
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


def _cdata_safe(s: str) -> str:
    return s.replace("]]>", "]]]]><![CDATA[>")


def emit_dllup(raw: str) -> Source:
    a, b = raw.split(D, 1)
    assert "\n???\n" not in a and "\n???\n" not in b
    return _make_source(raw, "\n???\n" + a + D + b + "\n???\n")


def emit_peg(raw: str) -> Source:
    a, b = raw.split(D, 1)
    return _make_source(raw, 'Start <- .*\nINPUT "' + _esc_dq(a) + D + _esc_dq(b) + '" PRINT $0\n')


def emit_aiml(raw: str) -> Source:
    a, b = raw.split(D, 1)
    return _make_source(
        raw,
        "<aiml><category><pattern>EMIT</pattern><template><![CDATA["
        + _cdata_safe(a)
        + D
        + _cdata_safe(b)
        + "]]></template></category><input>EMIT</input></aiml>\n",
    )


def emit_lsif(raw: str) -> Source:
    a, b = raw.split(D, 1)
    lines = [
        '{"id":1,"type":"vertex","label":"metaData","version":"0.6.0","positionEncoding":"utf-16"}',
        '{"id":2,"type":"vertex","label":"project","kind":"python"}',
        '{"id":3,"type":"vertex","label":"document","uri":"file:///tbl","languageId":"text"}',
        '{"id":4,"type":"vertex","label":"range","start":{"line":0,"character":0},"end":{"line":0,"character":1}}',
        '{"id":5,"type":"vertex","label":"hoverResult","result":{"contents":{"kind":"plaintext","value":"'
        + _esc_dq(a)
        + D
        + _esc_dq(b)
        + '"}}}',
        '{"id":6,"type":"edge","label":"contains","outV":2,"inVs":[3]}',
        '{"id":7,"type":"edge","label":"contains","outV":3,"inVs":[4]}',
        '{"id":8,"type":"edge","label":"textDocument/hover","outV":4,"inV":5}',
        "HOVER file:///tbl 0 0",
    ]
    return _make_source(raw, "\n".join(lines) + "\n")


def emit_saml(raw: str) -> Source:
    a, b = raw.split(D, 1)
    xml = (
        '<saml:Assertion xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" Version="2.0">'
        "<saml:Issuer>urn:o</saml:Issuer>"
        "<saml:Subject><saml:NameID>tbl</saml:NameID></saml:Subject>"
        '<saml:AttributeStatement><saml:Attribute Name="payload"><saml:AttributeValue><![CDATA['
        + _cdata_safe(a)
        + D
        + _cdata_safe(b)
        + "]]></saml:AttributeValue></saml:Attribute></saml:AttributeStatement>"
        "</saml:Assertion>\nEXTRACT payload\n"
    )
    return _make_source(raw, xml)


def emit_jte(raw: str) -> Source:
    a, b = raw.split(D, 1)

    def esc(s: str) -> str:
        return s.replace("@", "@@").replace("${", '${"${"}').replace("<%--", '${"<%--"}')

    return _make_source(raw, esc(a) + D + esc(b))


def emit_r2ml(raw: str) -> Source:
    a, b = raw.split(D, 1)
    xml = (
        '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML">'
        "<r2ml:Query><r2ml:PlainLiteral><![CDATA["
        + _cdata_safe(a)
        + D
        + _cdata_safe(b)
        + "]]></r2ml:PlainLiteral></r2ml:Query></r2ml:RuleBase>\n"
    )
    return _make_source(raw, xml)


def _wrap_replace(t, is_js: bool) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    if is_js:
        return (
            "const d = "
            + json.dumps(D)
            + ";\n"
            + "std.out.puts("
            + json.dumps(a + mark + b)
            + ".split("
            + json.dumps(mark)
            + ").join(d));\n"
        )
    return (
        "d = "
        + json.dumps(D)
        + "\n"
        + "print("
        + json.dumps(a + mark + b)
        + ".replace("
        + json.dumps(mark)
        + ", d), end='')\n"
    )


def py_wrap(t) -> str:
    return _wrap_replace(t, False)


def js_wrap(t) -> str:
    return _wrap_replace(t, True)


labels = {
    "dllup66006": [
        "dllup",
        "Daniel Lawrence Lu 2015 lightweight text markup (=== header, # TOC headings, tables, math, ~~~/??? blocks) / CPython WASI",
    ],
    "peg66006": [
        "PEG",
        "Bryan Ford POPL 2004 Parsing Expression Grammars (ordered choice /, &/! predicates, character classes, packrat) / CPython WASI",
    ],
    "aiml66006": [
        "AIML",
        "ALICE / AIML 2.1 conversational pattern language (Graphmaster _/*/^/#, topic/that, srai, think/set/get, condition) / CPython WASI",
    ],
    "lsif66006": [
        "Language Server Index Format",
        "Microsoft LSIF 0.6.0 NDJSON code intelligence graph (metaData, contains, next, textDocument/hover & definition) / CPython WASI",
    ],
    "saml66006": [
        "Security Assertion Markup Language",
        "OASIS SAML 2.0 XML protocol & assertion validator (StatusCode, Issuer, NameID, Conditions, AttributeStatement) / CPython WASI",
    ],
    "jte66006": [
        "Java Template Engine",
        "JTE (.jte) template language (@import, @param, @if/@elseif/@else, @for loops, ${...} expressions, <%-- --%>) / CPython WASI",
    ],
    "r2ml66006": [
        "R2ML",
        "REWERSE Rule Markup Language 0.4/0.5 XML rulebase (GroundFacts, DerivationRuleSet fixpoint, IntegrityRuleSet, Query) / CPython WASI",
    ],
}

wrap = {
    "dllup66006": emit_dllup,
    "peg66006": emit_peg,
    "aiml66006": emit_aiml,
    "lsif66006": emit_lsif,
    "saml66006": emit_saml,
    "jte66006": emit_jte,
    "r2ml66006": emit_r2ml,
}

tests = {
    "dllup66006": [
        (
            "Title\n===\n# Intro\n\nHello **world** and _code_.\n",
            '<header><h1 id="top">Title</h1><div class="toc"><ol><li><a href="#s1"><span class="tocnum">1</span> <span>Intro</span></a></ol></div></header>'
            '<h1 id="s1"><a href="#s1" class="hnum">1</a> <span>Intro</span></h1>'
            "<p>Hello <strong>world</strong> and <em>code</em>.</p>",
        ),
        (
            "> Quote\n\n* One\n* Two\n** Sub\n\n1. A\n2. B\n",
            "<blockquote>Quote</blockquote><ul><li>One</li><li>Two<ul><li>Sub</li></ul></li></ul><ol><li>A</li><li>B</li></ol>",
        ),
        (
            "| K | V |\n| a | b |\nCap\n\n$ x^2\n\n~~~\n<raw>\n~~~\n",
            '<figure id="table1"><table><tr><th>K</th><th>V</th></tr><tr><td>a</td><td>b</td></tr></table>'
            '<figcaption><a href="#table1" class="fignum">Table 1</a> Cap</figcaption></figure>'
            '<div class="math" id="eq1"><a href="#eq1" class="eqnum">1</a> x^2</div>'
            '<pre class="highlight">&lt;raw&gt;</pre>',
        ),
        (
            emit_dllup("x<y>\n" + D).replace(D, "OK"),
            "x<y>\nOK",
        ),
    ],
    "peg66006": [
        (
            'S <- &(A !"b") "a"+ B !.\n'
            'A <- "a" A? "b"\n'
            'B <- "b" B? "c"\n'
            'INPUT "aabbcc"\n',
            "(S 'a' 'a' (B 'b' (B 'b' 'c') 'c'))\n",
        ),
        (
            'Expr <- Term ("+" Term / "-" Term)*\n'
            "Term <- [0-9]+\n"
            'INPUT "12+34-5"\n',
            "(Expr (Term '1' '2') '+' (Term '3' '4') '-' (Term '5'))\n",
        ),
        (
            'P <- "(" P* ")" / [a-z]\n'
            'INPUT "(a(b))"\n',
            "(P '(' (P 'a') (P '(' (P 'b') ')') ')')\n",
        ),
        (
            emit_peg('p"\\s\n' + D).replace(D, "OK"),
            'p"\\s\nOK',
        ),
    ],
    "aiml66006": [
        (
            "<aiml>"
            '<category><pattern>NAME *</pattern><template><think><set name="u"><formal><star/></formal></set></think>Hi <get name="u"/>.</template></category>'
            "<category><pattern>WHO AM I</pattern><template><srai>GET USER</srai></template></category>"
            '<category><pattern>GET USER</pattern><template>You are <uppercase><get name="u"/></uppercase>.</template></category>'
            "<input>NAME ada</input><input>WHO AM I</input></aiml>\n",
            "Hi Ada.You are ADA.",
        ),
        (
            "<aiml>"
            "<category><pattern>HI</pattern><template>State?</template></category>"
            '<category><pattern>*</pattern><that>STATE?</that><template><think><set name="mood"><lowercase><star/></lowercase></set></think>'
            '<condition name="mood"><li value="ok">Good.</li><li>Noted.</li></condition></template></category>'
            "<input>HI</input><input>OK</input></aiml>\n",
            "State?Good.",
        ),
        (
            "<aiml>"
            "<category><pattern>RUN _ NOW</pattern><template>U:<star/>;</template></category>"
            "<category><pattern>RUN FAST NOW</pattern><template>EXACT;</template></category>"
            "<category><pattern>*</pattern><template>STAR</template></category>"
            "<input>RUN FAST NOW</input><input>OTHER</input></aiml>\n",
            "U:FAST;STAR",
        ),
        (
            emit_aiml("a&b<c>\n" + D).replace(D, "OK"),
            "a&b<c>\nOK",
        ),
    ],
    "lsif66006": [
        (
            '{"id":1,"type":"vertex","label":"metaData","version":"0.6.0","positionEncoding":"utf-16"}\n'
            '{"id":2,"type":"vertex","label":"document","uri":"file:///a.py","languageId":"python"}\n'
            '{"id":3,"type":"vertex","label":"range","start":{"line":1,"character":0},"end":{"line":1,"character":5}}\n'
            '{"id":4,"type":"vertex","label":"hoverResult","result":{"contents":{"kind":"markdown","value":"fn foo\\n"}}}\n'
            '{"id":5,"type":"edge","label":"contains","outV":2,"inVs":[3]}\n'
            '{"id":6,"type":"edge","label":"textDocument/hover","outV":3,"inV":4}\n'
            "SUMMARY\n"
            "HOVER file:///a.py 1 2\n",
            "vertices=4 edges=2 docs=1\nfn foo\n",
        ),
        (
            '{"id":1,"type":"vertex","label":"metaData","version":"0.6.0","positionEncoding":"utf-16"}\n'
            '{"id":2,"type":"vertex","label":"document","uri":"file:///def.ts","languageId":"ts"}\n'
            '{"id":3,"type":"vertex","label":"document","uri":"file:///use.ts","languageId":"ts"}\n'
            '{"id":4,"type":"vertex","label":"range","start":{"line":2,"character":4},"end":{"line":2,"character":9}}\n'
            '{"id":5,"type":"vertex","label":"range","start":{"line":10,"character":1},"end":{"line":10,"character":6}}\n'
            '{"id":6,"type":"vertex","label":"definitionResult"}\n'
            '{"id":7,"type":"edge","label":"contains","outV":2,"inVs":[4]}\n'
            '{"id":8,"type":"edge","label":"contains","outV":3,"inVs":[5]}\n'
            '{"id":9,"type":"edge","label":"textDocument/definition","outV":5,"inV":6}\n'
            '{"id":10,"type":"edge","label":"item","outV":6,"inVs":[4],"document":2}\n'
            "DEF file:///use.ts 10 3\n",
            "file:///def.ts:2:4\n",
        ),
        (
            '{"id":1,"type":"vertex","label":"metaData","version":"0.6.0","positionEncoding":"utf-16"}\n'
            '{"id":2,"type":"vertex","label":"document","uri":"file:///lib.rs","languageId":"rust"}\n'
            '{"id":3,"type":"vertex","label":"range","start":{"line":0,"character":0},"end":{"line":0,"character":3}}\n'
            '{"id":4,"type":"vertex","label":"resultSet"}\n'
            '{"id":5,"type":"vertex","label":"hoverResult","result":{"contents":{"kind":"plaintext","value":"let x: i32\\n"}}}\n'
            '{"id":6,"type":"edge","label":"contains","outV":2,"inVs":[3]}\n'
            '{"id":7,"type":"edge","label":"next","outV":3,"inV":4}\n'
            '{"id":8,"type":"edge","label":"textDocument/hover","outV":4,"inV":5}\n'
            "HOVER file:///lib.rs 0 0\n",
            "let x: i32\n",
        ),
        (
            emit_lsif('{"k":"v"}\n' + D).replace(D, "OK"),
            '{"k":"v"}\nOK',
        ),
    ],
    "saml66006": [
        (
            '<samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol" '
            'xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion">'
            '<samlp:Status><samlp:StatusCode Value="urn:oasis:names:tc:SAML:2.0:status:Success"/></samlp:Status>'
            '<saml:Assertion Version="2.0">'
            "<saml:Issuer>https://idp.example</saml:Issuer>"
            "<saml:Subject><saml:NameID>alice</saml:NameID></saml:Subject>"
            '<saml:Conditions NotBefore="2026-01-01T00:00:00Z" NotOnOrAfter="2027-01-01T00:00:00Z">'
            "<saml:AudienceRestriction><saml:Audience>https://sp.example</saml:Audience></saml:AudienceRestriction>"
            "</saml:Conditions>"
            '<saml:AttributeStatement><saml:Attribute Name="role"><saml:AttributeValue>admin</saml:AttributeValue></saml:Attribute></saml:AttributeStatement>'
            "</saml:Assertion></samlp:Response>\n"
            "EVAL_TIME=2026-06-01T12:00:00Z\n"
            "AUDIENCE=https://sp.example\n",
            "issuer=https://idp.example;subject=alice;attrs=role=admin\n",
        ),
        (
            '<saml:Assertion xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" Version="2.0">'
            "<saml:Issuer>idp2</saml:Issuer>"
            "<saml:Subject><saml:NameID>bob</saml:NameID></saml:Subject>"
            "<saml:AttributeStatement>"
            '<saml:Attribute Name="groups"><saml:AttributeValue>dev</saml:AttributeValue><saml:AttributeValue>ops</saml:AttributeValue></saml:Attribute>'
            '<saml:Attribute Name="dept"><saml:AttributeValue>eng</saml:AttributeValue></saml:Attribute>'
            "</saml:AttributeStatement></saml:Assertion>\n",
            "issuer=idp2;subject=bob;attrs=dept=eng,groups=dev|ops\n",
        ),
        (
            '<saml:Assertion xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" Version="2.0">'
            "<saml:Issuer>idp3</saml:Issuer>"
            "<saml:Subject><saml:NameID>carol</saml:NameID></saml:Subject>"
            '<saml:AttributeStatement><saml:Attribute Name="tok"><saml:AttributeValue>token-xyz\n</saml:AttributeValue></saml:Attribute></saml:AttributeStatement>'
            "</saml:Assertion>\nEXTRACT tok\n",
            "token-xyz\n",
        ),
        (
            emit_saml("<tag/>\n" + D).replace(D, "OK"),
            "<tag/>\nOK",
        ),
    ],
    "jte66006": [
        (
            "@import java.util.List\n"
            '@param String role = "admin"\n'
            '@if(role == "guest")\n'
            "Guest\n"
            '@elseif(role == "admin")\n'
            "Role=${role.toUpperCase()}\n"
            "@else\n"
            "User\n"
            "@endif\n",
            "Role=ADMIN\n",
        ),
        (
            '@param List items = ["ab", "cde"]\n'
            "@for(String x : items)\n"
            "${x}:${x.length()}\n"
            "@endfor\n",
            "ab:2\ncde:3\n",
        ),
        (
            "@param int n = 3\n"
            "@for(int i = 0; i < n; ++i)\n"
            '<%-- parity --%>[${i}=${i % 2 == 0 ? "E" : "O"}]\n'
            "@endfor\n@@",
            "[0=E]\n[1=O]\n[2=E]\n@",
        ),
        (
            emit_jte("@if\n${x}<%--\n" + D).replace(D, "OK"),
            "@if\n${x}<%--\nOK",
        ),
    ],
    "r2ml66006": [
        (
            '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML">'
            "<r2ml:GroundFacts>"
            '<r2ml:ReferencePropertyAtom r2ml:referencePropertyID="parent"><r2ml:ObjectName>a</r2ml:ObjectName><r2ml:ObjectName>b</r2ml:ObjectName></r2ml:ReferencePropertyAtom>'
            '<r2ml:ReferencePropertyAtom r2ml:referencePropertyID="parent"><r2ml:ObjectName>b</r2ml:ObjectName><r2ml:ObjectName>c</r2ml:ObjectName></r2ml:ReferencePropertyAtom>'
            "</r2ml:GroundFacts>"
            "<r2ml:DerivationRuleSet><r2ml:DerivationRule>"
            "<r2ml:conditions>"
            '<r2ml:ReferencePropertyAtom r2ml:referencePropertyID="parent"><r2ml:ObjectVariable r2ml:name="X"/><r2ml:ObjectVariable r2ml:name="Z"/></r2ml:ReferencePropertyAtom>'
            '<r2ml:ReferencePropertyAtom r2ml:referencePropertyID="parent"><r2ml:ObjectVariable r2ml:name="Z"/><r2ml:ObjectVariable r2ml:name="Y"/></r2ml:ReferencePropertyAtom>'
            "</r2ml:conditions>"
            "<r2ml:conclusion>"
            '<r2ml:ReferencePropertyAtom r2ml:referencePropertyID="grandparent"><r2ml:ObjectVariable r2ml:name="X"/><r2ml:ObjectVariable r2ml:name="Y"/></r2ml:ReferencePropertyAtom>'
            "</r2ml:conclusion>"
            "</r2ml:DerivationRule></r2ml:DerivationRuleSet>"
            '<r2ml:Query><r2ml:ReferencePropertyAtom r2ml:referencePropertyID="grandparent"><r2ml:ObjectVariable r2ml:name="X"/><r2ml:ObjectVariable r2ml:name="Y"/></r2ml:ReferencePropertyAtom></r2ml:Query>'
            "</r2ml:RuleBase>\n",
            "X=a,Y=c\n",
        ),
        (
            '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML">'
            "<r2ml:GroundFacts>"
            '<r2ml:ObjectClassificationAtom r2ml:classID="Gold"><r2ml:ObjectName>u1</r2ml:ObjectName></r2ml:ObjectClassificationAtom>'
            '<r2ml:AttributeAtom r2ml:attributeID="tier"><r2ml:ObjectName>u1</r2ml:ObjectName><r2ml:PlainLiteral>vip</r2ml:PlainLiteral></r2ml:AttributeAtom>'
            "</r2ml:GroundFacts>"
            "<r2ml:DerivationRuleSet><r2ml:DerivationRule>"
            "<r2ml:conditions>"
            '<r2ml:ObjectClassificationAtom r2ml:classID="Gold"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom>'
            '<r2ml:AttributeAtom r2ml:attributeID="tier"><r2ml:ObjectVariable r2ml:name="C"/><r2ml:DataLiteral r2ml:lexicalValue="vip"/></r2ml:AttributeAtom>'
            "</r2ml:conditions>"
            "<r2ml:conclusion>"
            '<r2ml:ObjectClassificationAtom r2ml:classID="Discount"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom>'
            "</r2ml:conclusion>"
            "</r2ml:DerivationRule></r2ml:DerivationRuleSet>"
            "<r2ml:IntegrityRuleSet><r2ml:IntegrityRule>"
            "<r2ml:constraint>"
            '<r2ml:ObjectClassificationAtom r2ml:classID="Discount"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom>'
            '<r2ml:ObjectClassificationAtom r2ml:classID="Banned"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom>'
            "</r2ml:constraint>"
            "</r2ml:IntegrityRule></r2ml:IntegrityRuleSet>"
            '<r2ml:Query><r2ml:ObjectClassificationAtom r2ml:classID="Discount"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom></r2ml:Query>'
            "</r2ml:RuleBase>\n",
            "C=u1\n",
        ),
        (
            '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML">'
            "<r2ml:GroundFacts>"
            '<r2ml:ObjectClassificationAtom r2ml:classID="Ready"><r2ml:ObjectName>ok</r2ml:ObjectName></r2ml:ObjectClassificationAtom>'
            "</r2ml:GroundFacts>"
            '<r2ml:Query><r2ml:ObjectClassificationAtom r2ml:classID="Ready"><r2ml:ObjectName>ok</r2ml:ObjectName></r2ml:ObjectClassificationAtom></r2ml:Query>'
            "</r2ml:RuleBase>\n",
            "true\n",
        ),
        (
            emit_r2ml("x<y>\n" + D).replace(D, "OK"),
            "x<y>\nOK",
        ),
    ],
}

bad = {
    "dllup66006": [
        "hello\n???\nunclosed\n",
        "| only one row\n",
        ":: broken_button\n",
    ],
    "peg66006": [
        'S <- S "a" / "a"\nINPUT "aa"\n',
        'S <- Missing\nINPUT "a"\n',
        'S <- "a"\nINPUT "b"\n',
    ],
    "aiml66006": [
        "<notaiml><category><pattern>A</pattern><template>B</template></category></notaiml>\n",
        "<aiml><category><pattern>A</pattern><template><badtag/></template></category><input>A</input></aiml>\n",
        "<aiml><category><pattern>A</pattern><template>B</template></category></aiml>\n",
    ],
    "lsif66006": [
        '{"id":1,"type":"vertex","label":"document","uri":"file:///a","languageId":"py"}\nSUMMARY\n',
        '{"id":1,"type":"vertex","label":"metaData","version":"0.6.0","positionEncoding":"utf-16"}\n'
        '{"id":2,"type":"edge","label":"contains","outV":99,"inVs":[1]}\nSUMMARY\n',
        '{"id":1,"type":"vertex","label":"metaData","version":"0.6.0","positionEncoding":"utf-16"}\n'
        '{"id":2,"type":"vertex","label":"document","uri":"file:///a","languageId":"py"}\n'
        '{"id":3,"type":"vertex","label":"document","uri":"file:///b","languageId":"py"}\n'
        '{"id":4,"type":"vertex","label":"range","start":{"line":0,"character":0},"end":{"line":0,"character":1}}\n'
        '{"id":5,"type":"edge","label":"contains","outV":2,"inVs":[4]}\n'
        '{"id":6,"type":"edge","label":"contains","outV":3,"inVs":[4]}\nSUMMARY\n',
    ],
    "saml66006": [
        '<saml:Assertion xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" Version="1.1">'
        "<saml:Issuer>idp</saml:Issuer><saml:Subject><saml:NameID>u</saml:NameID></saml:Subject></saml:Assertion>\n",
        '<saml:Assertion xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion" Version="2.0">'
        "<saml:Issuer>idp</saml:Issuer><saml:Subject><saml:NameID>u</saml:NameID></saml:Subject>"
        '<saml:Conditions NotBefore="2026-01-01T00:00:00Z" NotOnOrAfter="2026-02-01T00:00:00Z"/>'
        "</saml:Assertion>\nEVAL_TIME=2026-06-01T00:00:00Z\n",
        '<samlp:Response xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol" xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion">'
        '<samlp:Status><samlp:StatusCode Value="urn:oasis:names:tc:SAML:2.0:status:Responder"/></samlp:Status>'
        "</samlp:Response>\n",
    ],
    "jte66006": [
        "@if(true)\nhi\n",
        "@for(int i = 0; i < 3; ++i)\n${i}\n",
        "bad ${unclosed\n",
    ],
    "r2ml66006": [
        '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML">'
        "<r2ml:GroundFacts>"
        '<r2ml:ObjectClassificationAtom r2ml:classID="Vip"><r2ml:ObjectName>u1</r2ml:ObjectName></r2ml:ObjectClassificationAtom>'
        '<r2ml:ObjectClassificationAtom r2ml:classID="Banned"><r2ml:ObjectName>u1</r2ml:ObjectName></r2ml:ObjectClassificationAtom>'
        "</r2ml:GroundFacts>"
        "<r2ml:IntegrityRuleSet><r2ml:IntegrityRule><r2ml:constraint>"
        '<r2ml:ObjectClassificationAtom r2ml:classID="Vip"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom>'
        '<r2ml:ObjectClassificationAtom r2ml:classID="Banned"><r2ml:ObjectVariable r2ml:name="C"/></r2ml:ObjectClassificationAtom>'
        "</r2ml:constraint></r2ml:IntegrityRule></r2ml:IntegrityRuleSet>"
        '<r2ml:Query><r2ml:PlainLiteral>ok</r2ml:PlainLiteral></r2ml:Query></r2ml:RuleBase>\n',
        '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML"><r2ml:GroundFacts/></r2ml:RuleBase>\n',
        '<r2ml:RuleBase xmlns:r2ml="http://www.rewerse.net/I1/2006/R2ML">'
        '<r2ml:Query><r2ml:ObjectClassificationAtom r2ml:classID="Missing"><r2ml:ObjectName>x</r2ml:ObjectName></r2ml:ObjectClassificationAtom></r2ml:Query>'
        "</r2ml:RuleBase>\n",
    ],
}


def register(reg):
    urls = {
        "dllup66006": "https://pldb.io/concepts/dllup.html",
        "peg66006": "https://pldb.io/concepts/peg.html",
        "aiml66006": "https://pldb.io/concepts/aiml.html",
        "lsif66006": "https://pldb.io/concepts/lsif-format.html",
        "saml66006": "https://pldb.io/concepts/saml.html",
        "jte66006": "https://jte.gg/syntax/",
        "r2ml66006": "https://pldb.io/concepts/r2ml.html",
    }
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp66006a.py", k], tests[k], urls[k])

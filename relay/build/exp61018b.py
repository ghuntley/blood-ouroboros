import json
from xml.sax.saxutils import escape

D = "__INSERT_TABLE__"
KEY = "javaml61018"
NAME = "JavaML"
REF = "badros.com/greg/JavaML/"


class Source(str):
    pass


def _xml_attr(s):
    return escape(s, {'"': "&quot;", "\n": "&#10;", "\r": "&#13;", "\t": "&#9;"})


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        '<java-source-program name="Relay.java">\n'
        '  <class name="Relay">\n'
        '    <method name="main">\n'
        "      <block>\n"
        '        <send message="print"><target><var-ref name="System.out"/></target>'
        f'<arguments><literal-string value="{_xml_attr(left)}"/></arguments></send>\n'
        '        <send message="print"><target><var-ref name="System.out"/></target>'
        f"<arguments><literal-string><![CDATA[{D}]]></literal-string></arguments></send>\n"
        '        <send message="print"><target><var-ref name="System.out"/></target>'
        f'<arguments><literal-string value="{_xml_attr(right)}"/></arguments></send>\n'
        "      </block>\n"
        "    </method>\n"
        "  </class>\n"
        "</java-source-program>\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@JAVAML_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@JAVAML_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "Badros XML Java AST execution (<java-source-program>, <method>, <send>) / Python WASI"]
}
wrap = {KEY: emit}
bad = [
    "<not-javaml/>",
    "<java-source-program><class></class></java-source-program>",
    "<java-source-program><unclosed>",
]
tests = [
    (
        '<java-source-program name="Demo.java"><class name="Demo">'
        '<method name="fact"><formal-arguments><formal-argument name="n"/></formal-arguments>'
        '<block><if><test><binary-expr op="&lt;="><var-ref name="n"/><literal-number kind="integer" value="1"/></binary-expr></test>'
        '<true-case><return><literal-number kind="integer" value="1"/></return></true-case>'
        '<false-case><return><binary-expr op="*"><var-ref name="n"/>'
        '<send message="fact"><arguments><binary-expr op="-"><var-ref name="n"/><literal-number kind="integer" value="1"/></binary-expr></arguments></send>'
        '</binary-expr></return></false-case></if></block></method>'
        '<method name="main"><block><send message="print"><target><var-ref name="System.out"/></target>'
        '<arguments><send message="fact"><arguments><literal-number kind="integer" value="5"/></arguments></send></arguments></send></block></method>'
        "</class></java-source-program>",
        "120",
    ),
    (
        '<java-source-program name="Loop.java"><class name="Loop"><method name="main"><block>'
        '<local-variable name="s"><literal-number kind="integer" value="0"/></local-variable>'
        '<local-variable name="i"><literal-number kind="integer" value="1"/></local-variable>'
        '<loop kind="while"><test><binary-expr op="&lt;="><var-ref name="i"/><literal-number kind="integer" value="4"/></binary-expr></test>'
        '<block><assignment-expr op="+="><lvalue><var-set name="s"/></lvalue><var-ref name="i"/></assignment-expr>'
        '<assignment-expr op="+="><lvalue><var-set name="i"/></lvalue><literal-number kind="integer" value="1"/></assignment-expr></block></loop>'
        '<send message="print"><target><var-ref name="System.out"/></target><arguments><var-ref name="s"/></arguments></send>'
        "</block></method></class></java-source-program>",
        "10",
    ),
    (
        '<java-source-program name="Str.java"><class name="Str"><method name="main"><block>'
        '<send message="print"><target><var-ref name="System.out"/></target>'
        '<arguments><binary-expr op="+"><literal-string value="Java"/><literal-string value="ML"/></binary-expr></arguments></send>'
        "</block></method></class></java-source-program>",
        "JavaML",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61018a.py", KEY], tests, REF)

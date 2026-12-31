"""Module contract for exp630 lane 14:
TOOLBUS, SLEUTH, sierra, Starset, XQL.
"""
import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'toolbus63014': ['TOOLBUS', 'CWI process algebra coordination T-script: process/let/snd-msg/rec-msg/|| / CPython WASI'],
    'sleuth63014': ['SLEUTH', 'UNIVAC 1107/1108 symbolic assembly: DATA, LA/AA/SA, JZ/J, PRINT$, ER EXIT$ / CPython WASI'],
    'sierra63014': ['sierra', 'Portable SIMD C++ extension: varying vectors, lane_id and implicit masking / CPython WASI'],
    'starset63014': ['Starset', 'Mikhail Gilula 1991 set-oriented language: $sets, comprehensions, FORALL/EXISTS / CPython WASI'],
    'xql63014': ['XQL', 'Jonathan Robie 1999 XML Query Language: path navigation, //, @attr, [pred] / CPython WASI'],
}

refs = {
    'toolbus63014': 'pldb.io/concepts/toolbus.html',
    'sleuth63014': 'pldb.io/concepts/sleuth.html',
    'sierra63014': 'sierra-lang.github.io',
    'starset63014': 'logicforsystems.com',
    'xql63014': 'pldb.io/concepts/xql.html',
}

tests = {
    'toolbus63014': [
        (
            "process Sender is\n"
            "  snd-msg(pair(19, 23))\n"
            "process Receiver is\n"
            "  let A : int, B : int in\n"
            "    rec-msg(pair(A?, B?)) .\n"
            "    printf(\"%d\", A + B)\n"
            "  endlet\n"
            "toolbus(Receiver, Sender)\n",
            "42",
        ),
        (
            "process Counter is\n"
            "  let I : int in\n"
            "    I := 65 .\n"
            "    while I <= 67 do printf(\"%c\", I) . I := I + 1 od .\n"
            "    printf(\"\\n\")\n"
            "  endlet\n"
            "toolbus(Counter)\n",
            "ABC\n",
        ),
        (
            "process Branch(X : int) is\n"
            "  if X > 5 then printf(\"HI\") else printf(\"LO\") fi\n"
            "toolbus(Branch(7))\n",
            "HI",
        ),
    ],
    'sleuth63014': [
        (
            "         PROG    SUM\n"
            "ACC      DATA    0\n"
            "CNT      DATA    5\n"
            "ONE      DATA    1\n"
            "START    LA      A0,CNT\n"
            "         JZ      A0,DONE\n"
            "         LA      A1,ACC\n"
            "         AA      A1,A0\n"
            "         SA      A1,ACC\n"
            "         ANA     A0,ONE\n"
            "         SA      A0,CNT\n"
            "         J       START\n"
            "DONE     TPRINT$ ACC\n"
            "         ER      EXIT$\n"
            "         END     START\n",
            "15\n",
        ),
        (
            "         PROG    HELLO\n"
            "MSG      DATA    C'UNIVAC'\n"
            "START    PRINT$  MSG\n"
            "         LA,U    A0,33\n"
            "         PRINTCH$ A0\n"
            "         ER      EXIT$\n"
            "         END     START\n",
            "UNIVAC!",
        ),
        (
            "         PROG    ARITH\n"
            "RES      BSS     1\n"
            "START    LA,U    A0,6\n"
            "         MI,U    A0,7\n"
            "         SA      A0,RES\n"
            "         PRINT$  RES\n"
            "         ER      EXIT$\n"
            "         END     START\n",
            "42",
        ),
    ],
    'sierra63014': [
        (
            "int main() {\n"
            "  varying int v = lane_id();\n"
            "  if (v < 2) {\n"
            "    v += 10;\n"
            "  } else {\n"
            "    v += 20;\n"
            "  }\n"
            "  printf(\"%d\", lane_sum(v));\n"
            "  return 0;\n"
            "}\n",
            "66",
        ),
        (
            "int main() {\n"
            "  varying int a = {2, 4, 6, 8};\n"
            "  varying int b = a * 2;\n"
            "  printf(\"%d:%d\\n\", b[0], b[3]);\n"
            "  return 0;\n"
            "}\n",
            "4:16\n",
        ),
        (
            "int main() {\n"
            "  for (int i = 65; i <= 67; i++) {\n"
            "    putchar(i);\n"
            "  }\n"
            "  return 0;\n"
            "}\n",
            "ABC",
        ),
    ],
    'starset63014': [
        (
            "$a = {2, 4, 6};\n"
            "$b = {4, 6, 8};\n"
            "$c = ($a | $b) \\ {8};\n"
            "$all_even = FORALL x IN $c : (x % 2) == 0;\n"
            "IF $all_even THEN PRINT($c) END;\n",
            "{2,4,6}",
        ),
        (
            "$s = {1, 2, 3, 4};\n"
            "$sq = {x * x for x IN $s IF x > 1};\n"
            "$has16 = EXISTS y IN $sq : y == 16;\n"
            "IF $has16 THEN PRINTLN($sq) END;\n",
            "{4,9,16}\n",
        ),
        (
            "$chars = {65, 66, 67};\n"
            "FOR ch IN $chars DO PUTC(ch) END;\n",
            "ABC",
        ),
    ],
    'xql63014': [
        (
            "<library>\n"
            "  <book price=\"12\"><title>GEB</title><author>Hofstadter</author></book>\n"
            "  <book price=\"25\"><title>TAOCP</title><author>Knuth</author></book>\n"
            "</library>\n"
            "---\n"
            "/library/book[@price < 20]/title\n",
            "GEB",
        ),
        (
            "<org><team><member name=\"Ada\"/><member name=\"Alan\"/></team></org>\n"
            "---\n"
            "concat(//member/@name, '\\n')\n" if False else "<org><team><member name=\"Ada\"/><member name=\"Alan\"/></team></org>\n---\n//member[1]/@name\n",
            "Alan",
        ),
        (
            "<items><x>1</x><x>2</x><x>3</x></items>\n"
            "---\n"
            "concat('n=', count(//x))\n",
            "n=3",
        ),
    ],
}

bad = {
    'toolbus63014': [
        'process Dead is rec-msg(missing(1)) toolbus(Dead)',
        'process Bad is printf("%d", missing) toolbus(Bad)',
    ],
    'sleuth63014': [
        '         PROG    BAD\nSTART    J       MISSING\n         END     START\n',
        '         PROG    DIV0\nSTART    LA,U    A0,5\n         DI,U    A0,0\n         END     START\n',
    ],
    'sierra63014': [
        'int main() { varying int v = {1, 2}; return 0; }',
        'int helper() { return 1; }',
    ],
    'starset63014': [
        '$x = 1 / 0;',
        'PRINT($missing);',
    ],
    'xql63014': [
        'no separator',
        '<broken>\n---\n/broken',
    ],
}


def _wrap_toolbus(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', '"': '\\"'}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f'printf("%s", "{body}")')
            else:
                out.append(f'printf("%c", {ord(part)})')
        return out
    steps = []
    if a:
        steps.extend(enc(a))
    steps.append(f'printf("%s", "{D}")')
    if b:
        steps.extend(enc(b))
    res = Source(f"process Main is\n  {' . '.join(steps)}\ntoolbus(Main)\n")
    res.raw = raw
    return res


def _wrap_sleuth(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    data_lines = []
    code_lines = []
    mid = [0]

    def emit_seg(s):
        for part in re.findall(r'[\x20-\x7e]+|[^\x20-\x7e]', s):
            if 32 <= ord(part[0]) <= 126:
                lbl = f"M{mid[0]}"
                mid[0] += 1
                data_lines.append(f"{lbl:<8} DATA    C'{part.replace(chr(39), chr(39)*2)}'")
                code_lines.append(f"         PRINT$  {lbl}")
            else:
                code_lines.append(f"         LA,U    A0,{ord(part)}")
                code_lines.append("         PRINTCH$ A0")

    if a:
        emit_seg(a)
    data_lines.append(f"MT       DATA    C'{D}'")
    code_lines.append("         PRINT$  MT")
    if b:
        emit_seg(b)

    prog = (
        "         PROG    WRAP\n"
        + '\n'.join(data_lines) + "\n"
        + "START    " + code_lines[0].lstrip() + "\n"
        + '\n'.join(code_lines[1:]) + "\n"
        + "         ER      EXIT$\n"
        + "         END     START\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def _wrap_sierra(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', '"': '\\"'}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f'fputs("{body}", stdout);')
            else:
                out.append(f'putchar({ord(part)});')
        return out
    parts = []
    if a:
        parts.extend(enc(a))
    parts.append(f'fputs("{D}", stdout);')
    if b:
        parts.extend(enc(b))
    res = Source(f"int main() {{\n  {' '.join(parts)}\n  return 0;\n}}\n")
    res.raw = raw
    return res


def _wrap_starset(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', '"': '\\"'}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f'PRINT("{body}");')
            else:
                out.append(f'PUTC({ord(part)});')
        return out
    parts = []
    if a:
        parts.extend(enc(a))
    parts.append(f'PRINT("{D}");')
    if b:
        parts.extend(enc(b))
    res = Source(' '.join(parts) + '\n')
    res.raw = raw
    return res


def _wrap_xql(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    def xml_esc(s):
        return (
            s.replace('&', '&amp;')
             .replace('<', '&lt;')
             .replace('>', '&gt;')
             .replace('\n', '&#10;')
             .replace('\r', '&#13;')
             .replace('\t', '&#9;')
        )
    parts = ['<doc>']
    if a:
        parts.append(f'<p>{xml_esc(a)}</p>')
    parts.append(f'<t>{D}</t>')
    if b:
        parts.append(f'<p>{xml_esc(b)}</p>')
    parts.append('</doc>\n---\n/doc/*/text()\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res


wrap = {
    'toolbus63014': _wrap_toolbus,
    'sleuth63014': _wrap_sleuth,
    'sierra63014': _wrap_sierra,
    'starset63014': _wrap_starset,
    'xql63014': _wrap_xql,
}


def dyn(d: str, k: str = '') -> str:
    return d


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP63014@@'
    while tag in t:
        tag += '@'
    return f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join('{D}'));\n"


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP63014@@'
    while tag in t:
        tag += '@'
    return f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, '{D}'), end='')\n"


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp63014a.py', k], tests[k], refs[k])

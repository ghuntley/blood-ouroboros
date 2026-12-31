import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\0':
            out.append('\\0')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _xml_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '&':
            out.append('&amp;')
        elif ch == '<':
            out.append('&lt;')
        elif ch == '>':
            out.append('&gt;')
        elif o < 32 or o >= 127:
            out.append(f'&#{o};')
        else:
            out.append(ch)
    return ''.join(out)


def emit_vtml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(
        '<!--{ATTR ID=1 vers=1}-->'
        f'<!--{{INS ATT=1}}-->{_xml_esc(a)}<!--{{RAW}}-->{D}<!--{{/RAW}}-->{_xml_esc(b)}<!--{{/INS}}-->'
    )
    s.raw = raw
    s.k = 'vtmlver66010'
    return s


def emit_sdfformat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'<sdf version="1.9"><emit>{_xml_esc(a)}<raw>{D}</raw>{_xml_esc(b)}</emit></sdf>\n')
    s.raw = raw
    s.k = 'sdfformat66010'
    return s


def emit_hlisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'(PRINC "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw
    s.k = 'hlisp66010'
    return s


def emit_mrs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'($PRINC "{_c_esc(a)}{D}{_c_esc(b)}")\n')
    s.raw = raw
    s.k = 'mrs66010'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'vtmlver66010': ['versioned-text-markup-language', 'W3C WWW4 (1995) VTML document versioning markup (ATTR/INS/DEL/VIEW/LOG) / Python'],
    'sdfformat66010': ['sdf-format', 'Open Robotics SDFormat XML world & robot kinematics description language / Python'],
    'hlisp66010': ['HLISP', 'Eiichi Goto (1974) Hash LISP with monocopy hash-consing & associative tables / Python'],
    'mrs66010': ['MRS', 'Genesereth (1983) Stanford Metalevel Reasoning System ($ASSERT/$TRUEP/$LOOKUP/IF) / Python'],
}

wrap = {
    'vtmlver66010': emit_vtml,
    'sdfformat66010': emit_sdfformat,
    'hlisp66010': emit_hlisp,
    'mrs66010': emit_mrs,
}

tests = {
    'vtmlver66010': [
        (
            '<!--{ATTR ID=1 vers=1 author="fabio" date="1995-07-16"}-->'
            '<!--{ATTR ID=2 vers=CURRENT author="david" date=NOW}-->'
            '<!--{INS ATT=1}-->This is <!--{DEL ATT=2}-->your <!--{/DEL}--><!--{INS ATT=2}-->our <!--{/INS}-->doc.<!--{/INS}-->',
            'This is our doc.',
        ),
        (
            '<!--{ATTR ID=1 vers=1 author="ada" date="1995-07-16"}-->'
            '<!--{ATTR ID=2 vers=2 author="bob" date="1995-07-17"}-->'
            '<!--{VIEW vers=1}-->'
            '<!--{INS ATT=1}-->v1<!--{DEL ATT=2}-->-old<!--{/DEL}--><!--{/INS}-->'
            '<!--{INS ATT=2}-->-new<!--{/INS}-->',
            'v1-old',
        ),
        (
            '<!--{ATTR ID=1 vers=1 author="ada" date="1995"}-->'
            '<!--{ATTR ID=2 vers=2 author="bob" date="1996"}-->'
            '<!--{LOG}-->',
            'ID=1 vers=1 author=ada date=1995\nID=2 vers=2 author=bob date=1996\n',
        ),
        (
            emit_vtml('VT1\n"__INSERT_TABLE__"\t<tag>&VT2\n').replace(D, 'v1X'),
            'VT1\n"v1X"\t<tag>&VT2\n',
        ),
    ],
    'sdfformat66010': [
        (
            '<sdf version="1.9">\n'
            '  <world name="arena">\n'
            '    <gravity>0 0 -9.81</gravity>\n'
            '    <model name="rover">\n'
            '      <pose>0 0 0.5 0 0 0</pose>\n'
            '      <link name="chassis">\n'
            '        <inertial><mass>12.5</mass></inertial>\n'
            '        <collision><geometry><box><size>1 0.6 0.3</size></box></geometry></collision>\n'
            '      </link>\n'
            '      <link name="wheel_l">\n'
            '        <inertial><mass>2.5</mass></inertial>\n'
            '        <visual><geometry><cylinder><radius>0.2</radius><length>0.1</length></cylinder></geometry></visual>\n'
            '      </link>\n'
            '      <joint name="axle_l" type="revolute">\n'
            '        <parent>chassis</parent>\n'
            '        <child>wheel_l</child>\n'
            '        <axis><xyz>0 1 0</xyz></axis>\n'
            '      </joint>\n'
            '    </model>\n'
            '  </world>\n'
            '</sdf>\n',
            'sdf version=1.9\n'
            'world arena gravity=(0,0,-9.81)\n'
            'model rover static=false links=2 joints=1 mass=15\n'
            'joint axle_l (revolute): chassis -> wheel_l axis=(0,1,0)\n',
        ),
        (
            '<sdf version="1.8">\n'
            '  <model name="beacon">\n'
            '    <static>true</static>\n'
            '    <link name="body">\n'
            '      <visual><geometry><sphere><radius>0.5</radius></sphere></geometry></visual>\n'
            '    </link>\n'
            '  </model>\n'
            '</sdf>\n',
            'sdf version=1.8\n'
            'model beacon static=true links=1 joints=0 mass=0\n',
        ),
        (
            '<sdf version="1.10">\n'
            '  <model name="arm">\n'
            '    <link name="base"><inertial><mass>4</mass></inertial></link>\n'
            '    <link name="tip"><inertial><mass>1.5</mass></inertial></link>\n'
            '    <joint name="mount" type="fixed"><parent>world</parent><child>base</child></joint>\n'
            '    <joint name="slider" type="prismatic"><parent>base</parent><child>tip</child><axis><xyz>0 0 1</xyz></axis></joint>\n'
            '  </model>\n'
            '</sdf>\n',
            'sdf version=1.10\n'
            'model arm static=false links=2 joints=2 mass=5.5\n'
            'joint mount (fixed): world -> base\n'
            'joint slider (prismatic): base -> tip axis=(0,0,1)\n',
        ),
        (
            emit_sdfformat('SD1\n"__INSERT_TABLE__"<x>&SD2\n').replace(D, 's2X'),
            'SD1\n"s2X"<x>&SD2\n',
        ),
    ],
    'hlisp66010': [
        (
            '(SETQ A (HCONS \'X (HCONS \'Y NIL)))\n'
            '(SETQ B (HCONS \'X (HCONS \'Y NIL)))\n'
            '(SETQ C (NCONS \'X \'Y))\n'
            '(SETQ D (NCONS \'X \'Y))\n'
            '(PRINC (EQ A B)) (PRINC " ") (PRINC (EQ C D)) (TERPRI)\n',
            'T NIL\n',
        ),
        (
            '(SETQ T1 (MAKE-ASSOC))\n'
            '(ASET T1 \'(ALPHA 1) 42)\n'
            '(ASET T1 \'(BETA 2) 99)\n'
            '(PRINC (AGET T1 (HCONS \'ALPHA (HCONS 1 NIL))))\n'
            '(PRINC ":")\n'
            '(PRINC (LENGTH (AKEYS T1)))\n',
            '42:2',
        ),
        (
            '(DE FACT (N) (IF (<= N 1) 1 (* N (FACT (- N 1)))))\n'
            '(PRINC (MAPCAR (LAMBDA (K) (FACT K)) \'(3 4 5)))\n',
            '(6 24 120)',
        ),
        (
            emit_hlisp('HL1\n"__INSERT_TABLE__"\\HL2\n').replace(D, 'h3X'),
            'HL1\n"h3X"\\HL2\n',
        ),
    ],
    'mrs66010': [
        (
            '($ASSERT \'(PARENT ALICE BOB))\n'
            '($ASSERT \'(PARENT BOB CAROL))\n'
            '($ASSERT \'(IF (PARENT ?X ?Y) (PARENT ?Y ?Z) (GRANDPARENT ?X ?Z)))\n'
            '($PR ($TRUEP \'(GRANDPARENT ALICE ?WHO)))\n',
            '((?WHO . CAROL))\n',
        ),
        (
            '($ASSERT \'(EDGE A B))\n'
            '($ASSERT \'(EDGE B C))\n'
            '($ASSERT \'(EDGE A D))\n'
            '($ASSERT \'(IF (EDGE ?X ?Y) (REACH ?X ?Y)))\n'
            '($ASSERT \'(IF (EDGE ?X ?Z) (REACH ?Z ?Y) (REACH ?X ?Y)))\n'
            '($PRINC ($TRUEPS \'(REACH A ?N)))\n',
            '(((?N . B)) ((?N . D)) ((?N . C)))',
        ),
        (
            '(SETQ LOGS NIL)\n'
            '(TOASSERT TEMP (LAMBDA (P) (PROGN (SETQ LOGS (CONS (CAR (CDR P)) LOGS)) P)))\n'
            '($ASSERT \'(TEMP 37))\n'
            '($ASSERT \'(TEMP 42))\n'
            '($PRINC LOGS)\n',
            '(42 37)',
        ),
        (
            emit_mrs('MR1\n"__INSERT_TABLE__"\\MR2\n').replace(D, 'm4X'),
            'MR1\n"m4X"\\MR2\n',
        ),
    ],
}

bad = {
    'vtmlver66010': '<!--{ATTR ID=1 vers=1}--><!--{INS ATT=1}-->unclosed',
    'sdfformat66010': '<sdf version="1.9"><model name="bad"><link name="a"/><joint name="j" type="revolute"><parent>a</parent><child>missing</child></joint></model></sdf>',
    'hlisp66010': '(/ 10 0)',
    'mrs66010': '($TRUEP \'(UNCLOSED',
}

refs = {
    'vtmlver66010': 'w3.org/Conferences/WWW4/Papers/190/',
    'sdfformat66010': 'sdformat.org',
    'hlisp66010': 'dl.acm.org/doi/10.1145/1086837.1086842',
    'mrs66010': 'plato.stanford.edu/entries/logic-ai/',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp66010a.py', k], tests[k], refs[k])

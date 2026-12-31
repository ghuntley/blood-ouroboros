import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, code, lang_k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1, lang_k
    res = Source(code)
    assert res.isascii() and res.count(D) == 1, lang_k
    res.raw = raw
    res.k = lang_k
    return res


def _cdata(s):
    return '<![CDATA[' + s.replace(']]>', ']]]]><![CDATA[>') + ']]>'


def emit_xmlql(raw):
    left, right = raw.split(D)
    code = (
        'DOCUMENT "t" {\n'
        f'<d><c>{_cdata(left)}</c><c><![CDATA[{D}]]></c><c>{_cdata(right)}</c></d>\n'
        '}\n'
        'WHERE <d><c>$x</></> IN "t"\n'
        'CONSTRUCT $x\n'
    )
    return _make_source(raw, code, 'xmlql67003')


def _frisc_db_lines(s):
    if not s:
        return ''
    out = []
    # Split on chars requiring numeric byte DB (quotes, backslash, control chars)
    parts = re.split(r'(["\\\x00-\x1f\x7f])', s)
    cur_items = []
    cur_len = 0

    def flush():
        nonlocal cur_len
        if cur_items:
            out.append('     DB ' + ', '.join(cur_items) + '\n')
            cur_items.clear()
            cur_len = 0

    for p in parts:
        if not p:
            continue
        if len(p) == 1 and (p in ('"', '\\') or ord(p) < 32 or ord(p) == 127):
            item = str(ord(p))
            cur_items.append(item)
            cur_len += len(item) + 2
            if cur_len >= 96 or len(cur_items) >= 24:
                flush()
        else:
            for off in range(0, len(p), 96):
                chunk = p[off:off + 96]
                cur_items.append('"' + chunk + '"')
                cur_len += len(chunk) + 4
                if cur_len >= 96:
                    flush()
    flush()
    return ''.join(out)


def _frisc_db_compact(s):
    if not s:
        return ''
    out = []
    parts = re.split(r'(["\\\x00-\x1f\x7f])', s)
    cur_items = []
    cur_len = 0

    def flush():
        nonlocal cur_len
        if cur_items:
            out.append('DB ' + ','.join(cur_items) + '\n')
            cur_items.clear()
            cur_len = 0

    for p in parts:
        if not p:
            continue
        if len(p) == 1 and (p in ('"', '\\') or ord(p) < 32 or ord(p) == 127):
            item = '0' + hex(ord(p))[2:].upper().zfill(2)
            cur_items.append(item)
            cur_len += len(item) + 1
            if cur_len >= 120 or len(cur_items) >= 32:
                flush()
        else:
            for off in range(0, len(p), 120):
                chunk = p[off:off + 120]
                cur_items.append('"' + chunk + '"')
                cur_len += len(chunk) + 3
                if cur_len >= 120:
                    flush()
    flush()
    return ''.join(out)


def emit_frisc(raw):
    left, right = raw.split(D)
    code = (
        'MOVE A,R1\n'
        'MOVE B,R2\n'
        'SUB R2,R1,R2\n'
        'JP_Z E\n'
        'MOVE 0FFFF0000,R6\n'
        'L LOADB R0,(R1)\n'
        'STOREB R0,(R6)\n'
        'ADD R1,1,R1\n'
        'SUB R2,1,R2\n'
        'JP_NZ L\n'
        'E HALT\n'
        'A\n'
        + _frisc_db_compact(left)
        + f'DB "{D}"\n'
        + _frisc_db_compact(right)
        + 'B\n'
    )
    return _make_source(raw, code, 'frisc67003')


wrap = {
    'xmlql67003': emit_xmlql,
    'frisc67003': emit_frisc,
}

SPECS = {
    'xmlql67003': (
        'XML Query Language',
        'W3C 1998 XML-QL pattern-matching query language with WHERE <pat></> IN ... CONSTRUCT <tpl>, joins and Skolem grouping / CPython WASI',
        'www.w3.org/TR/1998/NOTE-xml-ql-19980819/',
        [
            (
                'DOCUMENT "bib.xml" {\n'
                '  <bib>\n'
                '    <book year="1994">\n'
                '      <title>TCP/IP</title>\n'
                '      <author><last>Stevens</last></author>\n'
                '    </book>\n'
                '    <book year="1999">\n'
                '      <title>XML-QL</title>\n'
                '      <author><last>Deutsch</last></author>\n'
                '    </book>\n'
                '  </bib>\n'
                '}\n'
                'WHERE <book year=$y><title>$t</><author><last>$a</></></> IN "bib.xml",\n'
                '      $y > "1995"\n'
                'CONSTRUCT <recent year=$y><title>$t</title><author>$a</author></recent>\n',
                '<recent year="1999"><title>XML-QL</title><author>Deutsch</author></recent>',
            ),
            (
                'DOCUMENT "pubs.xml" {\n'
                '  <pubs>\n'
                '    <paper><author>Ada</author><title>Notes</title></paper>\n'
                '    <paper><author>Ada</author><title>Engine</title></paper>\n'
                '    <paper><author>Alan</author><title>Turing</title></paper>\n'
                '  </pubs>\n'
                '}\n'
                'WHERE <paper><author>$a</><title>$t</></> IN "pubs.xml",\n'
                '      $a = "Ada"\n'
                'CONSTRUCT <group ID=Pub($a) by=$a><item>$t</item></group>\n',
                '<group by="Ada"><item>Notes</item><item>Engine</item></group>',
            ),
            (
                'WHERE <item id=$k><val>$v</></> IN "<root><item id=\\"7\\"><val>42</val></item></root>"\n'
                'CONSTRUCT <out key=$k>$v</out>\n',
                '<out key="7">42</out>',
            ),
            (emit_xmlql('a"b\'\\<c>&\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\'\\<c>&\nd\nZ'),
        ],
        'WHERE <book><title>$t</> IN "missing.xml" CONSTRUCT $t',
    ),
    'frisc67003': (
        'FRISC Assembly',
        'FER Zagreb 32-bit Fast RISC processor assembly (R0-R7/SP, SR flags, ALU/shifts, LOAD/STORE/B/H, PUSH/POP, JP/CALL/RET) / CPython WASI',
        'rosettacode.org/wiki/Category:FRISC_Assembly',
        [
            # Control 1: Subroutine CALL / RET / PUSH / POP computing sum 1..6 (=21) * 2 = 42, printing ASCII "42\n"
            (
                '`BASE D\n'
                'IO_OUT EQU %H FFFF0000\n'
                '       MOVE %H 10000, SP\n'
                '       MOVE 6, R0\n'
                '       CALL SUMN\n'
                '       SHL R0, 1, R0\n'
                '       CALL PUTINT\n'
                '       MOVE 10, R0\n'
                '       STOREB R0, (IO_OUT)\n'
                '       HALT\n'
                'SUMN   PUSH R1\n'
                '       MOVE 0, R1\n'
                'SLOOP  CMP R0, 0\n'
                '       JP_SLE SDONE\n'
                '       ADD R1, R0, R1\n'
                '       SUB R0, 1, R0\n'
                '       JP SLOOP\n'
                'SDONE  MOVE R1, R0\n'
                '       POP R1\n'
                '       RET\n'
                'PUTINT PUSH R1\n'
                '       PUSH R2\n'
                '       MOVE 0, R1\n'
                'DLOOP  CMP R0, 10\n'
                '       JP_ULT DEMIT\n'
                '       SUB R0, 10, R0\n'
                '       ADD R1, 1, R1\n'
                '       JP DLOOP\n'
                'DEMIT  ADD R1, \'0\', R2\n'
                '       STOREB R2, (IO_OUT)\n'
                '       ADD R0, \'0\', R2\n'
                '       STOREB R2, (IO_OUT)\n'
                '       POP R2\n'
                '       POP R1\n'
                '       RET\n',
                '42\n',
            ),
            # Control 2: Bitwise, rotate, arithmetic shift right, hex/bin bases and DW array access
            (
                '`BASE H\n'
                '       MOVE %B 101010, R0\n'
                '       SHL R0, 1, R1\n'
                '       SHR R1, 1, R2\n'
                '       XOR R2, %D 1, R3\n'
                '       CMP R3, 2B\n'
                '       JP_NE FAIL\n'
                '       MOVE MSG, R4\n'
                'NXT    LOADB R0, (R4)\n'
                '       CMP R0, 0\n'
                '       JP_Z END\n'
                '       STOREB R0, (0FFFF0000)\n'
                '       ADD R4, 1, R4\n'
                '       JP NXT\n'
                'FAIL   HALT\n'
                'END    HALT\n'
                'MSG    DB "FRISC-OK", 0A, 0\n',
                'FRISC-OK\n',
            ),
            # Control 3: Recursive factorial(5) = 120 using stack frame + halfword/byte checks
            (
                '`BASE D\n'
                '       MOVE %H 10000, SP\n'
                '       MOVE 5, R0\n'
                '       CALL FACT\n'
                '       CMP R0, 120\n'
                '       JP_NE BAD\n'
                '       MOVE \'Y\', R1\n'
                '       STOREB R1, (%H FFFF0000)\n'
                'BAD    HALT\n'
                'FACT   CMP R0, 1\n'
                '       JP_SGT F_REC\n'
                '       MOVE 1, R0\n'
                '       RET\n'
                'F_REC  PUSH R0\n'
                '       SUB R0, 1, R0\n'
                '       CALL FACT\n'
                '       POP R1\n'
                '       MOVE 0, R2\n'
                'MLOOP  CMP R1, 0\n'
                '       JP_Z MDONE\n'
                '       ADD R2, R0, R2\n'
                '       SUB R1, 1, R1\n'
                '       JP MLOOP\n'
                'MDONE  MOVE R2, R0\n'
                '       RET\n',
                'Y',
            ),
            (emit_frisc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        '       BOGUS_INSN R0, R1\n       HALT\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67003a.py', k], tests, ref)


def js_wrap(t):
    assert t.count(D) == 1
    slot = '@@EXP67003_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f'const d = {json.dumps(D)};\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = '@@EXP67003_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f'd = {json.dumps(D)}\n'
        f'print({json.dumps(body)}.replace({json.dumps(slot)}, d), end="")\n'
    )

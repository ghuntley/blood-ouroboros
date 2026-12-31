D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _emit_data_lines(s):
    lines = []
    i = 0
    n = len(s)
    while i < n:
        o = ord(s[i])
        if 32 <= o <= 126 and s[i] not in ('"', '\\'):
            j = i
            while j < n and (j - i) < 8192 and 32 <= ord(s[j]) <= 126 and s[j] not in ('"', '\\'):
                j += 1
            lines.append('    .ascii "' + s[i:j] + '"')
            i = j
        else:
            b = []
            while i < n and len(b) < 32 and not (32 <= ord(s[i]) <= 126 and s[i] not in ('"', '\\')):
                b.append(str(ord(s[i])))
                i += 1
            lines.append('    .byte ' + ','.join(b))
    return lines


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    data_lines = _emit_data_lines(left) + ['    .ascii "' + D + '"'] + _emit_data_lines(right) + ['    .byte 0']
    prog = (
        "    .org $0200\n"
        "    LDA #$00\n"
        "    STA $00\n"
        "    STA $F002\n"
        "    STA $F003\n"
        "    LDA #$80\n"
        "    STA $01\n"
        "    LDY #$00\n"
        "loop:\n"
        "    LDA ($00),Y\n"
        "    BEQ done\n"
        "    STA $F001\n"
        "    INC $00\n"
        "    BNE loop\n"
        "    INC $01\n"
        "    LDA $01\n"
        "    CMP #$C0\n"
        "    BNE loop\n"
        "    LDA #$80\n"
        "    STA $01\n"
        "    INC $F002\n"
        "    BNE loop\n"
        "    INC $F003\n"
        "    JMP loop\n"
        "done:\n"
        "    BRK\n"
        ".romdata\n"
        + '\n'.join(data_lines) + '\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mos650277055': [
        '6502 Assembly',
        'MOS Technology 6502 8-bit microprocessor assembly (zero-page/indexed/indirect modes, BCD, JSR/RTS, banked ROM, MMIO $F001) / QuickJS WASI',
    ],
}

wrap = {'mos650277055': emit}

tests = {
    'mos650277055': [
        # 1. Zero-page indirect indexed ($02),Y string loop + MMIO $F001 output
        (
            "    .org $0600\n"
            "    LDA #<msg\n"
            "    STA $02\n"
            "    LDA #>msg\n"
            "    STA $03\n"
            "    LDY #$00\n"
            "lp:\n"
            "    LDA ($02),Y\n"
            "    BEQ halt\n"
            "    STA $F001\n"
            "    INY\n"
            "    BNE lp\n"
            "halt:\n"
            "    BRK\n"
            "msg:\n"
            "    .asciiz \"6502 OK!\"\n",
            '6502 OK!',
        ),
        # 2. 16-bit addition with carry + BCD Decimal Mode (SED/ADC/CLD) + subroutine JSR/RTS
        (
            "numLO equ $20\n"
            "numHI equ $21\n"
            "    .org $0600\n"
            "    LDA #$F0\n"
            "    STA numLO\n"
            "    LDA #$03\n"
            "    STA numHI\n"
            "    CLC\n"
            "    LDA numLO\n"
            "    ADC #$10\n"
            "    STA numLO\n"
            "    LDA numHI\n"
            "    ADC #$00\n"
            "    STA numHI\n"
            "    JSR emit_hex\n"
            "    SED\n"
            "    LDA #$19\n"
            "    CLC\n"
            "    ADC #$01\n"
            "    CLD\n"
            "    STA numHI\n"
            "    JSR emit_hex\n"
            "    BRK\n"
            "emit_hex:\n"
            "    LDA numHI\n"
            "    LSR A\n"
            "    LSR A\n"
            "    LSR A\n"
            "    LSR A\n"
            "    JSR nibble\n"
            "    LDA numHI\n"
            "    AND #$0F\n"
            "nibble:\n"
            "    CLC\n"
            "    ADC #$30\n"
            "    CMP #$3A\n"
            "    BCC out\n"
            "    ADC #$06\n"
            "out:\n"
            "    STA $F001\n"
            "    RTS\n",
            '0420',
        ),
        # 3. Countdown loop with DEX/BNE and stack PHA/PLA
        (
            "    .org $0200\n"
            "    LDX #3\n"
            "    LDA #'A'\n"
            "push_lp:\n"
            "    PHA\n"
            "    CLC\n"
            "    ADC #1\n"
            "    DEX\n"
            "    BNE push_lp\n"
            "    LDX #3\n"
            "pop_lp:\n"
            "    PLA\n"
            "    STA $F001\n"
            "    DEX\n"
            "    BNE pop_lp\n"
            "    BRK\n",
            'CBA',
        ),
    ],
}

bad = {
    'mos650277055': (
        "    .org $0600\n"
        "    LDA #unknown_label\n"
        "    BRK\n"
    ),
}


def register(reg):
    reg(
        'mos650277055',
        'qjs',
        ['--std', '--script', '/tools/exp77055a_mos650277055.js'],
        tests['mos650277055'],
        'https://rosettacode.org/wiki/Category:6502_Assembly',
    )

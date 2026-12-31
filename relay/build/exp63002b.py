# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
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
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        '* = $0800\n'
        '  lda #<msg\n'
        '  sta $00\n'
        '  lda #>msg\n'
        '  sta $01\n'
        '  lda #`msg\n'
        '  sta $02\n'
        'loop:\n'
        '  lda $00\n'
        '  cmp #<msg_end\n'
        '  bne emit\n'
        '  lda $01\n'
        '  cmp #>msg_end\n'
        '  bne emit\n'
        '  lda $02\n'
        '  cmp #`msg_end\n'
        '  beq done\n'
        'emit:\n'
        '  lda [$00]\n'
        '  jsr $ffd2\n'
        '  inc $00\n'
        '  bne loop\n'
        '  inc $01\n'
        '  bne loop\n'
        '  inc $02\n'
        '  jmp loop\n'
        'done:\n'
        '  rts\n'
        '* = $010000\n'
        'msg:\n'
        '  .text "' + _esc(a) + D + _esc(b) + '"\n'
        'msg_end:\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'tass63002': ['TASS', '64tass / Omicron TASS 6502/65816 cross-assembler & CHROUT VM / QuickJS'],
}

wrap = {
    'tass63002': emit,
}

tests = [
    (
        '* = $0800\n'
        '  ldx #$00\n'
        'loop:\n'
        '  lda msg,x\n'
        '  beq done\n'
        '  jsr $ffd2\n'
        '  inx\n'
        '  jmp loop\n'
        'done:\n'
        '  rts\n'
        'msg:\n'
        '  .text "C64!\\n"\n'
        '  .byte 0\n',
        'C64!\n',
    ),
    (
        '* = $0800\n'
        '  lda #$30\n'
        '  clc\n'
        '  adc #$07\n'
        '  jsr $ffd2\n'
        '  rts\n',
        '7',
    ),
    (
        '* = $0800\n'
        '  ldy #$03\n'
        '- tya\n'
        '  clc\n'
        '  adc #$40\n'
        '  jsr $ffd2\n'
        '  dey\n'
        '  bne -\n'
        '  rts\n',
        'CBA',
    ),
    (
        emit('t0\t"\n__INSERT_TABLE__\n!').replace(D, '64T'),
        't0\t"\n64T\n!',
    ),
]

bad = [
    '* = $0800\n  bogusop #$01\n',
    '* = $0800\n  lda undefined_sym\n',
    '* = $0800\n  .text "unterminated\n',
]


def register(reg):
    reg('tass63002', 'qjs', ['--std', '--script', '/tools/exp63002a_tass.js'], tests, 'https://tass64.sourceforge.net/')

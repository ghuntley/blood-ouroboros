D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_logicc(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o == 27:
            out.append('\\e')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_holyasm(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_logicc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'entry:\n'
        '    out "' + _escape_logicc(left) + D + _escape_logicc(right) + '" -raw -spec.\n'
        '    exit -code:0.\n'
    )
    return _make_source(raw, prog, 'logicc86063')


def emit_holyasm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HolyAssembly wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_holyasm(left) + D + _escape_holyasm(right) + '"\nhalt\n'
    return _make_source(raw, prog, 'holyasm86063')


wrap = {
    'logicc86063': emit_logicc,
    'holyasm86063': emit_holyasm,
}


# --- Positive controls & negative checks ---

_LOGICC_CTRL_1 = """\
// Practical RAM + fn example from LogicC spec
fn DisplayResult -in:res:
    out "Read value: " -raw.
    out res.
    return.

entry:
    MemBlock = alloc -size:1024 -heap -else_error:label_mem_err.
    fill MemBlock -value:0x00 -bytes:1024.
    write 42 -target:MemBlock -offset:0 -type:i32.
    write 100 -target:MemBlock -offset:4 -type:i32.
    Val = read -source:MemBlock -offset:4.
    call DisplayResult -in:Val.
    free MemBlock -heap.
    exit -code:0.

label_mem_err:
    out "Memory allocation error!".
    exit -code:1.
"""

_LOGICC_CTRL_2 = """\
// Arithmetic precedence, safe div/mod by zero, and check/else blocks
entry:
    A = 2 + 3 * 4.
    B = (16 >> 2) | (1 << 3).
    Z = 99 / 0 + 77 % 0.
    check A == 14.
        check B == 12.
            out Z.
        else:
            out "B fail".
    else:
        out "A fail".
    exit -code:0.
"""

_LOGICC_CTRL_3 = """\
// repeat -count and -while plus jump/check -jump
fn Step:
    acc = acc + step.
    step = step + 1.
    return.

entry:
    acc = 0.
    step = 1.
    repeat Step -count:3.
    repeat Step -while:step <= 5.
    check acc == 15 -jump:ok.
    out "bad".
    jump done.
ok:
    out acc.
done:
    exit -code:0.
"""

_LOGICC_CTRL_4 = """\
// -spec escapes and -else_error handling on OOB alloc
entry:
    out "A\\tB\\n" -raw -spec.
    Big = alloc -size:20000000 -heap -else_error:oom.
    out "unexpected".
    exit -code:0.
oom:
    out "oom_caught".
    exit -code:0.
"""

_HOLYASM_CTRL_1 = """\
; Loop example from HolyAssemblyx86_x64 spec
    mov r1, 1
loop:
    print r1
    add r1, 1
    cmp r1, 5
    jle loop
    halt
"""

_HOLYASM_CTRL_2 = """\
; Subroutine call/ret, push/pop stack, mul/div/mod, and vow
    mov r1, 6
    push r1
    call square
    pop r2
    vow r2 == 36
    div r2, 5
    mov r3, 36
    mod r3, 5
    print "q=", r2, " r=", r3
    halt
square:
    pop r8
    mul r8, r8
    push r8
    ret
"""

_HOLYASM_CTRL_3 = """\
; Conditional branches (je/jne/jl/jg/jge) and sub
    mov r1, 10
    mov r2, 4
    sub r1, r2
    cmp r1, 6
    jne fail
    cmp r1, 5
    jg ok
fail:
    print "bad"
    halt
ok:
    print "ok:", r1
    halt
"""

_HOLYASM_CTRL_4 = """\
; Register inspection via show and escaped strings
    mov r1, 11
    mov r4, 22
    mov r8, 33
    show
    print "done\\t!"
    halt
"""


SPECS = {
    'logicc86063': (
        'LogicC',
        'LogicC low-level command-oriented language (16MB linear RAM, 32-bit LE alloc/fill/write/read, entry:/fn/call/repeat/check/else:/jump/out -raw -spec/exit) / CPython WASI',
        'https://github.com/Jimin-UA/LogicC',
        [
            (_LOGICC_CTRL_1, 'Read value: 100\n'),
            (_LOGICC_CTRL_2, '0\n'),
            (_LOGICC_CTRL_3, '15\n'),
            (_LOGICC_CTRL_4, 'A\tB\noom_caught\n'),
        ],
        [
            'out "no entry".\n',
            'entry:\n    out "missing dot"\n    exit -code:0.\n',
            'entry:\n    jump nowhere.\n',
        ],
    ),
    'holyasm86063': (
        'HolyAssemblyx86_x64',
        'HolyAssemblyx86_x64 assembly-style language (r1-r8 registers, labels, mov/add/sub/mul/div/mod/cmp/jmp/je..jge/call/ret/push/pop/print/show/vow/halt) / CPython WASI',
        'https://github.com/adam-tuxer/HolyAssemblyx86_x64',
        [
            (_HOLYASM_CTRL_1, '1\n2\n3\n4\n5\n'),
            (_HOLYASM_CTRL_2, 'q=7 r=1\n'),
            (_HOLYASM_CTRL_3, 'ok:6\n'),
            (_HOLYASM_CTRL_4, 'r1=11 r2=0 r3=0 r4=22 r5=0 r6=0 r7=0 r8=33\ndone\t!\n'),
        ],
        [
            'mov r9, 1\nhalt\n',
            'mov r1, 3\nvow r1 >= 10\nhalt\n',
            'pop r1\nhalt\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86063a.py', k], tests, ref)

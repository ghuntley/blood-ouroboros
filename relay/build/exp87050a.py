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


def _escape_azule_str(s):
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


def emit_azule(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Azule wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'proc main(01) {\n'
        '    print("' + _escape_azule_str(left) + D + _escape_azule_str(right) + '")\n'
        '    shift self = 00\n'
        '}\n'
    )
    return _make_source(raw, prog, 'azule87050')


wrap = {
    'azule87050': emit_azule,
}


# --- Positive controls & negative checks ---

_AZULE_CTRL_1 = """\
// Switchboard hierarchy transitions, same-cycle re-execution, and producer/consumer
var data int = 0
var msg string = "Azule"

proc alpha(01) {
    if proc.estado == 1 {
        print("01")
        shift self = 03
    }
    if proc.estado == 3 {
        print("03")
        shift self = 08
    }
    if proc.estado == 8 {
        print("08")
        data = 100
        shift consumer = 09
        shift self = 00
    }
}

proc consumer(00) {
    if msg.larg == 5 {
        print(msg + " OK")
    }
    print(data)
    shift self = 00
}
"""

_AZULE_CTRL_2 = """\
// Mutant types (agree, degre, mult), chained assignment, and reset
var life degre = 100
var adrenaline agree = 0
var bonus mult = 2

proc combat(01) {
    life = adrenaline = 25
    bonus = 3
    bonus = 2
    print(life)
    print(adrenaline)
    print(bonus)
    reset adrenaline
    print(adrenaline)
    shift self = 00
}
"""

_AZULE_CTRL_3 = """\
// [ciclos] budgeted loop, [infi] + proc.pause, and obito.all
var idx int = 0
var total int = 4
var ticks int = 0

proc worker(01) [ciclos: total] {
    print(idx)
    idx = idx + 1
}

proc monitor(02) [infi] {
    ticks = ticks + 1
    if proc(worker) == 00 {
        print(ticks)
        proc.pause
        obito.all
    }
}
"""

_AZULE_CTRL_4 = """\
// Records with inheritance, vectors, arrays of records, and ownership
record Entity
    pos vec2
end

record Particle : Entity
    life int
    active bit
end

record Vault
    secret int
end

var particles[2] Particle
var vault Vault

proc vault(01) {
    vault.secret = 77
    particles[0].pos = (10.0, 20.0)
    particles[0].pos.x = particles[0].pos.x + 2.5
    particles[0].life = 50
    particles[0].active = 1
    shift observer = 02
    shift self = 00
}

proc observer(00) {
    if particles[0].active == 1 {
        print(particles[0].pos.x)
        print(vault.secret)
    }
    shift self = 00
}
"""


SPECS = {
    'azule87050': (
        'Azule',
        'Process-oriented Switchboard language (var int/float/string/bit/vec2/vec3, mutant agree/degre/mult + reset, records/inheritance/ownership, arrays, proc(00..09), [infi]/[ciclos]/[burst], shift, obito) / CPython WASI',
        'https://github.com/AzuleScript/Azule',
        [
            (_AZULE_CTRL_1, '01\n03\n08\nAzule OK\n100\n'),
            (_AZULE_CTRL_2, '75\n25\n12\n0\n'),
            (_AZULE_CTRL_3, '0\n1\n2\n3\n4\n'),
            (_AZULE_CTRL_4, '12.5\n77\n'),
        ],
        [
            'var x int = 5\n',
            'proc main(01) {\n    print(undefined_var)\n}\n',
            'proc main(12) {\n    print("bad level")\n}\n',
            'var arr[2] int\nproc main(01) {\n    arr[5] = 1\n}\n',
            'record Vault\n    code int\nend\nvar vault Vault\nproc vault(00) {\n}\nproc intruder(01) {\n    vault.code = 9\n}\n',
            'proc main(01) [ciclos: 0] {\n    print("bad ciclos")\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87050a.py', k], tests, ref)

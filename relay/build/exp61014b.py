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

def _escape_cupit_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    for i in range(0, len(left), 8192):
        stmts.append('    WRITE("' + _escape_cupit_str(left[i:i+8192]) + '");')
    stmts.append('    WRITE("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('    WRITE("' + _escape_cupit_str(right[i:i+8192]) + '");')
    prog = (
        'TYPE RelayNet IS NETWORK\n'
        '  PROCEDURE MAIN() IS\n'
        '  BEGIN\n' + '\n'.join(stmts) + '\n'
        '  END PROCEDURE;\n'
        'END TYPE;\n'
    )
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'cupit61014': ['CuPit', 'CuPit-2 (Hopp & Prechelt) parallel neural network NODE/CONNECTION/REDUCTION / QuickJS WASI'],
}

wrap = {'cupit61014': emit}

tests = {
    'cupit61014': [
        (
            'TYPE Edge IS CONNECTION\n  INT VAR weight;\n  PROCEDURE weighted() RETURNS INT IS\n  BEGIN\n    RETURN SOURCE.val * ME.weight;\n  END PROCEDURE;\nEND TYPE;\nTYPE Neuron IS NODE\n  INT VAR val;\n  INT VAR sum;\n  CONNECTION INPUTS in[];\n  CONNECTION OUTPUTS out[];\n  PROCEDURE fire() IS\n  BEGIN\n    REDUCTION ME.in[].weighted() : rsum INTO ME.sum;\n  END PROCEDURE;\nEND TYPE;\nTYPE Net IS NETWORK\n  PROCEDURE MAIN() IS\n    Neuron VAR a := NEW Neuron(3, 0);\n    Neuron VAR b := NEW Neuron(4, 0);\n    Neuron VAR outN := NEW Neuron(0, 0);\n  BEGIN\n    CONNECT a.out TO outN.in WITH Edge(5);\n    CONNECT b.out TO outN.in WITH Edge(6);\n    outN.fire();\n    WRITE(outN.sum);\n  END PROCEDURE;\nEND TYPE;\n',
            '39',
        ),
        (
            'TYPE Link IS CONNECTION\n  INT VAR w;\n  PROCEDURE getW() RETURNS INT IS\n  BEGIN\n    RETURN ME.w;\n  END PROCEDURE;\nEND TYPE;\nTYPE Unit IS NODE\n  INT VAR id;\n  INT VAR best;\n  CONNECTION INPUTS in[];\n  CONNECTION OUTPUTS out[];\n  PROCEDURE maxIn() IS\n  BEGIN\n    REDUCTION ME.in[].getW() : rmax INTO ME.best;\n  END PROCEDURE;\nEND TYPE;\nTYPE Net IS NETWORK\n  PROCEDURE MAIN() IS\n    Unit VAR u1 := NEW Unit(1, 0);\n    Unit VAR u2 := NEW Unit(2, 0);\n    Unit VAR sink := NEW Unit(3, 0);\n  BEGIN\n    CONNECT u1.out TO sink.in WITH Link(12);\n    CONNECT u2.out TO sink.in WITH Link(42);\n    sink.maxIn();\n    WRITE(sink.best);\n  END PROCEDURE;\nEND TYPE;\n',
            '42',
        ),
        (
            'TYPE Layer IS NETWORK\n  INT VAR total := 0;\n  PROCEDURE MAIN() IS\n    INT VAR k;\n  BEGIN\n    FOR k := 1 TO 4 DO\n      ME.total := ME.total + k * k;\n    END FOR;\n    WRITE(ME.total);\n  END PROCEDURE;\nEND TYPE;\n',
            '30',
        ),
    ],
}

bad = {
    'cupit61014': 'TYPE EmptyNet IS NETWORK\n  PROCEDURE MAIN() IS\n  BEGIN\n    WRITE(missing);\n  END PROCEDURE;\nEND TYPE;\n',
}

def register(reg):
    reg(
        'cupit61014',
        'qjs',
        ['--std', '--script', '/tools/exp61014b_cupit61014.js'],
        tests['cupit61014'],
        'www.researchgate.net/publication/36452219_CuPit-2_Portable_and_efficient_high-level_parallel_programming_of_neural_networks',
    )

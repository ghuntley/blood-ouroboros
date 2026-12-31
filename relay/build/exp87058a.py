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


def _escape_c_double(s):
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


def emit_tumor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tumor-Script wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tumor87058')


def emit_gow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'runic omega {\n'
        '    revenge show yourself "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '}\n'
    )
    return _make_source(raw, prog, 'gow87058')


def emit_simplic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Simplic wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'PRINTLN "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'RETURN 0\n'
    )
    return _make_source(raw, prog, 'simplic87058')


def emit_wojak(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '<out expr={"' + _escape_c_double(left) + D + _escape_c_double(right) + '"}/>\n'
    return _make_source(raw, prog, 'wojak87058')


wrap = {
    'tumor87058': emit_tumor,
    'gow87058': emit_gow,
    'simplic87058': emit_simplic,
    'wojak87058': emit_wojak,
}


# --- Positive controls & negative checks ---

_TUMOR_CTRL_1 = """\
# RNA constants, gene recursion (apoptosis), and tumor biopsy
metastasis System.IO

gene fib(n):
    if n <= 1:
        apoptosis n
    apoptosis fib(n - 1) + fib(n - 2)

rna limit = 7
rna seq = tumor(10, 20, 30, 40)
spread(seq, 50)
rna excised = excise(seq, 1)
print("fib=" + fib(limit) + " bio=" + biopsy(seq, 2) + " mass=" + mass(seq) + " exc=" + excised)
"""

_TUMOR_CTRL_2 = """\
# Cell blueprint, mitosis, dna inside sterile quarantine (3/18 lines <= 20%), and necrosis
cell Specimen:
    rna tag = "C19"
    dna count = 12

gene main():
    rna p1 = mitosis Specimen()
    rna p2 = mitosis p1
    rna ncell = necrosis(2, 99)
    rna a = ncell
    rna b = ncell
    rna items = tumor()
    for i in range(1, 5):
        if i == 3:
            relapse
        spread(items, i)
    quarantine {
        rna exact = p1.count * 3
    }
    print("tag=" + p2.tag + " exact=" + exact + " nec=" + (a + b) + " tail=" + biopsy(items, 2))
"""

_TUMOR_CTRL_3 = """\
# Membrane receptors, bind/unbind, string lyse/fuse/hypertrophy/atrophy, and strain
rna rec = membrane("alpha", 11, "beta", 22)
bind(rec, "gamma", 33)
unbind(rec, "alpha")
rna words = lyse("tumor,cell,gene", ",")
rna joined = fuse(words, "|")
rna up = hypertrophy(atrophy("BiO"))
rna sub = resect(joined, 0, 10)
print("keys=" + mass(receptors(rec)) + " str=" + up + " sub=" + sub + " kind=" + strain(rec))
"""

_TUMOR_CTRL_4 = """\
# While loop with remission and math builtins
gene sum_until(limit):
    rna acc = tumor(0)
    rna step = tumor(0)
    while biopsy(step, 0) < 10:
        spread(step, biopsy(step, 0) + 1)
        excise(step, 0)
        if biopsy(step, 0) == limit:
            remission
        spread(acc, biopsy(acc, 0) + biopsy(step, 0))
        excise(acc, 0)
    apoptosis biopsy(acc, 0)

rna total = sum_until(6)
rna root = floor(sqrt(81))
rna p = pow(2, 5)
print("total=" + total + " root=" + root + " pow=" + p)
"""

_GOW_CTRL_1 = """\
// Variables, conditionals (trial / fate else / fate), and blade of chaos
i am the nota of 8;
trial nota blade of chaos 5 {
    revenge face me "reprovado";
} fate else nota blade of chaos 7 {
    revenge face me "recuperacao";
} fate {
    revenge face me "aprovado";
}
"""

_GOW_CTRL_2 = """\
// cyclone of chaos loop, rage of sparta, power up/down, fall, and together
runic omega {
    i am the acc of 0;
    cyclone of chaos i am the k of 1, k blade of chaos 5, k power up {
        acc = acc + k;
    }
    i am the down of 10;
    cyclone of chaos down, down rage of sparta 7, down power down {
        revenge show yourself (down fall 1) together ",";
    }
    revenge face me "sum=" together acc;
}
"""

_GOW_CTRL_3 = """\
// User-defined multi-word runic procedures and arguments
runic show banner - title, code {
    revenge face me "[" together title together ":" together code together "]";
}

runic omega {
    revenge show banner "Kratos", 42;
    revenge show banner "Atreus", 7;
}
"""

_GOW_CTRL_4 = """\
// Custom face me definition using show yourself and nested calls
runic face me - message {
    i am the endline of "\\n";
    revenge show yourself "GOW> " together message together endline;
}

runic countdown - start {
    cyclone of chaos start, start rage of sparta 0, start power down {
        revenge face me start;
    }
}

runic omega {
    revenge countdown 3;
}
"""

_SIMPLIC_CTRL_1 = """\
# Power calculation from Simplic spec
SET BASE = 4
SET EXPO = 3
SET RESULT = 1

WHILE EXPO GT 0 DO
    SET RESULT = RESULT * BASE
    DECR EXPO
DONE
PRINTLN "Result is: " + RESULT
RETURN 0
"""

_SIMPLIC_CTRL_2 = """\
# Nested WHILE loops and arithmetic
SET n = 4
SET sum = 0
WHILE n GT 0 DO
    SET inner = n
    WHILE inner GT 0 DO
        SET sum = sum + inner
        DECR inner
    DONE
    DECR n
DONE
PRINTLN "tetrahedral=" + sum
RETURN 0
"""

_SIMPLIC_CTRL_3 = """\
# Case-sensitive variables, arithmetic operators, and multiple PRINTLN
SET val = 10
SET VAL = 25
SET diff = VAL - val
SET prod = (diff * 3) + 5
PRINTLN "val=" + val + ",VAL=" + VAL
PRINTLN "prod=" + prod + ",div=" + (prod / 5)
RETURN 0
"""

_SIMPLIC_CTRL_4 = """\
# Countdown with INCR/DECR and comparison keywords
SET a = 1
SET b = 5
WHILE a LT b DO
    INCR a
DONE
IF a EQ b THEN
    PRINTLN "matched=" + a
ELSE
    PRINTLN "mismatch"
DONE
RETURN 0
"""

_WOJAK_CTRL_1 = """\
<!-- Variable declaration, arithmetic precedence, and single/brace attrs -->
<prim_declare type='int' identifier='a, b' expr='12, 30'/>
<prim_declare type={int} identifier={sum} expr={a + b}/>
<prim_declare type={int} identifier={prec} expr={2 + 3 * 4 ** 2 // 5}/>
<out expr={"sum=" + sum + " prec=" + prec + "\\n"}/>
"""

_WOJAK_CTRL_2 = """\
<!-- List declaration, indexing, while loop, and break/continue -->
<list_declare type={int} identifier={nums}>
    <elem expr={10}/>
    <elem expr={20}/>
    <elem expr={30}/>
    <elem expr={40}/>
</list_declare>
<prim_declare type={int} identifier={idx, total} expr={0, 0}/>
<while expr={idx < 4}>
    <if expr={idx == 1}>
        <assign identifier={idx} expr={idx + 1}/>
        <continue/>
    </if>
    <assign identifier={total} expr={total + nums[idx]}/>
    <assign identifier={idx} expr={idx + 1}/>
</while>
<out expr={"total=" + total + "\\n"}/>
"""

_WOJAK_CTRL_3 = """\
<!-- Decision chain (if / elif / else) and unary/postfix ops -->
<prim_declare type={int} identifier={grade} expr={72}/>
<if expr={grade >= 75}>
    <out expr={"passed\\n"}/>
</if>
<elif expr={grade >= 70}>
    <out expr={"conditional:" + (++grade) + "\\n"}/>
</elif>
<else>
    <out expr={"failed\\n"}/>
</else>
"""

_WOJAK_CTRL_4 = """\
<!-- Switch-case with break and default plus bitwise/cast ops -->
<prim_declare type={int} identifier={mode} expr={10}/>
<prim_declare type={string} identifier={label}/>
<switch eval={mode}>
    <case const={5}>
        <assign identifier={label} expr={"five"}/>
        <break/>
    </case>
    <case const={10}>
        <assign identifier={label} expr={"ten"}/>
        <break/>
    </case>
    <default>
        <assign identifier={label} expr={"other"}/>
    </default>
</switch>
<prim_declare type={int} identifier={bits} expr={(1 << 4) | 3}/>
<out expr={"label=" + label + " bits=" + bits + "\\n"}/>
"""


SPECS = {
    'tumor87058': (
        'Tumor-Script',
        'TumorScript biomorphic entropic esolang (.tmq: dna/rna, quarantine {}, cell/mitosis/gene/apoptosis, tumor/membrane/necrosis/biopsy) / CPython WASI',
        'https://github.com/yamanist0/Tumor-Script',
        [
            (_TUMOR_CTRL_1, 'fib=13 bio=40 mass=4 exc=20\n'),
            (_TUMOR_CTRL_2, 'tag=C19 exact=36 nec=198 tail=4\n'),
            (_TUMOR_CTRL_3, 'keys=2 str=BIO sub=tumor|cell kind=membrane\n'),
            (_TUMOR_CTRL_4, 'total=15 root=9 pow=32\n'),
        ],
        [
            'dna x = {1}\n',
            'quarantine {\n    rna x = 1\n}\nprint(x)\n',
            'rna x = 5\nx = 6\n',
            'rna n = necrosis(1, 7)\nprint(n + n)\n',
        ],
    ),
    'gow87058': (
        'gow-interpreter',
        'GOW God-of-War esolang (i am the ... of ..., runic/revenge, trial/fate, cyclone of chaos, blade of chaos/rage of sparta/fall/together, show yourself/face me) / CPython WASI',
        'https://github.com/VictorEdu-Dev/gow-interpreter',
        [
            (_GOW_CTRL_1, 'aprovado\n'),
            (_GOW_CTRL_2, '9,8,7,sum=10\n'),
            (_GOW_CTRL_3, '[Kratos:42]\n[Atreus:7]\n'),
            (_GOW_CTRL_4, 'GOW> 3\nGOW> 2\nGOW> 1\n'),
        ],
        [
            'revenge unknown_fn 1;\n',
            'i am the x of undefined_var;\n',
            'runic omega { revenge face me "unclosed";\n',
        ],
    ),
    'simplic87058': (
        'Simplic',
        'Simplic BASIC-inspired imperative language (SET, WHILE ... GT ... DO ... DONE, DECR/INCR, IF/ELSE, PRINTLN, RETURN, # comments) / CPython WASI',
        'https://github.com/pm-gth/Simplic',
        [
            (_SIMPLIC_CTRL_1, 'Result is: 64\n'),
            (_SIMPLIC_CTRL_2, 'tetrahedral=20\n'),
            (_SIMPLIC_CTRL_3, 'val=10,VAL=25\nprod=50,div=10\n'),
            (_SIMPLIC_CTRL_4, 'matched=5\n'),
        ],
        [
            'set x = 1\n',
            'SET x = 1\nWHILE x GT 0 DO\n    PRINTLN x\n',
            'PRINTLN missing_var\n',
        ],
    ),
    'wojak87058': (
        'wojak-mpl',
        'Wojak.MPL markup-syntax programming language (<prim_declare>, <list_declare>, <assign>, <out>, <if>/<elif>/<else>, <switch>/<case>, <while>, <!-- -->) / CPython WASI',
        'https://github.com/QueebSkeleton/wojak-mpl',
        [
            (_WOJAK_CTRL_1, 'sum=42 prec=11\n'),
            (_WOJAK_CTRL_2, 'total=80\n'),
            (_WOJAK_CTRL_3, 'conditional:73\n'),
            (_WOJAK_CTRL_4, 'label=ten bits=19\n'),
        ],
        [
            '<out expr={missing_ident}/>\n',
            '<if expr={true}><out expr={"open"}/>\n',
            '<prim_declare type={unknown} identifier={x} expr={1}/>\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87058a.py', k], tests, ref)

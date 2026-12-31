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


def emit_pappaya(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pappaya wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'function main(out_0: Stdout) {\n'
        '    print(out_0, "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'pappayalang82042')


def emit_norma(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Norma wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'norma82042')


def emit_cquiz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('c-quiz-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'apresentar("' + _escape_c_double(left) + D + _escape_c_double(right) + '").\n'
    return _make_source(raw, prog, 'cquiz82042')


wrap = {
    'pappayalang82042': emit_pappaya,
    'norma82042': emit_norma,
    'cquiz82042': emit_cquiz,
}


# --- Positive controls & negative checks ---

_PAPPAYA_CTRL_1 = """\
For each score from 49 to 51:
1. If the score is at least 50, say "pass".
1. Otherwise, say "fail".
"""

_PAPPAYA_CTRL_2 = """\
let PassMark = 50;
function grade(score: Int) -> String {
    if score >= 70 { return "merit"; }
    if score >= PassMark { return "pass"; }
    return "fail";
}
function report(out_0: Stdout, err_0: Stderr, line: String) {
    let parts = split_words(line);
    if len(parts) == 0 { return; }
    if len(parts) != 2 {
        print(err_0, "skipped: " + line);
    } else {
        let name = parts[0];
        match parse_int(parts[1]) {
            Some(score) => { print(out_0, name + ": " + grade(score)); }
            None => { print(err_0, "not a score: " + line); }
        }
    }
}
function main(out_0: Stdout, err_0: Stderr) {
    let text = "Ann 72\\nDi 55\\nBo 40\\nCy x\\nbad";
    for line in split(text, "\\n") {
        report(out_0, err_0, line);
    }
}
"""

_PAPPAYA_CTRL_3 = """\
enum Reply { Spoken(String), Silent }

function render(r: Reply) -> String {
    match r {
        Reply.Spoken(msg) => { return "say:" + msg; }
        Reply.Silent => { return "silent"; }
    }
}

function fact(n: Int) -> Int {
    if n <= 1 { return 1; }
    return n * fact(n - 1);
}

function main(out_0: Stdout) {
    let items = [Reply.Spoken("hi"), Reply.Silent];
    for r in items {
        print(out_0, render(r));
    }
    print(out_0, to_string(fact(5)));
}
"""

_NORMA_CTRL_1 = """\
var x = 10
x + 5
x - 3
x * 2
x / 4
var y = $x$
if x > 5 {
    print "x=$x$ y=$y$"
} elif x == 0 {
    print "zero"
} else {
    print "small"
}
"""

_NORMA_CTRL_2 = """\
struct Vector { X, Y, Z }
def sumVec: a, b, c {
    return (($a$ + $b$) + $c$)
}
var vec = Vector: 10, 20, 30
vec.X = 15
var a = 7
var pa = point: $a$
a = 9
var total = sumVec $vec.X$, $vec.Y$, $vec.Z$
print "sum=$total$ pa=$pa$"
"""

_NORMA_CTRL_3 = """\
var nums = [9, 2, 7]
append $nums$, 4
var sorted = sort $nums$
var part = slice $sorted$, 1, 2
var total = 0
for v in $part$ {
    total + $v$
}
var tag = toUpper "ok"
var n = length $sorted$
print "$tag$:$total$:$n$"
"""

_CQUIZ_CTRL_1 = """\
q1 as Questionario.
mc1 as Questao:EscolhaMultipla.
mc1->pergunta := "How old is Ariel?".
mc1->tema := [TECH->PROGRAMMING->PYTHON].
mc1->dificuldade := FACIL.
mc1->pontuacao := 50.
ans1 as Lista<Resposta:EscolhaMultipla>.
ans1 := { "10 years", -40 ; "16 years", 100 }.
mc1->respostas := ans1.
q1 % adicionarquestao(mc1).

mc2 as Questao:EscolhaMultipla.
mc2->pergunta := "Music?".
mc2->tema := [ART->MUSIC].
mc2->dificuldade := DIFICIL.
q1 % adicionarquestao(mc2).

g1 as Grupo.
g1 % adicionarquestoes(q1, tema = [TECH->PROGRAMMING], dificuldade = FACIL, tipo = "EscolhaMultipla").
para (q as Questao em g1->questoes)
inicio
    apresentar(q->pergunta & ":" & str(q->pontuacao)).
fim
"""

_CQUIZ_CTRL_2 = """\
a as Inteiro.
b as Inteiro.
a := 12.
b := 20.
se (a <- 10 ou b <- 10)
inicio
    apresentar("low").
fim
ouse (a >- 10 e b == 20)
inicio
    apresentar("ok:" & str(a + b)).
fim
senao
inicio
    apresentar("other").
fim
"""

_CQUIZ_CTRL_3 = """\
qz as Questionario.
tfq as Questao:VerdadeiroFalso.
tfq->pergunta := "Facts".
tfq->pontuacao := 40.
tfa as Lista<Resposta:VerdadeiroFalso>.
tfa := { "A", true, 50, -25 ; "B", false, 50, -25 }.
tfq->respostas := tfa.
tfq->respostadada := tfa.
qz % adicionarquestao(tfq).
qz % calcular().
apresentar("score=" & str(qz->pontuacao)).
para (r as Resposta:VerdadeiroFalso em tfa)
inicio
    se (r->texto == "A")
    inicio
        continuar.
    fim
    apresentar(r->texto).
    parar.
fim
"""


SPECS = {
    'pappayalang82042': (
        'pappaya-lang',
        'Pappaya (.papx strict + .pap English: let/function/enum/match/if/for/split/parse_int/print) / CPython WASI',
        'https://github.com/Unified-Open-Intelligence/pappaya-lang',
        [
            (_PAPPAYA_CTRL_1, 'fail\npass\npass\n'),
            (_PAPPAYA_CTRL_2, 'Ann: merit\nDi: pass\nBo: fail\n'),
            (_PAPPAYA_CTRL_3, 'say:hi\nsilent\n120\n'),
        ],
        [
            'enum Reply { Spoken(String), Silent }\nfunction main() {\n    let r = Reply.Silent;\n    match r {\n        Reply.Silent => {}\n    }\n}\n',
            'function main(out_0: Stdout) {\n    print(out_0, to_string(10 / 0));\n}\n',
        ],
    ),
    'norma82042': (
        'Norma',
        'Norma dynamic language (var/$var$/point:/def/struct/arrays/in-place ops/if-elif-else/while/for/print) / CPython WASI',
        'https://github.com/JBrosDevelopment/Norma',
        [
            (_NORMA_CTRL_1, 'x=6 y=6\n'),
            (_NORMA_CTRL_2, 'sum=65 pa=9\n'),
            (_NORMA_CTRL_3, 'OK:11:4\n'),
        ],
        [
            'print $missing$\n',
            'if x > {\n    print "bad"\n',
        ],
    ),
    'cquiz82042': (
        'c-quiz-language',
        'c-quiz-language (Questionario/Grupo/Questao/Resposta/Tema/Dificuldade/:=/->/%/se-ouse-senao/para/apresentar) / CPython WASI',
        'https://github.com/immarianaas/c-quiz-language',
        [
            (_CQUIZ_CTRL_1, 'How old is Ariel?:50\n'),
            (_CQUIZ_CTRL_2, 'ok:32\n'),
            (_CQUIZ_CTRL_3, 'score=40\nB\n'),
        ],
        [
            'x as Inteiro\napresentar("hi").\n',
            'undeclared := 42.\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82042a.py', k], tests, ref)

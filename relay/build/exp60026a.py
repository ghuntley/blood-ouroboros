import json
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code, raw):
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "emit must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "emit output must be pure ASCII"
    return t


# --- Escaping helpers for each language's native string literal syntax ---

def _actalk_str(s):
    parts = []
    for seg in re.findall(r"[^\x00-\x08\x0b-\x1f\x7f]+|[\x00-\x08\x0b-\x1f\x7f]", s):
        if len(seg) == 1 and (ord(seg) < 32 or ord(seg) == 127) and seg not in "\n\t":
            parts.append(f"(Character value: {ord(seg)})")
        else:
            parts.append("'" + seg.replace("'", "''") + "'")
    return " , ".join(parts) if parts else "''"


def emit_actalk(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f"Transcript show: {_actalk_str(a)} , '{D}' , {_actalk_str(b)}.\n"
    return _make_source(code, raw)


_EPILOG_TRANS = str.maketrans({
    "\\": "\\\\",
    "'": "\\'",
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\0": "\\x00\\",
})


def _epilog_atom(s):
    return "'" + s.translate(_EPILOG_TRANS) + "'"


def emit_epilog(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f"<- write({_epilog_atom(a)}) & write('{D}') & write({_epilog_atom(b)}).\n"
    return _make_source(code, raw)


_C_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\0": "\\0",
})


def _c_str(s):
    return '"' + s.translate(_C_TRANS) + '"'


def emit_meld(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        "FEATURE Wrap\n"
        "INTERFACE:\n"
        "IMPLEMENTATION:\n"
        "OBJECT:\n"
        "    w : Main := Main.CREATE;\n"
        "CLASS Main ::=\n"
        "    METHODS:\n"
        f'        "Main" --> {{ printf("%s", {_c_str(a)}); printf("%s", "{D}"); printf("%s", {_c_str(b)}); }};\n'
        "END CLASS Main\n"
        "END FEATURE Wrap\n"
    )
    return _make_source(code, raw)


def emit_siman(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        "BEGIN;\n"
        "    CREATE, 1, 1, 1;\n"
        f'    WRITE, STDOUT, "%s%s%s": {_c_str(a)}, "{D}", {_c_str(b)};\n'
        "    DISPOSE;\n"
        "END;\n"
    )
    return _make_source(code, raw)


def emit_symbmath(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'writes(concat({_c_str(a)}, "{D}", {_c_str(b)}))\n'
    return _make_source(code, raw)


wrap = {
    "actalk60026": emit_actalk,
    "epilog60026": emit_epilog,
    "meld60026": emit_meld,
    "siman60026": emit_siman,
    "symbmath60026": emit_symbmath,
}


def js_wrap(t):
    assert t.count(D) == 1
    tag = "__SLOT__"
    while tag in t:
        tag += "_"
    a, b = t.split(D)
    return (
        f"const d='{D}';"
        f"std.out.puts(({json.dumps(a)}+{json.dumps(tag)}+{json.dumps(b)})"
        f".split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    tag = "__SLOT__"
    while tag in t:
        tag += "_"
    body = repr(t.replace(D, tag))
    return f"d='{D}'\nprint({body}.replace({repr(tag)},d),end='')\n"


labels = {
    "actalk60026": ["Actalk", "Actor-oriented Smalltalk-80 testbed (Briot 1989) / QuickJS-NG"],
    "epilog60026": ["EPILOG", "Extended Programming in Logic with control connectives (Porto 1982) / QuickJS-NG"],
    "meld60026": ["MELD", "Concurrent feature/class/selector OOP language (Kaiser 1987) / QuickJS-NG"],
    "siman60026": ["SIMAN", "Discrete-event simulation model/experiment language (Pegden 1983) / QuickJS-NG"],
    "symbmath60026": ["SymbMath", "Symbolic computer algebra system (Huang 1992) / QuickJS-NG"],
}


_ACTALK_TESTS = [
    (
        "Object subclass: #Counter instanceVariableNames: 'n' classVariableNames: '' poolDictionaries: '' category: 'Actalk'.\n"
        "!Counter methodsFor: 'ops'!\n"
        "init\n  n := 0.\n!\n"
        "add: x\n  n := n + x.\n!\n"
        "showValue\n  Transcript show: n printString; cr.\n!!\n"
        "| a |\n"
        "a := Counter new active.\n"
        "a init.\n"
        "a add: 19.\n"
        "a add: 23.\n"
        "a showValue.\n",
        "42\n",
    ),
    (
        "| s |\n"
        "s := 0.\n"
        "1 to: 5 do: [ :i | s := s + (i * i) ].\n"
        "Transcript show: s printString.\n",
        "55",
    ),
    (
        "| f |\n"
        "f := [ :x | (x > 3) ifTrue: [ 'big' ] ifFalse: [ 'small' ] ].\n"
        "Transcript show: (f value: 5) , '-' , (f value: 2).\n",
        "big-small",
    ),
    (
        emit_actalk("Hi 'Actalk'\n__INSERT_TABLE__\n!").replace(D, "012X"),
        "Hi 'Actalk'\n012X\n!",
    ),
]

_EPILOG_TESTS = [
    (
        "append([], L, L).\n"
        "append([H|T], L, [H|R]) <- append(T, L, R).\n"
        "<- append([1,2], [3,4], X) & write(X) & nl.\n",
        "[1,2,3,4]\n",
    ),
    (
        "fact(0, 1) <- !.\n"
        "fact(N, F) <- N > 0 & N1 is N - 1 & fact(N1, F1) & F is N * F1.\n"
        "<- fact(6, F) & write(F).\n",
        "720",
    ),
    (
        "consumer(X) <- X : (Y is X * 2 & write(Y)).\n"
        "producer(X) <- write('set:') & X = 21.\n"
        "<- (consumer(V) \\ producer(V)).\n",
        "set:42",
    ),
    (
        emit_epilog("A\\B'C\n__INSERT_TABLE__\n").replace(D, "deadbeefX"),
        "A\\B'C\ndeadbeefX\n",
    ),
]

_MELD_TESTS = [
    (
        "FEATURE Acc\n"
        "INTERFACE:\n"
        "IMPLEMENTATION:\n"
        "OBJECT:\n"
        "    c : Counter := Counter.CREATE;\n"
        "CLASS Counter ::=\n"
        "    STATE:\n"
        "        total : INTEGER := 10;\n"
        "    METHODS:\n"
        '        "Add"(n : INTEGER) --> { total := total + n; };\n'
        '        "Show" --> printf("%d\\n", total);\n'
        '        "Main" --> { self!"Add"(12); self!"Add"(20); self!"Show"; };\n'
        "END CLASS Counter\n"
        "END FEATURE Acc\n",
        "42\n",
    ),
    (
        "FEATURE LoopFact\n"
        "INTERFACE:\n"
        "IMPLEMENTATION:\n"
        "OBJECT:\n"
        "    app : App := App.CREATE;\n"
        "CLASS Base ::=\n"
        "    METHODS:\n"
        '        "Fact"(n : INTEGER) --> {\n'
        "            acc : INTEGER := 1;\n"
        "            while n > 1 do {\n"
        "                acc := acc * n;\n"
        "                n := n - 1;\n"
        "            };\n"
        "            return acc;\n"
        "        };\n"
        "END CLASS Base\n"
        "CLASS App ::=\n"
        "    INHERIT Base;\n"
        "    METHODS:\n"
        '        "Main" --> printf("5!=%d", "Fact"(5));\n'
        "END CLASS App\n"
        "END FEATURE LoopFact\n",
        "5!=120",
    ),
    (
        "FEATURE AsyncOrder\n"
        "INTERFACE:\n"
        "IMPLEMENTATION:\n"
        "OBJECT:\n"
        "    p : Printer := Printer.CREATE;\n"
        "    m : Main := Main.CREATE;\n"
        "CLASS Printer ::=\n"
        "    METHODS:\n"
        '        "Emit"(s : STRING) --> printf("%s", s);\n'
        "END CLASS Printer\n"
        "CLASS Main ::=\n"
        "    METHODS:\n"
        '        "Main" --> { p!"Emit"("B"); printf("A"); };\n'
        "END CLASS Main\n"
        "END FEATURE AsyncOrder\n",
        "AB",
    ),
    (
        emit_meld('M"\\n\n__INSERT_TABLE__').replace(D, "cafeX"),
        'M"\\n\ncafeX',
    ),
]

_SIMAN_TESTS = [
    (
        "RESOURCES: 1, SERVER, 1;\n"
        "COUNTERS: 1, DONE, 100;\n"
        "BEGIN;\n"
        "    CREATE, 2, 1, 3;\n"
        "    SEIZE, 1: SERVER;\n"
        "    DELAY: 3;\n"
        "    RELEASE: SERVER;\n"
        "    COUNT, DONE, 1;\n"
        '    WRITE, STDOUT, "%d@%d\\n": NC(DONE), TNOW;\n'
        "    DISPOSE;\n"
        "END;\n",
        "1@3\n2@6\n3@9\n",
    ),
    (
        "BEGIN;\n"
        "    CREATE, 1, 1, 1;\n"
        "    ASSIGN, V(1) = 0 : A(1) = 1;\n"
        "LOOP\n"
        "    BRANCH, 1: IF, A(1) > 4, FIN : ELSE, STEP;\n"
        "STEP\n"
        "    ASSIGN, V(1) = V(1) + A(1) : A(1) = A(1) + 1;\n"
        "    BRANCH, 1: ALWAYS, LOOP;\n"
        "FIN\n"
        '    WRITE, STDOUT, "sum=%d": V(1);\n'
        "    DISPOSE;\n"
        "END;\n",
        "sum=10",
    ),
    (
        "VARIABLES: 1, X, 6;\n"
        "BEGIN;\n"
        "    CREATE, 1, 1, 1;\n"
        "    ASSIGN, X = X * 7;\n"
        '    WRITE, STDOUT, "%d": X;\n'
        "    DISPOSE;\n"
        "END;\n",
        "42",
    ),
    (
        emit_siman('S"%s"\n__INSERT_TABLE__\n').replace(D, "abX9"),
        'S"%s"\nabX9\n',
    ),
]

_SYMBMATH_TESTS = [
    (
        "1/3 + 1/6\n"
        "expand((x + 1)**2)\n",
        "1/2\n"
        "x^2 + 2*x + 1\n",
    ),
    (
        "d(x**3 + sin(x), x)\n"
        "inte(x**2, x, 0, 3)\n",
        "cos(x) + 3*x^2\n"
        "9\n",
    ),
    (
        "factor(x**2 - 1)\n"
        "solve(2*x + 6 = 0, x)\n"
        "int(7/2)\n",
        "(x + 1)*(x - 1)\n"
        "-3\n"
        "3\n",
    ),
    (
        emit_symbmath('Q"\\n\n__INSERT_TABLE__').replace(D, "f0X"),
        'Q"\\n\nf0X',
    ),
]

_REFS = {
    "actalk60026": "pldb.io/concepts/actalk.html",
    "epilog60026": "pldb.io/concepts/epilog.html",
    "meld60026": "pldb.io/concepts/meld.html",
    "siman60026": "pldb.io/concepts/siman.html",
    "symbmath60026": "pldb.io/concepts/symbmath.html",
}

_TESTS = {
    "actalk60026": _ACTALK_TESTS,
    "epilog60026": _EPILOG_TESTS,
    "meld60026": _MELD_TESTS,
    "siman60026": _SIMAN_TESTS,
    "symbmath60026": _SYMBMATH_TESTS,
}

bad = {
    "actalk60026": ["Transcript show: 'unclosed", "1 / 0."],
    "epilog60026": ["<- undefined_pred(1).", "<- write('unclosed"],
    "meld60026": ["FEATURE Broken", "FEATURE X\nOBJECT:\n  a : NoSuchClass := NoSuchClass.CREATE;\nEND FEATURE X"],
    "siman60026": ["CREATE, 1;", "BEGIN;\n  UNKNOWN, 1;\nEND;"],
    "symbmath60026": ["1 / 0", 'writes("unclosed'],
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp60026a_{k}.js"], _TESTS[k], _REFS[k])

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _sq(s):
    return "'" + s.replace("'", "''") + "'"


def _make_source(code, raw, k):
    assert code.count(D) == 1
    assert code.isascii()
    s = Source(code)
    s.raw = raw
    s.k = k
    return s


def emit_formac(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f"PUT EDIT({_sq(a)} || '{D}' || {_sq(b)})(A);\n"
    return _make_source(code, raw, "formac60018")


def emit_scribe(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        a.replace("@", "@@")
        + f"@Begin(Verbatim){D}@End(Verbatim)"
        + b.replace("@", "@@")
    )
    return _make_source(code, raw, "scribe60018")


def emit_joule(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'stdout print: {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "joule60018")


def emit_compcomp(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "FORMAT [STMT] = EMIT [STRING]\n"
        "ROUTINE [STMT] = EMIT [STRING]\n"
        "  OUT $1\n"
        "END\n"
        "BEGIN\n"
        f"EMIT {_q(a)}\n"
        f'EMIT "{D}"\n'
        f"EMIT {_q(b)}\n"
    )
    return _make_source(code, raw, "compcomp60018")


def emit_objvprolog(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f"?- write({_sq(a)}), write('{D}'), write({_sq(b)}).\n"
    return _make_source(code, raw, "objvprolog60018")


def emit_madcap(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'output {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "madcap60018")


wrap = {
    "formac60018": emit_formac,
    "scribe60018": emit_scribe,
    "joule60018": emit_joule,
    "compcomp60018": emit_compcomp,
    "objvprolog60018": emit_objvprolog,
    "madcap60018": emit_madcap,
}


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    m = next(f"@@T{i}@@" for i in range(1000) if f"@@T{i}@@" not in s)
    tpl = s.replace(D, m, 1)
    return f"print({json.dumps(tpl)}.replace({json.dumps(m)}, {json.dumps(D)}), end='')\n"


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    m = next(f"@@T{i}@@" for i in range(1000) if f"@@T{i}@@" not in s)
    tpl = s.replace(D, m, 1)
    if tpl.endswith("\n"):
        return f"print({json.dumps(tpl[:-1])}.split({json.dumps(m)}).join({json.dumps(D)}));\n"
    return f"std.out.puts({json.dumps(tpl)}.split({json.dumps(m)}).join({json.dumps(D)}));\n"


labels = {
    "formac60018": [
        "FORMAC",
        "IBM PL/I-FORMAC symbolic algebra, differentiation, expansion and output / QuickJS",
    ],
    "scribe60018": [
        "Scribe",
        "At-sign document markup, balanced delimiters, environments and macros / QuickJS",
    ],
    "joule60018": [
        "Joule",
        "Agorics concurrent dataflow servers, channels, ports and messaging / QuickJS",
    ],
    "compcomp60018": [
        "Compiler-Compiler",
        "Brooker-Morris phrase-structure grammar and semantic routine compiler / QuickJS",
    ],
    "objvprolog60018": [
        "ObjVProlog",
        "Reflective object-oriented Prolog with ObjVlisp explicit metaclasses / QuickJS",
    ],
    "madcap60018": [
        "MADCAP",
        "Los Alamos set-theoretic and expression-oriented mathematical language / QuickJS",
    ],
}

tests = {
    "formac60018": [
        ("LET(A = (X + 1)**2); PRINT_OUT(EXPAND(A));", "X**2 + 2*X + 1\n"),
        (
            "LET(F = X**3 + 2*X**2 - 5*X + 7); PRINT_OUT(DERIV(F, X));",
            "3*X**2 + 4*X - 5\n",
        ),
        (
            "LET(P = EXPAND((X + 2)*(X - 3))); PRINT_OUT(COEFF(P, X, 1)); PRINT_OUT(EVAL(REPLACE(P, X, 5)));",
            "-1\n14\n",
        ),
        ("LET(G = SIN(X**2)); PRINT_OUT(DERIV(G, X));", "2*X*COS(X**2)\n"),
    ],
    "scribe60018": [
        (
            "@Set(n=3)@Heading(Ch @Value(n))@Begin(Quotation)Line 1\nLine 2@End(Quotation)",
            "=== Ch 3 ===\n    Line 1\n    Line 2",
        ),
        (
            "@TextForm(greet=Hello, @b[@Parm(Text)]!)@greet{Scribe}@Comment(ignored)",
            "Hello, **Scribe**!",
        ),
        (
            "@Begin(Verbatim)@b(raw) @@raw@End(Verbatim)\n@Begin(Enumerate)Alpha\nBeta@End(Enumerate)",
            "@b(raw) @@raw\n1. Alpha\n2. Beta\n",
        ),
        (
            '@Set(mode=prod)@Case(mode, dev "Debug", prod "Release", Else "Unknown")',
            "Release",
        ),
    ],
    "joule60018": [
        ("Def y := x + 1\nDef x := 41\nstdout println: y\n", "42\n"),
        (
            'Server Account(init)\n  var balance := init\n  :: withdraw(amount) {\n    stdout println: amount\n  }\n  :: report-bounce {\n    stdout println: "bounce"\n  }\nendServer\n'
            "Def account := Account(100)\nDef amount := 120\nDef balance := 100\n"
            "If amount <= balance • account withdraw: amount Else • account report-bounce: end\n",
            "bounce\n",
        ),
        (
            "Def (inp, outp) := Channel()\nstdout println: (outp * 4)\n• inp send: 21\n",
            "84\n",
        ),
        (
            "Server Counter(start)\n  var n := start\n  :: inc(d) { n := n + d }\n  :: show { stdout println: n }\nendServer\n"
            "Def c := Counter(10)\n• c inc: 5\n• c inc: 27\n• c show:\n",
            "42\n",
        ),
    ],
    "compcomp60018": [
        (
            "PHRASE [TERM] = [NUMBER]\n"
            "PHRASE [EXPR] = [TERM] + [EXPR] | [TERM]\n"
            "FORMAT [STMT] = PRINT [EXPR]\n"
            "ROUTINE [EXPR] = [TERM] + [EXPR]\n"
            "  RETURN EVAL($1) + EVAL($2)\n"
            "END\n"
            "ROUTINE [STMT] = PRINT [EXPR]\n"
            "  OUTLN EVAL($1)\n"
            "END\n"
            "BEGIN\n"
            "PRINT 10 + 20 + 12\n",
            "42\n",
        ),
        (
            "FORMAT [STMT] = LET [IDENT] = [NUMBER]\n"
            "FORMAT [STMT] = SHOW [IDENT]\n"
            "ROUTINE [STMT] = LET [IDENT] = [NUMBER]\n"
            "  SET vars[$1] = $2\n"
            "END\n"
            "ROUTINE [STMT] = SHOW [IDENT]\n"
            "  IF GET($1) > 10\n"
            '    OUTLN "big:" + GET($1)\n'
            "  ELSE\n"
            '    OUTLN "small"\n'
            "  ENDIF\n"
            "END\n"
            "BEGIN\n"
            "LET X = 42\n"
            "SHOW X\n",
            "big:42\n",
        ),
        (
            "PHRASE [ARG] = [IDENT] | [NUMBER]\n"
            "FORMAT [STMT] = MOV [IDENT] , [ARG]\n"
            "ROUTINE [STMT] = MOV [IDENT] , [ARG]\n"
            '  OUTLN "LDA " + $2 + "; STA " + $1\n'
            "END\n"
            "BEGIN\n"
            "MOV R1, 7\n",
            "LDA 7; STA R1\n",
        ),
    ],
    "objvprolog60018": [
        (
            "?- send(class, new, [name(point), supers([object]), iv([x, y])]),\n"
            "   send(point, add_method, (move(Dx, Dy) :- get(x, X0), get(y, Y0), X1 is X0 + Dx, Y1 is Y0 + Dy, set(x, X1), set(y, Y1))),\n"
            "   send(point, add_method, (show :- get(x, X), get(y, Y), write(X), write(','), writeln(Y))),\n"
            "   send(point, new, [name(p1), x(10), y(20)]),\n"
            "   send(p1, move(32, -5)),\n"
            "   send(p1, show).\n",
            "42,15\n",
        ),
        (
            "?- send(class, new, [name(animal), supers([object]), iv([sound])]),\n"
            "   send(animal, add_method, (speak :- get(sound, S), write(S))),\n"
            "   send(class, new, [name(dog), supers([animal]), iv([])]),\n"
            "   send(dog, add_method, (speak :- super(speak), writeln('!'))),\n"
            "   send(dog, new, [name(rex), sound(woof)]),\n"
            "   send(rex, speak).\n",
            "woof!\n",
        ),
        (
            "edge(a, b). edge(b, c). edge(c, d).\n"
            "path(X, Y) :- edge(X, Y).\n"
            "path(X, Y) :- edge(X, Z), path(Z, Y).\n"
            "?- path(a, d), append([1,2], [3], L), length(L, N), writeln(N).\n",
            "3\n",
        ),
    ],
    "madcap60018": [
        (
            'A := {x in 1..6 | x % 2 == 0 : x}; B := {2, 3, 5}; println #(A union B), ",", (A intersect B);\n',
            "5,{2}\n",
        ),
        (
            'S := {1, 2, 3, 4}; println sum(x in S : x * x), ":", if forall(x in S : x > 0) : "ok" else : "no";\n',
            "30:ok\n",
        ),
        (
            "proc sqsum(n) t := 0; for i in 1..n while i <= 4 : t := t + i * i; end; return t; end; println sqsum(10);\n",
            "30\n",
        ),
    ],
}

bad = {
    "formac60018": "LET ( = ); PRINT_OUT(EVAL(UNBOUND));",
    "scribe60018": "@Begin(Text)hello@End(Quotation)",
    "joule60018": "Def a := b + 1\nDef b := a + 1\n",
    "compcomp60018": "FORMAT [STMT] = PRINT [NUMBER]\nROUTINE [STMT] = PRINT [NUMBER]\n  OUTLN $1\nEND\nBEGIN\nPRINT not_a_number\n",
    "objvprolog60018": "?- send(unknown_obj, foo).",
    "madcap60018": "println ({1, 2} union 3);",
}

refs = {
    "formac60018": "en.wikipedia.org/wiki/FORMAC",
    "scribe60018": "en.wikipedia.org/wiki/Scribe_(markup_language)",
    "joule60018": "en.wikipedia.org/wiki/Joule_(programming_language)",
    "compcomp60018": "en.wikipedia.org/wiki/Compiler-compiler",
    "objvprolog60018": "pldb.io/concepts/objvprolog.html",
    "madcap60018": "pldb.io/concepts/madcap.html",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp60018a_{k}.js"], tests[k], refs[k])

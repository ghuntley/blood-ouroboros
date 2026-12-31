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


def _make_source(code, raw, k):
    assert code.count(D) == 1
    assert code.isascii()
    s = Source(code)
    s.raw = raw
    s.k = k
    return s


def emit_lotos(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "lotos69026")


def emit_triple(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'WRITE {_q(a)}, "{D}", {_q(b)}.\n'
    return _make_source(code, raw, "triple69026")


def emit_deltaprolog(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f':- write({_q(a)}), write("{D}"), write({_q(b)}).\n'
    return _make_source(code, raw, "deltaprolog69026")


def emit_skookumscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'print({_q(a)})\nprint("{D}")\nprint({_q(b)})\n'
    return _make_source(code, raw, "skookumscript69026")


wrap = {
    "lotos69026": emit_lotos,
    "triple69026": emit_triple,
    "deltaprolog69026": emit_deltaprolog,
    "skookumscript69026": emit_skookumscript,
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
    "lotos69026": [
        "LOTOS",
        "ISO 8807 Language of Temporal Ordering Specification (process algebra + ACT ONE ADTs) / QuickJS",
    ],
    "triple69026": [
        "TRIPLE",
        "Sintek-Decker F-logic/Horn RDF inference and named-model query language / QuickJS",
    ],
    "deltaprolog69026": [
        "Delta Prolog",
        "Distributed Logic Programming with parallel // goals and synchronous !/? events / QuickJS",
    ],
    "skookumscript69026": [
        "SkookumScript",
        "Agog Labs game coroutine scripting with sync/race/branch blocks and _wait ticks / QuickJS",
    ],
}

tests = {
    "lotos69026": [
        (
            "specification SyncDemo[ch, out] : exit\n"
            "behaviour\n"
            "  Sender[ch] |[ch]| Receiver[ch, out]\n"
            "where\n"
            "  process Sender[c] : exit := c !42 ; exit endproc\n"
            "  process Receiver[c, o] : exit := c ?v:nat ; o !v ; exit endproc\n"
            "endspec\n",
            "ch!42 -> out!42 -> EXIT\n",
        ),
        (
            "specification ChoiceEnable[a, b] : exit\n"
            "behaviour\n"
            "  ([1 = 2] -> a !9 ; exit [] [3 = 3] -> b !7 ; exit) >> (a !8 ; exit)\n"
            "endspec\n",
            "b!7 -> a!8 -> EXIT\n",
        ),
        (
            "specification AdtDemo[res] : exit\n"
            "type NatOps is NaturalNumber\n"
            "  sorts nat\n"
            "  opns\n"
            "    inc : nat -> nat\n"
            "  eqns\n"
            "    forall x : nat ofsort nat\n"
            "    inc(x) = x + 1;\n"
            "endtype\n"
            "behaviour\n"
            "  res !inc(41) ; exit\n"
            "endspec\n",
            "res!42 -> EXIT\n",
        ),
    ],
    "triple69026": [
        (
            "alice[role -> researcher, dept -> ai]@hr.\n"
            "ai[budget -> 500]@finance.\n"
            "FORALL P, D, B P[funded_by -> B]@summary <- P[dept -> D]@hr AND D[budget -> B]@finance.\n"
            "?- alice[funded_by -> X]@summary.\n",
            "X=500\n",
        ),
        (
            "a[sub -> b]@ont.\n"
            "b[sub -> c]@ont.\n"
            "FORALL X, Y, Z X[sub -> Z]@ont <- X[sub -> Y]@ont AND Y[sub -> Z]@ont.\n"
            "?- a[sub -> T]@ont.\n",
            "T=b\nT=c\n",
        ),
        (
            "p1[status -> active]@nodes.\n"
            "p2[status -> retired]@nodes.\n"
            "FORALL N N[ok -> yes]@live <- N[status -> active]@nodes AND NOT N[status -> retired]@nodes.\n"
            "?- p2[ok -> R]@live.\n",
            "NONE\n",
        ),
    ],
    "deltaprolog69026": [
        (
            "sender(N) :- chan ! N.\n"
            "receiver(R) :- chan ? R, write(R), nl.\n"
            ":- sender(42) // receiver(X).\n",
            "42\n",
        ),
        (
            "prod(0) :- ch ! done.\n"
            "prod(N) :- N > 0, ch ! N, N1 is N - 1, prod(N1).\n"
            "cons(Acc) :- ch ? M, cons_step(M, Acc).\n"
            "cons_step(done, Acc) :- write(Acc), nl.\n"
            "cons_step(N, Acc) :- N \\= done, Acc1 is Acc + N, cons(Acc1).\n"
            ":- prod(5) // cons(0).\n",
            "15\n",
        ),
        (
            "pair(A, B) :- sync_ev ! A, res_ev ? B.\n"
            "responder :- sync_ev ? V, V2 is V * 3, res_ev ! V2.\n"
            ":- (pair(7, Out), write(Out), nl) // responder.\n",
            "21\n",
        ),
    ],
    "skookumscript69026": [
        (
            "!a: 0\n"
            "!b: 0\n"
            "sync [\n"
            "  [_wait(2) a := 15]\n"
            "  [_wait(1) b := 27]\n"
            "]\n"
            "println(a + b)\n",
            "42\n",
        ),
        (
            "!winner: \"none\"\n"
            "race [\n"
            '  [_wait(4) winner := "slow"]\n'
            '  [_wait(1) winner := "fast"]\n'
            "]\n"
            "println(winner)\n",
            "fast\n",
        ),
        (
            "!i: 1\n"
            "!sum: 0\n"
            "loop [\n"
            "  if i > 5 [exit]\n"
            "  sum := sum + i * i\n"
            "  i := i + 1\n"
            "]\n"
            "println(sum)\n",
            "55\n",
        ),
    ],
}

bad = {
    "lotos69026": (
        "specification Deadlock[a, b] : exit\n"
        "behaviour\n"
        "  (a !1 ; exit) || (b !2 ; exit)\n"
        "endspec\n"
    ),
    "triple69026": "bad_fact[x -> ].\n",
    "deltaprolog69026": ":- solo_ch ! 99.\n",
    "skookumscript69026": "println(undefined_sk_var)\n",
}

refs = {
    "lotos69026": "pldb.io/concepts/lotos.html",
    "triple69026": "pldb.io/concepts/triple.html",
    "deltaprolog69026": "pldb.io/concepts/delta-prolog.html",
    "skookumscript69026": "rosettacode.org/wiki/Category:SkookumScript",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp69026a_{k}.js"], tests[k], refs[k])

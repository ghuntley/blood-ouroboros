"""Module contract for exp620 lane 22: RPG III, ProTalk, LCC, SASL+LV, Raddle, REL, Port Language, PC."""

import json
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code: str, raw: str) -> Source:
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "must be pure ASCII"
    return t


_C_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
})


def _c_str(s: str) -> str:
    return '"' + s.translate(_C_TRANS) + '"'


def _sq_str(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


# --- 1. RPG III ---
def emit_rpgiii(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []

    def emit_text(s: str):
        parts = s.split("\n")
        for idx, part in enumerate(parts):
            if part:
                lines.append(f"     C                     DSPLY     {_sq_str(part)}")
            if idx < len(parts) - 1:
                lines.append("     C                     EXCEPT    NEWLN")

    emit_text(left)
    lines.append(f"     C                     DSPLY     '{D}'")
    emit_text(right)
    lines.append("     C                     RETRN")
    lines.append("     O        E  1             NEWLN")
    return _make_source("\n".join(lines) + "\n", raw)


# --- 2. ProTalk ---
def emit_protalk(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f":- write({_sq_str(left)}),\n"
        f"   write('{D}'),\n"
        f"   write({_sq_str(right)}).\n"
    )
    return _make_source(code, raw)


# --- 3. LCC ---
def emit_lcc(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "BEGIN\n"
        f"  TYPE {_c_str(left)};\n"
        f'  TYPE "{D}";\n'
        f"  TYPE {_c_str(right)};\n"
        "END\n"
    )
    return _make_source(code, raw)


# --- 4. SASL+LV ---
def emit_sasllv(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'{_c_str(left)} ++ "{D}" ++ {_c_str(right)}\n'
    return _make_source(code, raw)


# --- 5. Raddle ---
def emit_raddle(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "team Emitter {\n"
        "  role A { int done = 0; }\n"
        "  interaction Emit(A) when A.done == 0 {\n"
        f"    write({_c_str(left)});\n"
        f'    write("{D}");\n'
        f"    write({_c_str(right)});\n"
        "    A.done = 1;\n"
        "  }\n"
        "}\n"
    )
    return _make_source(code, raw)


# --- 6. REL ---
def emit_rel(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f"output {_c_str(left)};\n"
        f'output "{D}";\n'
        f"output {_c_str(right)};\n"
    )
    return _make_source(code, raw)


# --- 7. Port Language ---
def emit_portlang(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "seq {\n"
        f"  write({_c_str(left)});\n"
        f'  write("{D}");\n'
        f"  write({_c_str(right)});\n"
        "}\n"
    )
    return _make_source(code, raw)


# --- 8. PC (Parallel C) ---
def emit_pc(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "int main() {\n"
        f"  printf({_c_str(left)});\n"
        f'  printf("{D}");\n'
        f"  printf({_c_str(right)});\n"
        "  return 0;\n"
        "}\n"
    )
    return _make_source(code, raw)


def _make_sq_wrappers(tag: str, newline_split: bool = False):
    def js_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        if newline_split:
            return (
                f"const d={json.dumps(D)}.split(\"'\").join(\"''\")"
                ".split(\"\\n\").join(\"'\\n     C                     EXCEPT    NEWLN\\n     C                     DSPLY     '\");"
                f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
            )
        return (
            f"const d={json.dumps(D)}.split(\"'\").join(\"''\");"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
        )

    def py_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        if newline_split:
            return (
                f"d = ({json.dumps(D)}.replace(\"'\", \"''\")"
                ".replace(\"\\n\", \"'\\n     C                     EXCEPT    NEWLN\\n     C                     DSPLY     '\"))\n"
                f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
            )
        return (
            f"d = {json.dumps(D)}.replace(\"'\", \"''\")\n"
            f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
        )

    return js_w, py_w


def _make_dq_wrappers(tag: str):
    def js_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        return (
            f"const d={json.dumps(D)}"
            ".split('\\\\').join('\\\\\\\\')"
            ".split('\"').join('\\\\\"')"
            ".split('\\n').join('\\\\n')"
            ".split('\\r').join('\\\\r')"
            ".split('\\t').join('\\\\t');"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
        )

    def py_w(t: str) -> str:
        assert t.count(D) == 1
        slot = f"@@{tag}_SLOT@@"
        while slot in t:
            slot = "@" + slot + "@"
        body = t.replace(D, slot)
        return (
            f"d = ({json.dumps(D)}.replace('\\\\', '\\\\\\\\')"
            ".replace('\"', '\\\\\"')"
            ".replace('\\n', '\\\\n')"
            ".replace('\\r', '\\\\r')"
            ".replace('\\t', '\\\\t'))\n"
            f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
        )

    return js_w, py_w


_rpg_js, _rpg_py = _make_sq_wrappers("RPGIII", newline_split=True)
_pro_js, _pro_py = _make_sq_wrappers("PROTALK", newline_split=False)
_lcc_js, _lcc_py = _make_dq_wrappers("LCC")
_sasl_js, _sasl_py = _make_dq_wrappers("SASLLV")
_rad_js, _rad_py = _make_dq_wrappers("RADDLE")
_rel_js, _rel_py = _make_dq_wrappers("REL")
_port_js, _port_py = _make_dq_wrappers("PORT")
_pc_js, _pc_py = _make_dq_wrappers("PC")


def js_wrap(t: str, k: str = None) -> str:
    if k is None:
        # Infer from signature in t
        if "     C" in t:
            return _rpg_js(t)
        if ":- write(" in t:
            return _pro_js(t)
        if "BEGIN\n  TYPE" in t:
            return _lcc_js(t)
        if "team Emitter" in t:
            return _rad_js(t)
        if "output " in t:
            return _rel_js(t)
        if "seq {\n  write(" in t:
            return _port_js(t)
        if "int main() {\n  printf(" in t:
            return _pc_js(t)
        return _sasl_js(t)
    return {
        "rpgiii62022": _rpg_js,
        "protalk62022": _pro_js,
        "lcc62022": _lcc_js,
        "sasllv62022": _sasl_js,
        "raddle62022": _rad_js,
        "rel62022": _rel_js,
        "portlang62022": _port_js,
        "pc62022": _pc_js,
    }[k](t)


def py_wrap(t: str, k: str = None) -> str:
    if k is None:
        if "     C" in t:
            return _rpg_py(t)
        if ":- write(" in t:
            return _pro_py(t)
        if "BEGIN\n  TYPE" in t:
            return _lcc_py(t)
        if "team Emitter" in t:
            return _rad_py(t)
        if "output " in t:
            return _rel_py(t)
        if "seq {\n  write(" in t:
            return _port_py(t)
        if "int main() {\n  printf(" in t:
            return _pc_py(t)
        return _sasl_py(t)
    return {
        "rpgiii62022": _rpg_py,
        "protalk62022": _pro_py,
        "lcc62022": _lcc_py,
        "sasllv62022": _sasl_py,
        "raddle62022": _rad_py,
        "rel62022": _rel_py,
        "portlang62022": _port_py,
        "pc62022": _pc_py,
    }[k](t)


labels = {
    "rpgiii62022": ["RPG III", "IBM System/38 fixed-format C/O-spec structured business language / QuickJS"],
    "protalk62022": ["ProTalk", "Quintus Prolog object-oriented extension with create/>>, <<, <- / QuickJS"],
    "lcc62022": ["LCC", "CMU Language for Conversational Computing (JOSS + ALGOL-60 blocks) / QuickJS"],
    "sasllv62022": ["SASL+LV", "Utah equational SASL functional language with logical variables / QuickJS"],
    "raddle62022": ["Raddle", "MCC distributed language with teams, roles, and N-party interactions / QuickJS"],
    "rel62022": ["REL", "Caltech Rapidly Extensible Language with extensible relations & queries / QuickJS"],
    "portlang62022": ["Port Language", "Kerridge Communicating Parallel Processes with first-class ports & alt / QuickJS"],
    "pc62022": ["PC", "Univ of Houston Parallel C with SPMD parallel blocks, shared & barriers / QuickJS"],
}

wrap = {
    "rpgiii62022": emit_rpgiii,
    "protalk62022": emit_protalk,
    "lcc62022": emit_lcc,
    "sasllv62022": emit_sasllv,
    "raddle62022": emit_raddle,
    "rel62022": emit_rel,
    "portlang62022": emit_portlang,
    "pc62022": emit_pc,
}

refs = {
    "rpgiii62022": "pldb.io/concepts/rpg-iii.html",
    "protalk62022": "foldoc.org/ProTalk",
    "lcc62022": "dl.acm.org/doi/10.1145/2402536.2402558",
    "sasllv62022": "cs.utah.edu/techreports/1987/UUCS-87-027",
    "raddle62022": "dl.acm.org/doi/10.5555/25655.25659",
    "rel62022": "pldb.io/concepts/rel.html",
    "portlang62022": "onlinelibrary.wiley.com/doi/10.1002/spe.4380160106",
    "pc62022": "github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L7358",
}

tests = {
    "rpgiii62022": [
        (
            "     C                     EXSR      INITSR\n"
            "     C           RCDTYP    IFEQ      'A'\n"
            "     C           MSGFLD    DSPLY\n"
            "     C                     ELSE\n"
            "     C                     EXSR      PROCSR\n"
            "     C                     END\n"
            "     C                     RETRN\n"
            "     C           INITSR    BEGSR\n"
            "     C                     MOVE      'B'       RCDTYP\n"
            "     C                     MOVE      *BLANKS   MSGFLD\n"
            "     C                     ENDSR\n"
            "     C           PROCSR    BEGSR\n"
            "     C                     MOVE      'ACTIVE'  MSGFLD\n"
            "     C           MSGFLD    DSPLY\n"
            "     C                     ENDSR\n",
            "ACTIVE",
        ),
        (
            "     C                     Z-ADD     0         SUM\n"
            "     C                     Z-ADD     1         I\n"
            "     C           I         DOWLE     5\n"
            "     C           SUM       ADD       I         SUM\n"
            "     C                     ADD       1         I\n"
            "     C                     ENDDO\n"
            "     C           SUM       DSPLY\n"
            "     C                     RETRN\n",
            "15",
        ),
        (
            "     C                     MOVE      'IBM-'    HDR\n"
            "     C           HDR       CAT       'S38':0   OUT\n"
            "     C           OUT       DSPLY\n"
            "     C                     RETRN\n",
            "IBM-S38",
        ),
    ],
    "protalk62022": [
        (
            ":- class(point, none, [x(0), y(0)]).\n"
            ":- method(point, sum(S), (Self >> x(X), Self >> y(Y), S is X + Y)).\n"
            ":- create(point, P),\n"
            "   P << x(12),\n"
            "   P << y(30),\n"
            "   P <- sum(Total),\n"
            "   write('sum='), write(Total), nl.\n",
            "sum=42\n",
        ),
        (
            "parent(alice, bob).\n"
            "parent(bob, carol).\n"
            "ancestor(X, Y) :- parent(X, Y).\n"
            "ancestor(X, Z) :- parent(X, Y), ancestor(Y, Z).\n"
            ":- ancestor(alice, Who), Who \\= bob, write(Who).\n",
            "carol",
        ),
        (
            "fact(0, 1).\n"
            "fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n"
            ":- fact(6, R), write(R).\n",
            "720",
        ),
    ],
    "lcc62022": [
        (
            "BEGIN\n"
            "  INTEGER x := 10, sum := 0;\n"
            "  POINTER p := @x;\n"
            "  SET ^p := 25;\n"
            "  FOR i := 1 STEP 1 UNTIL 4 DO sum := sum + i;\n"
            '  TYPE "x=", x, " sum=", sum, LINE;\n'
            "END\n",
            "x=25 sum=10\n",
        ),
        (
            "1.10 SET acc = acc + k;\n"
            "1.20 SET k = k + 1;\n"
            "LET acc = 0;\n"
            "LET k = 1;\n"
            "FOR j = 1(1)5: DO PART 1;\n"
            'TYPE "acc=", acc;\n',
            "acc=15",
        ),
        (
            "BEGIN\n"
            "  PROCEDURE fact(n)\n"
            "  BEGIN\n"
            "    IF n <= 1 THEN RETURN 1 ELSE RETURN n * fact(n - 1);\n"
            "  END;\n"
            "  TYPE fact(5);\n"
            "END\n",
            "120",
        ),
    ],
    "sasllv62022": [
        (
            "fact 0 = 1;\n"
            "fact n = n * fact (n - 1);\n"
            ' "5!=" ++ (IF (fact 5) == 120 THEN "120" ELSE "bad")\n',
            "5!=120",
        ),
        (
            "append [] ys = ys;\n"
            "append (x:xs) ys = x : append xs ys;\n"
            "sum [] = 0;\n"
            "sum (x:xs) = x + sum xs;\n"
            "sum (append [1, 2] [3, 4])\n",
            "10",
        ),
        (
            "SOLVE (?x + ?y) (?x = 19, [1, ?y] = [1, 23])\n",
            "42",
        ),
    ],
    "raddle62022": [
        (
            "team Pipeline {\n"
            "  role Client { int req = 3; int ack = 0; }\n"
            "  role Server { int val = 0; }\n"
            "  role Logger { int count = 0; }\n"
            "  interaction Transfer(Client, Server, Logger) when Client.req > 0 {\n"
            "    provides Client: Client.req * 10;\n"
            "    accepts Server: val;\n"
            "    Logger.count = Logger.count + 1;\n"
            "    Client.req = Client.req - 1;\n"
            '    write(Server.val, " ");\n'
            "  }\n"
            "  interaction Done(Client, Logger) when Client.req == 0 && Logger.count > 0 {\n"
            '    write("n=", Logger.count);\n'
            "    Logger.count = 0;\n"
            "  }\n"
            "}\n",
            "30 20 10 n=3",
        ),
        (
            "team PingPong {\n"
            "  role A { int turn = 1; int score = 0; }\n"
            "  role B { int turn = 0; int rounds = 2; }\n"
            "  interaction Hit(A, B) when A.turn == 1 && B.rounds > 0 {\n"
            "    A.score = A.score + 5;\n"
            "    A.turn = 0;\n"
            "    B.turn = 1;\n"
            "  }\n"
            "  interaction Return(A, B) when B.turn == 1 && B.rounds > 0 {\n"
            "    B.rounds = B.rounds - 1;\n"
            "    B.turn = 0;\n"
            "    A.turn = 1;\n"
            "    if (B.rounds == 0) { write(\"score=\", A.score); }\n"
            "  }\n"
            "}\n",
            "score=10",
        ),
        (
            "team Consensus {\n"
            "  role N1 { int vote = 7; int ok = 0; }\n"
            "  role N2 { int vote = 7; int ok = 0; }\n"
            "  role N3 { int agreed = 0; }\n"
            "  interaction Agree(N1, N2, N3) when N1.vote == N2.vote && N1.ok == 0 {\n"
            "    provides N1: N1.vote;\n"
            "    accepts N3: agreed;\n"
            "    N1.ok = 1;\n"
            "    N2.ok = 1;\n"
            '    write("agreed:", N3.agreed);\n'
            "  }\n"
            "}\n",
            "agreed:7",
        ),
    ],
    "rel62022": [
        (
            'assert location of John = "Pasadena";\n'
            "output John's location, \":\", location of John;\n",
            "Pasadena:Pasadena",
        ),
        (
            "define class cities = Pasadena, Glendale, Burbank;\n"
            "assert population of Pasadena = 11366;\n"
            "assert population of Glendale = 3205;\n"
            "assert population of Burbank = 6689;\n"
            'output sum of population of cities, "/", count of population of cities;\n',
            "21260/3",
        ),
        (
            'define syntax "where is $x" => "location of $x";\n'
            'assert location of Alice = "Caltech";\n'
            "assert event John arrive at 1968;\n"
            'output where is Alice, ":", John arrived before 1970;\n',
            "Caltech:yes",
        ),
    ],
    "portlang62022": [
        (
            "process Producer(out) {\n"
            "  int i = 1;\n"
            "  while (i <= 4) { send(out, i * i); i = i + 1; }\n"
            "  send(out, 0);\n"
            "}\n"
            "process Consumer(inp) {\n"
            "  int sum = 0;\n"
            "  int v = 1;\n"
            "  while (v != 0) {\n"
            "    recv(inp, v);\n"
            "    sum = sum + v;\n"
            "  }\n"
            '  write("sum=", sum);\n'
            "}\n"
            "port ch;\n"
            "par { Producer(ch); Consumer(ch); }\n",
            "sum=30",
        ),
        (
            "port p1, p2;\n"
            "int x = 0;\n"
            "par {\n"
            "  seq { send(p2, 42); }\n"
            "  alt {\n"
            '    when(p1, x) { write("p1:", x); }\n'
            '    when(p2, x) { write("p2:", x); }\n'
            "  }\n"
            "}\n",
            "p2:42",
        ),
        (
            "port c;\n"
            "int a, b;\n"
            "par {\n"
            "  seq { send(c, 10); send(c, 20); }\n"
            '  seq { recv(c, a); recv(c, b); write(a + b); }\n'
            "}\n",
            "30",
        ),
    ],
    "pc62022": [
        (
            "shared int buf[4];\n"
            "int main() {\n"
            "  parallel (4) {\n"
            "    buf[pid] = (pid + 1) * 10;\n"
            "    barrier;\n"
            "    if (pid == 0) {\n"
            "      int sum = buf[0] + buf[1] + buf[2] + buf[3];\n"
            '      printf("n=%d sum=%d", nprocs, sum);\n'
            "    }\n"
            "  }\n"
            "  return 0;\n"
            "}\n",
            "n=4 sum=100",
        ),
        (
            "shared int acc = 0;\n"
            "int main() {\n"
            "  int i;\n"
            "  forall (i = 1; i <= 5; i++) {\n"
            "    acc += i * i;\n"
            "  }\n"
            '  printf("acc=%d", acc);\n'
            "  return 0;\n"
            "}\n",
            "acc=55",
        ),
        (
            "int fact(int n) {\n"
            "  if (n <= 1) return 1;\n"
            "  return n * fact(n - 1);\n"
            "}\n"
            "int main() {\n"
            '  printf("%d", fact(6));\n'
            "  return 0;\n"
            "}\n",
            "720",
        ),
    ],
}

bad = {
    "rpgiii62022": [
        "     C                     BADOP     X\n",
        "     C           1         IFEQ      1\n",
        "     C                     EXSR      NOSUCH\n",
        "     C           10        DIV       0         R\n",
    ],
    "protalk62022": [
        ":- undefined_pred(1).\n",
        ":- create(missing_class, X).\n",
        ":- X is 5 // 0.\n",
        ":- write('unterminated).\n",
    ],
    "lcc62022": [
        "BEGIN TYPE missing_var; END",
        "BEGIN INTEGER x := 1 / 0; END",
        "BEGIN TYPE 1;",
        "DO PART 99;",
    ],
    "sasllv62022": [
        "f x = unknown_id x;\nf 1\n",
        "1 / 0\n",
        "SOLVE ?x (?x = 1, ?x = 2)\n",
        '"unterminated',
    ],
    "raddle62022": [
        "team T { role A { int x = 1; } interaction Bad(Missing) { A.x = 2; } }",
        "team T { role A { int x = 1; } interaction Loop(A) when A.x == 1 { A.x = 1; } }",
        "team T { role A { int x = 1 / 0; } }",
        "team Unclosed {",
    ],
    "rel62022": [
        "output missing of entity;",
        "assert bad syntax;",
        'output "unterminated;',
        "unknown_cmd x;",
    ],
    "portlang62022": [
        "port c; int x; par { recv(c, x); }",
        "int x; write(missing_var);",
        "port c; int x = 5 / 0;",
        "par { write(1);",
    ],
    "pc62022": [
        "int main() { return missing; }",
        "int main() { int x = 1 / 0; return x; }",
        "int main() { parallel (0) { printf(\"x\"); } return 0; }",
        "int main() {",
    ],
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp62022a_{k}.js"], tests[k], refs[k])

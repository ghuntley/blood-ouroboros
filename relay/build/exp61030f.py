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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(f'main :- writes({_q(left)}), writes("{D}"), writes({_q(right)}).\n:- main.\n')
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "fghc61030": [
        "FGHC",
        "Ueda Flat Guarded Horn Clauses concurrent logic programming with guard commitment and suspension / CPython WASI",
    ]
}

wrap = {"fghc61030": emit}

tests = [
    (
        "filter_pos([], Out) :- true | Out = [].\n"
        "filter_pos([X|Xs], Out) :- X > 0 | Out = [X|Rest], filter_pos(Xs, Rest).\n"
        "filter_pos([X|Xs], Out) :- X =< 0 | filter_pos(Xs, Out).\n"
        "sum([], Acc, R) :- true | R = Acc.\n"
        "sum([X|Xs], Acc, R) :- true | Acc1 is Acc + X, sum(Xs, Acc1, R).\n"
        ":- filter_pos([-2, 10, 0, 32], Pos), sum(Pos, 0, Ans), write(Ans).\n",
        "42",
    ),
    (
        "consumer(X) :- X > 5 | write(X).\n"
        "producer(Y) :- true | Y = 99.\n"
        ":- consumer(V), producer(V).\n",
        "99",
    ),
    (
        "gen(0, Out) :- true | Out = [].\n"
        "gen(N, Out) :- N > 0 | N1 is N - 1, Out = [N|Rest], gen(N1, Rest).\n"
        ":- gen(3, L), write(L).\n",
        "[3,2,1]",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "fghc61030": [
        "wait_forever(X) :- X > 0 | write(X).\n:- wait_forever(U).\n",
        "p(1) :- true | write(1).\n:- p(2).\n",
        ":- write(\"unclosed).\n",
    ]
}

ref = "en.wikipedia.org/wiki/Guarded_Horn_Clauses"


def register(reg):
    reg("fghc61030", "python", ["-B", "/tools/exp61030f.py", "fghc61030"], tests, ref)

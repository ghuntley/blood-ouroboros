import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s: str) -> str:
    out = []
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
    return "".join(out)


def _make_emit(prefix: str, suffix: str):
    def emit_fn(raw: str) -> Source:
        if not raw.isascii():
            raise ValueError("raw must be ASCII")
        if raw.count(D) != 1:
            raise ValueError("raw must contain __INSERT_TABLE__ exactly once")
        left, right = raw.split(D)
        prog = prefix + _esc_c(left) + D + _esc_c(right) + suffix
        src = Source(prog)
        src.raw = raw
        return src

    return emit_fn


def _find_mark(s: str) -> str:
    for i in range(1000):
        m = f"@@M{i}@@"
        if m not in s:
            return m
    raise RuntimeError("no marker found")


def py_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"print(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".replace({json.dumps(mark)}, {json.dumps(D)}), end='')\n"
    )


def js_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"std.out.puts(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".split({json.dumps(mark)}).join({json.dumps(D)}));\n"
    )


SPECS = {
    "slamii63013": (
        "SLAM II",
        "Pritsker discrete-event/network simulation (GEN/NETWORK/CREATE/ACT/ASSIGN/WRITE) / CPython WASI",
        "pldb.io/concepts/slam-ii.html",
        _make_emit('GEN, R, M, 2026, 1;\nNETWORK;\n  CREATE, 1, 0, , 1;\n  WRITE, "', '";\n  TERMINATE, 1;\nENDNETWORK;\nFIN;\n'),
        [
            (
                "GEN, Pritsker, QueueModel, 2026, 1;\n"
                "INITIALIZE, 0, 100;\n"
                "NETWORK;\n"
                "  CREATE, 5, 0, 1, 3;\n"
                "  QUEUE(1);\n"
                "  ACT(1)/1, 4;\n"
                "  ASSIGN, XX(1)=XX(1)+1;\n"
                "  GOON, 1;\n"
                "  ACT, 0, , XX(1).EQ.3, OUT;\n"
                "  TERMINATE;\n"
                'OUT WRITE, "N=", XX(1), " T=", TNOW;\n'
                "  TERMINATE, 1;\n"
                "ENDNETWORK;\nFIN;\n",
                "N=3 T=14.0",
            ),
            (
                "GEN, A, B, 2026, 1;\n"
                "NETWORK;\n"
                "  CREATE, 1, 0, , 1;\n"
                "  ASSIGN, ATRIB(1)=6, ATRIB(2)=7;\n"
                "  WRITE, ATRIB(1)*ATRIB(2);\n"
                "  TERMINATE, 1;\n"
                "ENDNETWORK;\nFIN;\n",
                "42",
            ),
            (
                "GEN, A, B, 2026, 1;\n"
                "NETWORK;\n"
                "  CREATE, 2, 1, 1, 2;\n"
                "  ASSIGN, XX(2)=XX(2)+ATRIB(1);\n"
                "  ACT, 0, , TNOW.EQ.3, DONE;\n"
                "  TERMINATE;\n"
                "DONE WRITE, XX(2);\n"
                "  TERMINATE, 1;\n"
                "ENDNETWORK;\nFIN;\n",
                "4",
            ),
            (
                _make_emit('GEN, R, M, 2026, 1;\nNETWORK;\n  CREATE, 1, 0, , 1;\n  WRITE, "', '";\n  TERMINATE, 1;\nENDNETWORK;\nFIN;\n')(
                    "SLAM\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "ab12X"),
                "SLAM\nab12X\nOK\n",
            ),
        ],
        [
            "NETWORK;\nCREATE,1,0,,1;\nTERMINATE,1;\nENDNETWORK;\nFIN;",
            "GEN,A,B,2026,1;\nNETWORK;\nCREATE,1,0,,1;\nACT,0,,1,NO_SUCH;\nENDNETWORK;\nFIN;",
            "GEN,A,B,2026,1;\nNETWORK;\nCREATE,1,0,,1;\nASSIGN,XX(1)=1/0;\nENDNETWORK;\nFIN;",
            "GEN,A,B,2026,1;\nNETWORK;\nCREATE,1;\nENDNETWORK;",
        ],
    ),
    "starmod63013": (
        "StarMOD",
        "Distributed Modula with PROCESSOR MODULE, PORT, PROCESS BODY and := / CPython WASI",
        "doi.org/10.1109/TSE.1980.234548",
        _make_emit('MODULE Relay;\nBEGIN\n  WRITESTRING("', '");\nEND Relay.\n'),
        [
            (
                "MODULE Demo;\n"
                "  PROCESSOR MODULE Node1;\n"
                "    VAR acc: INTEGER;\n"
                "    PORT SumPort(n: INTEGER): INTEGER;\n"
                "    BEGIN\n"
                "      RETURN n * (n + 1) DIV 2;\n"
                "    END SumPort;\n"
                "    PROCESS BODY Worker;\n"
                "    BEGIN\n"
                "      acc := SumPort(6);\n"
                "      WRITEINT(acc * 2);\n"
                "    END Worker;\n"
                "  END Node1;\n"
                "END Demo.\n",
                "42",
            ),
            (
                "MODULE LoopTest;\n"
                "  VAR i, s: INTEGER;\n"
                "BEGIN\n"
                "  s := 0;\n"
                "  FOR i := 1 TO 5 DO\n"
                "    s := s + i;\n"
                "  END;\n"
                "  IF s > 10 THEN WRITESTRING(\"OK:\"); WRITEINT(s); END;\n"
                "END LoopTest.\n",
                "OK:15",
            ),
            (
                "MODULE LoopExit;\n"
                "  VAR x: INTEGER;\n"
                "BEGIN\n"
                "  x := 1;\n"
                "  LOOP\n"
                "    x := x * 2;\n"
                "    IF x >= 16 THEN EXIT; END;\n"
                "  END;\n"
                "  WRITEINT(x);\n"
                "END LoopExit.\n",
                "16",
            ),
            (
                _make_emit('MODULE Relay;\nBEGIN\n  WRITESTRING("', '");\nEND Relay.\n')(
                    "SMOD\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "face90X"),
                "SMOD\nface90X\nOK\n",
            ),
        ],
        [
            "MODULE Bad; BEGIN x := 1; END Bad.",
            "MODULE Bad; BEGIN WRITEINT(1 DIV 0); END Bad.",
            "MODULE Bad; BEGIN END WrongName.",
            'MODULE Bad; BEGIN WRITESTRING("unclosed); END Bad.',
        ],
    ),
    "use63013": (
        "USE",
        "UML Specification Environment with class invariants, pre/post OCL contracts and SOIL / CPython WASI",
        "github.com/useocl/use",
        _make_emit("model Relay\nend\n!write(\"", "\")\n"),
        [
            (
                "model Bank\n"
                "class Account\n"
                "attributes\n"
                "  balance : Integer\n"
                "operations\n"
                "  deposit(amt : Integer)\n"
                "    pre posAmt: amt > 0\n"
                "    post added: self.balance = self.balance@pre + amt\n"
                "constraints\n"
                "  inv nonNeg: self.balance >= 0\n"
                "end\n"
                "end\n"
                "!create a : Account\n"
                "!set a.balance := 10\n"
                "!openter a deposit(32)\n"
                "!set a.balance := 42\n"
                "!opexit\n"
                "?a.balance\n",
                "42",
            ),
            (
                "model Org\n"
                "class Item\n"
                "attributes\n"
                "  cost : Integer\n"
                "end\n"
                "end\n"
                "!create i1 : Item\n"
                "!set i1.cost := 15\n"
                "!create i2 : Item\n"
                "!set i2.cost := 25\n"
                "!create i3 : Item\n"
                "!set i3.cost := 5\n"
                "?Item.allInstances()->select(x | x.cost >= 10)->size()\n",
                "2",
            ),
            (
                "model Checks\n"
                "class Box\n"
                "attributes\n"
                "  w : Integer\n"
                "constraints\n"
                "  inv pos: self.w > 0\n"
                "end\n"
                "end\n"
                "!create b1 : Box\n"
                "!set b1.w := 7\n"
                "!create b2 : Box\n"
                "!set b2.w := 8\n"
                "?Box.allInstances()->forAll(b | b.w > 0)\n",
                "True",
            ),
            (
                _make_emit("model Relay\nend\n!write(\"", "\")\n")(
                    "USE\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "deadbeefX"),
                "USE\ndeadbeefX\nOK\n",
            ),
        ],
        [
            "model M\nclass C\nattributes\n  x : Integer\nconstraints\n  inv pos: self.x > 0\nend\nend\n!create c : C\n!set c.x := -1",
            "model M\nclass C\nattributes\n  x : Integer\noperations\n  inc(d : Integer)\n    pre pos: d > 0\nend\nend\n!create c : C\n!openter c inc(-5)\n!opexit",
            "model M\nclass C\nattributes\n  x : Integer\noperations\n  f()\n    post p: self.x = self.x@pre + 1\nend\nend\n!create c : C\n!openter c f()\n!opexit",
            "!create x : NoClass",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, *_) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: bad_list for k, (*_, bad_list) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp63013b.py", k], tests, ref)

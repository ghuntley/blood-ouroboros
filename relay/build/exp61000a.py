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
    "\0": "\\x00",
})


def _c_str(s: str) -> str:
    out = []
    for seg in re.findall(r"[^\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", s):
        o = ord(seg[0])
        if len(seg) == 1 and (o < 32 or o == 127) and seg not in "\n\r\t":
            out.append(f"\\x{o:02x}")
        else:
            out.append(seg.translate(_C_TRANS))
    return '"' + "".join(out) + '"'


def emit_chomski(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'begin {{ add {_c_str(left)}; add "{D}"; add {_c_str(right)}; print; quit; }}\n'
    return _make_source(code, raw)


def emit_csa(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "TF_BUILTIN(Emit, CodeStubAssembler) {\n"
        f'  Print({_c_str(left)}, "{D}", {_c_str(right)});\n'
        "  Return(Int32Constant(0));\n"
        "}\n"
    )
    return _make_source(code, raw)


def emit_elastic(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        '{"_docs":[{"v":'
        + json.dumps(left)
        + '},{"v":"'
        + D
        + '"},{"v":'
        + json.dumps(right)
        + '}],"query":{"match_all":{}},"_source":"v"}\n'
    )
    return _make_source(code, raw)


def emit_fgraal(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "procedure main();\n"
        "begin\n"
        f'  write({_c_str(left)}, "{D}", {_c_str(right)});\n'
        "end.\n"
    )
    return _make_source(code, raw)


def emit_herbrand(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'write({_c_str(left)}, "{D}", {_c_str(right)}).\n'
    return _make_source(code, raw)


def emit_glenda(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "int main() {\n"
        f'  printf("%s%s%s", {_c_str(left)}, "{D}", {_c_str(right)});\n'
        "  return 0;\n"
        "}\n"
    )
    return _make_source(code, raw)


def dyn(d: str, k: str = "") -> str:
    return d


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


SPECS = {
    "chomski61000": (
        "Chomski",
        "M.J. Bishop Pep/Nom parsing virtual machine (workspace, tape cells, stack, accumulator, .reparse) / QuickJS WASI",
        "https://nomlang.org/doc/commands/",
        emit_chomski,
        [
            (
                "begin { add \"alpha*beta*\"; push; push; pop; put; clear; pop; ++; put; clear; --; get; add \":\"; ++; get; print; quit; }\n",
                "beta*:alpha*",
            ),
            (
                "begin { add \"hello\"; upper; replace \"L\" \"_\"; cap; put; clear; mark \"start\"; ++; add \"world\"; swap; get; go \"start\"; get; print; quit; }\n",
                "worldHe__o",
            ),
            (
                "begin { add \"go\"; }\n"
                "parse>\n"
                "\"go\" { a+; count; \"go3\" { clear; add \"done:\"; count; print; quit; } clip; .reparse }\n",
                "done:3",
            ),
        ],
        [
            "begin { add \"unterminated }",
            "begin { go \"missing\"; }",
        ],
    ),
    "csa61000": (
        "CodeStudAssembler",
        "V8 CodeStubAssembler CFG IR (TF_BUILTIN, VARIABLE, Label/BIND, Branch/Goto, Word32Add) / QuickJS WASI",
        "https://v8.dev/blog/csa",
        emit_csa,
        [
            (
                "TF_BUILTIN(MyAdd, CodeStubAssembler) {\n"
                "  TNode<Int32T> thresh = Int32Constant(10);\n"
                "  TNode<Int32T> val = Int32Constant(15);\n"
                "  VARIABLE(res, MachineRepresentation::kWord32, Int32Constant(0));\n"
                "  Label gt(this), le(this), done(this);\n"
                "  Branch(Int32GreaterThan(val, thresh), &gt, &le);\n"
                "  BIND(&gt); { res.Bind(Word32Add(val, Int32Constant(10))); Goto(&done); }\n"
                "  BIND(&le); { res.Bind(Word32Add(thresh, val)); Goto(&done); }\n"
                "  BIND(&done); { Print(\"R=\", SmiFromInt32(res.value()), \"\\n\"); Return(res.value()); }\n"
                "}\n",
                "R=25\n",
            ),
            (
                "TF_BUILTIN(FactLoop, CodeStubAssembler) {\n"
                "  VARIABLE(acc, MachineRepresentation::kWord32, Int32Constant(1));\n"
                "  VARIABLE(i, MachineRepresentation::kWord32, Int32Constant(1));\n"
                "  Label loop(this), body(this), exit(this);\n"
                "  Goto(&loop);\n"
                "  BIND(&loop); Branch(Int32LessThan(i.value(), Int32Constant(6)), &body, &exit);\n"
                "  BIND(&body); {\n"
                "    acc.Bind(Word32Mul(acc.value(), i.value()));\n"
                "    i.Bind(Word32Add(i.value(), Int32Constant(1)));\n"
                "    Goto(&loop);\n"
                "  }\n"
                "  BIND(&exit); { Print(acc.value(), \"\\n\"); Return(acc.value()); }\n"
                "}\n",
                "120\n",
            ),
            (
                "TF_BUILTIN(BitCheck, CodeStubAssembler) {\n"
                "  TNode<Int32T> a = Word32And(Int32Constant(14), Int32Constant(7));\n"
                "  TNode<Int32T> b = Word32Or(a, Int32Constant(8));\n"
                "  Label eq(this), ne(this);\n"
                "  Branch(Word32Equal(b, Int32Constant(14)), &eq, &ne);\n"
                "  BIND(&eq); { Print(\"EQ:\", Word32Sub(b, Int32Constant(2))); Return(b); }\n"
                "  BIND(&ne); { Print(\"NE\"); Return(Int32Constant(0)); }\n"
                "}\n",
                "EQ:12",
            ),
        ],
        [
            "TF_BUILTIN(Bad, CodeStubAssembler) { Goto(&missing); Return(Int32Constant(0)); }",
            "TF_BUILTIN(NoRet, CodeStubAssembler) { Print(\"hi\"); }",
        ],
    ),
    "elastic61000": (
        "Elasticsearch Query DSL",
        "Elasticsearch JSON Query DSL (bool must/filter/must_not/should, match, term, range, sort, aggs) / QuickJS WASI",
        "https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html",
        emit_elastic,
        [
            (
                json.dumps({
                    "_docs": [
                        {"title": "Gaming Laptop Pro", "category": "electronics", "price": 1200, "brand": "acme"},
                        {"title": "Office Laptop", "category": "electronics", "price": 800, "brand": "beta"},
                        {"title": "Cheap Laptop", "category": "electronics", "price": 300, "brand": "acme"},
                        {"title": "Desk Lamp", "category": "home", "price": 600, "brand": "beta"},
                    ],
                    "query": {
                        "bool": {
                            "must": [{"match": {"title": "laptop"}}],
                            "filter": [
                                {"term": {"category.keyword": "electronics"}},
                                {"range": {"price": {"gte": 500, "lte": 1500}}},
                            ],
                        }
                    },
                    "sort": [{"price": "asc"}],
                    "_source": ["title", "price"],
                    "aggs": {"avg_price": {"avg": {"field": "price"}}},
                }),
                '{"hits":{"total":2,"hits":[{"_source":{"title":"Office Laptop","price":800}},{"_source":{"title":"Gaming Laptop Pro","price":1200}}]},"aggregations":{"avg_price":{"value":1000}}}\n',
            ),
            (
                json.dumps({
                    "_docs": [
                        {"name": "alpha-1", "tier": "gold"},
                        {"name": "alpha-2", "tier": "silver"},
                        {"name": "beta-1", "tier": "gold"},
                    ],
                    "query": {
                        "bool": {
                            "must": [{"prefix": {"name": "alpha"}}],
                            "must_not": [{"term": {"tier": "silver"}}],
                        }
                    },
                    "_source": "name",
                }),
                "alpha-1",
            ),
            (
                json.dumps({
                    "_docs": [
                        {"tag": "red", "qty": 4},
                        {"tag": "blue", "qty": 3},
                        {"tag": "red", "qty": 6},
                    ],
                    "size": 0,
                    "query": {"terms": {"tag": ["red", "blue"]}},
                    "aggs": {
                        "total_qty": {"sum": {"field": "qty"}},
                        "by_tag": {"terms": {"field": "tag", "size": 5}},
                    },
                }),
                '{"hits":{"total":3,"hits":[]},"aggregations":{"total_qty":{"value":13},"by_tag":{"buckets":[{"key":"red","doc_count":2},{"key":"blue","doc_count":1}]}}}\n',
            ),
        ],
        [
            "{not valid json",
            '{"_docs":[],"query":{"unknown_clause":{}}}',
        ],
    ),
    "fgraal61000": (
        "FGRAAL",
        "Basili/Rheinboldt FORTRAN Extended Graph Algorithmic Language (graph, set, cob, bd, union, inter, ~, for all) / QuickJS WASI",
        "https://doi.org/10.1007/BF01932042",
        emit_fgraal,
        [
            (
                "procedure bfs_step();\n"
                "begin\n"
                "  graph G;\n"
                "  set S, T, N;\n"
                "  assign(G, 1 -> 2);\n"
                "  assign(G, 1 -> 3);\n"
                "  assign(G, 2 -> 4);\n"
                "  assign(G, 3 -> 4);\n"
                "  assign(G, 4 -> 5);\n"
                "  S := {1};\n"
                "  T := cob(G, S);\n"
                "  N := cob(G, T) ~ S;\n"
                "  writeln(T, \"|\", N, \"|\", card(nodes(G)));\n"
                "end.\n",
                "{2,3}|{4}|5\n",
            ),
            (
                "procedure main();\n"
                "begin\n"
                "  set A, B, U, I;\n"
                "  integer sum;\n"
                "  node x;\n"
                "  A := {10, 20, 30};\n"
                "  B := {20, 30, 40};\n"
                "  U := A union B;\n"
                "  I := A inter B;\n"
                "  sum := 0;\n"
                "  for all x in U ~ I do sum := sum + x;\n"
                "  writeln(sum);\n"
                "end.\n",
                "50\n",
            ),
            (
                "procedure main();\n"
                "begin\n"
                "  graph G;\n"
                "  set R, F;\n"
                "  assign(G, 1 -> 2);\n"
                "  assign(G, 2 -> 3);\n"
                "  assign(G, 3 -> 4);\n"
                "  R := {1};\n"
                "  F := cob(G, R);\n"
                "  while F <> empty do\n"
                "  begin\n"
                "    R := R | F;\n"
                "    F := cob(G, F) ~ R;\n"
                "  end;\n"
                "  write(R);\n"
                "end.\n",
                "{1,2,3,4}",
            ),
        ],
        [
            "procedure main(); begin write(undefined_var); end.",
            "procedure main(); begin integer x; assign(x, 1 -> 2); end.",
        ],
    ),
    "herbrand61000": (
        "Herbrand",
        "Stanford Logic Group Herbrand Logic (sorted relation/function signatures, ground functional terms, <=, & ~ inference) / QuickJS WASI",
        "http://logic.stanford.edu/herbrand/herbrand.html",
        emit_herbrand,
        [
            (
                "relation parent/2.\n"
                "relation ancestor/2.\n"
                "parent(ann, bob).\n"
                "parent(bob, carl).\n"
                "parent(carl, dana).\n"
                "ancestor(X, Y) <= parent(X, Y).\n"
                "ancestor(X, Z) <= parent(X, Y) & ancestor(Y, Z).\n"
                "query ancestor(ann, Who).\n",
                "Who=bob\nWho=carl\nWho=dana\n",
            ),
            (
                "function cons/2.\n"
                "relation append/3.\n"
                "append(nil, Y, Y).\n"
                "append(cons(H, T), Y, cons(H, R)) <= append(T, Y, R).\n"
                "query append(cons(a, cons(b, nil)), cons(c, nil), Z).\n",
                "Z=cons(a,cons(b,cons(c,nil)))\n",
            ),
            (
                "relation edge/2.\n"
                "relation blocked/1.\n"
                "relation safe_step/2.\n"
                "edge(n1, n2).\n"
                "edge(n1, n3).\n"
                "blocked(n2).\n"
                "safe_step(X, Y) <= edge(X, Y) & ~blocked(Y).\n"
                "query safe_step(n1, Dest).\n",
                "Dest=n3\n",
            ),
        ],
        [
            "function f/1.\nrelation p/1.\nquery p(f(p(a))).\n",
            "relation p/2.\np(a).\n",
        ],
    ),
    "glenda61000": (
        "Glenda",
        "USM Glenda Linda-over-PVM coordination language (out/in/rd/inp/rdp/eval tuple space + pvm_mytid) / QuickJS WASI",
        "https://hopl.info/showlanguage.prx?exp=2139",
        emit_glenda,
        [
            (
                "int worker(int id, int x) {\n"
                "  return x * x + id;\n"
                "}\n"
                "int main() {\n"
                "  int a = 0, b = 0, ok = 0;\n"
                "  eval(\"sq\", worker(1, 6));\n"
                "  eval(\"sq\", worker(2, 7));\n"
                "  in(\"sq\", ?a);\n"
                "  in(\"sq\", ?b);\n"
                "  ok = inp(\"sq\", ?a);\n"
                "  printf(\"%d,%d,%d\\n\", a, b, ok);\n"
                "  return 0;\n"
                "}\n",
                "37,51,0\n",
            ),
            (
                "int main() {\n"
                "  int acc = 0, i = 0, v = 0;\n"
                "  out(\"sum\", 0);\n"
                "  for (i = 1; i <= 5; i++) {\n"
                "    in(\"sum\", ?acc);\n"
                "    out(\"sum\", acc + i);\n"
                "  }\n"
                "  rd(\"sum\", ?v);\n"
                "  printf(\"sum=%d,still=%d\\n\", v, rdp(\"sum\", ?v));\n"
                "  return 0;\n"
                "}\n",
                "sum=15,still=1\n",
            ),
            (
                "int main() {\n"
                "  int tid = pvm_mytid();\n"
                "  out(\"tid\", tid);\n"
                "  int got = 0;\n"
                "  if (inp(\"tid\", ?got) && got > 0) {\n"
                "    printf(\"ok:%d\", got);\n"
                "  }\n"
                "  return 0;\n"
                "}\n",
                "ok:1001",
            ),
        ],
        [
            "int main() { int x = 0; in(\"missing\", ?x); return 0; }",
            "int helper() { return 1; }",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp61000a_{k}.js"], tests, ref)

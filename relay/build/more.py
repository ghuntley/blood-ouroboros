def register(reg):
    def rb(n, tests):
        reg(
            n,
            "ruby",
            ["--disable-gems", "/tools/" + n + ".rb"],
            tests,
            "esolangs.org/wiki/" + n.capitalize(),
        )

    def py(n, tests, url=None):
        reg(
            n,
            "python",
            ["/tools/" + n + ".py"],
            tests,
            url or "esolangs.org/wiki/" + n.capitalize(),
        )

    rb("false", [("6 7*.", "42"), ("65,66,", "AB")])
    rb("thue", [("a::=b\nb::=~Yes\n::=\na", "Yes"), ("x::=~!\n::=\nxxx", "!!!")])
    reg("unlambda","qjs",["--std","--script","/tools/unlambda.js"], [("` .Ai".replace(" ", ""), "A"), ("``i.Bi", "B")],"esolangs.org/wiki/Unlambda")
    reg("subleq","subleq",[],[("6 -1 3 0 0 -1 65", "A"), ("9 10 3 10 -1 6 0 0 -1 1 67", "B")],"esolangs.org/wiki/Subleq")

    def ws(x):
        return x.translate(str.maketrans("012", " \t\n"))

    reg(
        "whitespace","wsfast",[],
        [(ws("000100000121200222"), "A"), (ws("00011202010001201222"), "6")], "esolangs.org/wiki/Whitespace",
    )
    py("underload", [("(a):*S", "aa"), ("((hi)S)^", "hi")])
    py("slashes", [("/a/b/aaa", "bbb"), ("/ab/x/aba", "xa")], "esolangs.org/wiki////")
    py(
        "sql",
        [("select 6*7", "42"), ("select upper('test')", "TEST")],
        "sqlite.org/lang.html",
    )

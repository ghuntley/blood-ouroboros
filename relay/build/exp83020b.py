import json

D = '__INSERT_TABLE__'
K = 'jsonpl83020'


class Source(str):
    pass


def emit_jsonpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    esc_left = json.dumps(left, ensure_ascii=True)[1:-1]
    esc_right = json.dumps(right, ensure_ascii=True)[1:-1]
    body = (
        '{"sys":"class","name":"P","vars":[],"call":{"sys":"call","name":"main","args":[]},'
        '"ret":{"sys":"val","type":"int","v":"0"},"funcs":[{"sys":"func","name":"main",'
        '"ret":{"sys":"val","type":"int","v":"0"},"args":[],"vars":[],"lines":['
        '{"sys":"call","name":"SYS::wr","args":[{"sys":"const","val":{"sys":"val","type":"string","v":"'
        + esc_left
        + D
        + esc_right
        + '"}}]}]}]}\n'
    )
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker + '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc:
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc:
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


def _val(t, v):
    return {"sys": "val", "type": t, "v": v}


def _const(t, v):
    return {"sys": "const", "val": _val(t, v)}


def _ref(t, path):
    return {"sys": "ref", "val": _val(t, path)}


def _op(t, v):
    return {"sys": "op", "type": t, "v": v}


_PROG_FOR_IF = json.dumps({
    "sys": "class",
    "name": "LoopBranchDemo",
    "vars": [
        {"sys": "var", "name": "classInt", "val": _val("int", "0")},
    ],
    "call": {"sys": "call", "name": "main", "args": []},
    "ret": _val("int", "0"),
    "funcs": [
        {
            "sys": "func",
            "name": "main",
            "ret": _val("int", "0"),
            "args": [],
            "vars": [],
            "lines": [
                {"sys": "note", "active": "false", "comment": "disabled debug note"},
                {
                    "sys": "for",
                    "start": _const("int", "0"),
                    "stop": _const("int", "5"),
                    "inc": _const("int", "1"),
                    "lines": [
                        {
                            "sys": "if",
                            "left": {
                                "sys": "exp",
                                "left": _ref("int", "#.vars.classInt"),
                                "op": _op("exp", "%"),
                                "right": _const("int", "2"),
                            },
                            "op": _op("bex", "=="),
                            "right": _const("int", "0"),
                            "thn": [
                                {"sys": "call", "name": "SYS::wr", "args": [_const("string", "E"), _ref("int", "#.vars.classInt"), _const("string", ";")]},
                            ],
                            "els": [
                                {"sys": "call", "name": "SYS::wr", "args": [_const("string", "O"), _ref("int", "#.vars.classInt"), _const("string", ";")]},
                            ],
                        },
                        {
                            "sys": "asgn",
                            "left": _ref("int", "#.vars.classInt"),
                            "op": _op("asgn", "+="),
                            "right": _const("int", "1"),
                        },
                    ],
                },
                {"sys": "call", "name": "SYS::wr", "args": [_const("string", "\n")]},
            ],
        }
    ],
})

_PROG_REC = json.dumps({
    "sys": "class",
    "name": "RecDemo",
    "vars": [],
    "call": {"sys": "call", "name": "main", "args": [_const("int", "6")]},
    "ret": _val("int", "0"),
    "funcs": [
        {
            "sys": "func",
            "name": "fact",
            "ret": _val("int", "1"),
            "args": [{"sys": "arg", "name": "n", "val": _val("int", "0")}],
            "vars": [],
            "lines": [
                {
                    "sys": "if",
                    "left": _ref("int", "$.args.n"),
                    "op": _op("bex", "<="),
                    "right": _const("int", "1"),
                    "thn": [{"sys": "return", "val": _const("int", "1")}],
                    "els": [
                        {
                            "sys": "return",
                            "val": {
                                "sys": "exp",
                                "left": _ref("int", "$.args.n"),
                                "op": _op("exp", "*"),
                                "right": {
                                    "sys": "call",
                                    "name": "#.funcs.fact",
                                    "args": [
                                        {
                                            "sys": "exp",
                                            "left": _ref("int", "$.args.n"),
                                            "op": _op("exp", "-"),
                                            "right": _const("int", "1"),
                                        }
                                    ],
                                },
                            },
                        }
                    ],
                }
            ],
        },
        {
            "sys": "func",
            "name": "main",
            "ret": _val("int", "0"),
            "args": [{"sys": "arg", "name": "k", "val": _val("int", "1")}],
            "vars": [{"sys": "var", "name": "ans", "val": _val("int", "0")}],
            "lines": [
                {
                    "sys": "asgn",
                    "left": _ref("int", "$.vars.ans"),
                    "op": _op("asgn", "="),
                    "right": {"sys": "call", "name": "fact", "args": [_ref("int", "$.args.k")]},
                },
                {
                    "sys": "call",
                    "name": "SYS::wr",
                    "args": [_const("string", "fact="), _ref("int", "$.vars.ans"), _const("string", "\n")],
                },
            ],
        },
    ],
})

_PROG_ARRAY_LIB = json.dumps({
    "sys": "class",
    "name": "ArrayLibDemo",
    "classes": [
        {
            "sys": "class",
            "name": "Helper",
            "vars": [],
            "ret": _val("int", "0"),
            "funcs": [
                {
                    "sys": "func",
                    "name": "emit",
                    "ret": _val("int", "0"),
                    "args": [{"sys": "arg", "name": "x", "val": _val("int", "0")}],
                    "vars": [],
                    "lines": [
                        {"sys": "call", "name": "SYS::wr", "args": [_const("string", "H:"), _ref("int", "$.args.x"), _const("string", "\n")]},
                    ],
                }
            ],
        }
    ],
    "vars": [
        {
            "sys": "var",
            "name": "ar1",
            "val": {
                "sys": "val",
                "type": "int[]",
                "strict": "true",
                "len": "2",
                "v": [
                    {"sys": "var", "name": "itm0", "val": _val("int", "11")},
                    {"sys": "var", "name": "itm1", "val": _val("int", "29")},
                ],
            },
        },
        {"sys": "var", "name": "ptrA", "val": _val("string", "ar1")},
    ],
    "call": {"sys": "call", "name": "main", "args": []},
    "ret": _val("int", "0"),
    "funcs": [
        {
            "sys": "func",
            "name": "main",
            "ret": _val("int", "0"),
            "args": [],
            "vars": [{"sys": "var", "name": "key", "val": _val("string", "itm1")}],
            "lines": [
                {
                    "sys": "call",
                    "name": "SYS::wr",
                    "args": [
                        _const("string", "v0="),
                        _ref("int", "#.vars.ar1.0"),
                        _const("string", ",v1="),
                        _ref("int", "#.vars.[#.vars.ptrA].[$.vars.key]"),
                        _const("string", ",len="),
                        {"sys": "call", "name": "SYS::len", "args": [_const("string", "ar1")]},
                        _const("string", "\n"),
                    ],
                },
                {
                    "sys": "call",
                    "name": "@.Helper.emit",
                    "args": [
                        {
                            "sys": "exp",
                            "left": _ref("int", "#.vars.ar1.itm0"),
                            "op": _op("exp", "+"),
                            "right": _ref("int", "#.vars.ar1.itm1"),
                        }
                    ],
                },
            ],
        }
    ],
})

labels = {
    K: [
        'JsonPL',
        'JSON-structured object programming language (class/func/var/ref/op/exp/bex/asgn/if/for/SYS::wr) / QuickJS',
    ],
}

wrap = {K: emit_jsonpl}

bad = {
    K: [
        '{"not_json": ',
        '{"sys": "func", "name": "bad_top"}',
        '{"sys":"class","name":"Err","vars":[],"call":{"sys":"call","name":"missingFn","args":[]},"funcs":[]}',
        '{"sys":"class","name":"Div0","vars":[],"call":{"sys":"call","name":"main","args":[]},"funcs":[{"sys":"func","name":"main","ret":{"sys":"val","type":"int","v":"0"},"args":[],"vars":[],"lines":[{"sys":"call","name":"SYS::wrInt","args":[{"sys":"exp","left":{"sys":"const","val":{"sys":"val","type":"int","v":"5"}},"op":{"sys":"op","type":"exp","v":"/"},"right":{"sys":"const","val":{"sys":"val","type":"int","v":"0"}}}]}]}]}',
    ]
}


def register(reg):
    tests = [
        (_PROG_FOR_IF, 'E0;O1;E2;O3;E4;\n'),
        (_PROG_REC, 'fact=720\n'),
        (_PROG_ARRAY_LIB, 'v0=11,v1=29,len=2\nH:40\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp83020b_jsonpl83020.js'], tests, 'https://github.com/vbrusca/JsonPL')

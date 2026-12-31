"""Builder module for Wave 860 Lane 38 (exp86038): 2 distinct languages (jstk, Trustee)."""

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_str(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif c == "\0":
            out.append("\\0")
        else:
            out.append(c)
    return "".join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _pick_tag(t):
    tag = "~T0~"
    i = 0
    while tag in t:
        i += 1
        tag = f"~T{i}~"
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
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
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


def emit_jstk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_str(left) + D + _escape_c_str(right) + '" print\n'
    return _make_source(raw, prog, "jstk86038")


def emit_trustee(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print_string "' + _escape_c_str(left) + D + _escape_c_str(right) + '"\n'
    return _make_source(raw, prog, "trustee86038")


wrap = {
    "jstk86038": emit_jstk,
    "trustee86038": emit_trustee,
}


# --- Positive controls & negative checks ---

_JSTK_CTRL_1 = """\
/* Arithmetic, coderef set, and while loop */
1 ,i set
0 ,acc set
(
    ,{ 5 i >= }
    ,{
        i acc + ,acc set
        i ++
    }
) while
"sum=" print
acc println
"""

_JSTK_CTRL_2 = """\
/* defun, recursion/cond, ret, and local setl */
(
    ,classify
    ( ,n )
    ,{
        10 ,local_bias setl
        (
            ,{ n 0 < } ,{ "neg" ret }
            ,{ n 0 == } ,{ "zero" ret }
            ,{ n local_bias + ret }
        ) cond
    }
) defun
-3 classify println
0 classify println
5 classify println
"""

_JSTK_CTRL_3 = """\
/* try-catch, tags, :macro defun (writes into caller frame), and exit */
(
    ,set_in_caller
    ( ,val )
    ,{ val ,macro_x setl }
    :macro
) defun
11 set_in_caller
macro_x println
(
    ,{ 1 0 / println }
    ,{ :ERR print ":" print println }
) try
"done" println
exit
"unreachable" println
"""

_JSTK_CTRL_4 = emit_jstk('line1\t"quoted"\\slash\n__INSERT_TABLE__\nend!').replace(D, "Z")


_TRUSTEE_CTRL_1 = """\
// Recursive let-fun, pipeline, and print_int
(* nested (* comment *) test *)
let fun fact ( n : int ) : int =
    if n = 0 then 1
    else n * fact (n - 1)
in
let r = 5 |> (
    fun f ( k : int ) : int =
        if k = 0 then 1
        else k * f (k - 1)
) in
let _ = print_int (fact 4) in
let _ = print_char ':' in
print_int r
"""

_TRUSTEE_CTRL_2 = """\
// Lists, tuples, projection, lambda, and string concat
let tup = ('a', 0, "hi!") in
let nums = [2, 4, 6] in
let xs = 1 :: nums in
let msg = ("anon" |> lambda (s : string) : string -> s ^ "_ok") in
let _ = print_char (proj tup 0) in
let _ = print_string (":" ^ (proj tup 2) ^ ":" ^ msg ^ ":") in
let _ = print_int (hd xs + hd (tl xs)) in
let _ = print_char ':' in
print_bool (is_empty [])
"""

_TRUSTEE_CTRL_3 = """\
// Trusted block with secret, declassify, handle, and plugin filter
let trust pwd = {
    let secret pass = "s3cr3t" in
    let fun checkpwd ( guess : string ) : bool = declassify ( pass = guess ) in
    handle : { checkpwd }
} in
let plugin filt = {
    let fun keep ( pred : string -> bool ) ( l : string list ) : string list =
        if l = [] then []
        else
            if pred ( hd l ) then ( hd l ) :: ( keep pred ( tl l ) )
            else ( keep pred ( tl l ) )
    in handle : { keep }
} in
let ok = pwd.checkpwd "s3cr3t" in
let bad = pwd.checkpwd "wrong" in
let res = filt.keep (lambda (s : string) : bool -> s <> "drop") ["a", "drop", "b"] in
let _ = print_bool ok in
let _ = print_char ':' in
let _ = print_bool bad in
let _ = print_char ':' in
print_string (hd res ^ hd (tl res))
"""

_TRUSTEE_CTRL_4 = emit_trustee('line1\t"quoted"\\slash\n__INSERT_TABLE__\nend!').replace(D, "Z")


SPECS = {
    "jstk86038": (
        "jstk",
        "JSTK reverse-polish stack+vstack language (,coderef, :Tag, {block}, (list), cond, while, defun/:macro, try, set/setl, ret, exit, print/println, /* */ comments) / CPython WASI",
        "https://github.com/monkeycodez/jstk",
        [
            (_JSTK_CTRL_1, "sum=15\n"),
            (_JSTK_CTRL_2, "neg\nzero\n15\n"),
            (_JSTK_CTRL_3, "11\n:ERR:Division by zero\ndone\n"),
            (_JSTK_CTRL_4, 'line1\t"quoted"\\slash\nZ\nend!'),
        ],
        [
            "undefined_sym println\n",
            "1 0 /\n",
            "\"unterminated\n",
            "/* unclosed comment\n",
        ],
    ),
    "trustee86038": (
        "Trustee",
        "Trustee statically-typed functional language with security primitives (let..in, let fun, lambda, |>, int/float/string/bool/char/tuple/list, proj/hd/tl/::/is_empty, print_T, trust/secret/declassify/handle, plugin, // and nested (* *) comments) / CPython WASI",
        "https://github.com/marcoantoniocorallo/Trustee",
        [
            (_TRUSTEE_CTRL_1, "24:120"),
            (_TRUSTEE_CTRL_2, "a:hi!:anon_ok:3:true"),
            (_TRUSTEE_CTRL_3, "true:false:ab"),
            (_TRUSTEE_CTRL_4, 'line1\t"quoted"\\slash\nZ\nend!'),
        ],
        [
            "1 + 2.5\n",
            "let trust p = { let secret s = \"x\" in handle : { s } } in p.s\n",
            "let trust p = { let secret s = \"x\" in let fun ok (u : unit) : bool = true in handle : { ok } } in p.s\n",
            "(* unclosed comment\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp86038a.py", k], tests, ref)

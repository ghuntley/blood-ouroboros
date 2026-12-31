"""Builder module for Wave 860 Lane 06 (exp86006): 1 distinct executable language (nevaarize)."""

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


def _escape_nva_str(s):
    out = []
    for c in s:
        o = ord(c)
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
        elif o < 32 or o >= 127:
            raise ValueError(f"unsupported control character 0x{o:02x} in Nevaarize string literal")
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


def emit_nevaarize(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write("' + _escape_nva_str(left) + D + _escape_nva_str(right) + '")\n'
    return _make_source(raw, prog, "nevaarize86006")


wrap = {
    "nevaarize86006": emit_nevaarize,
}


# --- Positive controls & negative checks ---

_NVA_CTRL_1 = """\
// Structs, stdlib math/time, async/await, and for-in loop
import stdlib math as m
import stdlib async as a

struct Task {
    name,
    priority
}

function score(task) {
    return task.priority * m.Abs(task.priority)
}

async function processTask(task) {
    return task.name + ":" + str(score(task))
}

tasks = [Task("Deploy", 5), Task("Docs", 2)]
for (task in tasks) {
    if (task.priority >= 3) {
        print(task.name, score(task))
    }
}

handle = processTask(tasks[0])
isTaskVal = a.isTask(handle)
result = await handle
print(result, isTaskVal)
"""

_NVA_CTRL_2 = """\
// Recursive function, while loop with break/continue, elif/else, and Range
function fib(n) {
    if (n <= 1) {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

acc = 0
for (i in Range(1, 8)) {
    if (i == 4) {
        continue
    }
    if (i > 6) {
        break
    }
    acc += fib(i)
}

k = 3
tags = []
while (k > 0) {
    if (k == 3) {
        tags = tags + ["H"]
    } elif (k == 2) {
        tags = tags + ["M"]
    } else {
        tags = tags + ["L"]
    }
    k -= 1
}
print("acc=" + str(acc), tags)
"""

_NVA_CTRL_3 = """\
/* Maps, try/catch/finally/throw, string stdlib, type/len, and nil return */
import stdlib string as st

function noReturn() {
    x = 1
}

cfg = {"lang": "nevaarize", "ver": 7}
trail = []
try {
    trail = trail + ["try"]
    if (cfg["ver"] >= 7) {
        throw "boom"
    }
} catch err {
    trail = trail + ["catch:" + str(err)]
} finally {
    trail = trail + ["fin"]
}

r = noReturn()
print(st.upper(cfg["lang"]), len(cfg), type(r), str(r), trail)
"""

_NVA_CTRL_4 = emit_nevaarize('line1\t"quoted"\\slash\n__INSERT_TABLE__\nend!').replace(D, "Z")

SPECS = {
    "nevaarize86006": (
        "nevaarize",
        "Nevaarize dynamically-typed imperative/structured language (no-underscore camelCase/PascalCase, struct, function, async/await, if/elif/else, while, for-in, try/catch/finally/throw, stdlib, print/write) / CPython WASI",
        "https://github.com/gtkrshnaaa/nevaarize",
        [
            (_NVA_CTRL_1, "Deploy 25\nDeploy:25 true\n"),
            (_NVA_CTRL_2, 'acc=17 ["H", "M", "L"]\n'),
            (_NVA_CTRL_3, 'NEVAARIZE 2 nil nil ["try", "catch:boom", "fin"]\n'),
            (_NVA_CTRL_4, 'line1\t"quoted"\\slash\nZ\nend!'),
        ],
        [
            "bad_ident = 1\nprint(bad_ident)\n",
            "return 42\n",
            "x = 1.\nprint(x)\n",
            'write("unclosed\n")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp86006a.py", k], tests, ref)

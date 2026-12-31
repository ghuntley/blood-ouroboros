D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_toast(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif 32 <= o <= 126:
            out.append(c)
        else:
            raise ValueError(f'Unsupported byte in Toast string literal: 0x{o:02x}')
    return ''.join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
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
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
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


def emit_toast(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Toast wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_toast(left) + D + _escape_toast(right) + '")\n'
    return _make_source(raw, prog, 'toast92058')


wrap = {
    'toast92058': emit_toast,
}


_TOAST_CTRL_1 = """\
# Variables, closures, control flow, and backwards baker
toast prefix = "Ada"
let count = 0

bake make_adder(base) {
    return fn(delta) {
        return base + delta
    }
}

fn classify(n) {
    if n < 0 {
        return "neg"
    } else if n == 0 {
        return "zero"
    } else {
        return "pos"
    }
}

let add10 = make_adder(10)
let sum = 0
for item in [1, 2, 3, 4, 5, 6] {
    if item == 2 {
        continue
    }
    if item == 6 {
        break
    }
    sum = sum + item
}

while count < 3 {
    count = count + 1
}

print(prefix + ":" + str(add10(5)) + ":" + str(sum) + ":" + str(count) + ":" + classify(0))
tnirp("!tsaoT")
print(unwrap("!tsaoT"))
"""

_TOAST_CTRL_2 = """\
# Crypto, string, and binary namespaces
let msg = "ATTACKATDAWN"
let enc = crypto.vigenere(msg, "LEMON", false)
let dec = crypto.vigenere(enc, "LEMON", true)
let b64 = crypto.base64_encode("crumbs")
let xh = crypto.xor_text("toast", "k")
print(crypto.rot("Gur synt", 13) + "|" + crypto.atbash("ABC"))
print(enc + "|" + dec + "|" + crypto.base64_decode(b64))
print(crypto.xor_hex(xh, "k") + "|" + string.upper("traveller"))
print(binary.from_binary(binary.to_binary("tea")) + "|" + crypto.sha256("toast"))
"""

_TOAST_CTRL_3 = """\
# Math, logic, lists, and maps with indexing and mutation
let items = ["tea", "toast"]
items[1] = "butter"
let report = {"port": 443, "state": "open"}
report["tls"] = true

let mat = math.matrix_multiply([[1, 2], [3, 4]], [[5], [6]])
print(str(items + ["jam"]) + "|" + str(report["port"]) + "|" + str(report["tls"]))
print(str(math.is_prime(997)) + "|" + str(math.prime_factors(360)) + "|" + str(math.gcd(84, 30)))
print(str(math.fibonacci(10)) + "|" + str(math.comb(10, 3)) + "|" + str(math.mod_pow(7, 128, 13)))
print(math.matrix_view(mat))
print(logic.truth_table(["A", "B"]))
"""

_TOAST_CTRL_4 = """\
# Native v0.4.0 security declarations and review helpers
target "training-web" {
    address: "192.0.2.10"
    description: "Fictional lab host"
}

scope "training-scope" {
    allow: ["192.0.2.0/24"]
    deny: ["192.0.2.200"]
    authorised: false
}

assessment "baseline-review" {
    target: "training-web"
    scope: "training-scope"
    notes: "Initial review plan"
}

let hdrs = {"server": "ExampleServer/1.0", "x-content-type-options": "nosniff"}
let findings = web.headers(hdrs)
let tgt = security.target("Lab", "192.0.2.10", "Offline")
let rep = security.report("Header Review", tgt, findings, [])
print(security.report_markdown(rep))
let note = security.finding("Manual note", "info", "manual", "Check CSP.", {}, "Add CSP")
print(str(security.assessment_add_finding("baseline-review", note)))
print(password.identify_hash(crypto.sha256("toast")) + "|" + type(hdrs) + "|" + str(true == 1))
"""


SPECS = {
    'toast92058': (
        'My_Custom_Programming_Language',
        'Toasted Traveller (Toast) custom interpreted language (toast/let, fn/bake closures, if/else/while/for-in, lists/maps, \\n/\\t/\\r/\\\\/\\"/\\\' escapes, target/scope/assessment DSL, crypto/math/binary/logic/security stdlib, print/tnirp/unwrap stdout) / CPython WASI',
        'https://github.com/toasted-time-traveller/My_Custom_Programming_Language',
        [
            (
                _TOAST_CTRL_1,
                'Ada:15:13:3:zero\n'
                'Toast!\n'
                'Toast!\n',
            ),
            (
                _TOAST_CTRL_2,
                'The flag|ZYX\n'
                'LXFOPVEFRNHR|ATTACKATDAWN|crumbs\n'
                'toast|TRAVELLER\n'
                'tea|a60ec1cf58f49cd2fab6d9e760ff1365f6a25dca50c09e9cfc553ce737a2af60\n',
            ),
            (
                _TOAST_CTRL_3,
                '["tea", "butter", "jam"]|443|true\n'
                'true|[2, 2, 2, 3, 3, 5]|6\n'
                '55|120|3\n'
                '17\n'
                '39\n'
                'A | B\n'
                'F | F\n'
                'F | T\n'
                'T | F\n'
                'T | T\n',
            ),
            (
                _TOAST_CTRL_4,
                '# Header Review\n'
                'Target: Lab (192.0.2.10)\n'
                '- [low] Missing strict-transport-security: Header strict-transport-security is not present.\n'
                '- [low] Missing content-security-policy: Header content-security-policy is not present.\n'
                '1\n'
                'SHA-256|map|false\n',
            ),
        ],
        [
            'print("a" + 1)\n',
            'let x = 10 / 0\nprint(x)\n',
            'print("bad\\qescape")\n',
            'missing_var = 42\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92058a.py', k], tests, ref)

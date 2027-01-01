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


def _escape_sl_str(s):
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
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_synesthesialisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(str "' + _escape_sl_str(left) + D + _escape_sl_str(right) + '")\n'
    return _make_source(raw, prog, 'synesthesialisp')


wrap = {
    'synesthesialisp': emit_synesthesialisp,
}


_SL_CTRL_1 = """(let
  ^{:model "offline"
    :model-args ["scene.jpg"]}
  [x 40
   y 2
   ans (+ x y)]
  (str "ans={ans}\\n"))
"""

_SL_CTRL_2 = """(let
  [focus (str "Wild Animals in fog")
   kind (if (~= "animal" focus) (str "fauna") (str "other"))]
  (str "focus={kind}\\n"))
"""

_SL_CTRL_3 = """(let
  [n 3
   tag (cond
         (= n 0) (str "zero")
         (= n 1) (str "one")
         (>= n 2) (str "many"))]
  (str tag ":" (- 10 n) "\\n"))
"""

_SL_CTRL_4 = """(let
  [ok (? "YES")
   no (? "N/A")
   picked (case (str "b")
            "a" (str "alpha")
            "b" (str "beta"))]
  (if (and ok (or no true))
    (str picked "\\t\\"ok\\"\\\\\\n")
    (str "fail\\n")))
"""


SPECS = {
    'synesthesialisp': (
        'SynesthesiaLisp',
        'SynesthesiaLisp multimodal LLM Lisp offline subset (let + ^{:meta} maps, str with {var} interpolation, ~= fuzzy match, ? loose boolean conformity, if/cond/case/and/or, arithmetic/comparisons) / CPython WASI',
        'https://github.com/nbardy/SynesthesiaLisp',
        [
            (_SL_CTRL_1, 'ans=42\n'),
            (_SL_CTRL_2, 'focus=fauna\n'),
            (_SL_CTRL_3, 'many:7\n'),
            (_SL_CTRL_4, 'beta\t"ok"\\\n'),
        ],
        [
            # Bare prompt string requires LLM in offline mode
            '"What is in this image?"\n',
            # Unbound variable
            '(str missing_var)\n',
            # Unclosed s-expression
            '(let [x 1] (str "{x}"\n',
            # Unknown form
            '(bogus 1 2)\n',
            # Division by zero
            '(str (/ 10 0))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {k: {'name': name, 'desc': desc, 'ref': ref} for k, (name, desc, ref, _, _) in SPECS.items()}
tools = ['exp_synesthesialisp.py']


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp_synesthesialisp.py', k], tests, ref)

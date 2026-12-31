import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('"')] = r'\"'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    prog = '(defn main [] (IO.print &"' + body + '"))\n'
    t = Source(prog)
    t.raw = raw
    return t

def py_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"

def js_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"

labels = {
    'carp64021': ['carp', 'Statically-typed non-GC Lisp with ownership/borrow operators / CPython WASI']
}

wrap = {'carp64021': emit}

bad = {
    'carp64021': '(defn main [] (IO.println &missing_carp_binding))\n'
}

_tests = [
    (
        '(defn fib [n]\n'
        '  (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))\n'
        '(defn main []\n'
        '  (let [s @(String.append &"fib7=" &(Int.str (fib 7)))]\n'
        '    (println* &s)))\n',
        'fib7=13\n',
    ),
    (
        '(defn main []\n'
        '  (let [xs @[10 20 30]\n'
        '        acc 0]\n'
        '    (for [i 0 (Array.length &xs)]\n'
        '      (set! acc (+ acc @(Array.nth &xs i))))\n'
        '    (IO.println &(Int.str acc))))\n',
        '60\n',
    ),
    (
        '(def tag @"carp")\n'
        '(defn main []\n'
        '  (IO.print &tag)\n'
        '  (IO.print &":")\n'
        '  (IO.print &(Int.str (String.length &tag))))\n',
        'carp:4',
    ),
]

def register(reg):
    reg('carp64021', 'python', ['-B', '/tools/exp64021j.py', 'carp64021'], _tests, 'https://github.com/carp-lang/carp')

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
    prog = '(print "' + body + '")\n'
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
    'autology64021': ['Autology', 'Reflective homoiconic Lisp exposing its *i* interpreter / CPython WASI']
}

wrap = {'autology64021': emit}

bad = {
    'autology64021': '(println missing_autology_sym)\n'
}

_tests = [
    (
        '(defn make-custom [base]\n'
        '  (fn [expr env]\n'
        '    (if (list? expr)\n'
        '      (if (= (first expr) \'dbl)\n'
        '        (* 2 (base (first (rest expr)) env))\n'
        '        (base expr env))\n'
        '      (base expr env))))\n'
        '(with-*i* (make-custom *default-i*)\n'
        '  (println (str "dbl=" (dbl 21))))\n',
        'dbl=42\n',
    ),
    (
        '(defn sq [x] (* x x))\n'
        '(let [xs (map sq (range 1 5))\n'
        '      total (reduce + 0 xs)]\n'
        '  (println (str "sum=" total)))\n',
        'sum=30\n',
    ),
    (
        '(def cfg (assoc {:lang "Autology"} :ver 2))\n'
        '(print (str (get cfg :lang) ":" (get cfg :ver)))\n',
        'Autology:2',
    ),
]

def register(reg):
    reg('autology64021', 'python', ['-B', '/tools/exp64021i.py', 'autology64021'], _tests, 'https://github.com/Kimbsy/autology')

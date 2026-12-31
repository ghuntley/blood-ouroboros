import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (f'&#{i};' if i < 32 and i not in (9, 10) else ('&#127;' if i == 127 else chr(i))) for i in range(128)}
_ESC_MAP[ord('&')] = '&amp;'
_ESC_MAP[ord('<')] = '&lt;'
_ESC_MAP[ord('>')] = '&gt;'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '&' not in s and '<' not in s and '>' not in s and '\r' not in s and all(ord(c) >= 32 or c in '\n\t' for c in s):
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    t = Source('<htmlplus><body><pre>' + body + '</pre></body></htmlplus>')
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
    'htmlplus61029': ['HTML+', 'Dave Raggett 1993 HTML+ SGML markup, tables, figures and math / CPython WASI']
}

wrap = {'htmlplus61029': emit}

bad = {
    'htmlplus61029': '<htmlplus><body><table><tr><td>unclosed</body></htmlplus>'
}

_tests = [
    (
        '<htmlplus><head><title>Sales</title></head><body><table border><caption>1993</caption><tr><th>Month</th><th>Rev</th></tr><tr><td>Nov</td><td>100</td></tr></table></body></htmlplus>',
        '[Sales]\nTable: 1993\nMonth | Rev\nNov   | 100\n',
    ),
    (
        '<htmlplus><body><fig src="diag.gif" alt="Arch"><caption>Overview</caption></fig><math>a + b <over> c</math></body></htmlplus>',
        '[FIG:diag.gif] Overview\n(a + b)/(c)\n',
    ),
    (
        '<htmlplus><body><ol><li>First<li>Second</ol><hr></body></htmlplus>',
        '1. First\n2. Second\n---\n',
    ),
    (
        '<htmlplus><body><pre>A&lt;B&amp;C</pre></body></htmlplus>',
        'A<B&C',
    ),
]

def register(reg):
    reg('htmlplus61029', 'python', ['-B', '/tools/exp61029f.py', 'htmlplus61029'], _tests, 'www.w3.org/MarkUp/HTMLPlus/htmlplus_1.html')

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
    t = Source('#JSGF V1.0;\ngrammar relay;\npublic <main> = "' + body + '";\nexpand <main>\n')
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
    'jsgf61029': ['JSGF', 'W3C JSpeech Grammar Format parser, weighted rules and tags / CPython WASI']
}

wrap = {'jsgf61029': emit}

bad = {
    'jsgf61029': '#JSGF V1.0;\ngrammar bad;\npublic <cmd> = open | close;\nmatch <cmd> "delete"\n'
}

_tests = [
    (
        '#JSGF V1.0 ISO8859-1 en;\ngrammar com.acme.commands;\npublic <basicCmd> = please <action> <object>;\n<action> = /10/ open {ACT=open} | /2/ close {ACT=close};\n<object> = [the | a] (window | file);\nmatch <basicCmd> "please open the window"\n',
        'OK <basicCmd> w=10 {ACT=open}\n',
    ),
    (
        '#JSGF V1.0;\ngrammar weights;\npublic <greet> = /1/ hi | /5/ hello;\nexpand <greet>\n',
        'hello',
    ),
    (
        '#JSGF V1.0;\ngrammar list;\npublic <items> = /2/ alpha [beta] | /1/ gamma;\nutterances <items>\n',
        '2: alpha\n2: alpha beta\n1: gamma\n',
    ),
    (
        '#JSGF V1.0;\ngrammar rep;\npublic <seq> = (go {DONE})+;\nmatch <seq> "go go go"\n',
        'OK <seq> w=1 {DONE,DONE,DONE}\n',
    ),
]

def register(reg):
    reg('jsgf61029', 'python', ['-B', '/tools/exp61029a.py', 'jsgf61029'], _tests, 'www.w3.org/TR/jsgf/')

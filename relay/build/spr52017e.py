wrap={}
labels={'limp17': ['Λιμπ', 'Finite communicating processes and successor functions / CPython WASI']}
controls=[('Alice<Hello, world!>', 'Hello, world!'), ('i<ok>.0|i[x].Alice<x>.0', 'ok'), ('i<Alice>.0|i[x].x<s(s(0))>.0', '\x02'), ('Alice<c(s(0),s(s(0)))>', '\x01\x02')]
bad=['z[x].0', 'Alice<>']
def register(reg):
    reg('limp17',"python",["-B","/tools/spr52017e/main.py"],controls,'esolangs.org/w/index.php?title=%CE%9B%CE%B9%CE%BC%CF%80&oldid=69311')

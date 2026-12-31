wrap={}
labels={'ptr17': ['*lang', 'Reference variables and dereference locations / CPython WASI']}
controls=[('new *a;\nout a;', '\x01'), ('new *a;\nb = &a;\nout b;\nout *b;\nout b;', '\x02\x01\x04'), ('new *a;\nnew *b;\n*a = b;\nout *a;', '\x02')]
bad=['out x;', 'new *a']
def register(reg):
    reg('ptr17',"python",["-B","/tools/spr52017b/main.py"],controls,'esolangs.org/w/index.php?title=*lang&oldid=182713')

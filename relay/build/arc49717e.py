def emit(s):
    assert s.endswith('\n') and '"' not in s
    return 'include io; io.prn("'+s[:-1]+'");\n'
wrap={'gurling17':emit}
labels={'gurling17':['Gurling','Global expressions, while, include io and cast / CPython WASI']}
controls=[(emit('hello\n'),'hello\n'),('include io; a = 3; while a { io.prn(a); a = a - 1; }','3\n2\n1\n'),('include io; include cast; a = cast.int("6"); io.prn(a*7);','42\n'),('include io; io.prn(2+5*3);','17\n')]
bad=['io.prn(4);','include io; io.prn(b);','include unknown;']
def register(reg):
    reg('gurling17','python',['-B','/tools/arc49717e/main.py'],controls,'github.com/skyraiderr5/gurling/blob/6d2f85e076e8a5515f040f1c013169c355de404b/Gurling.py')

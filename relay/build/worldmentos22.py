def mentos(s):
    assert s.endswith('\n') and all(s.splitlines())
    return 'next:3\nnext\n:skip\n'+''.join(':'+line+'\n' for line in s.splitlines())
wrap={'mentos':mentos}
labels={'mentos':['Mentos','Independent Mentos / Python WASI']}
def register(reg):
    reg('mentos','python',['-B','/tools/worldmentos22.py'],[
      ('tom:3\ntomato\n:wrong\n:right','right\n'),
      ('x:7\nx:4\nx\n:wrong\nx:\nx\n:ok','ok\n'),
      ('hey:no\n:abc:def','abc:def\n')],'esolangs.org/wiki/Mentos')

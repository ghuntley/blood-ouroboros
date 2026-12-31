from json import dumps
lib='"@sys/lib" @\n'
def blarb(s):
    assert s.endswith('\n') and '\0' not in s
    return lib+''.join(dumps(x,ensure_ascii=False)+' 0$printline\n' for x in s[:-1].split('\n'))+'0 0$exit\n'
wrap={'blarb':blarb}
labels={'blarb':['Blarb','64-bit stack and register VM / Python WASI']}
def register(reg):
    reg('blarb','python',['-B','/tools/atlas56d/run.py'],[
      (lib+'0 65 2 2 ! 2 2 ! 0$printline\n','A\n'),
      (lib+'66 2 3 ~ 1^\n0 3$ 0$printline\n','B\n'),
      (lib+'0 6 11 0$multiplyi\n0$printline\n','B\n'),
      (lib+'0 67 0 1 2 3\n#again\n1? 1^ again\n1^ 0$printline\n','C\n'),
      (blarb('a"b\\n\nZ\n'),'a"b\\n\nZ\n')
    ],'github.com/elimirks/BlarbVM/tree/1958098eac9e2ff20089648bccb21612f2c6425f')

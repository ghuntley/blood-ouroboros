class Code(str):pass
def encode(s):
 assert "'" not in s and s.endswith('\n')
 x=Code("WRITE '"+s[:-1].replace('\n',"'\nWRITE '")+"'\n")
 x.payload=getattr(s,'payload',None)
 return x
wrap={'rbase34':encode}
labels={'rbase34':['R:BASE','SET VARIABLE, numeric expressions, text literals and WRITE / CPython WASI']}
controls=[(encode('Hi  Joe\n'),'Hi  Joe\n'),('SET VARIABLE n INTEGER = 6\nSET VARIABLE a = (.n * 7)\nWRITE .a\n','42\n'),("SET VARIABLE who TEXT = 'World'\nWRITE .who\n",'World\n')]
negative='WRITE .unknown\n'
def register(reg):reg('rbase34','python',['-B','/tools/arc49734c/run.py'],controls,'www.rbase.com/support/rsyntax/write.html')

import json
class Code(str):pass
def prog(s):return 'let main(): Int64 =\n  '+s+'\n  0\n'
def encode(s):
 x=Code(prog('Stdlib.printAsWritten('+json.dumps(s)+')'))
 x.payload=getattr(s,'payload',None)
 return x
wrap={'darklang34':encode}
labels={'darklang34':['darklang','Darklang CLI string expressions and let bindings / CPython WASI']}
controls=[(encode('ok\n\"\\'),'ok\n"\\'),(prog('let v = "test"\n  Stdlib.printLine(String.toUppercase(v))'),'TEST\n'),(prog('Stdlib.printLine(String.append("AB", String.toLowercase("CD")))'),'ABcd\n')]
negative=prog('Stdlib.printLine(noSuchBinding)')
def register(reg):reg('darklang34','python',['-B','/tools/arc49734e/run.py'],controls,'github.com/darklang/dark/tree/54a2e5f07bdf33598d4175517c6bce31a824e63a')

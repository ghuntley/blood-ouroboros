from json import dumps
def jsonlispdsl(s):
 assert s.endswith('\n')
 return dumps(['print',['q',s[:-1]]],ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'jsonlispdsl':jsonlispdsl}
labels={'jsonlispdsl':['JSON-LISP','json-lisp-dsl 1.0.0 / QuickJS']}
def register(reg):
 reg('jsonlispdsl','qjs',['--std','--script','/tools/teamjsiljd-jsonlispdsl.js'],[('["print",["let",[["a",6]],["*","a",7]]]','42\n'),('["print",[["lambda",["x"],["+","x",2]],5]]','7\n')],'github.com/gliese1337/json-lisp/tree/f3ce917bc1e92f677a79b36a38bc27e375f531d2')

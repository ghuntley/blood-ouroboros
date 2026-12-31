import json
def tokir(s):
 assert s.endswith('\n') and not any(c in s for c in '\b\f')
 return '>'+json.dumps(s[:-1],ensure_ascii=False).replace('$',r'\$')+'\n'
wrap={'tokir':tokir}
labels={'tokir':['Tokir','tokir-lang/tokir / QuickJS']}
tests=[('x = 6\n>x * 7\n','42\n'),('name = "Ada"\n>"Hello, $name!"\n','Hello, Ada!\n')]
def register(reg):
 reg('tokir','qjs',['--std','--script','/tools/teamjsmineqtl-tokir.js'],tests,'github.com/tokir-lang/tokir/tree/f9e5f8b9975f023d0dcb8473f85ad235b902e9e5')

import json
def prismio(s):
 assert s.endswith('\n') and '${' not in s
 return 'fn main() {\nprintln('+json.dumps(s[:-1])+')\n}\n'
wrap={'prismio':prismio}
labels={'prismio':['Prismio','Original ranges, local bindings and interpolation subset / CPython WASI']}
controls=[('fn main() {\nlet tag = "test"\nfor i in 1..<4 {\nprintln("${tag}:${i}")\n}\n}\n','test:1\ntest:2\ntest:3\n'),('fn main() {\nlet x = 6\nlet y = x * 7\nprintln(y)\n}\n','42\n'),(prismio('hello "test"\n'),'hello "test"\n')]
negative='fn main() {\nprintln(unknown)\n}\n'
def register(reg):reg('prismio','python',['-B','/tools/spire48652c/run.py'],controls,'github.com/prismio-lang/prismio')

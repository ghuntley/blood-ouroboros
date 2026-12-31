import json
def valkyrie(s):
 assert s.endswith('\n')
 return 'if true { console.log('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
wrap={'valkyrie':valkyrie}
labels={'valkyrie':['Valkyrie','Valkyrie Bootstrap 0.0.3 / QuickJS']}
examples=[('let x = 6; if x == 6 { console.log(x * 7); }\n','42\n'),('let i = 0; while i < 3 { i = i + 1; console.log(i); }\n','1\n2\n3\n')]
def register(reg):
 reg('valkyrie','qjs',['--std','--script','/tools/teamjsmineuzj-valkyrie.js'],examples,'registry.npmjs.org/@valkyrie-language/valkyrie-bootstrap/0.0.3')

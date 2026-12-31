import json
def willet(s):
 assert s.endswith('\n')
 return 'const emit = #(msg) => console.log(msg) emit('+json.dumps(s[:-1],ensure_ascii=False).replace("'",r'\u0027')+')\n'
wrap={'willet':willet}
labels={'willet':['Willet','willet 0.0.1-alpha20 / QuickJS']}
examples=[('const add = #(x y) => x + y\nconsole.log(add(17 25))\n','42\n'),('const f = #(x) => x * x\nconsole.log(f(8))\n','64\n'),('console.log(:foo)\n','foo\n')]
def register(reg):
 reg('willet','qjs',['--std','--script','/tools/teamjsmineuzl-willet.js'],examples,'registry.npmjs.org/willet/0.0.1-alpha20')

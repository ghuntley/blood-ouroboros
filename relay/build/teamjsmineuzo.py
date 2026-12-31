import json
def vexon(s):
 assert s.endswith('\n')
 return 'let message = '+json.dumps(s[:-1],ensure_ascii=False)+'; print(message);\n'
wrap={'vexon':vexon}
labels={'vexon':['Vexon','vexonlang 0.4.4 / QuickJS']}
examples=[('fn sq(x) { return x*x; } print(sq(8));','64\n'),('let x = 6; print(x * 7);','42\n')]
def register(reg):
 reg('vexon','qjs',['--std','--script','/tools/teamjsmineuzo-vexon.js'],examples,'registry.npmjs.org/vexonlang/0.4.4')

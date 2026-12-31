import json
def vela(s):
 assert s.endswith('\n')
 return 'let msg: string = '+json.dumps(s[:-1],ensure_ascii=False)+'; print(msg);\n'
wrap={'vela':vela}
labels={'vela':['Vela','vela-lang 0.2.0 / QuickJS']}
examples=[('fn twice(x: number): number { return x * 2; } print(twice(21));','42\n'),('let xs: number[] = [5, 8, 13]; print(xs[1]);','8\n')]
def register(reg):
 reg('vela','qjs',['--std','--script','/tools/teamjsmineuzm-vela.js'],examples,'registry.npmjs.org/vela-lang/0.2.0')

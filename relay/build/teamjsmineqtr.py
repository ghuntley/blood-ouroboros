import json
def cor(s):
 assert s.endswith('\n')
 literal=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace("'",r"\x27").replace('$',r'\x24')
 return "func init() { console.log('"+literal+"') }\n"
wrap={'cor':cor}
labels={'cor':['cor','yosbelms/cor / QuickJS']}
tests=[("func init() { console.log(6 * 7) }\n","42\n"),("func init() { console.log('red' + 'fox') }\n","redfox\n")]
def register(reg):
 reg('cor','qjs',['--std','--script','/tools/teamjsmineqtr-cor.js'],tests,'github.com/yosbelms/cor/tree/347fc4b712774f7005f49fd9c83da403fac4e778')

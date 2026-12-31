import json
def whenjs(s):
 assert s.endswith('\n')
 a=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('{',r'\x7b').replace('}',r'\x7d').replace('\\"',r'\x22').replace("'",r'\x27')
 return "function once(){console.log('"+a+"')}\n"
wrap={'whenjs':whenjs}
labels={'whenjs':['Whenever.js','whenever.js / QuickJS']}
def register(reg):
 reg('whenjs','qjs',['--std','--script','/tools/teamjsmineuzb-whenever.js'],[("function first(){add('second',2)}function second(){console.log('x')}",'x\nx\nx\n'),("function first(){console.log('A')} function second(){defer('first',function(){console.log('B')})}",'A\nB\n')],'github.com/sarahgp/whenever.js/tree/aa99fc4752fcbf568c8bfc059b26187a2e784a8b')

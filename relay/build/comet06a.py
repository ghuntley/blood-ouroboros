import json
def emit(s):
 return 'let message = '+json.dumps(s,ensure_ascii=False)+'\nmessage\n'
wrap={'inthon':emit}
labels={'inthon':['Inthon','Independent Inthon expression and function VM / QuickJS']}
def register(reg):
 reg('inthon','qjs',['--std','--script','/tools/comet06a.js'],[
 ('let xs = [7, 3, 4]\nxs[0] * (xs[1]+xs[2])','49'),
 ('fn greet(name: str) -> str {return "Hello, " + name + "!"}\nlet msg = greet("M")\nmsg','Hello, M!'),
 ('fn fac(n:int) -> int { if n < 2 { return 1 } return n*fac(n-1) } fac(6)','720'),
 ('let n = 0\nwhile n < 6 { n = n+1 }\nn**2','36'),
 ('let total = 0\nfor i in [1,2,3] {total=total+i}\ntotal','6'),
 (emit('a\n"\\b\t'),'a\n"\\b\t')
 ],'esolangs.org/wiki/Inthon')
bad=[b'let x = missing',b'fn f(x:int) { return x+ } f(2)',b'let x = 2\nx(3)']

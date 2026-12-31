import json
def tranquility(s):
 assert s.isascii() and not any(c in s for c in '\b\f\x7f')
 return 'let text = '+json.dumps(s)+'\ntext\n'
wrap={'tranquility':tranquility}
labels={'tranquility':['Tranquility','sz-piotr/tranquility / QuickJS']}
tests=[('let x = 6\nx * 7\n','42'),('let value = "red"\nvalue = "blue"\nvalue\n','blue')]
def register(reg):
 reg('tranquility','qjs',['--std','--script','/tools/teamjsmineqtn-tranquility.js'],tests,'github.com/sz-piotr/tranquility/tree/f54a3428cde1e6343037d623d68e19a8e7508f00')

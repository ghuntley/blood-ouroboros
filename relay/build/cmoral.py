import json
D='__INSERT_TABLE__'
class Source(str):pass
codes=tuple('p%do'%i for i in range(256))
def encode(t):
 return ''.join(codes[n] for n in t.encode())
def picostack(s):
 x=Source(D.join(map(encode,s.split(D)))+'\n')
 x.target=s
 return x
def jambo(x):
 assert x.target.isascii()
 return 'kazi code(c) { rudisha "p"+c.charCodeAt(0)+"o" }\nandika('+json.dumps(x.target)+'.split("").map(code).join(""))\n'
wrap={'picostack':picostack}
labels={'picostack':['PicoStack','cheezbrgr1/picostack']}
def register(reg):
 reg('picostack','cmoralpicostack',[],[('p6p7an\n','13'),('p4dan\n','8'),('p65o\n','A'),(picostack('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/cheezbrgr1/picostack')

D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
class Link(str):pass
def emit(s):
 assert s.isascii()
 o=Link(prefix+D.join(map(table,s.split(D)))+suffix);o.raw=s
 return o
def tags():
 pairs=dict(zip(alpha,'ghijklmnopqrstuvw'))
 return [*pairs.items()]+[(v,enc(c)) for c,v in pairs.items()]
prefix=suffix=''
def enc(c):return 'push '+str(ord(c))+'\nprint\n'
def parent(s):
 import json
 from collections import Counter
 keys='ABCDEFGHIJKLMNOPQRSTUVWYZgjklmoqvwxyz'
 a,b=s.raw.split(D)
 codes=dict(zip((c for c,_ in Counter(a+b).most_common() if c not in alpha),keys))
 codes.update({c:c for c in alpha})
 def pack(x):return x.translate({i:codes.get(chr(i),enc(chr(i)).replace('push ','@').replace('\nprint\n','%').translate(str.maketrans(dict(zip('0123456789','!#$&()*+,/'))))) for i in range(128)})
 packed=pack(a)+D+pack(b[:-1])
 q=json.dumps
 body=q(packed)
 def rep(x,y):
  nonlocal body
  body+='.replace('+q(x)+','+q(y)+')'
 for c,k in codes.items():rep(k,'@'+str(ord(c)).translate(str.maketrans('0123456789','!#$&()*+,/'))+'%')
 for i,k in enumerate('!#$&()*+,/'):rep(k,str(i))
 rep('@','push ');rep('%','\nprint\n')
 assert b
 return 'print('+body+'+'+q(enc(b[-1])[:-1])+')\n' 
cases=[('push 6\npush 7\nmult\nprint','*'),('push 65\npop\nleft\nright\npusht\nprint','A'),('push 2\npush 68\nsub\ndup\nprint\nprint','BB'),(emit('Hi!'),'Hi!')]
bad=[b'dup',b'push 0\npush 1\ndiv']

wrap={'mexico':emit}
labels={'mexico':['Mexico','Offline source stack and tape VM / C WASI']}
def register(reg):
 reg('mexico','spr52000d',[],cases,'esolangs.org/wiki/Mexico')

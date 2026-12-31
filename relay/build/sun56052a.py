import json
D='__INSERT_TABLE__'
class Code(str):pass
best={0:''}
queue=[0]
for i in queue:
 for val,op in ((i+1,'i'),(i-1,'d'),(i*i,'s')):
  if 0<=val<=200 and val not in best:best[val]=best[i]+op;queue.append(val)
def op(i):return 'n'+best[i]+'o'
def encode(s):return s.translate({i:op(i) for i in range(128)})
def fish(s):
 assert s.isascii()
 g=Code('0 '+D.join(map(encode,s.split(D))));g.orig=s;return g
wrap={'fish52':fish}
labels={'fish52':['Goldfish','Static function accumulators, dynamic calls and code copying / CPython WASI']}
controls=[('0 iisiiiisiiio','C'),('0 icnicnic\n1 NIISIIIISIIO','BBB'),('0 iisiiiisio','A'),('0 NIISIIIISOoh','@\0')]
negative='0 ?'
def register(reg):reg('fish52','python',['-B','/tools/sun56052a/run.py'],controls,'esolangs.org/wiki/Goldfish')

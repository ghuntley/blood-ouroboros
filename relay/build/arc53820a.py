import json,random,string,spr52059a as src
D=src.D
A=src.alphabet
class Code(str):pass
N=712
alphabet=list(range(N))
random.Random(N).shuffle(alphabet)
idx={x:' '+str(i) for i,x in enumerate(alphabet)}
def nums(x):return x.translate(idx)
def ind(s):
 assert s.endswith('\n')
 z=Code('set 712\nprint'+D.join(nums(x) for x in s[:-1].split(D))+'\n')
 z.plain=s.plain
 return z
keys='0123456789 setprin\n'
calls={ord(c):'C'+k for c,k in zip(keys,string.ascii_lowercase)}
def literal(c):
 n=ord(c);r=int(n**.5)
 return 'D'+'x'*r+'c'+'x'*(n-r*r)+'K'
def fish(x):
 assert set(x)<=set(keys)
 return x.translate(calls)
def df(s):
 z=Code(''.join('X'+k+literal(c)+'C' for c,k in zip(keys,string.ascii_lowercase))+D.join(fish(x) for x in s.split(D))+'\n')
 z.plain=s.plain
 return z
wrap=dict(indxd20=ind,dfx20=df)
def expand(d,k):
 return nums(src.ocode(d)) if k=='indxd20' else fish(nums(src.ocode(d)))
def expr(s,k,fn):
 x=s.plain
 chars=sorted(set(x.replace(D,'')+A))
 pool=string.ascii_letters+string.punctuation
 safe=[c for c in pool if c not in A+''.join(expand(c,k) for c in chars)]
 safe=safe[:-1]+[safe[-1]+c for c in safe[:-1]]; assert len(chars)<=len(safe)
 markers=dict(zip(chars,safe))
 expr=json.dumps(D.join(t.translate({ord(c):markers[c] for c in chars}) for t in x.split(D)))
 for a,b in [(c,markers[c]) for c in A]+[(markers[c],expand(c,k)) for c in reversed(chars)]:
    expr=fn+'('+expr+','+json.dumps(a)+','+json.dumps(b)+')'
 return expr
def gql(s):
 header=''.join('X'+k+literal(c)+'C' for c,k in zip(keys,string.ascii_lowercase))
 return 'RETURN '+json.dumps(header+fish('set 712\nprint'))+' || '+expr(s,'dfx20','REPLACE')+' || '+json.dumps(fish(nums('s')+'\n'))+' AS line\n'
labels={'indxd20':['IndXd','Seeded permutation indexing and control flow / CPython WASI'],'dfx20':['Deadfish x','XKCD accumulator and named functions / CPython WASI']}
bad={'indxd20':'set 3\nprint 3','dfx20':'CZ'}
def register(reg):
 reg('indxd20','python',['-B','/tools/arc53820a.py','indxd20'],[('set 712\nprint'+nums('Hi'),'Hi\n'),('set 712\ngt'+nums('AB')+'\njumpz 4\nexit 1\nprint'+nums('C'),'C\n'),('set 712\neql'+nums('AB')+'\nnot\njumpz 5\nprint'+nums('D')+'\nexit','D\n')],'github.com/Notxnorand73/indXd/blob/f4e833bad43023899bf672c2ebb6d782a1336542/indxd.py')
 reg('dfx20','python',['-B','/tools/arc53820a.py','dfx20'],[('XUxKCxxcxxxxcCUCU','AB'),('xxccckxk','01'),('xxxxcddkDdk','140')],'esolangs.org/w/index.php?title=Deadfish_x&oldid=146651')

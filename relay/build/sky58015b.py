import collections,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def num(n):return '|'+'^'*n+'|'
def enc(n):
 forms=[num(n)]
 for i in range(2,13):
  q,r=divmod(n,i)
  forms.append(num(i)+'x'+num(q)+('+'+num(r) if r else ''))
  if r:forms.append(num(i)+'x'+num(q+1)+'-'+num(i-r))
 return '{<'+min(forms,key=len)+'>}\n'
codes={i:enc(i) for i in range(128)}
def table(d):return d.translate(codes)
def emit(s):
 assert s.isascii()
 t=Source(D.join(map(table,s.split(D)))+'\n');t.raw=s
 return t
def tya(t):
 pool='ghijklmnopqrstuvwyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 keys=iter(list(pool)+['~'+k for k in pool]+['?'+k for k in pool])
 counts=collections.Counter(t.raw.replace(D,''))
 tags={k:k for k in A}
 for k,n in counts.most_common():
  if k not in tags:tags[k]=next(keys)
 raw=D.join(s.translate(str.maketrans(tags)) for s in t.raw.split(D))
 body="'"+raw+"'"
 for k in sorted(tags,key=lambda x:(-len(tags[x]),counts[x]+1000000*(x in A))):
  rep=table(k).replace('{','@').replace('}','!').replace('\n',':')
  body+=".replace('"+tags[k]+"', '"+rep+"')"
 for tag,n in zip('@!:',(123,125,10)):
  body+=".replace('"+tag+"', chr("+str(n)+"))"
 return 'print('+body+')\n'
wrap={'exp15':emit}
prior={'tya':tya}
labels={'exp15':['Exp','Unary-count expressions and accumulator / C WASI']}
def register(reg):
 reg('exp15','sky58015b',[],[('{{<|^^|+|^^^|x|^^^^|>}}','20'),('{<|^^^^^^^^^| x |^^^^^^^^|>}','H'),('{{<|^^^^^^|/|^^|>}}@~\n{{<~ + |^^|>}}','35'),('{{<||-|^^|>}}','-2')],'esolangs.org/w/index.php?title=Exp&oldid=114913')

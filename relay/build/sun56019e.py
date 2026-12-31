import collections,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def constants():
 a=['1)-','1']
 for n in range(2,256):
  e=[a[-1]+'1+']
  if n%2==0:e.append(a[n//2]+')+')
  for i in range(2,17):
   if n%i==0 and i<n:e.append(a[n//i]+a[i]+'*')
   if i*i==n:e.append(a[i]+')*')
   if n%(2**i)==0 and i<n:e.append(a[n>>i]+a[i]+'L')
  a.append(min(e,key=len))
 for n in reversed(range(1,255)):
  a[n]=min((a[n],a[n+1]+'1-'),key=len)
 return [v+',' for v in a]
table=constants()
def code(c):return ''.join(table[i] for i in c.encode())
def dyn(d,k):return d.translate({ord(c):code(c) for c in set(d)})
def enc(s):
 x=Source(D.join(dyn(a,None) for a in s.split(D))+'@\n')
 x.raw=s
 return x
def fairbear(x):
 if not isinstance(x,Source):
  import goteamfn
  return goteamfn.fairbear(x)
 s=x.raw;hist=collections.Counter(s.replace(D,'')+A)
 pool=[c for c in string.ascii_letters if c not in A+'L']
 e=pool.pop();keys=pool+[e+c for c in pool]+[e*2+c for c in pool]+[e*3+c for c in pool]+[e*4+c for c in pool]
 mapping=dict(zip([c for c,n in hist.most_common()],keys))
 assert len(mapping)==len(hist)
 body=D.join(t.translate(str.maketrans(mapping)) for t in s.split(D))
 pairs=[(c,mapping[c]) for c in A]+[(mapping[c],code(c)) for c in reversed(mapping)]
 return 'let src = "'+body+'"\n'+''.join('src = replace(src, "'+a+'", "'+b+'")\n' for a,b in pairs)+'print src + "@"\n'
wrap={'ringfire19':enc}
overrides={'fairbear':fairbear}
labels={'ringfire19':['Trapping 100 people in a ring of fire','Single-row stack arithmetic, shifts, box and byte output / CPython WASI']}
reject={'ringfire19':'1,d'}
def register(reg):
 reg('ringfire19','python',['-B','/tools/sun56019e/main.py'],[('1)+)*)*1L1+,@','!'),('1)+pP1+.@','3 '),('1))+=.@','0 '),('1)+1G.@','1 ')],'esolangs.org/w/index.php?title=Trapping_100_people_in_a_ring_of_fire&oldid=205067')

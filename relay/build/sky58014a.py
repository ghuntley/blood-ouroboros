import collections,string,heapq
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Code(str):pass
def paths(n):
 seen={};q=[(0,'',n)]
 while q:
    cost,word,k=heapq.heappop(q)
    if k in seen:continue
    seen[k]=word
    for op,v in [('5',k+1),('6',k-1),('37',k*2),('3E',0)]:
        if 0<=v<256:heapq.heappush(q,(cost+len(op),word+op,v))
 return seen
def steps(s):
 out=''
 while s:
    n=1 if len(s)==1 or s[1]=='3' else 2
    out+='54'+s[:n].ljust(2,'F')+'4 '
    s=s[n:]
 return out
n=51
init='53374 '+steps(paths(2)[n])
ops=paths(n)
def token(k):
 w=ops[k]
 if not w:return '54314 '
 return '54394 '+steps(w)[:-2]+'1 '
tab={k:token(k) for k in range(128)}
def dyn(s,k):return s.translate(tab)
def emit(s):
 assert s.isascii()
 p=Code(init+D.join(t.translate(tab) for t in s.split(D))+'BFFFF\n')
 p.raw=s
 return p
def host(p):
 raw=p.raw
 freq=collections.Counter(raw.replace(D,'')+A)
 pool=[x for x in string.ascii_letters+string.digits+'!%&()*+,-./:;<=>?@[]^_~' if x not in A]
 chars=[x for x,n in freq.most_common() if x not in A]
 mp=dict(zip(chars,pool));mp.update({a:a for a in A})
 assert len(mp)==len(freq)
 body=D.join(t.translate(str.maketrans(mp)) for t in raw.split(D))
 choices=' | '.join('(I"'+mp[c]+'"...->... & O...->"'+tab[ord(c)][::-1]+'"... )' for c in mp)
 return '{B:I,O}I->"'+body+'" & O->"'+init[::-1]+'" & ('+choices+')* & O...->"'+r'\{000a}FFFFB'+'"...\n'
wrap={'xrf14':emit}
prior={'tandem':host}
names={'xrf14':'XRF'}
ids={'xrf14':75646}
labels={'xrf14':['XRF','Checked chunk machine with data-dependent addresses / C WASI']}
bad={'xrf14':'FFFF','tandem':'{B:I,O}(O->x | O->y)'}
def register(reg):
 import atlas15d
 def old(k,v,args,tests,ref):
    reg(k,v,['-B','/tools/sky58014a/tandem.py'],tests+[('{B:I,O}I->aba & ((Ia...->... & O...->x...) | (Ib...->... & O...->y...))*','xyx')],ref)
 atlas15d.register(old)
 reg('xrf14','sky58014a',[],[('5551B','\x03'),('53374 54374 54374 54374 54374 54374 541FF BFFFF','@'),('8B1BF','\0'),('53374 54374 543E4 541FB','\0')],'esolangs.org/wiki/XRF?oldid=75646')

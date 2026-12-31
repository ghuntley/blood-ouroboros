import json,string,spr52059a as prev
A,D=prev.alphabet,prev.D
def one(c):return '-'+str(ord(c))+'|$|'
lut={i:one(chr(i)) for i in range(128)}
def expand(s,k):return prev.wcode(s).translate(lut)
class Program(str):pass
def emit(s):
 t=Program('!0 0 0|'+D.join(x.translate(lut) for x in s.split(D))+'\n')
 t.source=s.plain
 return t
def bridge(s):
 x=s.source
 chars=sorted(set(x.replace(D,'')+A))
 # Assign non-colliding printable symbols for static characters and data.
 safe=[c for c in string.ascii_letters+string.punctuation if c not in A+'-|$']
 safe=safe[:-1]+[safe[-1]+c for c in safe[:-1]]
 assert len(chars)<=len(safe)
 keys=dict(zip(chars,safe))
 text=json.dumps(D.join(t.translate({ord(c):keys[c] for c in chars}) for t in x.split(D)))
 for a,b in [(c,keys[c]) for c in A]+[(keys[c],expand(c,None)) for c in reversed(chars)]:
    text='replace('+text+','+json.dumps(a)+','+json.dumps(b)+')'
 return 'module Main\nimport String (replace)\nexport main() = print('+json.dumps('!0 0 0|'+one('>'))+' ++ '+text+' ++ '+json.dumps('.\n!\n'.translate(lut))+')\n'
wrap={'deque560':emit}
labels={'deque560':['~','Signed deque, conditional insertion and loops / C WASI']}
bad={'deque560':'$|'}
def register(reg):
 reg('deque560','sun56020b',['deque'],[('!0 0 64|++0|%|','65'),('!0 0 0|!0 0 66|!0 0 65|{$|}','AB'),('!1 1 12|#0 1 80|~|$|','P'),('!0 0 3|-42|%|','42')],'esolangs.org/w/index.php?title=~&oldid=37361')

from collections import Counter
import string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Code(str):pass
def cell(n):
 return '+'+str(n)+' < +'+str(256-n)+' '
def table(s):return s.translate({ord(c):cell(ord(c)) for c in set(s)})
def lottery(t):
 t=t.encode().decode("latin1")
 assert '\0' not in t
 z=Code('1 . '+D.join(map(table,t.split(D)))+';\n')
 z.raw=t
 return z
def berlin(v):
 # Reserve decimal digits for arithmetic operands and a disjoint alphabet for compressed static bytes.
 x=v.raw
 counts=Counter(x.replace(D,''))
 other=[c for c,_ in counts.most_common() if c not in A]
 pool=[c for c in string.ascii_letters if c not in A]
 keys=pool[:-4]+[i+j for i in pool[-4:] for j in pool[:-4]]
 chars='0123456789'+''.join(other)
 tokens=dict(zip(chars,keys));assert len(tokens)==len(chars)
 enc=str.maketrans({c:tokens[c] for c in other})
 raw=D.join(t.translate(enc) for t in x.split(D))
 repl=[(c,tokens[c]) for c in '0123456789']
 repl.extend((tokens.get(c,c),cell(ord(c))) for c in sorted(list(A)+other,key=lambda c:(-len(tokens.get(c,c)),counts[c]+(250000 if c in A else 0))))
 repl.append(('@','1'))
 expr='x "@ . '+raw+r'\x3b"'
 for a,b in repl:expr+=' x x.replaceAll("'+a+'" "'+b+'")'
 return 'let(['+expr+'] log(x))\n'
wrap={'lottery38':lottery}
hosts={'berlin':berlin}
k='lottery38'
records={k:('𝔯𝔦𝔊𝔤𝔈𝔇 𝔩𝔒𝔱𝔗𝔢𝔯𝔜','esolangs.org/w/index.php?oldid=197508','Weighted graph, byte arithmetic, jumps and ticket scheduling',[
 ('1 . +52 < ;','4'),('1 . +250 +71 < ;','A'),('1 . . |0:1:4 +65 ^ +66 < ;','B'),('1 . +3 < -1:2 ;','\3\2\1')],'1 . +oops ;')}
labels={k:[n,f+' / CPython WASI'] for k,(n,r,f,t,b) in records.items()}
def register(reg):
 for k,(n,r,f,t,b) in records.items():reg(k,'python',['-B','/tools/sky58038b/main.py',k],t,r)

import json
D='__INSERT_TABLE__'
def lap(s):
 return 'def str main() return '+json.dumps(s)+'; end'
def trans(s):
 return ''.join('io<-$%02X'%c for c in s.encode())
class Encoded(str):pass
def te(s):
 t=Encoded(D.join(map(trans,s.split(D))))
 t.target=s.raw
 return t
def grr(s):
 t=s.target
 assert not set(t).intersection(' []\nΏλΞΩ')
 alphabet=''.join(sorted(set(t+'0123456789abcdefX')))
 return '[Ώ <- Ξ'+t+'Ω\n'+'\n'.join('Ξ'+a+' <- '+trans(stac(a))+'Ξ' for a in alphabet)+'\nΞΩ <- λ]'
def stac(s):
 return ''.join(str(x)+'o' for x in s.encode())
def sta(s):
 t=Encoded(D.join(map(stac,s.split(D))))
 t.raw=s
 return t
def dynamic(d,name):
 code=stac if name=='staccues' else lambda c:trans(stac(c))
 return d.translate({i:code(chr(i)) for i in range(128)})
wrap={'lapyst':lap,'grr506':grr,'transio':te,'staccues':sta}
data={
'lapyst':('Lapyst','Typed locals, conditional and scalar returns','lang.lapyst.dev/language/ref/syntax/declarations',[
 ('def int main() var int x = 6; return x*7; end','42'),
 ('def str main() if 2+3>4 then return "yes"; else return "no"; end end','yes'),
 ('def int main() var str x = "Testing"; return x.len; end','7'),
 (lap('Ξ\n'),'Ξ\n')],'def int main() return "bad"; end'),
'grr506':('Grr','Flat recursive and parameterized string rewriting','esolangs.org/w/index.php?title=Grr&oldid=67555',[
 ('[Ώ <- DUP(abc)\nDUP(x) <- xx]','abcabc'),
 ('[Ώ <- SWAP(A)(B)\nSWAP(x)(y) <- yx]','BA'),
 ('[Ώ <- Axx.\nAx <- 1A\nA. <- λ]','11'),
 ('[Ώ <- AT\nT <- z\nA <- λ]','z')],'[A <- B]'),
'transio':('Transio','Port, deque, bitwise and branching transaction VM','esolangs.org/w/index.php?title=Transio&oldid=117170',[
 ('front1 <- $6 mul <- $7 io <- front1','*'),
 ('front1 <- $41 back1 <- $42 io <- back1 io <- back1','BA'),
 ('a <- $61 ip <- $2 io <- $30 io <- a','a'),
 ('front1 <- $20 shl <- $1 add <- $1 io <- front1','A')],'io <- $'),
'staccues':('Staccues','Two loop forms, queue, stack and accumulator operations','esolangs.org/w/index.php?title=Staccues&oldid=195132',[
 ('3*{65o}','AAA'),('64,+.o','A'),('7,V3,Vv.nv.n','73'),('4,6,ln','2')],'4*{')}
native={'transio','staccues'}
labels={k:[v[0],v[1]+(' / WASI C' if k in native else ' / CPython WASI')] for k,v in data.items()}
def register(reg):
 for k,(_,desc,ref,tests,bad) in data.items():
  if k in native:reg(k,'ivy50649a',[k],tests,ref)
  else:reg(k,'python',['-B','/tools/ivy50649a/'+k+'.py'],tests,ref)

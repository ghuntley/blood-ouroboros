import json
D='__INSERT_TABLE__'
def digits(i):
 hi,lo=divmod(i,16)
 return '6'+str(hi)+str(min(9,lo))+('00'+str(lo-9) if lo>9 else '')+'8'
def pearcode(s):return s.translate({i:'<%d\n'%i for i in range(128)})
def heckcode(s):
 assert s.isascii()
 return s.translate({i:digits(i) for i in range(128)})
class Source(str):pass
def stage(base,before,after,text):
 r=Source(text);r.base=base;r.first=before;r.last=after;return r
def heckivy(s):
 return stage(s,'','',D.join(heckcode(x) for x in s.split(D)))
def frame(s,a,b):
 return stage(s.base,a+s.first,s.last+b,a+s+b)
def iincivy(s):return frame(s,'1:','OUT')
def tempivy(s):return frame(s,'(',')S')
def starivy(s):
 assert '"' not in s
 return frame(s,'|<P> "', '" [[:P]]')
def pearivy(s):return stage(s.base,s.first,s.last,D.join(pearcode(x) for x in s.split(D)))
def metaivy(s):
 q=json.dumps
 data=','.join(q(pearcode(digits(i))) for i in range(128))
 return ('val tab = Vector.fromList ['+data+'];\nval text = lift '+q(s.base)+';\n'
  'print (run <'+q(pearcode(s.first))+' ^ String.translate (fn c => Vector.sub(tab, Char.ord c)) ~text ^ '+q(pearcode(s.last))+'>);\n')
wrap={f.__name__:f for f in (metaivy,pearivy,starivy,tempivy,iincivy,heckivy)}
def field(d,k):
 code=heckcode(d)
 return pearcode(code) if k=='pearivy' else code
info={
'metaivy':('MetaML','www.usenix.org/legacy/events/dsl99/full_papers/sheard/sheard_html/node3.html','staging, functions and vector lookup',[
 ('val a = lift (3 + 4); print (Int.toString (run <~a * 6>));','42'),
 ('val z = <"wo" ^ "rd">; print (run z);','word'),
 ('val t = Vector.fromList ["A","B"]; print (String.translate (fn c => Vector.sub(t, Char.ord c - 65)) "BAB");','BAB')],'print (run 5);'),
'pearivy':('Pear Wiggler',201213,'unicode output, references, addition and equality',[
 ('<52','4'),('var 1(32,33)\n1 + 1\n<%1==33','\x00'),('var 5(5,6)\n<%5==%5','\x01')],'<%3'),
'starivy':('S*n',154077,'page assignment, composition, arithmetic and printing',[
 ('|<P> "left" <Q> "right" <R>{Q|P} [[:R]]','rightleft'),('|<N>[6*7] [[:N]]','42'),('|<X> "ok" X','ok')],'|[[:X]]'),
'tempivy':('Temporal',190969,'Underload stack plus time shove',[
 ('(A)(B)~*S','BA'),('(xy):*S','xyxy'),('(H)(123)<S','H'),('(Yo)(xyz)<S','Yo')],'(A)~'),
'iincivy':('IINC',8488,'numbered lines, command lists and stack',[
 ('1:2INC 2:41OUT','42'),('1:5PUSH 2:3POP 3:8OUT','5'),('1:3(OUT,2OUT,QUIT) 2:7OUT','35')],'2:3OUT 2:4QUIT'),
'heckivy':('Heck',88974,'hex codons, stack, labels and jumps',[
 ('62000A9','42'),('60040164883016418','A'),('6488645864C864C864F8','HELLO')],'6A')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,r,d,t,e) in info.items()}
def register(reg):
 for k,(n,r,d,t,e) in info.items():
  reg(k,'python',['-B','/tools/ivy50629a/'+k+'.py'],t,'esolangs.org/w/index.php?oldid='+str(r) if isinstance(r,int) else r)

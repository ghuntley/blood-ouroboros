import json
D='__INSERT_TABLE__'
class Src(str):
 def __new__(cls,s,raw):
  v=str.__new__(cls,s);v.raw=raw;return v
def code(s,t):return s.translate(t)
xt={i:'|'+chr(i)+']1 P' for i in range(128)}
rt={i:'\1'+chr(i)+'\6' for i in range(128)}
ut={i:'r1 %03d;outc;'%i for i in range(128)}
def cells(s):
 assert len(s)%2==0
 return ''.join(s[j:j+2]+'\n' for j in range(0,len(s),2)).replace(' ','_')
def layout(s):
 return '_p    _0    _!\n$o    #o    st\np_    p_    r_\nA_    ms    op\n=_    g_\nr1    op\n=;    A_\nr2\n=;\n'+s
tables={'xx16':xt,'rename16':{i:x.translate(rt) for i,x in xt.items()},'unasm16':ut,'popcrn':{i:cells(x) for i,x in ut.items()}}
def enc(d,k):return d.translate(tables[k]) if k in tables else d
def es(s,t,raw):return Src(D.join(t(x) for x in s.split(D)),raw)
def xx(s):return es(s,lambda x:x.translate(xt),s)
def ren(s):return es(s,lambda x:x.translate(rt),s.raw)
def un(s):return Src('r1=;r2=;'+D.join(x.translate(ut) for x in s.split(D)),s)
def pop(s):return Src(layout(D.join(map(cells,s[8:].split(D)))),s.raw)
fmt='r1\n_%d\n%02d\n;o\nut\nc;\n'
def cilk(s):
 return 'int cilk_main() { char s[]='+json.dumps(s.raw)+'; printf('+json.dumps(layout(''))+'); for(int i=0;i<strlen(s);i++){ cilk_spawn printf('+json.dumps(fmt)+',s[i]/100,s[i]%100); cilk_sync; } }'
def upc(s):
 f='|%c]1 P'.replace('%c','@').translate(rt).replace('@','%c')
 return 'int main() { char s[]='+json.dumps(s.raw)+'; if(MYTHREAD==0) { for(int i=0;i<strlen(s);i++){ printf('+json.dumps(f).replace('\\u0001','\\001').replace('\\u0006','\\006')+',s[i]); } } upc_barrier; }'
wrap={'upc16':upc,'rename16':ren,'xx16':xx,'cilk16':cilk,'popcrn':pop,'unasm16':un}
names=['Unified Parallel C','Rename','Xⁿxₙ','Cilk++','P0pCrn','Unasm']
refs=['upc.lbl.gov/lang-overview.shtml','esolangs.org/w/index.php?title=Rename&oldid=98151','esolangs.org/w/index.php?title=X%E2%81%BFx%E2%82%99&oldid=171944','rosettacode.org/wiki/Category:Cilk%2B%2B?oldid=145498','esolangs.org/w/index.php?title=P0pCrn&oldid=115579','esolangs.org/w/index.php?title=Unasm&oldid=104821']
desc=['two-thread SPMD and barriers','binary stack and opcode renaming','circular tape, moves and concatenate','fork-join printf loop','columnar string variables and messages','two-register arithmetic and compare']
labels={k:[name,'Independent '+d+' / '+('CPython' if k in ('upc16','cilk16') else 'C')+' WASI'] for k,name,d in zip(wrap,names,desc)}
def pc(x):
 assert len(x)>=4 and len(x)%2==0
 header=layout('').split('r1    op')[0]
 return header+x[:2]+'    op\n'+x[2:4]+'    A_\n'+cells(x[4:])
controls={
'upc16':[('int main() { printf("%d",MYTHREAD); upc_barrier; printf("%d",THREADS); }','0122'),('int main() { if(MYTHREAD==1) { printf("%d",THREADS+3); } }','5'),('int main() { if(MYTHREAD==0) { printf("A"); } upc_barrier; if(MYTHREAD==1) { printf("B"); } }','AB')],
'rename16':[('\1A\4B\3\6\6','ABAB'),('\1a\1b\7\16\6','ba'),('\1Q\17\1\5','Q')],
'xx16':[('|b]1 P> P','bA'),('|x]$P','Ax'),('|Y]1 ^YP> P','A')],
'cilk16':[('int cilk_main() { cilk_spawn printf("%d",7*6); cilk_sync; }','42'),('int cilk_main() { char s[]="XY"; for(int i=0;i<strlen(s);i++){ cilk_spawn printf("%c",s[i]); cilk_sync; } }','XY'),('int cilk_main() { cilk_spawn printf("%d",9%4); cilk_sync; printf("!"); }','1!')],
'popcrn':[(pc('Test'),'Test'),(pc('hi_X'),'hi X'),(pc('Word')+'      ms\n      g_\n      op\n      A_\n','WordWord')],
'unasm16':[('r1 6;r2 7;r1*;out','42'),('r2 66;swap;r1-;outc','A'),('r1 1;r2 3;cmp;out;swap;out','3')]}
negative=dict(zip(wrap,['int main() { bogus; }','\6','1','int cilk_main() { xxx; }',pc('Word').replace('A_','X_',1),'r1 7;r2=;r1/']))
def register(reg):
 for k,r in zip(wrap,refs):
  vm,args=('python',['-B','/tools/ivy50616a/parallel.py',k]) if k in ('upc16','cilk16') else ('ivy50616a',[k])
  reg(k,vm,args,controls[k],r)

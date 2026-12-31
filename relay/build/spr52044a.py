import json,string
D='__INSERT_TABLE__'
def tape(s):
 return s.translate({x:str(x)+',' for x in range(1,128)})
def stackcode(s):
 return s.translate({x:'~'+chr(x)+'=' for x in range(1,128)})
reg=dict(zip('0123456789,t.!\ni>ouag~=',string.ascii_lowercase))
init=''.join(v+'+'*ord(c) for c,v in reg.items())
def music(s):
 return s.translate({ord(c):v+'!' for c,v in reg.items()})
class Program(str):pass
def turina(s):
 assert s.isascii() and s.endswith('\n') and '\0' not in s
 y=Program('t.!'+D.join(tape(x) for x in s[:-1].split(D))+'10!.0\ni.>0.outa\ng.2')
 y.raw=s[:-1]
 return y
def stack(s):
 y=Program(D.join(stackcode(x) for x in s.split(D)))
 y.raw=s.raw
 return y
def bitoven(s):
 y=Program(init+D.join(music(x) for x in s.split(D)))
 y.raw=s.raw
 return y
def cmain(body):
 return 'int printf(const char *, ...); int main(void){'+body+'return 0;}\n'
def table(d,n):
 q=tape(d)
 if n=='turina44':return q
 q=stackcode(q)
 return music(q) if n=='bitoven44' else q
def upc(s):
 head=init+music(stackcode('t.!'))
 tail=music(stackcode('10!.0\ni.>0.outa\ng.2'))
 alph=sorted(set(s.raw.replace(D,'')+'0123456789abcdefX'))
 codes=','.join('['+str(ord(c))+']='+json.dumps(table(c,'bitoven44')) for c in alph)
 return cmain('char s[]='+json.dumps(s.raw)+'; char *tab[128]={'+codes+'}; int i; if(MYTHREAD==0) printf("'+head+'"); upc_barrier; upc_forall(i=0;s[i];i++;0) printf(tab[(int)s[i]]); upc_barrier; if(MYTHREAD==0) printf("'+tail+'"); ')
wrap={'upcs44':upc,'bitoven44':bitoven,'tilde44':stack,'turina44':turina}
labels={'upcs44':['UPC','Two-thread Unified Parallel C affinity loop and barrier interpreter / CPython WASI'],'bitoven44':['Bitoven','Textual register and loop interpreter / CPython WASI'],'tilde44':['~-=+:;@!','Stack combinators and absolute jumps / CPython WASI'],'turina44':['Turina','Mutable integer tape and conditional state transitions / CPython WASI']}
refs={'upcs44':'upc.lbl.gov/publications/upc_spec_1.2.pdf','bitoven44':'esolangs.org/w/index.php?title=Bitoven&oldid=66761','tilde44':'esolangs.org/w/index.php?title=~-%3D%2B:;@!&oldid=182913','turina44':'esolangs.org/w/index.php?title=Turina&oldid=183212'}
controls={
'upcs44':[(cmain('int i; upc_forall(i=0;i<6;i++;i) printf("%d",MYTHREAD);'),'010101'),(cmain('if(MYTHREAD==1) printf("A"); upc_barrier; if(MYTHREAD==0) printf("B");'),'AB'),(cmain('int i; upc_forall(i=0;i<3;i++;0) printf("%d",i*THREADS);'),'024'),(cmain('char s[]="aba"; char *tab[128]={[97]="hello",[98]="!"}; int i; upc_forall(i=0;s[i];i++;1) printf(tab[(int)s[i]]);'),'hello!hello')],
'bitoven44':[('a+++[aa-b++]b!','\x06'),('A-A++A!','\x01'),('a'+'+'*65+'a!a++a!','AC'),('x+x?x!','\0')],
'tilde44':[('~A~ -+=','!'),('~!:+=','B'),('~A:~A@=','A'),('~Q~Z~\x01;=','Q')],
'turina44':[('t.!64,66!.0\ni.any.inc\ni.>0.outa\ng.3','AB'),('t.!7!.0\ni.any.mul.6\ni.any.out','42'),('t.!64!.0\nf.0.1\ni.any.outa','A'),('t.!65,0,90!.0\ni.>0.outa\ng.2','A')]}
negative={'upcs44':cmain('printf("%d",unknown);'),'bitoven44':'[aa+','tilde44':'=','turina44':'t.!10!.0\nj.-1\ni.any.out'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spr52044a/main.py',k],controls[k],refs[k])
def pikt(s):
 assert s.endswith('\n') and not set('\n#$\\')&set(s[:-1])
 return 'Signal begin output "'+s[:-1].replace('"','" . $char(34) . "')+'"\n'
wrap['pikt44']=pikt
labels['pikt44']=['PIKT','PIKT begin/end sections, variables, arithmetic and stdout / CPython WASI']
refs['pikt44']='fossies.org/linux/pikt/lib/configs_samples/files/doc_pikt_ref_files.cfg'
controls['pikt44']=[('Trial begin\nset #x = 7 * 6\noutput $text(#x)','42\n'),('Title begin\nset $s = "line"\noutput $s . $char(33)','line!\n'),('Trial begin\nset #n = 70\nset #n += 1\noutput $char(#n)\nend\noutput "bye"','G\nbye\n')]
negative['pikt44']='Birth begin output $missing'
def sk8(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'sendToLog '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap['sk844']=sk8
labels['sk844']=['SK8','SK8Script listener, collections and iteration / CPython WASI']
refs['sk844']='upload.wikimedia.org/wikipedia/commons/e/e1/SK8_UserGuide.pdf'
controls['sk844']=[('repeat with i from 2 to 4\nsendToLog i * 2\nend repeat','4\n6\n8\n'),('repeat with c in {"red","blue"}\nsendToLog c & "!"\nend repeat','red!\nblue!\n'),('repeat with n from 6 to 1 by -2\nsendToLog n\nend repeat','6\n4\n2\n'),('sendToLog "A" & "BC"','ABC\n')]
negative['sk844']='sendToLog undef'
controls['pikt44'].append(('Trial begin output $substitute($substitute("AA","A","BC"),"C","!")','B!B!\n'))

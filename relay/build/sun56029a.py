import json,string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class State(str):pass
def frame(t,**args):
 v=State(t);vars(v).update(args);return v
def emit(s,lut):return D.join(x.translate(str.maketrans(lut)) for x in s.split(D))
# Build short balanced expressions on RunR's value stack
exp={i:str(i) for i in range(10)}
for n in range(10,128):
 opts=[exp[n-x]+'^'+str(x)+'A' for x in range(1,10)]
 opts.extend(exp[n//x]+'^'+str(x)+'M' for x in range(2,10) if n%x==0)
 if n%2==0:opts.append(exp[n//2]+'^A')
 exp[n]=min(opts,key=len)
rr={chr(i):x+'O' for i,x in exp.items()}
def runr29(s):return frame('S'+emit(s,rr)+'F',base=s)
ops=dict(zip('0123456789^AMSOF',string.ascii_lowercase))
def signature(x,c):
 return x+' 0 : alloc 2 copy*[+]=c 0 0 '+str(ord(c))+' printc* 0 free* 0 : '
h='copy*[+]=c 3 printc* 1 alloc 1 free* 1 '
def cion29(s):
 # Emit a table of subroutines for common words and one for each instruction.
 proc=h+''.join(signature(x,c) for c,x in ops.items())
 def calls(y):return ''.join(ops[x]+' ' for x in y)
 chars=sorted(set(s.base.replace(D,'')).difference(alpha))
 ids=[a+b for a in string.ascii_lowercase for b in string.ascii_lowercase]
 mapped=dict(zip(alpha+''.join(chars),list(string.ascii_uppercase[:17])+ids))
 proc+=''.join(x+' 0 : '+calls(rr[c])+': ' for c,x in mapped.items())
 lut={c:x+' ' for c,x in mapped.items()}
 head=proc+'main 0 : '+calls('S')
 return frame(head+emit(s.base,lut)+calls('F')+':',raw=s.base,head=head,lut=lut,tail=calls('F')+':')
def cofield(d):return d.translate(str.maketrans({c:x+' ' for c,x in zip(alpha,string.ascii_uppercase)}))
# Prepare a small fixed tape. A duplicated pointer selects a character.
charset='IHGFEDCBA JKLMNOPQ'+string.ascii_lowercase+'0123456789:*=+[]'
origin=charset.index(' ')
prefix='>'.join('+'*ord(c) for c in charset)+'<'*(len(charset)-origin-1)
def select(c):
 v=charset.index(c)-origin
 return '"'+'>'*v+'<'*(-v)+'.#' if v else '.'
st={c:select(c) for c in charset}
sttab={c:select(x)+'.' for c,x in zip(alpha,string.ascii_uppercase)}
def stack29(s):return frame(prefix+emit(s,st),src=s)
def espro29(s):
 def loop(t,laws):
  law=['se signo egalas '+repr(c)+', Eldonu '+json.dumps(v) for c,v in laws.items()]
  return 'por ia signo en "'+t+'":\n'+',\n'.join(law[:-1])+' kaj\n'+law[-1]
 h=s.src.head
 head=loop(h,{c:st[c] for c in sorted(set(h))})
 keys=[c for c in string.ascii_letters+string.digits+string.punctuation if c not in alpha and c not in ("'",'"',chr(92))]
 sub=dict(zip(list(s.src.lut)[len(alpha):],keys))
 assert len(sub)==len(s.src.lut)-len(alpha)
 laws={sub.get(c,c):emit(t,st) for c,t in s.src.lut.items()}
 body=loop(emit(s.src.raw,sub),laws)
 return 'statike Montri jene:\nEldonu "'+prefix+'",\n'+head+',\n'+body+' kaj\nEldonu '+json.dumps(emit(s.src.tail,st))+'.'
def every29(s):return '"'+s.replace('\\','\\\\').replace('"','\\"')+'".\n'
wrap={f.__name__:f for f in [every29,espro29,stack29,cion29,runr29]}
def field(d,k):
 return {'runr29':lambda:emit(d,rr),'cion29':lambda:cofield(d),'stack29':lambda:emit(d,sttab)}.get(k,lambda:d)()
def es(s):return 'statike Montri jene:\n'+s+'.'
def call(s):return h+'main 0 : '+s+' :'
info={
'every29':('Literally every golflang ever',195611,'stack integers, text, arithmetic and ASCII',[
 ('5!Z','120'),('67&Z','6'),('32%ZZ','32'),("L.'Q.",'!Q')],'.'),
'espro29':('Espro',102692,'Esperanto static methods with assignment, loops, conditional statements and Eldoni',[
 (es('entjera nulo iĝu 2 kaj\nEldonu nulo+5'),'7'),
 (es('Eldonu "ok",\npor ia signo en "abc":\nse signo egalas \'c\', Eldonu "!" kaj\nse signo egalas \'b\', Eldonu "B" kaj\nEldonu "."'),'okB!.'),
 (es('entjera totalo iĝu 3,\ntotalon alkrementu kaj\nEldonu totalon'),'4')],es('Eldonu nekonaton')),
'stack29':('StackPoint',177416,'integer tape with pointer stack and named jumps',[
 ('+'*65+'.','A'),('+'*64+'loop:+.->halt^<loop@halt:','A'),('+'*66+'>+~.' .replace('~','"~<'),'B')],'~'),
'cion29':('Cíonom',103520,'routine frames and standard allocation, indexed copy and output calls',[
 (call('alloc 3 copy*[+]=c 0 1 66 copy*[+]=c 0 0 65 printc* 0'),'AB'),
 (h+signature('say','!')+'main 0 : say say :','!!'),
 (call('alloc 2 copy*[+]=c 0 0 97 copy*[+]=c 0 0 65 printc* 0 free* 0'),'A')],call('alloc 2 copy*[+]=c 0 2 65')),
'runr29':('RunR',97827,'straight lanes with stack arithmetic and conditional skips',[
 ('S8^8M^1AOF','A'),('S7^6MOF','*'),('S9^9M&1@$OF','\x01'),('S7^9M&8$OF','?')],'SvOF')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,r,d,y,z) in info.items()}
def register(reg):
 for k,(n,r,d,tests,neg) in info.items():reg(k,'python',['-B','/tools/sun56029a/'+k+'.py'],tests,'esolangs.org/w/index.php?title='+{'cion29':'C%C3%ADonom'}.get(k,n.replace(' ','_'))+'&oldid='+str(r))

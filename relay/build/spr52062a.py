import json
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
def carry(code,original):
 x=Source(code);x.data=original
 return x
def enc(s,k):
 pattern={'echo62':'send 1 1 {}\nnop\nprint\n','something62':'ADD {}\nMOV 1\n','simplack':'push {}\n'}[k]
 return s.translate({i:pattern.format(i) for i in range(128)})
def emit(s,k):return D.join(enc(t,k) for t in s.split(D))
def echo(s):
 assert s.isascii() and '\0' not in s
 return carry(emit(s,'echo62'),s)
def something(s):
 def phrase(t):return ''.join('ZER\nADD '+str(ord(c))+'\nCHR\n' for c in t)
 back='TAS\nMOV 1\nLBL 1\nCBZ 2\nMOV -1\n'+phrase('send 1 1 ')+'MOV 1\nVAL\nMOV -1\n'+phrase('\nnop\nprint\n')+'MOV 2\nGTO 1\nLBL 2\nHLT\n'
 return carry('MOV 1\n'+emit(s.data,'something62')+back,s.data)
def simplack(s):
 after=s.split(D)[1].split('TAS\n',1)[1]
 chars='MOV 1\nAD'
 seed=enc(chars,'simplack')
 def put(t):return ''.join('output '+str(chars.index(c))+' a\n' for c in t)
 loop=put('ADD ')+'output 8 i\n'+put('\nMOV 1\n')+'pop 8\nif 8 0 goto 16\ngoto 1\npop 8\noutput 8 a\npop 8\nif 8 0 goto 21\ngoto 17\nexit\n'
 assert loop.count('\n')==21
 front='goto 22\n'+loop+seed
 tail='push 0\n'+put('MOV 1\n')+'goto 1\n'
 text=s.data+chr(0)+'TAS\n'+after
 return carry(front+emit(text,'simplack')+tail,(front,text,tail))
def record(i,mode):
 code='01 %02x 0d'%i if mode=='C' else '01 70 0d 01 75 0d 01 73 0d 01 68 0d 01 20 0d 01 %02x 0c 01 0a 0d'%i
 assert len(code)<=62
 return code.ljust(62)+'\n'
def encode(t,mode,asm=False):
 return t.translate({i:(" DC C'%s%02x'\n"%(mode,i) if asm else record(i,mode)) for i in range(128)})
def jackass(s):
 h,t,f=s.data
 return carry(encode(h,'C')+D.join(encode(v,'P') for v in t.split(D))+encode(f,'C'),s.data)
def control():
 return """SEND START 0
 BALR 12,0
 USING *,12
 LR 11,14
 OPEN (OUT,(OUTPUT))
 LA 3,DATA
NEXT CLI 0(3),X'00'
 BE DONE
 CLI 0(3),C'P'
 BE NUMBER
 MVC CHAR+3(2),1(3)
 PUT OUT,CHAR
 B ADV
NUMBER MVC PUSH+48(2),1(3)
 PUT OUT,PUSH
ADV LA 3,3(,3)
 B NEXT
DONE CLOSE (OUT)
 BR 11
OUT DCB DSORG=PS,DDNAME=SYSOUT,MACRF=PM,RECFM=F,LRECL=62,BLKSIZE=62
CHAR DC CL62'01 00 0d'
PUSH DC C'"""+record(0,'P')[:31]+"'\n DC C'"+record(0,'P')[31:62]+"'\nDATA DS 0C\n"
end=" DC X'00'\n END SEND\n"
def alc(s):
 h,t,f=s.data
 return carry(control()+encode(h,'C',True)+D.join(encode(x,'P',True) for x in t.split(D))+encode(f,'C',True)+end,s.data)
def dms(s):
 h,t,f=s.data
 def loop(v,x,mode):
  return 'String '+v+' = '+json.dumps(x)+'; for (i = 0; i < len('+v+'); i++) { k = asc(mid('+v+',i,1)); Result(" DC C\''+mode+'" + mid(digits,floor(k/16),1) + mid(digits,mod(k,16),1) + "\'\\n"); } '
 l,r=t.split(chr(0))
 return 'Number i, k; String digits = "0123456789abcdef"; Result('+json.dumps(control())+'); '+loop('head',h,'C')+loop('source',l,'P')+'Result(" DC C\'P00\'\\n"); '+loop('body',r,'P')+loop('tail',f,'C')+'Result('+json.dumps(end)+')'
def box(t):return '{| class="wikitable"\n| '+t+'\n|}\n'
def wiki(s):
 assert ' || ' not in s and '\n' not in s
 return box('&rarr;')+box(s)+box('')+'<br>\n'
def table(d,k):
 if k in ('echo62','something62','simplack'):return enc(d,k)
 if k in ('jackass','alc62'):return encode(d,'P',k=='alc62')
 return d
wrap={'echo62':echo,'something62':something,'simplack':simplack,'jackass':jackass,'alc62':alc,'dms62':dms,'wikitables':wiki}
labels={
'alc62':['ALC','IBM System/360 assembler and fixed-record PUT / C WASI'],
'echo62':['Echo','Discrete pulse and wall machine / C WASI'],
'something62':['Something','Indexed byte tape with branch labels / C WASI'],
'simplack':['Simplack','Integer stack with indexed arithmetic and jumps / C WASI'],
'wikitables':['Wikitables','Single thread grid with unary tables / CPython WASI'],
'jackass':['Jackass','Hexadecimal stack bytecode / C WASI'],
'dms62':['DMS','DigitalMicrograph Script scalar loops and string expressions / CPython WASI']}
refs={'alc62':'github.com/FerGv/lexical-analyzer/blob/630f8dc78692dcbf134fe753c95fa73ead1c8c3e/LANGUAGE.TXT#L'+'664','echo62':'Echo&oldid=91131','something62':'Something&oldid=88961','simplack':'Simplack&oldid=77805','wikitables':'Wikitables&oldid=131237','jackass':'Jackass&oldid=105625','dms62':'rosettacode.org/wiki/Loops/For?oldid=423504#DMS'}
def board(*cells):return ''.join(map(box,cells))+'<br>\n'
def demo(body,constants):
 return "TEST START 0\n OPEN (F,(OUTPUT))\n"+body+" CLOSE (F)\n BR 14\nF DCB DSORG=PS,DDNAME=SYSOUT,MACRF=PM,RECFM=F,LRECL=2,BLKSIZE=2\n"+constants+" END TEST\n"
tests={
'alc62':[(demo(" PUT F,A\n","A DC C'Hi'\n"),'Hi\n'),(demo(" LA 2,B\n MVC A+1(1),0(2)\n PUT F,A\n","A DC C'AZ'\nB DC C'B'\n"),'AB\n'),(demo(" LA 3,A\n LA 3,1(,3)\n CLI 0(3),C'B'\n BE OK\n PUT F,A\nOK PUT F,B\n","A DC C'AB'\nB DC C'42'\n"),'42\n')],
'echo62':[('send 1 1 65\nnop\nprint','A'),('send 3 1 33\nnop\nprint','B'),('send 1 1 64\nnop\nredirect 1 1\nnop\nprint','@')],
'something62':[('ADD 69\nSUB 4\nCHR','A'),('ADD 3\nLBL 1\nVAL\nSUB 1\nCBZ 2\nGTO 1\nLBL 2\nHLT','321'),('ADD 42\nMOV 2\nADD 55\nTAS\nVAL','42')],
'simplack':[('push 37\npush 5\nincrease 0 $1\noutput 0 i','42'),('push 66\npush 65\npop 0\noutput 0 a','A'),('push 1\noutput 0 i\nincrease 0 1\nif 0 4 goto 5\ngoto 1\nexit','123')],
'wikitables':[(board('&rarr;','A','B',''),'AB'),(board('&rarr;','0 || 9','.',''),'9'),(board('&rarr;','0 || 6','7 || 8\n|-\n| 6 || 42','.',''),'42')],
'jackass':[('01 06 01 07 09 0c','42'),('01 41 0d 06 01 01 07 0d','AB'),('01 03 01 05 03 08 0c','2')],
'dms62':[('Number i\nfor (i = 1; i <= 4; i++)\n{\nResult(i*i)\n}','14916'),('String s = "abc"\nResult(asc(mid(s,1,1)))','98'),('Number v = 42\nResult("n=" + v + "\\n")','n=42\n')]}
bad={'alc62':demo(' B MISSING\n',''),'echo62':'send 0 1 2','something62':'GTO 4','simplack':'pop 0','wikitables':box('&rarr;'),'jackass':'07','dms62':'Result(missing)'}
def register(reg):
 for k in wrap:
  c=k in ('echo62','something62','simplack','jackass','alc62')
  r=refs[k]
  reg(k,'spr52062a' if c else 'python',[k] if c else ['-B','/tools/spr52062a/run.py',k],tests[k],r if '/' in r else 'esolangs.org/w/index.php?title='+r)

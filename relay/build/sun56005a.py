D='__INSERT_TABLE__'
class Frame(str):pass
def eenc(i):return '<:%02X:~$'%i
def name(i):return 'Q'+chr(65+i//26)+chr(65+i%26)
def penc(i):return 'PUT '+name(i)+'\n'
def trans(s,f):return s.translate({i:f(i) for i in range(128)})
def expand(s,f):
 assert s.isascii()
 x=Frame(D.join(trans(y,f) for y in s.split(D)));x.raw=s;return x
def num(i):
 if i<10:return ['SUB ONE ONE','ONE','TWO','ADD ONE TWO','ADD TWO TWO','SUB SIX ONE','SIX','ADD SIX ONE','ADD SIX TWO','SUB TEN ONE'][i]
 return 'ADD MUL TEN '+num(i//10)+' '+num(i%10)
def prg(s):
 raw=s.raw
 codes=sorted(set(map(ord,raw.replace(D,'')+'0123456789abcdefX')))
 hdr=''.join('VAR ARR CHR '+name(i)+'\n' for i in codes)
 hdr+=''.join('SET '+name(i)+' ARR '+' '.join(num(ord(c)) for c in eenc(i))+' END\n' for i in codes)
 hdr+='\n'*(-len(hdr)%8)
 x=Frame(hdr+expand(raw,penc));x.raw=raw;x.hdr=hdr;return x
def call(i):return '@C%02X'%i
def emit(s):return ''.join('.T%02X'%ord(c) for c in s)
def ssl(s):
 codes=sorted(set(map(ord,s.raw.replace(D,'')+'0123456789abcdefX')))
 letters=sorted(set(s.hdr+''.join(penc(i) for i in codes)))
 head='OUTPUT: '+' '.join('T%02X=%d'%(ord(c),ord(c)) for c in letters)+'; RULES Main:'+emit(s.hdr)
 tail='; '+''.join(call(i)[1:]+':'+emit(penc(i))+';' for i in codes)+' END'
 x=Frame(head+expand(s.raw,call)+tail);x.raw=s.raw;x.head=head;x.tail=tail;return x
def vert(s):
 assert '"' not in s and "'" not in s and '\n' not in s
 return s[::-1].translate({i:chr(i)+'\n' for i in range(128)})
def rain(s):
 begin='0\n"\n'+vert(s.tail)
 begin=':\n'*(-len(begin)//2%4)+begin
 end=vert(s.head)+'"\n: ;\n| <\n^ :\n? $\n; :\n> |\n;\n'
 end=end.ljust((len(end)+7)//8*8)
 x=Frame(begin+D.join(vert(trans(y,call)) for y in reversed(s.raw.split(D)))+end)
 x.raw=s.raw;x.hdr=begin;x.end=end;return x
def asm(s):
 return """MAIN CSECT
         OPEN (OUT,(OUTPUT))
         LARL 6,HEAD
         LGFI 7,%d
HLOOP    MVC BUF(8),0(6)
         PUT OUT,BUF
         LA 6,8(6)
         BCT 7,HLOOP
         LARL 2,INPUT
         LARL 3,MAP
         LGFI 4,SIZE
         AR 2,4
         AGHI 2,-1
LOOP     XR 5,5
         IC 5,0(2)
         SLL 5,3
         AR 5,3
         MVC BUF(8),0(5)
         PUT OUT,BUF
         AGHI 2,-1
         BCT 4,LOOP
         LARL 6,TAIL
         LGFI 7,%d
TLOOP    MVC BUF(8),0(6)
         PUT OUT,BUF
         LA 6,8(6)
         BCT 7,TLOOP
         CLOSE (OUT)
         BR 14
OUT      DCB DDNAME=OUT,DSORG=PS,MACRF=PM,RECFM=F,LRECL=8
BUF      DS CL8
HEAD     DC X'%s'
TAIL     DC X'%s'
MAP      DC X'%s'
INPUT    DC CA'%s'
SIZE     EQU *-INPUT
         END MAIN
"""%(len(s.hdr)//8,len(s.end)//8,s.hdr.encode().hex().upper(),s.end.encode().hex().upper(),''.join(vert(call(i)) for i in range(128)).encode().hex().upper(),s.raw.replace('&','&&').replace("'","''").replace("\n","'\n         DC X'0A'\n         DC CA'"))
wrap=dict(hlasm05=asm,rain05=rain,ssl05=ssl,prg05=prg,e0815=lambda s:expand(s,eenc))
def table(d,name):
 if name=='ssl05':return trans(d,call)
 if name=='rain05':return vert(trans(d,call))
 return trans(d,penc if name=='prg05' else eenc)
def records(n,text):
 return """MAIN CSECT
 OPEN (OUT,(OUTPUT))
 LARL 2,STR
 LGFI 3,%d
COPY MVC BUF(1),0(2)
 PUT OUT,BUF
 LA 2,1(2)
 BCT 3,COPY
 CLOSE (OUT)
 BR 14
OUT DCB DDNAME=OUT,DSORG=PS,MACRF=PM,RECFM=F,LRECL=1
BUF DS CL1
STR DC CA'%s'
 END MAIN
"""%(n,text)
labels={
'rain05':['Rain','Bidirectional stack grid, nested calls, string mode and arithmetic / CPython WASI'],
'ssl05':['S/SL','Output token declarations, rule calls, return and emission / CPython WASI'],
'hlasm05':['HLASM','CSECT storage, z register instructions, branches and fixed-record output / CPython WASI'],
'prg05':['PRG','Three-letter token declarations, numeric prefix expressions and character arrays / CPython WASI'],
'e0815':['0815','Register rotations, queue, arithmetic and ASCII output / CPython WASI']}
refs=['esolangs.org/w/index.php?title=Rain&oldid=91461','www.zmailer.org/zman/zapp-ssl-lang.shtml','publib.boulder.ibm.com/epubs/pdf/asmr1010.pdf','esolangs.org/w/index.php?title=PRG&oldid=175837','esolangs.org/w/index.php?title=0815&oldid=138882']
tests={
'rain05':[('\n'.join('23+#;'),'5'),('\n'.join('63*^+#;'),'36'),('1 ;\n> |\n# ;\n;','1')],
'ssl05':[('OUTPUT: A=65 B; RULES M: .B.A; END','BA'),('OUTPUT: LL=76; RULES M: @L@L; L: .LL; END','LL'),('OUTPUT: A=65; RULES M: @K; K: .A >> .A; END','A')],
'hlasm05':[(records(2,'Page'),'Pa'),(records(3,'Box').replace('LA 2,1','LA 2,0'),'BBB'),(records(3,'aBcDe').replace('LA 2,1','LA 2,2'),'ace')],
'prg05':[('PUT ARR MUL SIX TEN END','<'),('VAR CHR ABC\nSET ABC POW TWO SIX\nPUT ARR ABC ADD ABC ONE END','@A'),('VAR ARR CHR KEY\nSET KEY ARR ADD SIX TEN END\nPUT KEY PUT KEY','\x10'*2)],
'e0815':[('<:40:x<:1:+$','A'),('<:6:x<:B:*$','B'),('<:43:~><:01:{~$','C')]}
def register(reg):
 for k,ref in zip(labels,refs):reg(k,'python',['-B','/tools/sun56005a/execute.py',k],tests[k],ref)

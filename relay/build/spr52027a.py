import json
D='__INSERT_TABLE__'
class Source(str):pass
def code(s,t):
 x=Source(t);x.target=s;return x
def expand(s,f):
 assert s.isascii()
 return D.join(x.translate({i:f(i) for i in range(128)}) for x in s.split(D))
def lout(s):
 assert s.endswith('\n') and all(k not in s for k in ('@End @Verbatim','@Include','@SysInclude'))
 return '@Verbatim @Begin\n'+s+'@End @Verbatim\n'
def swim(s):return 'document where document = '+json.dumps(s)+'\n'
def cbytes(s):return expand(s,lambda i:'putchar('+str(i)+');')
pre='#include <stdio.h>\nvoid main() {\n'
post='\nreturn 0;\n};\n'
def tiny(s):return code(s,pre+cbytes(s)+post)
def nom(s):
 t=s.target
 # The source is a JSON literal embedded in ISWIM. Its control bytes are escaped.
 # Select sentinels outside that text and the raw table and target alphabet.
 one,two=[c for c in '~&|^%:' + chr(1) + chr(2) if c not in t][:2]
 old=sorted(set(t+'0123456789abcdefX'))
 risk=set('putchar();0123456789')
 rename={c:one+two*(i+1)+one for i,c in enumerate(sorted(risk))}
 changes=list(rename.items())+[(rename.get(c,c),cbytes(c)) for c in old if c not in risk]+[(rename[c],cbytes(c)) for c in rename]
 repl=''.join('replace '+json.dumps(c)+' '+json.dumps(v)+';\n' for c,v in changes)
 return 'begin {\nadd '+json.dumps(pre)+'; print; clear;\nadd '+json.dumps(t)+';\n'+repl+'print; clear; add '+json.dumps(post)+'; print; quit;\n}\n'
def vsbytes(s):return expand(s,lambda i:'!'+str(i)+')')
def vs(s):return code(s,vsbytes(s)+'#\n')
def cycle(t):
 assert '@' not in t
 return 'p'+t+'@'*(len(t)+1)+'o'
def at(s):return code(s,D.join(cycle(t) for t in s.split(D))+'\n')
def xliteral(t):
 assert '~q' not in t and '~n' not in t
 text=t.replace('"','~q').replace('\n','~n')
 return 'StrTran(StrTran("'+text+'","~q",Chr(34)),"~n",Chr(10))'
def xd(s):
 a,b=s.target.target.split(D)
 def loop(v,last=False):
  return '''src := '''+xliteral(v)+'''
out := "p"
FOR i := 1 TO Len(src)
   out += "!" + LTrim(Str(Asc(SubStr(src,i,1)))) + ")"
NEXT
'''+('out += Chr(35) + Chr(10)\n' if last else '')+'''result += out + Replicate("@",Len(out)) + "o"
'''
 return '''PROCEDURE Main()
LOCAL src AS STRING
LOCAL out AS STRING
LOCAL result := ""
LOCAL i AS INT
'''+loop(a)+loop('`22'+D).replace('i := 1','i := 4')+loop(b,True)+'''
QOut(result)
RETURN
'''
wrap=dict(xdev27=xd,atlang27=at,varsig27=vs,nom27=nom,tinyc27=tiny,iswim27=swim,lout27=lout)
def table(d,k):
 if k=='atlang27':return cycle(vsbytes(d))
 if k=='varsig27':return vsbytes(d)
 if k=='tinyc27':return cbytes(d)
 return d
labels={k:[n,d+' / CPython WASI'] for k,n,d in [
('xdev27','XDev','Procedures, locals, nested iteration, string expressions'),
('atlang27','AT','Command and function stacks with print and cycle'),
('varsig27','Varsig','Tape and stack with byte arithmetic'),
('nom27','Nom','Workspace, tape and literal replacements'),
('tinyc27','--C-=C-C--','Void variables, arithmetic and character output'),
('iswim27','ISWIM','Where expressions, functions and arithmetic'),
('lout27','Lout','Text composition, simple symbol definitions and verbatim objects')]}
def prog(b):return 'PROCEDURE Main()\n'+b+'\nRETURN\n'
def nb(b):return 'begin { '+b+' quit; }'
tests={
'xdev27':[(prog('LOCAL i AS INT\nLOCAL a := 2\nFOR i := 1 TO 3\na += i\nNEXT\nQOut(a)'),'8\n'),(prog('QOut(Chr(65) + Replicate("b",3))'),'Abbb\n'),(prog('LOCAL x := "tiger"\nQOut(StrTran(x,"ig","ow"))'),'tower\n')],
'atlang27':[('abc@@@ppp','abc'),('pqrs@@@@o','qrs'),('zpq@@@pppXY@@pp','zpqXY'),('pYES@@@@opNO@@@o','YESNO')],
'varsig27':[('!60~+5!)#','A'),('!65:))#','AA'),('+70]+69!)[!)#','EF')],
'nom27':[(nb('add "bar"; replace "a" "ee"; print;'),'beer'),(nb('add "a"; put; add "b"; get; print;'),'aba'),(nb('add "xx"; replace "x" "y"; replace "y" "!"; print;'),'!!')],
'tinyc27':[(pre+'void a = 61, b = 4; putchar(a+b);'+post,'A'),(pre+'void n = 105; n=n-1; putchar(n);'+post,'h'),(pre+'putchar(6+60);putchar(67);'+post,'BC')],
'iswim27':[('x+1 where x = 5','6'),('double(9) where double(n) = n * 2','18'),('name where name = "local"','local')],
'lout27':[('def @Tea { Earl Grey }\n@Tea with milk\n','Earl Grey with milk\n'),('def @A { x }\ndef @B { @A@A }\n@B','xx'),('def @A { once }\n@A@PP@A','once\nonce')]}
bad={'xdev27':prog('QOut(missing)'),'atlang27':'x@@p','varsig27':'?','nom27':'begin { bogus; }','tinyc27':pre+'putchar(missing);'+post,'iswim27':'x where a = 2','lout27':'@Undeclared'}
refs={'xdev27':'rosettacode.org/wiki/Loops/For?oldid=423504#XDev','nom27':'rosettacode.org/wiki/Hello_world/Text?oldid=423581#Nom','lout27':'archive.debian.org/debian/pool/main/l/lout/lout_3.39.orig.tar.gz','iswim27':'en.wikipedia.org/w/index.php?title=ISWIM&oldid=1359705686'}
for k,n in [('varsig27',76532),('tinyc27',35509),('atlang27',100740)]:refs[k]='esolangs.org/w/index.php?oldid='+str(n)
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spr52027a/main.py',k],tests[k],refs[k])

def pano(s):
 # Bound the depth of the generated BASIC concatenation expressions.
 from ivy50627a import pano as original
 body=original(s)
 if body.count('chr$(')<24:return body
 head,assignment,tail=body.split('\n',2)
 import re
 parts=re.split(r'("\+chr\$\(\d+\)\+")',assignment[3:])
 lines=[]
 for idx in range(0,len(parts),32):
  chunk=''.join(parts[idx:idx+32])
  lines.append(('s$=' if idx==0 else 's$=s$+"')+chunk+('"' if idx+32<len(parts) else ''))
 return head+'\n'+'\n'.join(lines)+'\n'+tail

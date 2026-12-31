import string
D='__INSERT_TABLE__'
class Code(str):pass
def sug(s):
 assert not set(s.replace(D,''))-set(string.ascii_uppercase)
 p=Code('H,'+s);p.old=s;return p
def produce(s):
 from sun56048b import producer
 p=producer(s.old)
 assert p.startswith('"')
 return '"H,'+p[1:]
wrap=dict(sugsky38=sug)
hosts=dict(ognl=produce)
wiki='esolangs.org/w/index.php?oldid='
records={'sugsky38':('Sugueziume',wiki+'163872','Self-modifying string queue, interleaving, jumps and substitution',[
 ('DH,ABC,XY','AXBYC '),('KH,HELLO,BABAB','HLO'),('LH,X,LEFT,RIGHT','LEFT'),('RH,AB,AXAB','BXBB'),('QHHH,ABC','CBA'),('JHJH,X,PRINT','PRINT')],'H')}
labels={k:[n,f+' / CPython WASI'] for k,(n,r,f,t,b) in records.items()}
def register(reg):
 for k,(n,r,f,t,b) in records.items():reg(k,'python',['-B','/tools/sky58038a/main.py',k],t,r)

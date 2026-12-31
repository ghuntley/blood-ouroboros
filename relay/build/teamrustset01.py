import teamrustap,teamrustr
D='__INSERT_TABLE__'
chars={n:'set!'+str(n) for n in range(128)}
def encode(s):
 assert s.isascii()
 return s.translate(chars)
class Program(str):pass
def set01(s):
 p=Program(D.join(encode(t) for t in s.split(D)))
 p.source=s
 return p
def squirrel(p):
 src=teamrustap.squirrel(p.source)
 head,sep,rest=src.partition('hex(@"')
 args,tail=rest.rsplit(';print(',1)
 assert sep
 rendered=head.replace('print(','emit(')+sep+args+';emit('+tail
 return 'local pieces=[];for(local k=0;k<128;k++){pieces.append("set!"+k);}function emit(s){local text="";foreach(c in s){text+=pieces[c];if(text.len()>=512){print(text);text="";}}print(text);}' + rendered
wrap={'set01':set01}
labels={'set01':['Set','Local Rust / Set (batch subset)']}
def register(reg):
 reg('set01','teamrustset01',[],[('set!Aset!(A+1)','AB'),('seta3set!Zseta(a-1)[a/0]set?2','ZZZ'),('seta66[a=0]set!X[a/0]set!a','B')],'github.com/somebody1234/Set/tree/4a8f4ef4bb9e62eb46e388a3fe75c59c11ef839b')

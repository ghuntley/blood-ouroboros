from json import dumps as q

D='__INSERT_TABLE__'
def iebel(c):
 return f'{ord(c)} {ord(c)} -2\n'
def bit(c):
 return '>'*15+'<'.join('~'*int(b) for b in f'{ord(c):08b}'[::-1])+'('
def pilas(c):
 n=ord(c)
 return str(n>>4)+''.join(':+1+' if n&(1<<i) else ':+' for i in (3,2,1,0))+'.'
encoders=dict(iebel=iebel,pilas=pilas,bit_tilde=bit)
class Generated(str):
 def __new__(cls,s,fn,suffix=''):
  assert s.isascii() and s.count(D)==1
  item=str.__new__(cls,D.join(''.join(map(fn,part)) for part in s.split(D))+suffix)
  item.target=s
  return item
def wren(item):
 return 'var s='+q(item.target).replace('%','\\%')+"""
var a=[]
for (b in s.bytes) {
a.add("%(b) %(b) -2\\n")
if (a.count==256) {
System.write(a.join())
a=[]
}
}
System.write(a.join())"""
def golfscript(item):
 table=' '.join(bit(chr(i)) for i in range(128))
 return "'"+table+"' ' '/:z; '"+item.target.replace(chr(92),chr(92)*2).replace("'",chr(92)+"'")+"' {z"+chr(92)+"=}%"
def risor(item):
 s=item.target.replace('"','`+chr(34)+`')
 assert '`' not in item.target
 table=' '.join(pilas(chr(i)) for i in range(128))
 return 'x := `'+s+'`; y:=`'+table+'`.split(` `); out:=[]; for _,c:=range x {out.append(y[ord(c)])}; ``.join(out)+`\n0{0}`'
wrap=dict(wren=wren,risor=risor,golfscript=golfscript,iebel=lambda s:Generated(s,iebel),pilas=lambda s:Generated(s,pilas,'\n0{0}'),bit_tilde=lambda s:Generated(s,bit,'\n'))
rows=[
 ('iebel','IEBEL',('0: 65 65 -2','A'),('66 66 -5\n66 1 -2\n0 0 -1','C')),
 ('pilas','Pilas',(pilas('A')+'\n0{0}','A'),('9~        \n  :+:+.','$')),
 ('bit_tilde','bit~',('>~<(' ,'@'),('~{~}'+bit('K'),'K')),
]
labels={n:[name,'Ouroboros Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  reg(n,'teamrusto',[n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)

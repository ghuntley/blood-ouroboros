from json import dumps as q
D='__INSERT_TABLE__'
def kx(c):return f'k {ord(c)} y '
def code(s):return ''.join(map(kx,s))
def expand(d,name):
 body=code(d)
 return body if name=='kxgxyo' else '.^'*len(body)+'_\n'+body
class K(str):
 def __new__(cls,s):
  assert s.isascii() and s.count(D)==1
  item=str.__new__(cls,D.join(map(code,s.split(D))))
  item.target=s
  return item
def tile(item):
 left,right=item.split(D)
 t=str.__new__(K,left+'.^'*len(left)+'~~~~'+'^'*len(left)+'~~~~~~^~~~~~~'+'.^'*len(right)+D+right)
 t.target=item.target
 return t
def gentee(item):
 left,right=item.target.split(D)
 return ('''func pack(str s) str {
arr.str a
for c in Split(s,"") { a+="k "+str(int(c[0]))+" y " }
return Join(a,"")
}
run {
str h=pack('''+q(left)+''')
str t=pack('''+q(D+right)+''')
Print(h+Repeat(".^",*h)+"~~~~"+Repeat("^",*h)+"~~~~~~^~~~~~~"+Repeat(".^",*t)+"_\\n"+t)
}''').replace(chr(10),';')
wrap=dict(kxgxyo=K,at_slash_quote=tile,gentee=gentee)
rows=[
 ('kxgxyo','kxgxyo',('k 33 g x y','B'),('k 0 z k 8 y r o k 81 y','Q')),
 ('at_slash_quote','_@/"',('AB.^._','AB'),('AB/._','B')),
]
labels={n:[name,'Ouroboros Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  reg(n,'teamrustq',[n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)

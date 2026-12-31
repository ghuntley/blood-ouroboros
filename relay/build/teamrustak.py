from json import dumps
D='__INSERT_TABLE__'
def encode(s):
 v=0
 t=[]
 for c in s.encode('ascii'):
  t.append(('>'*(7*(c-v)) if c>=v else '-'*(v-c))+'.')
  v=c
 return ''.join(t)+'-'*v
class OwO(str):
 def __new__(cls,s):
  assert s.count(D)==1
  item=str.__new__(cls,D.join(map(encode,s.split(D)))+'!')
  item.target=s
  return item
def xur(item):
 return ('fn main() -> str {let a=[];for t in ['+','.join(map(dumps,[item.target.split(D)[0],D,item.target.split(D)[1]]))+'] {let p=0;for c in t.bytes() {if c>p {a.push(">>>>>>>".repeat(c-p)+".");}else{a.push("-".repeat(p-c)+".");}p=c;}a.push("-".repeat(p));}a.join("")+"!"}')
wrap={'owo':OwO,'xur':xur}
labels={'owo':['OwO','Ouroboros Rust']}
def register(reg):
 reg('owo','teamrustak',['owo'],[('>'*(7*65)+'.!','A'),('/-./'+'>'*(7*33)+'.-..!', '!  ')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/owo')

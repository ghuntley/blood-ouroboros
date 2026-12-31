from json import dumps as q
D='__INSERT_TABLE__'
def cw(c):
 return ''.join('S+;' if b=='1' else 'S ;' for b in f'{ord(c):07b}')
def expand(d):
 return ''.join(map(cw,d))+'R\nR'+' '*(21*len(d))
class Ring(str):
 def __new__(cls,s):
  assert s.isascii() and s.count(D)==1
  left,right=s.split(D)
  n=max(len(left),len(right))*21
  top=''.join(map(cw,left)).ljust(n)
  low=''.join(map(cw,right))[::-1].ljust(n)
  item=str.__new__(cls,'z'+top+D+low+'R\n')
  item.target=s
  return item
def vida(item):
 left,right=item.target.split(D)
 n=max(len(left),len(right))
 return ('''let a=[] for i in range 128 {let v=`` for j in range 7 {if (i>>(6 - j))&1==1 {v+=`S+;`} else {v+=`S ;`}} a.append(v)}
let p=[] for c in '''+q(left)+''' {p.append(a[Int(c)])}
let t=[] for c in `'''+D+'''` {t.append(a[Int(c)])}
let u=[] for c in '''+q(right)+''' {u.append(a[Int(c)])}
let x=``.join(t)
print(`z`+``.join(p)+` `*'''+str(21*(n-len(left)))+''' +x+"R\\nR"+` `*x.length()+``.join(``.join(u).split(``).reversed())+` `*'''+str(21*(n-len(right)))+''' +`R`)''').replace(chr(10),' ')
wrap=dict(vida=vida,clockwise=Ring)
def sample(c):return 'z'+cw(c)+'R\nR'+' '*21+'R'
labels={'clockwise':['Clockwise','Ouroboros Rust']}
def shen(s):
 parts=[]
 for text in s.split('"'):
  if parts:parts.append('(n->string 34)')
  parts.append('"'+text+'"')
 while len(parts)>1:
  parts=['(cn '+a+' '+b+')' for a,b in zip(parts[::2],parts[1::2])] + ([parts[-1]] if len(parts)%2 else [])
 return parts[0]
wrap['shen']=shen
def taglate(s):
 assert not any(c in s for c in '\r\n\0')
 return s+'\ngyigz'
wrap['taglate']=taglate
labels['taglate']=['Taglate','Ouroboros Rust']
def register(reg):
 reg('clockwise','teamrusts',['clockwise'],[(sample('A'),'A'),('-;S;;;;;;!\nR        R','@')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/clockwise')
 reg('taglate','teamrusts',['taglate'],[(taglate('AB'),'AB'),('AB\nei','B')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/taglate')

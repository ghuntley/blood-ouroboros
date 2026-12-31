from json import dumps as q
from goteamd import raw
from goteaml import line
def tick(s):
 assert chr(96) not in s
 return chr(96)+s+chr(96)
def dtl(s):
 pairs=[]
 for k in (2048,1024,512,256,128,64,32,16,8,4):
  token='~Q'+str(k)+'~'
  assert token not in s
  run=chr(92)*k
  if s.count(run)*(2*k-len(token))>60:
   s=s.replace(run,token)
   pairs.append((token,k))
 expr=q(s,ensure_ascii=False).replace('{',chr(92)+'{')
 for key,k in pairs:
  expr='replace('+expr+','+q(key)+',repeat('+q(chr(92))+','+str(k)+'))'
 return 'fn main() -> string => '+expr
wrap={
 'dtl':dtl,
 'goose':lambda s:'print('+q(s,ensure_ascii=False)+')',
 'gor':lambda s:'print('+raw(line(s))+')\n',
 'jsonata':lambda s:'$string('+safe(s)+')\n',
 'grol':lambda s:'print((x=>x)('+tick(s)+'))',
 'goblin':lambda s:'print('+tick(line(s))+')\n',
 'pharos':lambda s:'print '+q(line(s))+'\n',
 'pyle':lambda s:'echo('+q(line(s))+')\n',
}
rows=[
 ('dtl','DTL','xraph/dtl',('fn main() -> int => 6 * 7','42'),(dtl('abc'),'abc')),
 ('goose','Goose','calico32/goose',('print(6*7)','42'),('print("abc")','abc')),
 ('gor','Gor','IWhitebird/Gor',('print(6*7)','42\n'),('print("abc")','abc\n')),
 ('grol','Grol','grol-io/grol',('x:=6;print(x*7)','42'),(wrap['grol']('hi'),'hi')),
 ('goblin','Goblin','aisk/goblin',('print(6*7)','42\n'),(wrap['goblin']('abc\n'),'abc\n')),
 ('pharos','Pharos','abhinavtripathy/pharos',('print 6*7','42\n'),('print "hi"','hi\n')),
 ('pyle','Pyle','Fus3n/pyle-go-prototype',('echo(6*7)','42\n'),('echo("hi")','hi\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamn'+n,[],[a,b],'github.com/'+url)
wrap['sht']=lambda s:chr(96)+s.replace(chr(96),chr(92)+chr(96))+chr(96)+chr(10)
from goteamh import safe

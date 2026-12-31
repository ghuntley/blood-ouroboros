from json import dumps as q
def line(s):
 assert s.endswith('\n')
 return s[:-1]
def bubble(s):
 # Hex table data cannot contain ~. Shorten long backslash runs in the surrounding source.
 s=line(s)
 pairs=[]
 for k in (2048,1024,512,256,128,64,32,16,8,4):
  key='~'+chr(65+len(pairs))
  assert key not in s
  run=chr(92)*k
  if s.count(run)*(2*k-2)>40:
   s=s.replace(run,key)
   pairs.append((key,k))
 expr=q(s)
 for key,k in pairs:
  expr='replace('+expr+','+q(key)+',repeattext('+q(chr(92))+','+str(k)+'))'
 return 'say '+expr+'\n'
wrap={
 'mack':lambda s:'print('+q(line(s))+')\n',
 'velari':lambda s:'begin\nprint '+q(line(s))+'\nend\n',
 'pluos':lambda s:'fn main() -> Unit uses io {\nprint('+q(line(s))+')\n}\n',
 'bubble':bubble,
}
rows=[
 ('bubble','Bubble','joe-chelladurai/bubblecode','say 6*7','say replace("hXX","XX","i")'),
 ('pluos','Pluos','im-anishraj/pluos','fn main() -> Unit uses io {\nprint(6*7)\n}',wrap['pluos']('hi\n')),
 ('velari','VelaRi','zyrndotio/Velari','begin\nprint 6*7\nend',wrap['velari']('hi\n')),
 ('mack','Mack','xeronith/mack','print(6*7)','print("hi")'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamk'+n,[],[(a,'42\n'),(b,'hi\n')],'github.com/'+url)

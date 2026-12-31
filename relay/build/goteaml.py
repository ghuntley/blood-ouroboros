from json import dumps as q
def line(s):
 assert s.endswith('\n')
 return s[:-1]
def bubble(s):
 # Quote-free outer program for TinVM. Compress backslashes in the inner program.
 s=line(s)
 pairs=[]
 for k in (2048,1024,512,256,128,64,32,16,8,4,2,1):
  key='~'+chr(65+len(pairs))
  assert key not in s
  run=chr(92)*k
  if k==1 or s.count(run)*k>48:
   s=s.replace(run,key)
   pairs.append((key,'repeattext(numtochar(92),'+str(k)+')'))
 for k in (34,39,10,13,9,35,59):
  key='~'+chr(65+len(pairs))
  assert key not in s
  if chr(k) in s:
   s=s.replace(chr(k),key)
   pairs.append((key,'numtochar('+str(k)+')'))
 expr="'"+s+"'"
 for key,value in pairs:
  expr="replace("+expr+",'"+key+"',"+value+")"
 return 'say '+expr+'\n'
def tin(s):
 assert '"' not in s and '\\' not in s and '\n' not in s[:-1]
 return 'println "'+line(s)+'" \n'
def noot(s):
 assert s.endswith(' \n')
 return 'noot!('+q(s[:-2])+')\n'
def sht(s):
 assert chr(96) not in s
 return chr(96)+s+chr(96)
wrap={
 'tinvm':tin,
 'bubble':bubble,
 'noot': noot,
 'sht':sht,
 'rush':lambda s:'print('+q(line(s))+')\n',
 'pengu':lambda s:'say '+q(line(s))+'\n',
 'mihan':lambda s:'chap '+q(s)+'\n',
 'clank':lambda s:'main : () -> <io> () = print('+q(line(s))+')\n',
}
rows=[
 ('tinvm','TinVM','RednibCoding/tinvm',('print 6*7','42'),('println "hi"','hi\n')),
 ('noot','Nootlang','Jomy10/nootlang',('noot!(6*7)','42 \n'),('noot!("hi")','hi \n')),
 ('rush','Rush','zhubert/rush',('print(6*7)','42\n'),('print("hi")','hi\n')),
 ('pengu','Pengu','v4nsh0x/pengu',('say 6*7','42\n'),('say "hi"','hi\n')),
 ('clank','Clank','dalurness/clank',('main : () -> <io> () = print(show(6 * 7))','42\n'),(wrap['clank']('hi\n'),'hi\n')),
 ('sht','SHT','renatopp/shtlang',('6*7','42'),(sht("Hello"),'Hello')),
 ('mihan','Mihan','SSNamahsos/Mihan-Language',('chap 6*7','42'),('chap "hi"','hi')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteaml'+n,[],[a,b],'github.com/'+url)

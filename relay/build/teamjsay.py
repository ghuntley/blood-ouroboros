from functools import lru_cache
from teamjsw import packed,lit
D='__INSERT_TABLE__'
width=24
def word(i):return f'{i%(1<<width):0{width}b}'[::-1]
def program(ops,sp):
 prefix=''.join('1'+b for b in bin(width-3)[3:][::-1])+'0'
 return prefix.ljust(width,'0')+''.join(map(word,[2,4,sp]+ops))
def asm():
 ops=[4,0,0,1]
 for i in range(8):
  ops+=[0,1,15]
  if i==7:ops+=[15]
  else:ops+=[4,15,0,-1,12]
 ops+=[0,4,3]
 ops[2]=len(ops)+4
 ops+=[15]
 return program(ops,len(ops)+7)+word(0)*3
head=asm()
@lru_cache(maxsize=128)
def emit(c):return word(ord(c))
class Program(str):pass
def bbounce(s):
 assert s.isascii() and '\x00' not in s
 x=Program(head+D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def vega(item):
 s=item.target
 chars=set(s.replace(D,'')+'0123456789Xabcdef')
 a,b,t=[c for c in 'QYZ^~@%#!=z?' if c not in chars][:3]
 x=packed(t+s,'vega')
 for c,v in [('0',a),('1',b)]+[(c,emit(c)) for c in sorted(chars-set('01'),key=lambda c:(c!='2',c))]+[(a,emit('0')),(b,emit('1')),('2','0'),(t,head)]:
  key=lit(c,'vega')
  val=lit(v,'vega')
  x='join(split('+x+','+key+'),'+val+')'
 return x
wrap={'bbounce':bbounce}
rows=[('bbounce','BitBounce','Hakerh400 / QuickJS','esolangs.org/wiki/BitBounce',(program([0,1,15,0,3,0,2,13,15,0,0,15],32),'\x01'),(head+emit('B'),'B'),'')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsay-'+n+'.js'],[a,b],url)

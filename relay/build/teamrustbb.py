from teamrustp import Generated,encoders,D
from json import dumps as q
from functools import lru_cache
digits='ABCDEFGHIJKLMNOP'
def name(i):return 'F'+digits[i//16]+digits[i%16]
base='import func putByte(b byte)\ntype byte { a0,a1,a2,a3,a4,a5,a6,a7 }\n'
def fn(i):
 return 'func '+name(i)+'() {\nvar b byte\n'+''.join('set b.a'+str(j)+'\n' for j in range(7) if i>>j&1)+'putByte(b)\n}\n'
head=base+''.join(map(fn,range(128)))+'func main() {\n'
tail='}\n'
@lru_cache(None)
def emit(c):return name(ord(c))+'()\n'
def rego(item):
 a,b=item.target.split(D)
 assert set(a+b)<=set(chr(i) for i in range(32,127))|{'\n'}
 title='concat("",[substring("ABCDEFGHIJKLMNOP",floor(i/16),1),substring("ABCDEFGHIJKLMNOP",i%16,1)])'
 defs='concat("",[sprintf("func F%s() {\\nvar b byte\\n%sputByte(b)\\n}\\n",['+title+',concat("",[sprintf("set b.a%d\\n",[j])|some j,x in [1,2,4,8,16,32,64];bits.and(i,x)>0])])|i:=numbers.range(0,127)[_]])'
 def code(s):
  return 'concat("",[sprintf("F%s()\\n",['+title+'])|c:=split('+q(s)+',"")[_];i:=indexof('+q(''.join(map(chr,range(10,127))))+',c)+10])'
 data='strings.replace_n('+q({c:emit(c) for c in '0123456789abcdefX'})+',"'+D+'")'
 return 'concat("",['+','.join((q(base),defs,q('func main() {\n'),code(a),data,code(b),q(tail)))+'])'+chr(10)
wrap={'blo':lambda s:Generated(s,emit,head,tail),'rego':rego}
encoders['blo']=emit
labels={'blo':['blo','qpliu Go']}
def register(reg):
 reg('blo','teamrustbb',['blo'],[(base+fn(65)+'func main() {\n'+emit('A')+'}\n','A'),(base+'func main() {\nvar b byte\nset b.a6\nset b.a2\nif b.a2 {\nputByte(b)\n}\n}\n','D')],'github.com/qpliu/esolang/tree/master/blo')

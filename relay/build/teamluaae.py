import functools,json
from teamluat import quill as ordinary
D='__INSERT_TABLE__'
class Encoded(str):pass
@functools.cache
def emit(byte):
 n=byte
 tens,ones=divmod(n,9)
 digs='5'*(tens//5)+(str(tens%5) if tens%5 else '')+'8'*ones
 digs=digs or '0'
 return ':'+digs[0]+('+'+digs[1:] if len(digs)>1 else '')+'@6'
def encode(s):return ''.join(map(emit,s.encode()))
def cubically(s):
 x=Encoded(D.join(map(encode,s.split(D)))+'\n')
 x.source=s
 return x
def quill(s):
 if not isinstance(s,Encoded):return ordinary(s)
 keys=sorted(set(s.source.encode()+b'0123456789abcdefX'))
 tab=','.join('["\\%03d".__native]="%s".__native'%(c,emit(c)) for c in keys)
 return 'namespace Relay using System class Program function Main() local t={'+tab+'} local result=__lua.string.gsub('+json.dumps(s.source,ensure_ascii=False)+'.__native,".".__native,t) __lua.print(result) return 0 end end\n'
wrap={'cubically':cubically}
labels={'cubically':['Cubically','Cubically/cubically-lua']}
def register(reg):
 reg('cubically','lua',['/tools/teamluaae/cubically.lua'],[(':2+1%6','27'),('R1%0','6'),(cubically('abc\n'),'abc\n')],'github.com/Cubically/cubically-lua')

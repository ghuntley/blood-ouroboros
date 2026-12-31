D='__INSERT_TABLE__'
class Program(str):pass
def encode(s):return s.translate({n:'#'+str(n)+'&' for n in range(128)})
def emit(s):
 assert s.isascii()
 out=Program(D.join(map(encode,s.split(D)))+'\n');out.raw=s
 return out
def bridge(s):
 text=s.raw
 reserved=set(text+'0123456789abcdefX')
 pool=iter(c for c in 'GHJPQUVWZqx' if c not in reserved)
 decoded={}
 for c in ['\\','"', ' ']:
  key=next(pool,None)
  if key is None:break
  text=text.replace(c,key)
  decoded[key]=c
 def q(t):return "'"+t.replace("'","''").replace("&","'+CHAR(38)+'").replace("\n","'+CHAR(10)+'")+"'"
 def rep(a,b):return 'SET @s=REPLACE(@s,'+q(a)+','+q(b)+');'
 chars=set(text.replace(D,'0123456789abcdefX'))
 special='0123456789#&'
 assert not set('~?')&chars
 tokens={c:'~'+'?'*(i+1)+'~' for i,c in enumerate(special)}
 code='DECLARE @s varchar(max)='+q(text)+';'
 for c in special:code+=rep(c,tokens[c])
 for c in sorted(chars-set(special)):code+=rep(c,encode(decoded.get(c,c)))
 for c in special:code+=rep(tokens[c],encode(c))
 return code+'SELECT @s;\n'
wrap={'whenthe':emit}
labels={'whenthe':['When The','Stack arithmetic, rotation and ASCII output / QuickJS']}
def register(reg):
 reg('whenthe','qjs',['--std','--script','/tools/ivy50606c.js'],[
 ('#6#7*$','42'),('#60#5+&','A'),('#70#65($$','7065'),('#111#10%$','1')
 ],'esolangs.org/wiki/When_The')
bad=[b'&',b'#10#0/$',b'#999&']

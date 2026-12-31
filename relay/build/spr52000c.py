D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
class Link(str):pass
def emit(s):
 assert s.isascii()
 o=Link(prefix+D.join(map(table,s.split(D)))+suffix);o.raw=s
 return o
def tags():
 pairs=dict(zip(alpha,'ghijklmnopqrstuvw'))
 return [*pairs.items()]+[(v,enc(c)) for c,v in pairs.items()]
prefix=''.join(('i\ng'+str(3*i-1)+','+str(i-1)+'\n' if i else '')+'m\n' for i in range(128))
suffix=''
def enc(c):return '!'+str(ord(c))+'\n'
def parent(s):
 from collections import Counter
 a,b=s.raw.split(D)
 assert b
 chars='hjklnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 m=dict(zip((k for k,_ in Counter(a+b).most_common()),chars))
 def pack(t):return t.translate({i:m.get(chr(i),enc(chr(i))[:-1]+'|') for i in range(128)})
 body="string t='"+D+"';"
 def put(k,v):return "t=replace_string(t,'"+k+"','"+v+"');"
 for k,v in tags():body+=put(k,v.replace('\n','|'))
 body+="t='"+pack(a)+"'+t+'"+pack(b[:-1])+"';"
 for k,v in m.items():body+=put(v,enc(k)[:-1]+'|')
 body+="t='"+prefix.replace('\n','|')+"'+t;"
 return body+put('|',r'\n')+"print(t+'"+enc(b[-1])[:-1]+"');\n"
cases=[('i\ng1,64\n!','A'),('i\ni\nm\no\n~0','1'),('m\ni\ng2,65\n!1','B'),(emit('Ab\n'),'Ab\n')]
bad=[b'o',b'g0,1']

wrap={'mox00':emit}
labels={'mox00':['Mox','Line-addressed tape interpreter / C WASI']}
def register(reg):
 reg('mox00','spr52000c',[],cases,'esolangs.org/wiki/Mox')

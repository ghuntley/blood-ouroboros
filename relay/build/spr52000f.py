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
prefix=''
suffix=''
def enc(c):
 pos=0;r=''
 for i,bit in enumerate(format(ord(c),'08b')):
  if bit=='1':
   if pos<i:r+='.'+'+'*(i-pos)+';'
   r+='. ;'.replace(' ','');pos=i
 return r+'.'+'+'*(8-pos)+';>>?;?++++++++;'
def parent(s):
 from collections import Counter
 a,b=s.raw.split(D)
 chars='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 m={c:c for c in alpha}
 m.update(dict(zip((k for k,_ in Counter(a+b).most_common() if k not in alpha),list(chars)+['!'+c for c in chars]+['~'+c for c in chars])))
 t=a.translate(str.maketrans(m))+D+b.translate(str.maketrans(m))
 text="var text: '"+t+"';"
 for c,k in reversed(m.items()):text+="$text: string:sub[$text.'"+k+"'.'"+enc(c)+"'];"
 return text+"usr:state[$text];\n"
cases=[(',;>,;.;>.;>;','10\n'),('/nand/,.?;>,;','1'),(',+;,;,++++++;,;>>?;','A'),(emit('AB!'),'AB!')]
bad=[b',+?;',b'>r;']

wrap={'senn':emit}
labels={'senn':['Senn','Three-pointer NAND machine / C WASI']}
def register(reg):
 reg('senn','spr52000f',[],cases,'esolangs.org/wiki/Senn')

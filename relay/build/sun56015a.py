import string,json,collections
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
head='#Section Tape\n'
tail='db 00\n#Section Code\nMain:\nLNGTH tpa, 8\nnext:\nTEST tpa\nJE done\nINT 2\nSHRRG tpa, 8\nJMP next\ndone:\nINT 0\n'
def table(s):
 return s.translate({i:'db %02X\n'%i for i in range(128)})
class Program(str):pass
def emit(s):
 assert s.isascii() and '\0' not in s
 x=Program(head+D.join(map(table,s.split(D)))+tail)
 x.raw=s
 return x
def torque(x):
 s=x.raw
 count=collections.Counter(s.replace(D,''))
 pool=[v for v in string.ascii_letters+'!^@*=,;:?_' if v not in alpha+'ABCDEFGHIJKLMNOPQ']
 tags={k:k for k in alpha}
 slots=iter(pool+['~'+v for v in pool]+['|'+v for v in pool]+['{'+v for v in pool])
 for c,_ in count.most_common():
  if c not in tags:tags[c]=next(slots)
 raw=D.join(t.translate(str.maketrans(tags)) for t in s.split(D))
 def q(t):return " NL ".join(map(json.dumps,t.split(chr(10))))
 out=['%s = '+q(raw)+';']
 def rep(a,b):out.append('%s = strReplace(%s, '+q(a)+', '+q(b)+');')
 for n,c in enumerate(string.digits+'abcdefX'):rep(c,'['+str(chr(65+n))+']')
 # Substitute dynamic values via escaped markers, without recursing into the spelling.
 for c,key in sorted(tags.items(),key=lambda item:-len(item[1])):
  if c not in alpha:rep(key,table(c))
 for n,c in enumerate(alpha):rep('['+chr(65+n)+']',table(c))
 return ''.join(out)+'echo('+q(head)+' @ %s @ '+q(tail[:-1])+');\n'
wrap={'tapasm15':emit}
prior={'torquescript':torque}
labels={'tapasm15':['TAPASM','Tape window, flag branches and byte output / C WASI']}
def register(reg):
 def demo(data,code):return head+data+'#Section Code\n'+code+'\nINT 0\n'
 reg('tapasm15','sun56015a',[],[(demo('db 41\n','INT 2'),'A'),(demo('db 42\ndb 43\n','SHRRG tpa, 8\nINT 2\nSHRLF tpa, 8\nINT 2'),'CB'),(demo('db FF\ndb 78\n','TEST tpa\nJF full\nINT 0\nfull:\nSHRRG tpa, 8\nINT 2'),'x')],'esolangs.org/w/index.php?title=TAPASM&oldid=74380')

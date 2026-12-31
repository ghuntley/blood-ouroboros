import re
def stackfest(s):
 assert s.isascii()
 parts=['st = >>']
 for x in re.findall(r'[^"\r\n]+|["\r\n]',s):
  arg=str(ord(x)) if x in '"\r\n' else '"'+x+'"'
  parts.append('push '+arg+' into st')
 return '\n'.join(parts)+'\nreverse in st\nwhile st != null:\n    outascii from st\nend\n'
wrap={'stackfest':stackfest}
labels={'stackfest':['Stackfest','Stackfest named-stack and loop subset on QuickJS']}
def register(reg):
 reg('stackfest','qjs',['--std','--script','/tools/orbit55b.js'],[
 ('a = >>\npush 7 into a\npush 6 into a\nmult in a\noutint from a','42'),
 ('a = >>\npush "cba" into a\nwhile a != null:\n    outascii from a','abc'),
 ('a = >>\nb = >>\npush 8 into a\npop from a as x\npush x into b\npush 3 into b\nsubtract in b\noutint from b','5'),
 (stackfest('one\n"two"\n'),'one\n"two"\n')],'esolangs.org/w/index.php?title=Stackfest&oldid=202984')

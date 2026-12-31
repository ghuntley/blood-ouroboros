def staple(s):
 assert s.isascii()
 out=[]
 for i,p in enumerate(s.split(';')):
  if i:out.append('putc;59;')
  t=p.rstrip()
  if t:out.append('putc;"'+t+';')
  for c in p[len(t):]:out.append('putc;'+str(ord(c))+';')
 return ''.join(reversed(out))
wrap={'staple':staple}
labels={'staple':['StaPLe','Scheme code and data stacks']}
def register(reg):
 reg('staple','qjs',['--std','--script','/tools/schemethirtyseven/staple.js'],[
 ('put;*;7;6;','42 '),
 ('putc;push;R65;','A'),
 ('putc;eval;[+;1;64;];','A'),
 ('ife;True;[putc;65;];[putc;66;];','A'),
 ('putc;putc;swap;66;65;','AB'),
 (staple('a ;b\n;"\t'),'a ;b\n;"\t')],
 'github.com/Bradcomp/StaPLe')

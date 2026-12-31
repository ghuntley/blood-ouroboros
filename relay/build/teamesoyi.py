import re
def six10(s):
 assert s.endswith('\n')
 fragments=[]
 for p in re.split(r'(["\s])',s[:-1]):
  if not p:continue
  if p=='"' or p.isspace():fragments.append('chr('+str(ord(p))+')')
  else:fragments.append('"'+p.replace('\\','\\\\')+'"')
 return 'print('+'+'.join(fragments)+')\n'
wrap={'six10':six10}
labels={'six10':['Six10','IsacSvensson/Six10']}
def register(reg):
 reg('six10','python',['-B','/tools/teamesoyi/main.py'],[('print(6*7)\n','42\n'),('x=39\nprint(x+3)\n','42\n'),(six10('foo "x"\\n\n'),'foo "x"\\n\n')],'github.com/IsacSvensson/Six10/tree/43c20441d6d744bfda641180e690a6a626e3a084')

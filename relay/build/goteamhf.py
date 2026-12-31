from goteaml import line
import re
def quark(s):
 t=line(s)
 parts=['chr('+str(ord(k))+')' if k in ['"','{','}','<','>','`'] else '`'+k+'`' for k in re.split(r'(["{}<>`])',t) if k]
 while len(parts)>1:parts=['('+parts[i]+'+'+parts[i+1]+')' if i+1<len(parts) else parts[i] for i in range(0,len(parts),2)]
 return 'println('+parts[0]+')\n'
wrap={'quark':quark}
labels={'quark':['Quark','janqx/quark-lang']}
def register(reg):
 reg('quark','goteamhfquark',[],[('println(6*7)','42\n'),('fn twice(a) { return a + a }\nprintln(twice(21))','42\n'),(quark('a"b\nc\n'),'a"b\nc\n')],'github.com/janqx/quark-lang')

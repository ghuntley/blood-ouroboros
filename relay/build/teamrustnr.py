import re
def stack(s):
 import teamrustnh
 return ' 34 decode print '.join(teamrustnh.stack_ultimate(p).rstrip('\n') for p in s.split('"'))+'\n'
def stuck(s):
 assert s.isascii() and '"' not in s and '\n' not in s[:-1] and s.endswith('\n')
 pieces=re.split(r'(?<=\\)(?=[nt])',s[:-1])
 return ' '.join('"'+p+'" write' for p in pieces if p)+' "\\n" write\n'
wrap={'stuck_u':stuck}
labels={'stuck_u':['Stuck','utshowmh/stuck']}
def register(reg):
 reg('stuck_u','teamrustnr',[],[('6 7 * write','42'),('"Hi" write','Hi'),('if true then 42 write else 1 write end','42'),('10 4 - write','6')],'github.com/utshowmh/stuck')

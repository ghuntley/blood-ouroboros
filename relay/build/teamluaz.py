def nano(s):
 assert s.endswith('\n')
 lines=s[:-1].split('\n')
 assert all(line and not line[0].isspace() for line in lines)
 return ''.join('var source='+line+'\ntex(source)\n' for line in lines)
wrap={'nanoeven':nano}
labels={'nanoeven':['Nano (Even838)','Even838/Nano-interpreter']}
def register(reg):
 reg('nanoeven','lua',['/tools/teamluaz/nanoeven.lua'],[('var x=word\nfor(2){tex(x)}\n','word\nword\n'),('var x=one\nvar x=two\ntex(x)\n','two\n'),(nano('a "b"\nc\n'),'a "b"\nc\n')],'github.com/Even838/Nano-interpreter')

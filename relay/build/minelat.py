def latym(s):
 assert s.endswith('\n') and '"' not in s
 return 'inprimo posthac die "'+s[:-1]+'" usque huc\n'
wrap={'latym':latym}
labels={'latym':['Latym','fmaachadoo/Latym-language']}
def register(reg):
 reg('latym','python',['-B','/tools/minelat/run.py'],[('inprimo posthac die 6 multiplica 7 usque huc\n','42\n'),('lux aequipar 4\ninprimo posthac die lux adde 5 usque huc\n','9\n'),(latym('π\\tab\nnext\n'),'π\\tab\nnext\n')],'github.com/fmaachadoo/Latym-language/tree/3856b0aec3d860a379542db50e60a3dbd5bfdcaa')
def damavand(s):
 assert s.endswith('\n')
 return "print '"+s[:-1].encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22')+"'\n"

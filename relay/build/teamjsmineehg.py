import json
def say(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'humal':say}
labels={'humal':['Humal','qvelop/humal compiler / QuickJS']}
tests=[('let years = 20\nif years >= 18\n    print "Adult"\nelse\n    print "Child"\n','Adult\n'),('let i = 1\nwhile i < 4\n    print i*i\n    i++\n','1\n4\n9\n')]
def register(reg):
 reg('humal','qjs',['--std','--script','/tools/teamjsmineehg-humal.js'],tests,'github.com/qvelop/humal/tree/3c46014ecb8a225a0210f6c6346d194eacd73c41')

def humal_literal(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1]
 return "print '"+t.replace(r'\"',r'\x22').replace("'",r'\x27')+"'\n"
wrap['humal']=humal_literal

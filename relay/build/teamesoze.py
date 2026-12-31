def imperivm(s):
 assert s.endswith('\n')
 assert not any(c in s[:-1] for c in ['"', '#'])
 return 'main begin '+'\n'.join('print "'+x+'"' for x in s[:-1].split('\n'))+' end\n'
wrap={'imperivm':imperivm}
labels={'imperivm':['Imperivm','TheVaultdweller13/imperivm']}
def register(reg):
 reg('imperivm','python',['-B','/tools/teamesoze/main.py'],[('main begin print 42 end','42\n'),('main begin push 6\npop x\nprint x end','6\n'),(imperivm('Hello world\n'),'Hello world\n')],'github.com/TheVaultdweller13/imperivm/tree/1d42248a323ca4d69ee4ba14f841379c8e82d8dc')

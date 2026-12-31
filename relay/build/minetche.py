def tchescripta(s):
 assert s.endswith('\n')
 return ''.join('mostra "'+x+'".\n' for x in s[:-1].split('\n'))
wrap={'tchescripta':tchescripta}
labels={'tchescripta':['Tchescripta','mdutra/tchescripta']}
def register(reg):
 reg('tchescripta','python',['-B','/tools/minetche/run.py'],[('mostra 6 vezes 7.\n','42\n'),('mostra 8 mais 2.\n','10\n'),(tchescripta('a"b\\c\nπ\n'),'a"b\\c\nπ\n')],'github.com/mdutra/tchescripta/tree/4563cb9b42a76bcbb38eeefff3d24fc65c588b25')

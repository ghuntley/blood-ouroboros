def kpp(s):
 assert s.endswith('\n')
 return ''.join('print "'+x.replace('"',r'\"')+'".\n' for x in s[:-1].split('\n'))
wrap={'kpp':kpp}
labels={'kpp':['K++','classifiedstudentkabir/K-Programming-Language']}
def register(reg):
 reg('kpp','python',['-B','/tools/pyilh/run.py'],[('let n be 6. print n times 7.','42\n'),(kpp('a"b\nc\n'),'a"b\nc\n')],'github.com/classifiedstudentkabir/K-Programming-Language')

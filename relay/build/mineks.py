def kks(s):
 assert s.endswith('\n') and '=' not in s and '#' not in s
 return ''.join("print:'"+line+"'\n" for line in s[:-1].split('\n'))
wrap={'kks':kks}
labels={'kks':['K-Script (Siraparapu)','Karthik-Siraparapu-1/K-Script']}
def register(reg):
 reg('kks','python',['-B','/tools/mineks/run.py'],[('n = 6 * 7\nprint:n\n','42\n'),("def: greet do:\n    print:'hi'\nrun: greet\n",'hi\n'),(kks('a"b\\c d\nnext\n'),'a"b\\c d\nnext\n')],'github.com/Karthik-Siraparapu-1/K-Script/tree/5f8e58758c11871f8b682d72351877803769ed07')

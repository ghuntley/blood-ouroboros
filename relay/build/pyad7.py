from json import dumps
def alpha(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'alpha':alpha}
labels={'alpha':['Alpha','felcopentesting/alpha-lang']}
def register(reg):
 reg('alpha','python',['-B','/tools/pyad7/run.py'],[('var n = 6; print(n * 7);','42\n'),('print(len("abcd"));','4\n'),(alpha('a"b\n{c}\n'),'a"b\n{c}\n')],'github.com/felcopentesting/alpha-lang')

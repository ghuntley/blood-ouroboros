from json import dumps
def epscript(s):
 assert s.endswith('\n')
 t=dumps(s[:-1],ensure_ascii=False)
 return 'output('+t+')\n'
wrap={'epscript':epscript}
labels={'epscript':['EPScript','HeavyNotFat/EPScript']}
def register(reg):
 reg('epscript','python',['-B','/tools/mineep/run.py'],[('var n = 7; output(n * 6)','42\n'),('function sq(n) { return n*n }\noutput(sq(8))','64\n'),(epscript('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/HeavyNotFat/EPScript/tree/da7c81ed695bf51fe07446c3c6364205e8c7012f')

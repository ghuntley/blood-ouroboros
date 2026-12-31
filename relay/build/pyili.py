from json import dumps
def lumen(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'lumenjarvis':lumen}
labels={'lumenjarvis':['Lumen (Jarvis-the-og)','Jarvis-the-og/Lumen-Programming-Language']}
def register(reg):
 reg('lumenjarvis','python',['-B','/tools/pyili/run.py'],[('var x = 6; print(x * 7);','42\n'),(lumen('a"b\nc\n'),'a"b\nc\n')],'github.com/Jarvis-the-og/Lumen-Programming-Language')

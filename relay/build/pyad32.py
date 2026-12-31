def anitcode(s):
 assert s.endswith('\n')
 return 'let msg = '+repr(s[:-1])+'\nprint(msg)\n'
wrap={'anitcode':anitcode}
labels={'anitcode':['AnitCode+','AnitorGG/AnitCode-']}
def register(reg):
 reg('anitcode','python',['-B','/tools/pyad32/run.py'],[('let x = 6\nprint(x * 7)','42\n'),('let a = 14 % 5\nlet b = a + 1\nprint(b)','5\n'),(anitcode('a"b\'c\\d\nx\n'),'a"b\'c\\d\nx\n')],'github.com/AnitorGG/AnitCode-')

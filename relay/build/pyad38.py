def aul(s):
 assert s.endswith('\n')
 return 'tp Py as out.py\nmsg '+ascii(s[:-1])+'\necho msg\n'
wrap={'aul':aul}
labels={'aul':['Arc Utility Language','NightNovaNN/Arc-v0.1']}
def register(reg):
 reg('aul','python',['-B','/tools/pyad38/run.py'],[('tp Py as out.py\nx 6\ny x * 7\necho y','42\n'),('tp Py as out.py\nname "anish"\necho name\necho 10','anish\n10\n'),(aul('a"b\'c\\d\nx\n'),'a"b\'c\\d\nx\n')],'github.com/NightNovaNN/Arc-v0.1')

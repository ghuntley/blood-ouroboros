def readable(s):
 assert s.endswith('\n') and len(s.splitlines())==1
 return 'say "'+s[:-1]+'"\nno\nclose\n'
labels={'readable':['Readable Programming Language','Python-Dev123-programming/Readable_Programming_Language']}
wrap={'readable':readable}
def register(reg):
 reg('readable','python',['-B','/tools/pyqt2170f/readable.py'],[('multiply:\n6\n7\nclose\n','The result is: 42.0.\n'),('say "hi"\nyes\ngreeting\nshow print value of greeting\nclose\n','hi\nhi\n'),(readable('a"b\\c\n'),'a"b\\c\n')],'github.com/Python-Dev123-programming/Readable_Programming_Language')

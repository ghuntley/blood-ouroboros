import re
def bhramcode(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 parts=re.split(r'(["\\])',s[:-1])
 body=' + '.join("'"+t+"'" if i%2 else '"'+t+'"' for i,t in enumerate(parts))
 return 'display('+body+')\n'
wrap={'bhramcode':bhramcode}
labels={'bhramcode':['BhramCode','TheDivyansh007/BhramCode']}
def register(reg):
 reg('bhramcode','python',['-B','/tools/pyad31/run.py'],[('var double = func(n) -> n * 2\ndisplay(double(21))','42\n'),('display("ab" + \'c\')','abc\n'),(bhramcode('a"b\\c\n'),'a"b\\c\n')],'github.com/TheDivyansh007/BhramCode')

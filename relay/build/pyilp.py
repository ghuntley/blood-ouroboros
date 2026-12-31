def intlangsys(s):
 assert s.endswith('\n')
 return ''.join('assign string '+x+' out\nprint out\n' for x in s[:-1].split('\n'))
wrap={'intlangsys':intlangsys}
labels={'intlangsys':['IntLangSys','SpaceMau5e/Interpreted-Programming-Language-Version-1']}
def register(reg):
 reg('intlangsys','python',['-B','/tools/pyilp/run.py'],[('assign int 6 n\nmultiply n 7 int r\nprint r\n','42\n'),(intlangsys('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/SpaceMau5e/Interpreted-Programming-Language-Version-1')

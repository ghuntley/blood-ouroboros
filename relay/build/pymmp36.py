def microlang(s):
 assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
 return "display '"+s[:-1]+"'\n"
wrap={'microlang':microlang}
labels={'microlang':['Microlang','greywolfcode/Microlang']}
def register(reg):
 reg('microlang','python',['-B','/tools/pymmp36/run.py'],[('make int a = 6 * 7\ndisplay a\n','42\n'),("make int a = 1\nif ( a < 2 ) then\n{\n display 'yes'\n}\n","yes\n"),(microlang('hello\n'),'hello\n')],'github.com/greywolfcode/Microlang')

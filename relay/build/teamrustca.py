from json import dumps
def xbasic(s):
 assert s.endswith('\n')
 return 'print '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'xbasic':xbasic}
labels={'xbasic':['xBASIC','xbasic']}
def register(reg):
 reg('xbasic','teamrustca',[],[('print 6*7\n','42\n'),('print "Hi"\n','Hi\n')],'git.scd31.com/stephen/xbasic')

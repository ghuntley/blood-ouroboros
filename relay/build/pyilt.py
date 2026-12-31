from json import dumps
def ksmc(s):
 assert s.endswith('\n')
 return '.ksm\npush '+dumps(s[:-1],ensure_ascii=False)+'\nprint\n'
wrap={'ksmc':ksmc}
labels={'ksmc':['KSM','fligma/ksmc']}
def register(reg):
 reg('ksmc','python',['-B','/tools/pyilt/run.py'],[('.ksm\npush 6\npush 7\nmul\nprint\n','42\n'),(ksmc('a"b\nc\n'),'a"b\nc\n')],'github.com/fligma/ksmc')

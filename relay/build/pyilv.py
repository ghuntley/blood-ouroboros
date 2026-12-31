from json import dumps
def karn(s):
 assert s.endswith('\n')
 return '! '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'karn':karn}
labels={'karn':['KARN','karn-lang/karn']}
def register(reg):
 reg('karn','python',['-B','/tools/pyilv/run.py'],[('! 6 * 7\n','42\n'),(karn('a"b\nc\n'),'a"b\nc\n')],'github.com/karn-lang/karn')

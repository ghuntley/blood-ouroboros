from json import dumps
def bowline(s):
 assert s.endswith('\n') and not any(c in s for c in '\r\t\b\f')
 return '> '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'bowline':bowline}
labels={'bowline':['Bowline','Seif796/bowline']}
def register(reg):
 reg('bowline','python',['-B','/tools/pyad22/run.py'],[('> 6 * 7\n','42\n'),('> "hello " + "me"\n','hello me\n'),(bowline('a"b\nc\n'),'a"b\nc\n')],'github.com/Seif796/bowline')

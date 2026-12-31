from json import dumps
def cyberhunt(s):
 assert s.endswith('\n') and not s.startswith('#') and not any(c in s for c in '\r\b\f')
 return 'shuro\nlikho '+dumps(s[:-1],ensure_ascii=False)+'\nkhatam\n'
wrap={'cyberhunt':cyberhunt}
labels={'cyberhunt':['cyberHunt','riaz4764/cyberHunt']}
def register(reg):
 reg('cyberhunt','python',['-B','/tools/pyad25/run.py'],[('shuro\nlikho 6 gunaa 7\nkhatam\n','42\n'),('shuro\nlikho 3 jodo 2\nkhatam\n','5\n'),(cyberhunt('a"b\nc\n'),'a"b\nc\n')],'github.com/riaz4764/cyberHunt')

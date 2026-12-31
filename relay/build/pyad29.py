from json import dumps
def kherroubi(s):
 assert s.endswith('\n')
 return '{ show '+dumps(s[:-1],ensure_ascii=False)+' }\n'
wrap={'kherroubi':kherroubi}
labels={'kherroubi':['Custom Programming Language (Kherroubi)','amine-kherroubi/custom-programming-language']}
def register(reg):
 reg('kherroubi','python',['-B','/tools/pyad29/run.py'],[('{ keep number x = 6\nshow x * 7 }','42\n'),('{ show 3+2 }','5\n'),(kherroubi('a"b\nc\n'),'a"b\nc\n')],'github.com/amine-kherroubi/custom-programming-language')

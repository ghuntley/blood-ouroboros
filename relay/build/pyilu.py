from json import dumps
def kittenscript(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'kittenscript':kittenscript}
labels={'kittenscript':['KittenScript','stripepython/KittenScript']}
def register(reg):
 reg('kittenscript','python',['-B','/tools/pyilu/run.py'],[('print(6*7)\n','42\n'),(kittenscript('a"b\nc\n'),'a"b\nc\n')],'github.com/stripepython/KittenScript')

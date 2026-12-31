from json import dumps
def luxv2(s):
 assert s.endswith('\n')
 return '"print"('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'luxv2':luxv2}
labels={'luxv2':['Lux (c1490b-code)','c1490b-code/luxv2']}
def register(reg):
 reg('luxv2','python',['-B','/tools/pyilx/run.py'],[('let x = 6\n"print"(x*7)\n','42\n'),(luxv2('a"b\nc\n'),'a"b\nc\n')],'github.com/c1490b-code/luxv2')

from json import dumps
def bpl(s):
 assert s.endswith('\n')
 return 'দেখাও('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'bpl':bpl}
labels={'bpl':['Bangla Programming Language (Suptho)','suptho/bpl']}
def register(reg):
 reg('bpl','python',['-B','/tools/pyad18/run.py'],[('দেখাও(6*7)','42\n'),('দেখাও(2+3)','5\n'),(bpl('a"b\nc\n'),'a"b\nc\n')],'github.com/suptho/bpl')

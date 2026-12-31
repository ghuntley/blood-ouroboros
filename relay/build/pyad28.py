from json import dumps
def checkerlang(s):
 assert s.endswith('\n')
 return 'println('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'checkerlang':checkerlang}
labels={'checkerlang':['Checkerlang','damianbrunold/checkerlang-py']}
def register(reg):
 reg('checkerlang','python',['-B','/tools/pyad28/run.py'],[('println(6*7)','42\n'),('println(3+2)','5\n'),(checkerlang('a"b\nc\n'),'a"b\nc\n')],'github.com/damianbrunold/checkerlang-py')

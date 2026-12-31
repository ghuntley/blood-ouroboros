import json
def nexlang505(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'nexlang505':nexlang505}
labels={'nexlang505':['NexLang','LegendCoderDev505/NexLang']}
def register(reg):
 reg('nexlang505','python',['-B','/tools/pymmp22/run.py'],[('@n = 6\nprint @n * 7\n','42\n'),('print 2 + 3\n','5\n'),(nexlang505('a"b\n'),'a"b\n')],'github.com/LegendCoderDev505/NexLang')

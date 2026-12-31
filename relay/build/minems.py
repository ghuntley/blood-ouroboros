import json
def mscript(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'mscript':mscript}
labels={'mscript':['Mscript','momo-AUX1/Mscript']}
def register(reg):
 reg('mscript','python',['-B','/tools/minems/run.py'],[('print 6*7','42\n'),('a = 8\nprint a + 1','9\n'),(mscript('a"b\\c d\nnext\n'),'a"b\\c d\nnext\n')],'github.com/momo-AUX1/Mscript/tree/e758ef13909a8769fabc07d790406ff4f6320e1b')

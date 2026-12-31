from json import dumps
def chronostack(s):
 assert s.endswith('\n')
 return dumps(s[:-1],ensure_ascii=False)+' tick pop pop 1 rewind pop\n'
wrap={'chronostack':chronostack}
labels={'chronostack':['ChronoStack','brayevalerien/ChronoStack']}
def register(reg):
 reg('chronostack','python',['-B','/tools/pyad19/run.py'],[('6 7 *','42\n'),('3 dup +','6\n'),(chronostack('a"b\nx\n'),'a"b\nx\n')],'github.com/brayevalerien/ChronoStack')

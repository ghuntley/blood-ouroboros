import json
def emit(s):
 assert s.endswith('\n') and s.isascii()
 return 'puts '+json.dumps(s[:-1])+'\n'
labels={'guish':['Guish','Independent Guish procedural command subset / CPython WASI']}
wrap={'guish':emit}
controls=[('prod = { if eq(@1,0) { return 1 } else { return mul(@1,prod(sub(@1,1))) } } puts prod(6)','720\n'),('diff = { return sub(@1,@2) } puts diff(49,7)','42\n'),('n = 3 puts mul(n,n)','9\n'),(emit('hi\n"ok"\n'),'hi\n"ok"\n')]
def register(reg):reg('guish','python',['-B','/tools/spire48614c/guish.py'],controls,'rosettacode.org/wiki/Factorial#Guish')

import json
def prog(s):return 'main:\n'+s+'\nexit(0)\n'
def emit(s):
 assert s.isascii() and '\\' not in s and '\r' not in s
 return prog('{'+json.dumps(s)+'}print')
wrap={'amazinghopper':emit}
labels={'amazinghopper':['Amazing Hopper','Postfix data, variables and arithmetic / CPython WASI']}
negative=prog('{1}mul,print')
def register(reg):
 reg('amazinghopper','python',['-B','/tools/arc49755e/main.py'],[
 (prog('{6,7}mul,print'),'42'),(prog('{5}mov(n),{n,13}sub,print'),'8'),
 (prog('{2,3}add,cpy(y),{y}mul,print'),'25'),(emit('Hi "a"\n'),'Hi "a"\n')],'rosettacode.org/wiki/Category:Amazing_Hopper')

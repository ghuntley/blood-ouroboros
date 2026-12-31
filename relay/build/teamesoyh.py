import json
def qqqueue(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)+' print\n'
wrap={'qqqueue':qqqueue}
labels={'qqqueue':['QQ','jdkaplan/QQ']}
def register(reg):
 reg('qqqueue','python',['-B','/tools/teamesoyh/main.py'],[('1 2 + print','3\n'),('"hello world"\nprint','hello world\n'),(qqqueue('Hi "abc"\\\n'),'Hi "abc"\\\n')],'github.com/jdkaplan/QQ/tree/18cdf5230e9faf77a256211ab6f56393462c2f4d')

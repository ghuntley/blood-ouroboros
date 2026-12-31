import json
def kdscript(s):
 assert s.endswith('\n')
 assert '\\' not in s
 return 'echo '+json.dumps(s,ensure_ascii=False)+'\n' 
wrap={'kdscript':kdscript}
labels={'kdscript':['kdscript','KDesp73/kdscript']}
def register(reg):
 reg('kdscript','python',['-B','/tools/teamesozl/main.py'],[('echo 6 * 7','42'),('echo "Hello"\necho " World"','Hello World'),(kdscript('a"b\n'),'a"b\n')],'github.com/KDesp73/kdscript/tree/8876e9cd57708aa227c5cbd78d3a214ceae8647f')

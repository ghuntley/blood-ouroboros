import json
def orbscript(s):
 assert s.endswith('\n')
 return 'say '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'orbscript':orbscript}
labels={'orbscript':['OrbScript','mryuvraj1/OrbScript']}
def register(reg):
 reg('orbscript','python',['-B','/tools/pymmp27/run.py'],[('set n 42\nshow n\n','42\n'),('repeat 2\nsay "go"\nendrepeat\n','go\ngo\n'),(orbscript('a"b\n'),'a"b\n')],'github.com/mryuvraj1/OrbScript')

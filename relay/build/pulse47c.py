import json
def verbexx(s):
 return '@STDOUT '+json.dumps(s,ensure_ascii=False)+';\n'
wrap={'verbexx':verbexx}
labels={'verbexx':['Verbexx','Independent Verbexx subset / CPython WASI']}
def register(reg):
 reg('verbexx','python',['-B','/tools/pulse47c/run.py'],[('@VAR a b = 2 1; @SAY (@IF (a < b) then:{"low"} else:{"high"});', 'high\n'), ('@VAR a = 6; @STDOUT (a * 7);', '42')],'rosettacode.org/wiki/Category:Verbexx')

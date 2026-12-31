import json
def literal(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def politekh(s):
 return 'PleasePrint '+literal(s)+'\n'
def merilang(s):
 return 'likho('+literal(s)+')\n'
def tenon(s):
 import teamrustby
 return teamrustby.wrap['tenon'](s)+'\n'
wrap={'politekh':politekh,'merilang':merilang}
labels={'politekh':['PoliteScript','khuonghoanghuy/PoliteScript'],'merilang':['MeriLang','XploitMonk0x01/merilang']}
def register(reg):
 for n,path,tests in [
  ('politekh','prun.py',[('PleasePrint 6 * 7\n','42\n'),('PleaseLet count = 1\nPleaseSet count = count + 2\nPleasePrint count\n','3\n')]),
  ('merilang','mrun.py',[('maan a = 6\nlikho(a * 7)\n','42\n'),('agar 4 > 3 {\n likho("sahi")\n}\n','sahi\n')])]:
  reg(n,'python',['-B','/tools/pymmp37/'+path],tests+[(wrap[n]('a"b\\n\n'),'a"b\\n\n')],'github.com/'+labels[n][1])

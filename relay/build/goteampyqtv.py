import json
def silica(s):
 assert s.endswith('\n')
 return 'sfn main() { sprint('+json.dumps(s[:-1],ensure_ascii=False)+') }\n'
def slowlaggy(s):
 assert s.endswith('\n') and len(s.splitlines())==1 and s[0] not in "\"'" and s[-2] not in "\"'"
 return 'if 6 * 7 == 42:\nprintln "'+s[:-1]+'"\nendif\n'
wrap={'silica':silica,'slowlaggy':slowlaggy}
labels={'silica':['Silica','sufiyan-sabeel/silica'],'slowlaggy':['Slow-Laggy','TorhamDev/Slow-Laggy']}
def register(reg):
 for n,f,t in [('silica','silicarun',[('sfn main() { sprint(6 * 7) }','42\n'),('sfn main() { let n = 15\n sprint(n + 2) }','17\n'),(silica('a"b\nc\\d\n'),'a"b\nc\\d\n')]),('slowlaggy','slowlaggy',[('if 5 < 3:\nprintln "no"\nendif\nprintln "yes"','yes\n'),('if 25 - 8 == 17:\nprintln "right"\nendif','right\n'),(slowlaggy('abc"d\\ef\n'),'abc"d\\ef\n')])]:
  reg(n,'python',['-B','/tools/goteampyqtv/'+f+'.py'],t,'github.com/'+labels[n][1])

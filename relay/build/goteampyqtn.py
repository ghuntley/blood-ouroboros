import json
def rkdlang(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def spppy(s):
 assert s.endswith('\n')
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\x22').replace("'",r'\x27').replace('#',r'\x23')
 return "let payload be '"+body+"'\noutput: {payload}\n"
def questlang(s):
 assert s.endswith('\n') and '"' not in s
 return 'quest relay { print "'+s[:-1]+'" }\nrun quest relay\n'
wrap={'questlang':questlang,'rkdlang':rkdlang,'spppy':spppy}
labels={'questlang':['QuestLang','mehmethirkali/questlang'],'spppy':['SPP','SalajPro/SPP-Programming-Language'],'rkdlang':['RKD_Lang','RishavDas0307/RKD_Lang']}
files={'questlang':'questlang','spppy':'spprun','rkdlang':'rkdlang'}
def register(reg):
 for n,t in [('questlang',[('quest start { var n = 6 print n * 7 } run quest start','42\n'),('character mage { hp: 18 } quest read { print mage.hp } run quest read','18\n')]),('spppy',[('let n be 6\noutput: {n * 7}','42\n'),('let a be "Hi"\noutput: {a} world','Hi world\n')]),('rkdlang',[('let x = 6\nprint(x * 7)','42\n'),('if 5 > 2 { print("yes") } else { print("no") }','yes\n')])]:
  reg(n,'python',['-B','/tools/goteampyqtn/'+files[n]+'.py'],t+[(wrap[n]("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/'+labels[n][1])

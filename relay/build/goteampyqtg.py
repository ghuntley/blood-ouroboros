import json
def tpluspy(s):
 assert s.endswith('\n')
 t=s[:-1]
 if '{' in t and '}' in t:t=t.replace('{','{{').replace('}','}}')
 body=json.dumps(t,ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\x22').replace("'",r'\x27').replace('#',r'\x23')
 return "say '"+body+"'\n"
wrap={'tpluspy':tpluspy}
labels={'tpluspy':['T++','taezeem14/T-Plus-Plus']}
def register(reg):
 reg('tpluspy','python',['-B','/tools/goteampyqtg/tpluspy.py'],[('let n be 6\nsay n * 7','42\n'),('let x be 19\nsay "n={x}"','n=19\n'),(tpluspy('a"b\nc\\d{4}#\n'),'a"b\nc\\d{4}#\n')],'github.com/taezeem14/T-Plus-Plus')
 reg('thinglang','python',['-B','/tools/goteampyqtg/thinglang.py'],[('THIS total IS 42\nTHINGSAY total','42\n'),('NOTAGAIN\n THINGSAY "ok"\nTIMES IS 3','ok\nok\nok\n'),(thinglang('a"b\\c\n'),'a"b\\c\n')],'github.com/Rasa8877/ThingLang')
def thinglang(s):
 assert s.endswith('\n') and len(s.splitlines())==1 and not s.startswith('"') and not s.endswith('"\n')
 return 'THINGSAY "'+s[:-1]+'"\n'
wrap['thinglang']=thinglang
labels['thinglang']=['ThingLang','Rasa8877/ThingLang']

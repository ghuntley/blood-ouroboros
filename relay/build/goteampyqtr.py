import json
def sanitylang(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+').\n'
def ridlang(s):
 assert s.endswith('\n')
 return 'out('+json.dumps(s[:-1],ensure_ascii=False).replace(chr(92)+'"',r'\u0022')+')\nline\n'
wrap={'sanitylang':sanitylang,'ridlang':ridlang}
labels={'sanitylang':['SanityLang','Solenopsisbot/SanityLangInterpreter'],'ridlang':['RID','Aloy17/RID-language']}
def register(reg):
 for n,t in [('sanitylang',[('sure n = 6.\nprint(n * 7).','42\n'),('print("Hi" & " there").','Hi there\n')]),('ridlang',[('Let n = 6\nout(n * 7)\nline','42\n'),('Let name = "you"\nout("Hi " + name)\nline','Hi you\n')])]:
  reg(n,'python',['-B','/tools/goteampyqtr/'+n+'.py'],t+[(wrap[n]('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/'+labels[n][1])

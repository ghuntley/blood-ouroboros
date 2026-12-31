import json
def sanski(s):
 assert s.endswith('\n')
 return 'vad('+json.dumps(s[:-1],ensure_ascii=False).replace('(',r'\x28').replace('.',r'\x2e').replace("'",r'\x27')+')\n'
def quarkscript(s):
 assert s.endswith('\n') and "'" not in s
 return "stdout '"+s[:-1]+"';\n"
wrap={'quarkscript':quarkscript,'sanski':sanski}
labels={'quarkscript':['QuarkScript','ExityxXx/QuarkScript'],'sanski':['Sanski','AshwinTripathi2004/Sanski']}
def register(reg):
 for n,f,t in [('quarkscript','quarkrun','var value : Int = 6; stdout value * 7;'),('sanski','sanskyrun','karya twice(n):\n    vapasi n*2\nvad(twice(21))')]:
  reg(n,'python',['-B','/tools/goteampyqt/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])

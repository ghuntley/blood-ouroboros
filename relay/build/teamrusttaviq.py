def taviq(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'show "'+s[:-1]+'"\n'
wrap={'taviq':taviq}
labels={'taviq':['TAVIQ','TouchMeCode/TAVIQ']}
def register(reg):
 reg('taviq','teamrusttaviq',[],[('let a = 50\nshow a - 8','42\n'),('create intelligence Assistant',"Intelligence 'Assistant' created.\n"),('show "foo" + "bar"','foobar\n')],'github.com/TouchMeCode/TAVIQ')
def logos(s):
 from json import dumps
 assert s.endswith('\n')
 t=dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\u0022').replace("'",r'\u0027')
 return "emit ≔ console.log('"+t+"')\n"

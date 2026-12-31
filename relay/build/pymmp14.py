import json
def piss(s):
 assert s.endswith('\n')
 return 'leak '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
def parset(s):
 assert s.endswith('\n')
 text=s[:-1].replace('\\','\\\\').replace('\n',r'\n').replace('"',r'\x22').replace("'",r'\x27')
 return "println '"+text+"'\n"
def oimama(s):
 assert s.endswith('\n')
 text=s[:-1].replace('\\','\\\\').replace('\n',r'\n').replace('"',r'\x22').replace("'",r'\x27')
 return "mama bol('"+text+"')\n"
def quoted(s,op):
 assert s.endswith('\n') and '"' not in s
 return ''.join(op+' "'+line+'"\n' for line in s[:-1].split('\n'))
def makajscript(s):return quoted(s,'SHOW')
def minishield(s):return quoted(s,'PRINT')
wrap={'oimama':oimama,'piss':piss,'parset':parset,'makajscript':makajscript,'minishield':minishield}
labels={'oimama':['Oi Mama','TahsinRaihan/oi-mama'],'piss':['piss','WismutHansen/piss'],'parset':['Parset','skidrow8852/Parset'],'makajscript':['MakajScript','LowkMakaj/MakajScript'],'minishield':['MiniShield','sathya334/minishield']}
def register(reg):
 for key,runner,controls in [
 ('oimama','oi.py',[('dhor mama n = 7\nmama bol(n * 6)\n','42\n'),('mama bol(2 + 3)\n','5\n')]),
 ('piss','leak.py',[('puddle x = 7\nleak x * 6\n','42\n'),('valve inc(a) { flush a + 1 }\nleak inc(4)\n','5\n')]),
 ('parset','parset/run.py',[('x := 7\nprintln x * 6\n','42\n'),('println 2 + 3\n','5\n')]),
 ('makajscript','mks.py',[('SHOW 7 * 6\n','42\n'),('REPEAT 2 TIMES\nSHOW "go"\nSTOP\n','go\ngo\n')]),
 ('minishield','mini/run.py',[('SET x TO 7\nPRINT x * 6\n','42\n'),('FOR i FROM 1 TO 2\nPRINT i\nEND FOR\n','1\n2\n')])]:
  reg(key,'python',['-B','/tools/pymmp14/'+runner],controls+[(wrap[key]('a\\b\n'),'a\\b\n')],'github.com/'+labels[key][1])

def poemqs(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'Say "'+s[:-1]+'"\n'
def parstr(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n')
 return "yaz ('"+t+"')\n"
wrap={'poemqs':poemqs,'parstr':parstr}
labels={'poemqs':['PoemScript','qs-netizen/Poem-Script'],'parstr':['PARS','Omerfaruk-aydn/Pars']}
def register(reg):
 for key,runner,tests in [
  ('poemqs','poem',[('Set x to 42\nSay x\n','42\n'),('Repeat 2 times\n    Say "hi"\n','hi\nhi\n'),(poemqs("a'b\\n\n"),"a'b\\n\n")]),
  ('parstr','parsrun',[('x = 6\nyaz (x*7)\n','42\n'),('2 kez tekrarla i\nyaz: merhaba\nson\n','merhaba\nmerhaba\n'),(parstr('a"b\\n\n'),'a"b\\n\n')])]:
  reg(key,'python',['-B','/tools/pymmp51/'+runner+'.py'],tests,'github.com/'+labels[key][1])

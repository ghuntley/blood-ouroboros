from goteaml import line
def xepro(s):
 t=line(s)
 assert ' ' in t and '\n' not in t
 def q(v):
  return "'"+v.replace(chr(92),chr(92)*2).replace("'",r'\x27').replace('"',r'\x22').replace(' ',r'\x20')+"'"
 a,b=t.split(' ',1)
 return ',Math '+q(a+' ')+' + '+q(b)+'\n'
wrap={'xepro':xepro}
labels={'xepro':['XEPro','ConnorTippets/XEProInterpreter']}
def register(reg):
 reg('xepro','python',['-B','/tools/pymuz45/start.py','-nc','-'],[(",Math 6 * 7\n",'42\n'),('.Echo "hello world"\n','hello world\n'),(xepro('abc x\'y\\Z\n'),'abc x\'y\\Z\n')],'github.com/ConnorTippets/XEProInterpreter')

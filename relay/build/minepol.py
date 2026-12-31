def minipol(s):
 assert s.endswith('\n')
 x=s[:-1]
 q,r=sorted(['"',"'"],key=x.count)
 return 'imprimir '+q+x.replace(q,q+'+'+r+q+r+'+'+q)+q+'\n'
wrap={'minipol':minipol}
labels={'minipol':['Mini Spanish–Polish','Flavio-Balbuena-Escobar/Mini-Spanish_Polish-Python-interpreter']}
def register(reg):
 reg('minipol','python',['-B','/tools/minepol/run.py'],[('a = 6\nimprimir a * 7\n','42.0\n'),('wypisz "A"+"da"\n','Ada\n'),(minipol('π"\\q\'\n'),'π"\\q\'\n')],'github.com/Flavio-Balbuena-Escobar/Mini-Spanish_Polish-Python-interpreter/tree/5dd7dbecc1e93260a7cd46620088ee53c2b867fa')

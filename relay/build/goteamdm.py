import re
from goteaml import line
def igcse(s):
 t=line(s)
 assert '"' not in t and chr(10) not in t
 return 'OUTPUT "'+t+'"\n'
def rista(s):
 t=line(s)
 terms=['chr('+str(ord(x))+')' if i%2 else '᚛'+x+'᚜' for i,x in enumerate(re.split(r'(["\\᚛᚜\n\t])',t)) if x]
 return 'print('+('+'.join(terms) if terms else '᚛᚜')+')᛬\n'
wrap={'igcse':igcse,'rista':rista}
labels={'igcse':['Cambridge IGCSE pseudocode','ang083ntu2/igcseinterpreter'],'rista':['Rista','naki0227/rista']}
def register(reg):
 reg('igcse','goteamdmigcse',[],[('DECLARE a : INTEGER\na <-- 6\nOUTPUT a * 7','42\n'),(igcse('abc\n'),'abc\n')],'github.com/ang083ntu2/igcseinterpreter')
 reg('rista','goteamdmrista',[],[('answer := 6*7᛬\nprint(answer)᛬','42\n'),(rista('a"b\n'),'a"b\n')],'github.com/naki0227/rista')

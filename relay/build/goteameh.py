from json import dumps
from goteaml import line
def dadlang(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1]
 for c in '{}«»':t=t.replace(c,chr(92)+c)
 return 'اطبع(«'+t+'»)\n'
def qurtc(s):
 import re
 t=line(s)
 assert not re.search(r'(?<!\\)(?:\\\\)*"',t)
 return 'функция ештеңе негізгі() { жаз("'+t+'"); }\n'
wrap={'dadlang':dadlang,'qurtc':qurtc}
labels={'dadlang':['Ḍād (ضاد)','mtwalli/dad-lang'],'qurtc':['Qurt (Құрт)','Ualikhan21/qurtc']}
def register(reg):
 reg('dadlang','goteamehdadlang',[],[('اطبع(6 * 7)','42\n'),(dadlang('a"b\n'),'a"b\n')],'github.com/mtwalli/dad-lang')
 reg('qurtc','goteamehqurtc',[],[('функция ештеңе негізгі() { жаз(6 * 7); }','42\n'),(qurtc('abc\n'),'abc\n')],'github.com/Ualikhan21/qurtc')

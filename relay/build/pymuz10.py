from json import dumps
from goteaml import line
def pyweft(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
def pyzlang(s):return 'show '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'pyweft':pyweft,'pyzlang':pyzlang}
labels={'pyweft':['Weft (branchless)','llm-generated-lang/weft'],'pyzlang':['ZLang (Zaid Sahibole)','zaidbuilds-dotcom/ZLang']}
def register(reg):
 reg('pyweft','python',['-B','/tools/pymuz10/wf.py'],[('print(6 * 7)\n','42\n'),('print(select(false, 1, 8))\n','8\n'),(pyweft('A"\\\nB\n'),'A"\\\nB\n')],'github.com/llm-generated-lang/weft')
 reg('pyzlang','python',['-B','/tools/pymuz10/zl.py'],[('make x = 6\nshow x * 7\n','42\n'),('make name = "Zaid"\nshow "Hello, " + name\n','Hello, Zaid\n'),(pyzlang('A"\\\nB\n'),'A"\\\nB\n')],'github.com/zaidbuilds-dotcom/ZLang')

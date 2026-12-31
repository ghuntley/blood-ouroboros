from goteaml import line
from json import dumps
def vendetta(s):return 'echo '+dumps(line(s),ensure_ascii=False)+'\n'
def zubaan(s):
 t=line(s)
 assert '"' not in t and '\n' not in t and not t.endswith('\\')
 return 'arz.kia("'+t+'");\n'
wrap={'vendetta':vendetta,'zubaan':zubaan}
labels={'vendetta':['Vendetta','HackerDefuse/vendetta'],'zubaan':['Zubaan-e-Ghalib','codewithalphadotcom/Zubaan-e-Ghalib']}
def register(reg):
 for n,f,t,a in [('vendetta','ven','mask x = 6\necho x * 7\n','42.0\n'),('zubaan','zu','kehdo x hai 35 jama 7; arz.kia(x);\n','42\n')]:
  reg(n,'python',['-B','/tools/pymuz5/'+f+'.py'],[(t,a),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])

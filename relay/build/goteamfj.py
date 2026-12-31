from goteaml import line
from json import dumps
def calyre(s):
 t=line(s)
 assert '"""' not in t and not t.endswith('"')
 return 'print("""'+t+'""")\n'
def nilo(s):return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
def orblang(s):return 'PRINT '+dumps(line(s),ensure_ascii=False)+'\n'
def sprigpy(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'calyre':calyre,'nilo':nilo,'orblang':orblang,'sprigpy':sprigpy}
labels={'calyre':['Calyre','Matt-The-Generico/calyre'],'nilo':['Nilo','jack-low/nilo-lang'],'orblang':['Orb','Aviato-Dynamics/ORBLANG'],'sprigpy':['Sprig (abudahoom)','abudahoom/sprig-language']}
def register(reg):
 for n,f,t in [('calyre','crun','let x = 7\nprint(x * 6)'),('nilo','nrun','let n = 6; print(n * 7);'),('orblang','orun','DIM n AS INT = 6\nPRINT n * 7'),('sprigpy','srun','fn times(x) { return x * 7 }\nfor n in [6] { print(times(n)) }')]:
  reg(n,'python',['-B','/tools/goteamfj/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])

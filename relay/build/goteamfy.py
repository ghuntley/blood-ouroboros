from goteaml import line
from json import dumps
def samrat(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
def vibescript(s):return 'spill_the_tea '+dumps(line(s),ensure_ascii=False)+';\n'
wrap={'samrat':samrat,'vibescript':vibescript}
labels={'samrat':['Samrat','GamingOP69/Programming-Language'],'vibescript':['VibeScript','shivamChauhan9389/Mini-Programming-Language-MPL-']}
def register(reg):
 for n,f,t in [('samrat','s','print(6 * 7)'),('vibescript','v','spill_the_tea 6 * 7;')]:
  reg(n,'python',['-B','/tools/goteamfy/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"bc\n'),'a"bc\n')],'github.com/'+labels[n][1])

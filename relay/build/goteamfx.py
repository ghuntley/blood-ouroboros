from json import dumps
from goteaml import line
def plain(s):
 assert ' plus ' not in s.lower() and not line(s).endswith('.') and '\n' not in line(s)
 return 'Show '+line(s)+'.\n'
def void(s):
 assert '#(' not in s
 return 'echo '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'plainscript':plain,'voidreact':void}
labels={'plainscript':['PlainScript','kaizen170845-cmyk/PlainScript'],'voidreact':['Void (reactive)','voidparagon34/void']}
def register(reg):
 for n,f,t in [('plainscript','plainscript','Show 36 plus 6.'),('voidreact','v','echo 6 * 7')]:
  reg(n,'python',['-B','/tools/goteamfx/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"bc\n'),'a"bc\n')],'github.com/'+labels[n][1])

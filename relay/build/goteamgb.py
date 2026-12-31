from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def snake(s):
 assert '${' not in s
 return 'show '+q(s)+'\n'
def ember(s):return 'print('+q(s)+')\n'
def rex(s):return 'rex.show('+q(s)+')\n'
wrap={'snakegov':snake,'emberram':ember,'rexza':rex}
labels={'snakegov':['Snake (govindevern)','govindevern/snake'],'emberram':['Ember (ramsaran70707)','ramsaran70707/ember-lang'],'rexza':['Rex (Alysium)','alysiumcorporationstudios/Rex-Programming-Lang']}
def register(reg):
 for n,f,t in [('snakegov','s','let n = 6\nshow n * 7'),('emberram','e','let n = 7\nprint(6 * n)'),('rexza','r','rex.show(6 * 7)')]:
  reg(n,'python',['-B','/tools/goteamgb/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"bc\n'),'a"bc\n')],'github.com/'+labels[n][1])

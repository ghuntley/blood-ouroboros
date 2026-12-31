from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def lumapy(s):return 'print('+q(s)+');\n'
def tarnish(s):
 assert '\n' not in line(s)
 return 'gleam '+q(s)+'\n'
def sproutvm(s):return 'print '+q(s)+';\n'
wrap={'lumapy':lumapy,'tarnish':tarnish,'sproutvm':sproutvm}
labels={'lumapy':['Luma (Compilerlab)','thanhmaitran/compilerlab-luma'],'tarnish':['TARNISH','teodoucet29-ux/tarnish-esolang'],'sproutvm':['Sprout (parthbagwe)','parthbagwe/sprout-bytecode-vm']}
def register(reg):
 for n,f,t,r in [('lumapy','l','let x: int = 6; print(x*7);','42'),('tarnish','t','forge greeting = "Hello, world!"\ngleam greeting','Hello, world'),('sproutvm','s','fn m(x){return x*7;} print m(6);','42')]:
  reg(n,'python',['-B','/tools/goteamfu/'+f+'.py'],[(t,r+'\n'),(wrap[n]('a"bc\n'),'a"bc\n')],'github.com/'+labels[n][1])

from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def projectlang(s):return 'print('+q(s)+');\n'
def forgepy(s):return 'fn main() { print('+q(s)+'); }\n'
def vibes(s):return 'manifesting '+q(s)+'\n'
wrap={'projectlang':projectlang,'forgepy':forgepy,'vibes':vibes}
labels={'projectlang':['Project Lang','Subhadeeppaulv/Project_Lang'],'forgepy':['Forge (Apurba94)','Apurba94/forge-lang'],'vibes':['Vibes','Harshit-Gupta-2005/Vibes_Lang']}
def register(reg):
 for n,f,t in [('projectlang','l','func m(x){return x*7;} print(m(6));'),('forgepy','f','fn m(x: int) -> int {return x*6;} fn main(){print(m(7));}'),('vibes','v','x vibes with 6\ny vibes with 7\nmanifesting x * y')]:
  reg(n,'python',['-B','/tools/goteamft/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])

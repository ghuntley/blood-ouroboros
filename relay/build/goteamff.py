from goteaml import line
from json import dumps
def kira(s):return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
def vellum(s):
 assert chr(13) not in s
 return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
def dive(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'kira':kira,'vellum':vellum,'dive':dive}
labels={'kira':['Kira','limem01/kira-lang'],'vellum':['Vellum','heykodex/vellum'],'dive':['Dive','kelvinn2w/dive-lang']}
def register(reg):
 for n,f,t in [('kira','krun','const n = 6\nfn times(x) { x * n }\nprint(times(7))'),('vellum','vrun','let a = [7, 6]\nprint(sorted(a)[0] * a[0])'),('dive','drun','function times(n):\n    return n * 7\nprint(times(6))')]:
  reg(n,'python',['-B','/tools/goteamff/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])

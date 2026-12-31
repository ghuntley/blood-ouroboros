from json import dumps

def fe(s):
 assert s.endswith('\n')
 return '(print '+dumps(s[:-1],ensure_ascii=False)+')\n'
def umka(s):
 return 'fn main() { printf("%s", '+dumps(s,ensure_ascii=False)+') }\n'
wrap={'fe':fe,'umka':umka}
labels={'fe':['fe','rxi/fe'],'umka':['Umka','vtereshkov/umka-lang']}
def register(reg):
 reg('fe','cmorefe',[],[('(= sq (fn (x) (* x x))) (print (sq 8))','64\n'),("(print (car '(abc def)))",'abc\n'),(fe('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/rxi/fe')
 reg('umka','cmoreumka',[],[('fn main(){printf("%d",6*7)}','42'),('fn sq(x: int): int {return x*x}\nfn main(){printf("%d",sq(8))}','64'),(umka('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/vtereshkov/umka-lang')

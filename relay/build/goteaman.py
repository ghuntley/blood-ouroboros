from json import dumps
from goteaml import line
def av(expr):return 'pckg main; fun main() | void { print('+expr+'); }\n'
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={
 'smalltalk':lambda s:"'"+line(s).replace("'","''")+"'\n",
 'gates':lambda s:q(s)+'\n',
 'evalfilter':lambda s:'print('+dumps(s,ensure_ascii=False)+'); return true;\n',
 'avenir':lambda s:av(q(s)),
}
rows=[
 ('smalltalk','Smalltalk','SealNTibbers/GotalkInterpreter','(6 * 7) printString'),
 ('gates','Gates','lujjjh/gates','6 * 7'),
 ('evalfilter','eval-filter','skx/evalfilter','if (7 > 6) { print(6 * 7); } return true;'),
 ('avenir','Avenir','Avenir-lang/Avenir','pckg main; fun main() | void { var x | int = 6; print(x * 7); }'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteaman'+n,[],[(a,'42' if n=='evalfilter' else '42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)

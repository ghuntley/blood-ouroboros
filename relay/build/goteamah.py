from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def npp(s):
 assert '"' not in s
 return 'suna "'+line(s)+'";\n'
wrap={
 'drift':lambda s:'print('+dumps(s,ensure_ascii=False)+')\n',
 'prismlang':lambda s:'print('+q(s)+')\n',
 'molt':lambda s:'import "std:io"\nio.print('+q(s)+')\n',
 'fucklang':lambda s:'fuck '+q(s)+'\n',
 'yal':lambda s:'(print '+q(s)+')\n',
 'yacal':lambda s:q(s)+'\n',
 'plan':lambda s:'println('+q(s)+');\n',
 'npp':npp,
}
rows=[
 ('drift','Drift','Mustafa4ngin/Drift','fn double(x: int) -> int { x * 2 }\nprint(double(21))'),
 ('prismlang','PrismLang','Mustafa4ngin/PrismLang','let x = 6\nprint(`${x * 7}`)'),
 ('molt','Molt','OMouta/molt-lang','import "std:io"\nio.print(6*7)'),
 ('fucklang','FuckLang','CaoHaoran-Dev/FuckLang','fuck 6*7'),
 ('yal','YAL','skx/yal','(let* (x 6) (print (* x 7)))'),
 ('yacal','YACAL','bragov4ik/yacal','(cond (> 7 6) (* 6 7) 0)'),
 ('plan','PLAN','PicoTools/plan','println(6*7);'),
 ('npp','Nasty Plus Plus','salillakra/npp','suna 6*7;'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamah'+n,[],[(a,'42' if n=='drift' else '42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
def pointfree(s):
 # JSON encoding an empty string yields two quotes. Use the first as a delimiter.
 first,*rest=s.split('"')
 return '"'+first+'"'+''.join(' "" >json 0 at + "'+chunk+'" +' for chunk in rest)+'\n'

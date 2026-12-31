from json import dumps
from goteaml import line
def q(s):return dumps(s,ensure_ascii=False)
def fim(x):
 return "Dear Princess Celestia: Relay.\nToday I learned output.\nI said "+x+".\nThat's all about output.\nYour faithful student, Robin.\n"
wrap={
 'ual':lambda s:'print('+q(s)+')\n',
 'mica_auzzy':lambda s:'print('+q(line(s))+');\n',
 'fim':lambda s:fim(q(line(s))),
}
rows=[
 ('fim','FiM++','Jaezmien/fim',(fim('6 times 7'),'42\n')),
 ('ual','ual','ha1tch/ual',('print(6*7)','42')),
 ('mica_auzzy','Mica (Auzzy)','auzzybuilds/mica',('fn scale(n){return n*7;} print(scale(6));','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamab'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)

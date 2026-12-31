from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def pipe(s):
 assert "'" not in s and '\\' not in s and '\n' not in line(s)
 return "`"+line(s).replace(chr(96),chr(96)+' + "`" + '+chr(96))+"`\n"
wrap={
 'pipelang':pipe,
 'fixmarge':lambda s:q(s)+' redogh\n',
 'lito':lambda s:'println('+q(s)+')\n',
}
rows=[
 ('pipelang','PIPE Lang','renatopp/pipelang',('if true { 42 } else { 0 }','42\n')),
 ('fixmarge','fiXmArgeScript','otnc/fiXmArgeScript',('(6 * 7) redogh\n','42\n')),
 ('lito','Lito','robotii/lito',('println(123 class name)','Integer\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamap'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)

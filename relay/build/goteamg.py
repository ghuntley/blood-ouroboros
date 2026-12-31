from json import dumps as q
def line(s):
 assert s.endswith('\n')
 return s[:-1]
wrap={
 'jin':lambda s:'print('+q(line(s)).replace('{','{{').replace('}','}}')+')\n',
 'sprout':lambda s:'print('+q(line(s))+')\n',
 'fal':lambda s:'escribe '+q(line(s))+'\n',
}
rows=[
 ('jin','Jin','jojin1709/jin',('print(6*7)','42\n'),('print("a{{b}}")','a{b}\n')),
 ('fal','Fal','NissanBoss/Fal',('escribe 6 por 7','42\n'),('escribe "Hola"','Hola\n')),
 ('sprout','Sprout','DanielCuevas1208/sprout-lang',('print(6*7)','42\n'),('print("hello")','hello\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamg'+n,[],[a,b],'github.com/'+url)
